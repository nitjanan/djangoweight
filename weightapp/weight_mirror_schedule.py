# -*- coding: utf-8 -*-
"""ตารางเวลาส่งสำเนาข้อมูลชั่ง (weight_mirror) ของแต่ละตาชั่ง

แบ่งตาชั่งเป็น 3 กลุ่มตามจำนวนรายการชั่งเข้า/ออกต่อวัน แล้วให้แต่ละตาชั่งส่งในวินาทีที่ไม่ตรงกัน
ไม่ให้ตาชั่งหลายสิบตัวยิง server พร้อมกัน (WAF บล็อก) ; ตัวเลขอ้างอิงจากข้อมูลจริงเดือน 08/2026 :
    A >= 150 รายการ/วัน ส่งทุก 5 นาที ; B 50-149 ทุก 10 นาที ; C < 50 ทุก 15 นาที

ค่าที่ตาชั่งได้รับ (next_payload) :
    enabled       ส่งได้หรือไม่ (ต้องเปิดทั้งแถว '*' และแถวของตาชั่ง)
    interval_min  รอบส่ง
    offset_sec    วินาทีที่เลื่อนในรอบ : ส่งเมื่อ (วินาทีของวัน - offset_sec) หาร (interval_min*60) ลงตัว
    pause_until   ห้ามส่งก่อนเวลานี้ (null = ไม่หยุด)
    max_batches   ส่งค้างได้ไม่เกินกี่ชุดต่อรอบ
"""
import zlib
from datetime import date, timedelta

from django.db.models import Count

from weightapp.models import BaseWeightStation, Weight, WeightMirrorStationConfig

TIER_INTERVAL_MIN = {'A': 5, 'B': 10, 'C': 15}
TIER_A_MIN_EVENTS = 150
TIER_B_MIN_EVENTS = 50
# ช่วงที่กระจายวินาทีเลื่อนของทุกตาชั่ง = รอบของกลุ่ม B
SPREAD_SEC = 600
MAX_BATCHES_PER_RUN = 3
MIN_INTERVAL_MIN = 1
MAX_INTERVAL_MIN = 120


def tier_for(events_per_day):
    if events_per_day >= TIER_A_MIN_EVENTS:
        return 'A'
    if events_per_day >= TIER_B_MIN_EVENTS:
        return 'B'
    return 'C'


def interval_of(cfg):
    if cfg.interval_min:
        return max(MIN_INTERVAL_MIN, min(MAX_INTERVAL_MIN, int(cfg.interval_min)))
    return TIER_INTERVAL_MIN.get(cfg.tier, TIER_INTERVAL_MIN['B'])


def station_status(cfg, now):
    """สถานะการส่งของตาชั่ง ใช้ทั้งหน้า admin และหน้าสำรองข้อมูลชั่ง (weight/mirror/)"""
    if cfg.station_code == WeightMirrorStationConfig.GLOBAL:
        return 'สวิตช์รวม'
    if not cfg.enabled:
        return 'ปิด'
    if cfg.pause_until and cfg.pause_until > now:
        return 'หยุดพัก'
    if cfg.last_seen_at is None:
        return 'ยังไม่เคยส่ง'
    if cfg.last_client_error:
        return 'มี error'
    # ส่งเฉพาะตอนมีข้อมูล : เงียบนานในเวลางานอาจแค่ไม่มีรถชั่ง ใช้ดูประกอบกับ last_pending
    if now - cfg.last_seen_at > timedelta(minutes=interval_of(cfg) * 6):
        return 'เงียบ'
    return 'ปกติ'


def _hash_offset(station_code, interval_min):
    # ตาชั่งใหม่ที่ยังไม่ผ่านการคำนวณตอนกลางคืน : ได้วินาทีเลื่อนคงที่จากรหัสตาชั่ง
    return zlib.crc32(station_code.encode('utf-8')) % (interval_min * 60)


def global_config():
    cfg, _ = WeightMirrorStationConfig.objects.get_or_create(
        station_code=WeightMirrorStationConfig.GLOBAL, defaults={'enabled': False})
    return cfg


def station_config(station_code):
    """แถวของตาชั่ง ; ตาชั่งที่ไม่เคยเห็นจะถูกสร้างแบบปิดไว้ (เปิดทีละตาชั่งจาก admin)"""
    if not station_code:
        return None
    cfg = WeightMirrorStationConfig.objects.filter(station_code=station_code).first()
    if cfg is None:
        cfg, _ = WeightMirrorStationConfig.objects.get_or_create(
            station_code=station_code,
            defaults={'enabled': False, 'tier': 'B',
                      'offset_sec': _hash_offset(station_code, TIER_INTERVAL_MIN['B'])})
    return cfg


def next_payload(cfg, gcfg, now):
    """ค่าตั้งค่ารอบถัดไปที่ส่งกลับให้ตาชั่ง ; cfg = None เมื่อตาชั่งไม่ได้ส่ง station_code มา"""
    enabled = bool(gcfg.enabled and cfg is not None and cfg.enabled)
    interval_min = interval_of(cfg) if cfg is not None else TIER_INTERVAL_MIN['B']
    offset_sec = (cfg.offset_sec if cfg is not None else 0) % (interval_min * 60)

    pauses = [p for p in (gcfg.pause_until, cfg.pause_until if cfg is not None else None) if p and p > now]
    pause_until = max(pauses) if pauses else None
    return {
        'enabled': enabled,
        'interval_min': interval_min,
        'offset_sec': offset_sec,
        'pause_until': pause_until.isoformat() if pause_until else None,
        'max_batches': MAX_BATCHES_PER_RUN,
    }


def events_per_day(days=30, today=None):
    """{bws: รายการชั่งเข้า/ออกต่อวันทำงาน} จากตาราง weight (ข้อมูลที่อัพโหลดแล้ว) ; 1 ใบชั่ง = 2 รายการ"""
    today = today or date.today()
    start = today - timedelta(days=days)
    rows = (Weight.objects
            .filter(date__gte=start, date__lt=today, is_cancel=False, bws__isnull=False)
            .values('bws', 'date')
            .annotate(n=Count('pk')))
    total, workdays = {}, {}
    for r in rows:
        total[r['bws']] = total.get(r['bws'], 0) + r['n'] * 2
        workdays[r['bws']] = workdays.get(r['bws'], 0) + 1
    return {bws: round(total[bws] / workdays[bws]) for bws in total}


def recompute(days=30, today=None, dry_run=False):
    """คำนวณกลุ่มและวินาทีเลื่อนของทุกตาชั่งใหม่ ; ตาชั่งที่ล็อกกลุ่มเอง (tier_manual) คงกลุ่มเดิม

    เรียงตาชั่งจากงานเยอะไปน้อย แล้วกระจายวินาทีเลื่อนให้ห่างกันเท่าๆ กันในช่วง 10 นาที
    คืนค่า list ของ (station_code, tier, interval_min, offset_sec, events_per_day)
    """
    counts = events_per_day(days, today)
    configs = {c.station_code: c for c in
               WeightMirrorStationConfig.objects.exclude(station_code=WeightMirrorStationConfig.GLOBAL)}
    # ตาชั่งที่ยังไม่มีแถว (มียอดชั่ง หรืออยู่ใน base_weight_station แต่ยังไม่มียอด เช่นสถานีใหม่) : สร้างแบบปิดไว้
    # สถานีใหม่ที่ยังไม่มียอดได้กลุ่ม C ไปก่อน ; ถ้ารู้ว่างานเยอะ ให้ตั้งกลุ่มเองใน admin แล้วติ๊กล็อกกลุ่ม
    for bws in set(counts) | set(BaseWeightStation.objects.values_list('id', flat=True)):
        if bws and bws not in configs:
            configs[bws] = WeightMirrorStationConfig(station_code=bws, enabled=False)

    for code, cfg in configs.items():
        cfg.events_per_day = counts.get(code, 0)
        if not cfg.tier_manual:
            cfg.tier = tier_for(cfg.events_per_day)

    ordered = sorted(configs.values(), key=lambda c: (-c.events_per_day, c.station_code))
    n = len(ordered) or 1
    result = []
    for i, cfg in enumerate(ordered):
        cfg.offset_sec = int(i * SPREAD_SEC / n) % (interval_of(cfg) * 60)
        result.append((cfg.station_code, cfg.tier, interval_of(cfg), cfg.offset_sec, cfg.events_per_day))
        if not dry_run:
            cfg.save()
    return result
