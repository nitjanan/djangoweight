# -*- coding: utf-8 -*-
"""หน้าเว็บ "สำรองข้อมูลชั่ง" (weight/mirror/) : ดูสำเนาข้อมูลชั่งที่ตาชั่งส่งขึ้นมาตลอดวัน

เฉพาะ superuser ; แสดงตามแท็บบริษัทที่เลือก : ตาชั่งของบริษัทนั้นใน base_weight_station
หรือ mine_code ของสำเนา (= BaseCompany.code ; ตาชั่งใหม่ที่ยังไม่มีใน base_weight_station)
ข้อมูลในหน้านี้เป็นสำเนาไว้กู้ local DB ของตาชั่ง ไม่ใช่รายการชั่งจริง (รายการจริงอยู่ที่ Weight Table)
API ที่ตาชั่งใช้อยู่ที่ views_weight_mirror.py
"""
from datetime import datetime

from django.contrib.auth.decorators import login_required
from django.core.exceptions import PermissionDenied
from django.core.paginator import Paginator
from django.db.models import Count, Max, Q
from django.shortcuts import redirect, render
from django.utils.dateparse import parse_date

from weightapp.models import BaseWeightStation, WeightMirror, WeightMirrorStationConfig
from weightapp.views import findCompanyIn
from weightapp.weight_mirror_schedule import interval_of, station_status

PAGE_SIZE = 25

# ชื่อคอลัมน์ local ของตาชั่ง (คีย์ใน payload) -> ชื่อ field ฝั่ง server (Weight)
# กลับด้านจาก ServerToLocal ใน WeightMirrorRestore.cs (โปรแกรมตาชั่ง) ; แก้ที่นั่นต้องแก้ที่นี่ด้วย
LOCAL_TO_SERVER = {
    'weight_id': 'weight_id', 'วันที่': 'date', 'วันที่ชั่งเข้า': 'date_in', 'วันที่ชั่งออก': 'date_out',
    'เวลาชั่งเข้า': 'time_in', 'เวลาชั่งออก': 'time_out', 'เลขที่เอกสาร': 'doc_id',
    'รหัสทะเบียนรถ': 'car_registration', 'ทะเบียนรถ': 'car_registration_name', 'จังหวัด': 'province',
    'รหัสคนขับ': 'driver', 'คนขับ': 'driver_name', 'รหัสลูกค้า': 'customer', 'ลูกค้า': 'customer_name',
    'site_id': 'site', 'หน้างาน': 'site_name', 'mill_id': 'mill', 'โรงโม่': 'mill_name',
    'stone_type_id': 'stone_type', 'ชนิดหิน': 'stone_type_name', 'จ่ายเงิน': 'pay',
    'รหัสผู้ชั่ง': 'scale_id', 'ชื่อผู้ชั่ง': 'scale_name', 'รหัสผู้ตัก': 'scoop', 'ชื่อผู้ตัก': 'scoop_name',
    'ชนิดvat': 'vat_type', 'ประเภทหิน': 'stone_color', 'car_team_id': 'car_team', 'ทีม': 'car_team_name',
    'ล้าง': 'clean_type', 'ขนส่ง': 'transport', 'หมายเหตุ': 'note', 'ค่าขนส่ง': 'ship_cost',
    'carry_type_name': 'carry_type_name', 'line_type': 'line_type', 'ลักษณะถุง': 'bag_type',
    'ชนิดปุ๋ย': 'fertilizer_name', 'น้ำหนักบรรจุ': 'pack_weight', 'ราคาตัน': 'price_per_ton', 'vat': 'vat',
    'คิว': 'q', 'จำนวณเงิน': 'amount', 'จำนวนเงินสุทธิ': 'amount_vat', 'น้ำหนักรถ': 'weight_in',
    'น้ำหนักรวม': 'weight_out', 'น้ำหนักสินค้า': 'weight_total', 'oil_content': 'oil_content',
    'origin_weight': 'origin_weight', 'origin_q': 'origin_q', 'ค่าบรรทุก': 'freight_cost', 'จำนวนตัน': 'ton',
    'จำนวนกระสอบ': 'sack', 'ค่าขึ้น': 'price_up', 'ค่าลง': 'price_down', 'ค่าขึ้นรวม': 'price_up_total',
    'ค่าลงรวม': 'price_down_total', 'ค่าบรรทุกรวม': 'freight_cost_total',
    'base_weight_station_name': 'base_weight_station_name', 'is_s': 'is_s', 'is_cancel': 'is_cancel',
    'exp_bill': 'exp_bill', 'exp_change': 'exp_change', 'exp_remission': 'exp_remission',
    'exp_note': 'exp_note', 'exp_type': 'exp_type', 'bws': 'bws', 'do_doc_no': 'do_doc_no',
    'stone_desc': 'stone_desc',
}

# คอลัมน์ใน Weight Table ที่ใช้ชื่อ field ต่างจากข้างบน (ชื่อจากตารางที่ join)
_TABLE_ALIAS = {
    'customer__customer_name': 'customer_name', 'mill__mill_name': 'mill_name',
    'stone_type__base_stone_type_name': 'stone_type_name', 'site_display': 'site_name',
}

# field ที่ไม่มีในหน้า Weight Table : ตั้งชื่อเรียกแบบเดียวกัน (verbose_name ใน model เป็นภาษาอังกฤษ)
_EXTRA_LABELS = {
    'weight_id': 'weight_id', 'date_in': 'วันที่ชั่งเข้า', 'date_out': 'วันที่ชั่งออก',
    'car_registration': 'รหัสทะเบียนรถ', 'driver': 'รหัสผู้ขับ', 'customer': 'รหัสลูกค้า',
    'site': 'รหัสปลายทาง', 'mill': 'รหัสต้นทาง', 'stone_type': 'รหัสชนิดหิน', 'scale_id': 'รหัสผู้ชั่ง',
    'scoop': 'รหัสผู้ตัก', 'car_team': 'รหัสทีม', 'ship_cost': 'ค่าขนส่ง', 'bag_type': 'ลักษณะถุง',
    'fertilizer_name': 'ชนิดปุ๋ย', 'pack_weight': 'น้ำหนักบรรจุ', 'freight_cost': 'ค่าบรรทุก', 'ton': 'จำนวนตัน',
    'sack': 'จำนวนกระสอบ', 'price_up': 'ค่าขึ้น', 'price_down': 'ค่าลง', 'price_up_total': 'ค่าขึ้นรวม',
    'price_down_total': 'ค่าลงรวม', 'freight_cost_total': 'ค่าบรรทุกรวม', 'exp_bill': 'บิลส่งออก',
    'exp_change': 'เปลี่ยนแปลง (ส่งออก)', 'exp_remission': 'ลดหย่อน (ส่งออก)', 'exp_note': 'หมายเหตุส่งออก',
    'exp_type': 'ประเภทส่งออก', 'bws': 'รหัสตาชั่ง',
}

# คีย์ของตาชั่งที่ไม่มีใน server (มีเฉพาะในตาชั่ง)
_LOCAL_ONLY_LABELS = {'do_id': 'รหัสใบสั่งขาย (ตาชั่ง)'}


def _detail_fields():
    """[(คีย์ใน payload, ชื่อเรียกตามหน้า Weight Table)] เรียงตามคอลัมน์ Weight Table แล้วตามด้วยช่องอื่น"""
    from weightapp.views import WEIGHT_TABLE_EXPORT_COLUMNS
    server_to_local = {v: k for k, v in LOCAL_TO_SERVER.items()}
    fields, seen = [], set()
    for field, label, _fmt in WEIGHT_TABLE_EXPORT_COLUMNS:
        local = server_to_local.get(_TABLE_ALIAS.get(field, field))
        if local and local not in seen:
            fields.append((local, str(label)))
            seen.add(local)
    for local, server in LOCAL_TO_SERVER.items():
        if local not in seen:
            fields.append((local, _EXTRA_LABELS.get(server, server)))
            seen.add(local)
    for local, label in _LOCAL_ONLY_LABELS.items():
        if local not in seen:
            fields.append((local, label))
    return fields


DETAIL_FIELDS = _detail_fields()

# ช่องค้นหาข้อความ : หาในคีย์เหล่านี้ของ payload (ชื่อคอลัมน์ตาราง weight ฝั่งตาชั่ง)
SEARCH_KEYS = ('เลขที่เอกสาร', 'ทะเบียนรถ', 'ลูกค้า', 'do_doc_no')

ACTION_LABELS = dict(WeightMirror.ACTION_CHOICES)

# สถานะการส่ง -> สี badge
STATUS_CLASS = {
    'ปกติ': 'success', 'เงียบ': 'warning', 'มี error': 'danger', 'หยุดพัก': 'warning',
    'ยังไม่เคยส่ง': 'secondary', 'ปิด': 'secondary', 'ไม่มีตาราง': 'secondary',
}


def _row(m):
    """ดึงช่องที่ใช้แสดงในตารางออกจาก payload ; payload ทั้งแถวส่งให้หน้าต่างรายละเอียดด้วย"""
    p = m.payload if isinstance(m.payload, dict) else {}
    return {
        'id': m.id,
        'station_code': m.station_code,
        'row_id': m.row_id,
        'action': m.action,
        'action_label': ACTION_LABELS.get(m.action, m.action),
        'rev': m.rev,
        'is_deleted': m.is_deleted,
        'is_cancel': bool(p.get('is_cancel')),
        'record_date': m.record_date,
        'received_at': m.received_at,
        'queued_at': m.queued_at,
        'doc_id': p.get('เลขที่เอกสาร') or '',
        'time_in': p.get('เวลาชั่งเข้า') or '',
        'time_out': p.get('เวลาชั่งออก') or '',
        'car': p.get('ทะเบียนรถ') or '',
        'customer': p.get('ลูกค้า') or '',
        'stone': p.get('ชนิดหิน') or p.get('ประเภทหิน') or '',
        'weight_in': p.get('น้ำหนักรถ'),
        'weight_out': p.get('น้ำหนักรวม'),
        'weight_total': p.get('น้ำหนักสินค้า'),
        'scale_name': p.get('ชื่อผู้ชั่ง') or '',
        'payload': p,
    }


def _stations(base, now):
    """สรุปต่อตาชั่ง : จำนวนสำเนา, วันที่ชั่งล่าสุด, รับเข้าล่าสุด และสถานะการส่งจากตารางส่งสำเนา"""
    rows = list(base.values('station_code', 'comp_code').annotate(
        total=Count('id'),
        deleted=Count('id', filter=Q(is_deleted=True)),
        last_record=Max('record_date'),
        last_received=Max('received_at'),
    ).order_by('station_code'))
    configs = {c.station_code: c for c in WeightMirrorStationConfig.objects.filter(
        station_code__in=[r['station_code'] for r in rows] + [WeightMirrorStationConfig.GLOBAL])}
    gcfg = configs.get(WeightMirrorStationConfig.GLOBAL)
    for r in rows:
        cfg = configs.get(r['station_code'])
        if cfg is None:
            r['status'], r['interval'], r['tier'] = 'ไม่มีตาราง', None, ''
        else:
            r['status'] = station_status(cfg, now)
            r['interval'], r['tier'] = interval_of(cfg), cfg.tier
            r['last_pending'] = cfg.last_pending
            r['last_client_error'] = cfg.last_client_error
        r['status_class'] = STATUS_CLASS.get(r['status'], 'secondary')
    return rows, (gcfg.enabled if gcfg else False)


def station_chips(company_in, params, now):
    """แถบตาชั่งบนหน้า Weight Table : ตาชั่งของบริษัทที่เลือก + สถานะสำรองข้อมูล
    query = ตัวกรองเดิม + ตาชั่งนี้ (ตัวที่เลือกอยู่ = เอาออก) เริ่มที่หน้าแรกเสมอ"""
    codes = list(BaseWeightStation.objects.filter(company__code__in=company_in)
                 .order_by('id').values_list('id', flat=True))
    configs = {c.station_code: c for c in WeightMirrorStationConfig.objects.filter(station_code__in=codes)}
    selected = params.get('bws') or ''
    chips = []
    for code in codes:
        cfg = configs.get(code)
        status = station_status(cfg, now) if cfg else 'ไม่มีตาราง'
        query = params.copy()
        for key in ('page', 'edited', 'bws'):
            query.pop(key, None)
        if code != selected:
            query['bws'] = code
        chips.append({
            'code': code, 'active': code == selected, 'query': query.urlencode(),
            'status': status, 'status_class': STATUS_CLASS.get(status, 'secondary'),
            'pending': cfg.last_pending if cfg else None, 'last_seen': cfg.last_seen_at if cfg else None,
        })
    return chips


@login_required(login_url='login')
def weightMirrorTable(request):
    if not request.user.is_superuser:
        raise PermissionDenied
    try:
        active = request.session['company_code']
        company_in = findCompanyIn(request)
    except Exception:
        return redirect('logout')

    now = datetime.now()
    codes = [c['code'] for c in company_in]
    station_ids = BaseWeightStation.objects.filter(company__code__in=codes).values('id')
    base = WeightMirror.objects.filter(Q(station_code__in=station_ids) | Q(mine_code__in=codes), table_name='weight')
    stations, global_enabled = _stations(base, now)

    # ตัวกรอง
    f = {
        'station': (request.GET.get('station') or '').strip(),
        'date_from': (request.GET.get('date_from') or '').strip(),
        'date_to': (request.GET.get('date_to') or '').strip(),
        'q': (request.GET.get('q') or '').strip(),
        'action': (request.GET.get('action') or '').strip(),
        'deleted': (request.GET.get('deleted') or '').strip(),
    }
    qs = base
    if f['station']:
        qs = qs.filter(station_code=f['station'])
    d_from, d_to = parse_date(f['date_from']) if f['date_from'] else None, parse_date(f['date_to']) if f['date_to'] else None
    if d_from:
        qs = qs.filter(record_date__gte=d_from)
    if d_to:
        qs = qs.filter(record_date__lte=d_to)
    if f['q']:
        cond = Q(row_id=f['q'])
        for key in SEARCH_KEYS:
            cond |= Q(**{'payload__%s__icontains' % key: f['q']})
        qs = qs.filter(cond)
    if f['action'] in ACTION_LABELS:
        qs = qs.filter(action=f['action'])
    if f['deleted'] == 'only':
        qs = qs.filter(is_deleted=True)
    elif f['deleted'] == 'hide':
        qs = qs.filter(is_deleted=False)

    page = Paginator(qs.order_by('-received_at', '-id'), PAGE_SIZE).get_page(request.GET.get('page'))
    rows = [_row(m) for m in page]

    context = {
        'page': page,
        'rows': rows,
        # ข้อมูลทั้งแถวของหน้านี้ ให้ปุ่ม "ดู" เปิดหน้าต่างรายละเอียดโดยไม่ต้องโหลดใหม่
        'payloads': {str(r['id']): r['payload'] for r in rows},
        # ชื่อเรียกและลำดับช่องในหน้าต่างรายละเอียด (ตามหน้า Weight Table)
        'detail_fields': DETAIL_FIELDS,
        'stations': stations,
        'global_enabled': global_enabled,
        'f': f,
        'actions': WeightMirror.ACTION_CHOICES,
        'has_filter': any(f.values()),
        'weightMirror_page': 'active',
        active: 'active',
    }
    return render(request, 'weight/weightMirrorTable.html', context)
