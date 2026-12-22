# -*- coding: utf-8 -*-
"""ยอดตามใบสั่งขาย : sale_order.py, sale_order_backfill.py, views_sale_order.py"""
import json
from datetime import date, timedelta
from decimal import Decimal
from unittest.mock import MagicMock, patch

from django.test import TestCase

from weightapp.models import (BaseAffiliatedCompany, BaseCompany, BaseWeightStation, DeliveryOrder,
                              SaleOrderBackfillDay, SaleOrderItem)
from weightapp.sale_order import upsert_sale_item


class SaleItemUpsertTests(TestCase):

    def test_same_stone_two_rows_are_two_items(self):
        a = upsert_sale_item('SO-001', 101, 500, product_code='01ST')
        b = upsert_sale_item('SO-001', 105, 200, product_code='01ST')
        self.assertNotEqual(a.pk, b.pk)

    def test_number_and_text_id_are_same_item(self):
        a = upsert_sale_item('SO-001', 101, 500)
        b = upsert_sale_item(' SO-001 ', '101', '500')
        self.assertEqual(a.pk, b.pk)
        self.assertEqual(SaleOrderItem.objects.count(), 1)

    def test_same_item_id_in_other_order_is_other_item(self):
        a = upsert_sale_item('SO-001', 101, 500)
        b = upsert_sale_item('SO-002', 101, 900)
        self.assertNotEqual(a.pk, b.pk)

    def test_missing_key_returns_none(self):
        for no, item in ((None, 101), ('  ', 101), ('SO-001', None), ('SO-001', ' ')):
            self.assertIsNone(upsert_sale_item(no, item, 500))
        self.assertEqual(SaleOrderItem.objects.count(), 0)

    def test_existing_values_kept_and_blanks_filled(self):
        upsert_sale_item('SO-001', 101, 'abc', product_code='01ST')
        self.assertIsNone(SaleOrderItem.objects.get().sale_qty)
        upsert_sale_item('SO-001', 101, 500, product_code='99ST', customer_name='ลูกค้า ก')
        item = SaleOrderItem.objects.get()
        self.assertEqual(item.sale_qty, Decimal('500'))
        self.assertEqual(item.product_code, '01ST')
        self.assertEqual(item.customer_name, 'ลูกค้า ก')


def k2m_row(doc_no='DO-1', sale=True, **extra):
    row = {'docNo': doc_no, 'mine_code': 'MINE_A', 'qty': 100, 'carCompany': 2, 'carCustomer': 1,
           'customerCode': 'C01', 'customerName': 'ลูกค้า ก', 'productCode': '01ST', 'productName': 'หิน 3/4',
           'deliveryCode': 'X___SITE', 'status': 'open', 'unitName': 'ตัน'}
    if sale:
        row.update(saleNo='SO-001', saleItemId=101, saleQty=500)
    row.update(extra)
    return row


class K2MMixin:
    """k2m จำลอง : self.k2m[วันที่] = รายการแถว ; วันที่อยู่ใน self.k2m_down จะต่อไม่ได้"""

    def setUp(self):
        super().setUp()
        aff = BaseAffiliatedCompany.objects.create(name='AFF')
        self.mine = BaseCompany.objects.create(name='Mine A', code='MINE_A', aff_so=aff)
        BaseCompany.objects.create(name='Mine B', code='MINE_B', aff_so=aff)
        self.k2m, self.k2m_down, self.k2m_days = {}, set(), []
        for target, kwargs in (('requests.get', {'side_effect': self._get}),
                               ('get_k2m_api_url', {'return_value': 'http://k2m.test'}),
                               ('get_k2m_api_token', {'return_value': 'x'})):
            patcher = patch('weightapp.views.' + target, **kwargs)
            patcher.start()
            self.addCleanup(patcher.stop)

    def _get(self, url, headers=None, params=None, timeout=None):
        day = date.fromisoformat(params['deliveryDate'])
        if params['page'] == 1:
            self.k2m_days.append(day)
        if day in self.k2m_down:
            raise ConnectionError('k2m down')
        response = MagicMock()
        response.json.return_value = {'data': self.k2m.get(day, []) if params['page'] == 1 else []}
        return response


class K2MInsertLinkTests(K2MMixin, TestCase):
    DAY = date(2026, 12, 20)

    def pull(self, *rows):
        from weightapp.views import insertDeliveryFromApiK2M
        self.k2m[self.DAY] = list(rows)
        return insertDeliveryFromApiK2M(self.DAY)

    def test_k2m_insert_links_item(self):
        self.pull(k2m_row())
        item = DeliveryOrder.objects.get().sale_order_item
        self.assertEqual((item.sale_no, item.sale_item_id, item.sale_qty), ('SO-001', '101', Decimal('500')))

    def test_k2m_update_links_existing_do(self):
        DeliveryOrder.objects.create(doc_no='DO-1', comp_code='MINE_A', delivery_date=self.DAY, status='open')
        self.pull(k2m_row())
        self.assertEqual(DeliveryOrder.objects.get().sale_order_item.sale_item_id, '101')

    def test_k2m_twice_no_duplicates(self):
        self.pull(k2m_row())
        self.pull(k2m_row())
        self.assertEqual((SaleOrderItem.objects.count(), DeliveryOrder.objects.count()), (1, 1))

    def test_k2m_without_sale_fields_still_inserts(self):
        result = self.pull(k2m_row(sale=False))
        self.assertIsNone(DeliveryOrder.objects.get().sale_order_item)
        self.assertIn('Error=0', result)


class StationLinkTests(TestCase):

    def setUp(self):
        company = BaseCompany.objects.create(name='Mine A', code='MINE_A')
        BaseWeightStation.objects.create(id='BWS_01', des='Station', company=company)

    def weigh(self, sale=True, **extra):
        payload = {'weight_id': 101, 'bws': 'BWS_01', 'comp_code': 'MINE_A', 'delivery_date': '2026-12-22',
                   'do_id': 501, 'do_doc_no': 'DO-1', 'carry_type_name': 'ส่งให้', 'weight_ton': 10.5,
                   'weight_q': 7, 'unit_name': 'ตัน', 'car_company': 2, 'car_customer': 0, 'status': 'open',
                   'qty': 100}
        if sale:
            payload.update(sale_no='SO-001', sale_item_id='101', sale_qty=500, product_code='01ST',
                           product_name='หิน 3/4', customer_code='C01', customer_name='ลูกค้า ก')
        payload.update(extra)
        response = self.client.post('/api/uc_weight_delivery/', json.dumps(payload), content_type='application/json')
        self.assertEqual(response.status_code, 200, response.content)
        return DeliveryOrder.objects.get()

    def test_station_payload_links_item(self):
        do = self.weigh()
        self.assertEqual(do.sale_order_item.sale_item_id, '101')
        self.assertEqual(do.sale_order_item.product_name, 'หิน 3/4')
        self.assertEqual(do.qty_tot, Decimal('10.5'))

    def test_old_station_keeps_link(self):
        first = self.weigh()
        second = self.weigh(sale=False, weight_ton=12)
        self.assertEqual(second.sale_order_item_id, first.sale_order_item_id)
        self.assertEqual(second.qty_tot, Decimal('12'))

    def test_bad_sale_fields_do_not_block_weighing(self):
        do = self.weigh(sale_no='X' * 60, sale_qty='abc')
        self.assertIsNone(do.sale_order_item)
        self.assertEqual(do.qty_tot, Decimal('10.5'))


class BackfillTests(K2MMixin, TestCase):
    """ทยอยผูกใบเก่าในรอบ 03:30 ; YESTERDAY = วันที่รอบปกติดึงไปแล้ว"""

    def setUp(self):
        super().setUp()
        self.yesterday = date.today() - timedelta(days=1)

    def day(self, n):
        """วันที่ก่อนเมื่อวาน n วัน"""
        return self.yesterday - timedelta(days=n)

    def old_do(self, day, doc_no=None, **extra):
        values = {'doc_no': doc_no or f'DO-{day}', 'comp_code': 'MINE_A', 'delivery_date': day, 'status': 'open'}
        values.update(extra)
        return DeliveryOrder.objects.create(**values)

    def run_backfill(self):
        from weightapp.sale_order_backfill import backfill
        self.k2m_days = []
        return backfill(self.yesterday)

    def test_link_day_only_sets_item(self):
        from weightapp.sale_order_backfill import link_day
        do = self.old_do(self.day(1), 'DO-1', customer_name='ชื่อเดิม', site_id='S9', qty=7)
        self.k2m[self.day(1)] = [k2m_row(status='cancel')]
        self.assertTrue(link_day(self.day(1)))
        do.refresh_from_db()
        self.assertEqual(do.sale_order_item.sale_item_id, '101')
        self.assertEqual((do.customer_name, do.site_id, do.qty, do.status), ('ชื่อเดิม', 'S9', Decimal('7'), 'open'))

    def test_link_day_does_not_create_do(self):
        from weightapp.sale_order_backfill import link_day
        self.k2m[self.day(1)] = [k2m_row()]
        self.assertTrue(link_day(self.day(1)))
        self.assertEqual((DeliveryOrder.objects.count(), SaleOrderItem.objects.count()), (0, 0))

    def test_backfill_newest_seven_days(self):
        for n in range(1, 11):
            self.old_do(self.day(n))
            self.k2m[self.day(n)] = [k2m_row(f'DO-{self.day(n)}')]
        self.assertEqual(self.run_backfill(), 'BackfillDays=7, BackfillError=0')
        self.assertEqual(self.k2m_days, [self.day(n) for n in range(1, 8)])
        self.run_backfill()
        self.assertEqual(self.k2m_days, [self.day(n) for n in range(8, 11)])
        self.assertFalse(DeliveryOrder.objects.filter(sale_order_item=None).exists())

    def test_backfill_skips_older_than_60_days(self):
        today = date.today()
        self.old_do(today - timedelta(days=60))
        self.old_do(today - timedelta(days=61))
        self.run_backfill()
        self.assertEqual(self.k2m_days, [today - timedelta(days=60)])

    def test_backfill_day_without_sale_fields_not_retried(self):
        self.old_do(self.day(1), 'DO-1')
        self.k2m[self.day(1)] = [k2m_row(sale=False)]
        self.run_backfill()
        self.assertEqual(self.k2m_days, [self.day(1)])
        self.run_backfill()
        self.assertEqual(self.k2m_days, [])

    def test_backfill_failure_is_retried(self):
        for n in (1, 2):
            self.old_do(self.day(n), f'DO-{n}')
            self.k2m[self.day(n)] = [k2m_row(f'DO-{n}')]
        self.k2m_down = {self.day(1)}
        self.assertEqual(self.run_backfill(), 'BackfillDays=0, BackfillError=1')
        self.assertEqual(self.k2m_days, [self.day(1)])  # k2m ล่ม : หยุดรอบนี้ ไม่ไล่ดึงวันอื่นต่อ
        self.assertEqual(SaleOrderBackfillDay.objects.count(), 0)
        self.k2m_down = set()
        self.assertEqual(self.run_backfill(), 'BackfillDays=2, BackfillError=0')

    def test_330_view_runs_yesterday_then_backfill(self):
        self.old_do(self.day(1), 'DO-OLD')
        self.k2m = {self.yesterday: [k2m_row('DO-NEW')], self.day(1): [k2m_row('DO-OLD')]}
        text = self.client.get('/get_api_delivery_order_3_30am/').content.decode()
        self.assertIn('Insert=1', text)
        self.assertIn('BackfillDays=1', text)
        self.assertEqual(self.k2m_days, [self.yesterday, self.day(1)])

    def test_330_view_survives_backfill_error(self):
        self.k2m[self.yesterday] = [k2m_row('DO-NEW')]
        with patch('weightapp.sale_order_backfill.backfill', side_effect=RuntimeError('boom')), \
                self.assertLogs('weightapp.views', 'ERROR'):
            response = self.client.get('/get_api_delivery_order_3_30am/')
        self.assertEqual(response.status_code, 200)
        self.assertIn('Insert=1', response.content.decode())
        self.assertNotIn('boom', response.content.decode())
