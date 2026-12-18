# -*- coding: utf-8 -*-
"""ตารางส่งสำเนาข้อมูลชั่ง : next ในคำตอบ bulk, batch_id กันซ้ำ, config endpoint, คำนวณกลุ่มทุกคืน"""
from datetime import date, datetime, timedelta
from io import StringIO

from django.contrib.auth.models import User
from django.core.management import call_command
from django.test import TestCase
from django.urls import reverse
from rest_framework.test import APIClient

from weightapp.models import (BaseWeightStation, Weight, WeightMirror, WeightMirrorBatch,
                              WeightMirrorStationConfig)
from weightapp.weight_mirror_schedule import recompute, tier_for

GLOBAL = WeightMirrorStationConfig.GLOBAL


def item(row_id, note='a'):
    return {'table_name': 'weight', 'row_id': str(row_id), 'action': 'I', 'rev': 0,
            'queued_at': '2026-12-18T08:00:00+07', 'payload': {'weight_id': row_id, 'วันที่': '2026-12-18',
                                                               'หมายเหตุ': note}}


class MirrorClientMixin:

    def setUp(self):
        self.client = APIClient()
        self.client.force_authenticate(User.objects.create_user('scale', 'scale@t.com', 'pw12345!'))

    def bulk(self, items, station='W1V', **extra):
        body = {'comp_code': 'SLC', 'mine_code': 'M1', 'station_code': station, 'items': items}
        body.update(extra)
        return self.client.post(reverse('weightMirrorBulk'), body, format='json')

    def turn_on(self, station='W1V', **fields):
        WeightMirrorStationConfig.objects.update_or_create(station_code=GLOBAL, defaults={'enabled': True})
        fields.setdefault('enabled', True)
        WeightMirrorStationConfig.objects.update_or_create(station_code=station, defaults=fields)


class BulkNextTests(MirrorClientMixin, TestCase):

    def test_off_by_default_and_unknown_station_is_created_off(self):
        data = self.bulk([item(1)]).json()
        self.assertEqual(data['saved'], 1)
        self.assertFalse(data['next']['enabled'])
        cfg = WeightMirrorStationConfig.objects.get(station_code='W1V')
        self.assertFalse(cfg.enabled)
        self.assertLess(data['next']['offset_sec'], data['next']['interval_min'] * 60)

    def test_needs_both_global_and_station_switch(self):
        self.turn_on(tier='A', offset_sec=52)
        nxt = self.bulk([item(1)]).json()['next']
        self.assertEqual((nxt['enabled'], nxt['interval_min'], nxt['offset_sec'], nxt['max_batches']),
                         (True, 5, 52, 3))

        WeightMirrorStationConfig.objects.filter(station_code=GLOBAL).update(enabled=False)
        self.assertFalse(self.bulk([item(2)]).json()['next']['enabled'])

    def test_tier_and_manual_interval(self):
        self.turn_on(tier='C', offset_sec=1000)
        nxt = self.bulk([item(1)]).json()['next']
        self.assertEqual((nxt['interval_min'], nxt['offset_sec']), (15, 100))
        WeightMirrorStationConfig.objects.filter(station_code='W1V').update(interval_min=3)
        self.assertEqual(self.bulk([item(2)]).json()['next']['interval_min'], 3)

    def test_pause_until_uses_latest_future_pause(self):
        later = datetime.now() + timedelta(hours=12)
        self.turn_on(pause_until=datetime.now() + timedelta(hours=1))
        WeightMirrorStationConfig.objects.filter(station_code=GLOBAL).update(pause_until=later)
        nxt = self.bulk([item(1)]).json()['next']
        self.assertEqual(nxt['pause_until'][:16], later.isoformat()[:16])

        WeightMirrorStationConfig.objects.update(pause_until=datetime.now() - timedelta(minutes=1))
        self.assertIsNone(self.bulk([item(2)]).json()['next']['pause_until'])

    def test_no_station_code_is_never_enabled(self):
        self.turn_on()
        response = self.client.post(reverse('weightMirrorBulk'),
                                    {'comp_code': 'SLC', 'items': [item(1)]}, format='json')
        self.assertEqual(response.status_code, 200)
        self.assertFalse(response.json()['next']['enabled'])

    def test_records_last_seen_pending_and_error(self):
        self.bulk([item(1), item(2)], pending=17, last_error='timeout')
        cfg = WeightMirrorStationConfig.objects.get(station_code='W1V')
        self.assertIsNotNone(cfg.last_seen_at)
        self.assertEqual((cfg.last_saved, cfg.last_pending, cfg.last_client_error), (2, 17, 'timeout'))

        self.bulk([item(3)], last_error='')
        cfg.refresh_from_db()
        self.assertEqual((cfg.last_saved, cfg.last_pending, cfg.last_client_error), (1, 17, ''))


class BatchIdTests(MirrorClientMixin, TestCase):

    def test_same_batch_is_saved_once(self):
        first = self.bulk([item(1, note='first')], batch_id='W1V-1').json()
        self.assertEqual(first['saved'], 1)
        again = self.bulk([item(1, note='changed')], batch_id='W1V-1').json()
        self.assertEqual((again['saved'], again['duplicate']), (0, True))
        self.assertIn('next', again)
        self.assertEqual(WeightMirror.objects.get(row_id='1').payload['หมายเหตุ'], 'first')
        self.assertEqual(WeightMirrorBatch.objects.count(), 1)

    def test_without_batch_id_still_upserts(self):
        self.bulk([item(1, note='a')])
        self.bulk([item(1, note='b')])
        self.assertEqual(WeightMirror.objects.get(row_id='1').payload['หมายเหตุ'], 'b')
        self.assertEqual(WeightMirrorBatch.objects.count(), 0)


class ConfigEndpointTests(MirrorClientMixin, TestCase):

    def test_returns_next_for_station(self):
        self.turn_on(tier='B', offset_sec=264)
        data = self.client.get(reverse('weightMirrorConfig'), {'station_code': 'W1V'}).json()
        self.assertEqual((data['next']['enabled'], data['next']['interval_min'], data['next']['offset_sec']),
                         (True, 10, 264))

    def test_requires_station_and_auth(self):
        url = reverse('weightMirrorConfig')
        self.assertEqual(self.client.get(url).status_code, 400)
        self.assertEqual(APIClient().get(url, {'station_code': 'W1V'}).status_code, 401)


class RecomputeTests(TestCase):
    """กลุ่มจากยอดชั่งบน server : 1 ใบชั่ง = ชั่งเข้า + ชั่งออก = 2 รายการ"""

    TODAY = date(2026, 9, 1)

    def add_weights(self, bws, per_day, days=2, cancel=0):
        BaseWeightStation.objects.get_or_create(id=bws, defaults={'des': bws})
        wid = Weight.objects.count() + 1
        for d in range(days):
            day = self.TODAY - timedelta(days=d + 1)
            for i in range(per_day + cancel):
                Weight.objects.create(weight_id=wid, date=day, bws_id=bws, is_cancel=i >= per_day)
                wid += 1

    def test_tier_thresholds(self):
        self.assertEqual([tier_for(n) for n in (565, 150, 149, 50, 49, 0)], ['A', 'A', 'B', 'B', 'C', 'C'])

    def test_tiers_offsets_and_manual_lock(self):
        self.add_weights('J2S', 80)            # 160 รายการ/วัน -> A
        self.add_weights('W1V', 40, cancel=5)  # 80 (ใบยกเลิกไม่นับ) -> B
        self.add_weights('T2V', 6)             # 12 -> C
        WeightMirrorStationConfig.objects.create(station_code='Y2V', tier='A', tier_manual=True)
        WeightMirrorStationConfig.objects.create(station_code=GLOBAL, enabled=True)

        BaseWeightStation.objects.create(id='T9S', des='สถานีใหม่ ยังไม่มียอดชั่ง')
        rows = {r[0]: r for r in recompute(today=self.TODAY)}
        self.assertNotIn(GLOBAL, rows)
        self.assertEqual({k: (v[1], v[2], v[4]) for k, v in rows.items()},
                         {'J2S': ('A', 5, 160), 'W1V': ('B', 10, 80), 'T2V': ('C', 15, 12), 'T9S': ('C', 15, 0),
                          'Y2V': ('A', 5, 0)})
        # เรียงจากงานเยอะ แล้วกระจายห่างเท่ากันในช่วง 600 วินาที
        self.assertEqual([rows[k][3] for k in ('J2S', 'W1V', 'T2V', 'T9S', 'Y2V')], [0, 120, 240, 360, 180])
        self.assertFalse(WeightMirrorStationConfig.objects.get(station_code='T9S').enabled)
        self.assertFalse(WeightMirrorStationConfig.objects.get(station_code='J2S').enabled)
        self.assertTrue(WeightMirrorStationConfig.objects.get(station_code='Y2V').tier_manual)

    def test_dry_run_saves_nothing(self):
        self.add_weights('J2S', 80)
        recompute(today=self.TODAY, dry_run=True)
        self.assertFalse(WeightMirrorStationConfig.objects.filter(station_code='J2S').exists())

    def test_command_purges_old_batches(self):
        old = WeightMirrorBatch.objects.create(batch_id='old')
        WeightMirrorBatch.objects.filter(pk=old.pk).update(received_at=datetime.now() - timedelta(days=8))
        WeightMirrorBatch.objects.create(batch_id='new')
        out = StringIO()
        call_command('weight_mirror_schedule', stdout=out)
        self.assertEqual(list(WeightMirrorBatch.objects.values_list('batch_id', flat=True)), ['new'])
        self.assertIn('deleted 1 old batches', out.getvalue())

    def test_command_today_option(self):
        self.add_weights('J2S', 80)
        out = StringIO()
        call_command('weight_mirror_schedule', '--today', self.TODAY.isoformat(), stdout=out)
        cfg = WeightMirrorStationConfig.objects.get(station_code='J2S')
        self.assertEqual((cfg.tier, cfg.events_per_day), ('A', 160))
