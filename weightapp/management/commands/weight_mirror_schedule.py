# -*- coding: utf-8 -*-
"""คำนวณตารางส่งสำเนาข้อมูลชั่งของทุกตาชั่งใหม่ จากยอดชั่ง 30 วันล่าสุด และลบ batch_id ที่เก่ากว่า 7 วัน

ตั้ง cron/Task Scheduler วันละครั้งตอนกลางคืน :
    python manage.py weight_mirror_schedule
ดูผลก่อนโดยไม่บันทึก :
    python manage.py weight_mirror_schedule --dry-run
ฐานสำเนาที่ข้อมูลจบในอดีต : นับย้อนจากวันที่กำหนด
    python manage.py weight_mirror_schedule --today 2026-09-21
"""
from datetime import date, datetime, timedelta

from django.core.management.base import BaseCommand

from weightapp.models import WeightMirrorBatch
from weightapp.weight_mirror_schedule import recompute

BATCH_KEEP_DAYS = 7


class Command(BaseCommand):
    help = 'คำนวณกลุ่ม/รอบ/วินาทีเลื่อนของการส่งสำเนาข้อมูลชั่งใหม่ และลบ batch เก่า'

    def add_arguments(self, parser):
        parser.add_argument('--days', type=int, default=30)
        parser.add_argument('--dry-run', action='store_true')
        parser.add_argument('--today', type=date.fromisoformat, default=None,
                            help='นับย้อน --days วันก่อนวันนี้ (YYYY-MM-DD) ค่าเริ่มต้น = วันนี้')

    def handle(self, *args, **options):
        days = max(options['days'], 7)
        dry_run = options['dry_run']
        rows = recompute(days=days, today=options['today'], dry_run=dry_run)

        # ข้อความ output เป็น ASCII : console ของ Windows (cp1252) / Task Scheduler พิมพ์ภาษาไทยแล้ว error
        self.stdout.write('%-8s %-5s %8s %8s %12s' % ('bws', 'tier', 'min', 'offset_s', 'events/day'))
        for code, tier, interval_min, offset_sec, events in rows:
            self.stdout.write('%-8s %-5s %8d %8d %12d' % (code, tier, interval_min, offset_sec, events))

        if dry_run:
            self.stdout.write('dry-run: nothing saved')
            return

        cutoff = datetime.now() - timedelta(days=BATCH_KEEP_DAYS)
        deleted, _ = WeightMirrorBatch.objects.filter(received_at__lt=cutoff).delete()
        self.stdout.write('saved %d stations; deleted %d old batches' % (len(rows), deleted))
