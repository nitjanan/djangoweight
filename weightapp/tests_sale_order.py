# -*- coding: utf-8 -*-
"""ยอดตามใบสั่งขาย : sale_order.py, sale_order_backfill.py, views_sale_order.py"""
import io
import json
from datetime import date, timedelta
from decimal import Decimal
from unittest.mock import MagicMock, patch

from django.contrib.auth.models import User
from django.test import TestCase, override_settings
from django.urls import reverse
from openpyxl import load_workbook
from rest_framework.test import APIClient

from weightapp.models import (BaseAffiliatedCompany, BaseCompany, BaseVisible, BaseWeightStation,
                              DeliveryOrder, SaleOrderBackfillDay, SaleOrderItem, UserProfile)
from weightapp.sale_order import sale_order_summary, upsert_sale_item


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
        self.k2m_bad_companies = set()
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
        if day in self.k2m_down or params['company'] in self.k2m_bad_companies:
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


class StationMixin:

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


class StationLinkTests(StationMixin, TestCase):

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

    def test_link_day_mine_blank_or_changed_in_k2m(self):
        """k2m ไม่ส่ง mine_code หรือส่งคนละเหมืองในสังกัดเดียวกัน : เลขที่ DO เดียวกันยังเป็นใบเดียวกัน"""
        from weightapp.sale_order_backfill import link_day
        BaseCompany.objects.get_or_create(code='MINE_X', defaults={'name': 'Mine X', 'aff_so': self.mine.aff_so})
        blank = self.old_do(self.day(1), 'DO-1')
        changed = self.old_do(self.day(1), 'DO-2')
        self.k2m[self.day(1)] = [k2m_row('DO-1', mine_code=None), k2m_row('DO-2', mine_code='MINE_X')]
        self.assertTrue(link_day(self.day(1)))
        for do in (blank, changed):
            do.refresh_from_db()
            self.assertIsNotNone(do.sale_order_item, do.doc_no)
            self.assertEqual(do.comp_code, 'MINE_A')

    def test_link_day_ignores_other_affiliation(self):
        from weightapp.sale_order_backfill import link_day
        other = self.old_do(self.day(1), 'DO-1', comp_code='OTHER')
        self.k2m[self.day(1)] = [k2m_row('DO-1', mine_code=None)]
        self.assertTrue(link_day(self.day(1)))
        other.refresh_from_db()
        self.assertIsNone(other.sale_order_item)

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

    def test_one_bad_company_does_not_block_others(self):
        bad = BaseAffiliatedCompany.objects.create(name='AAA_BAD')
        BaseCompany.objects.create(name='Bad', code='BAD', aff_so=bad)
        # เรียกบริษัทที่เสียก่อนเสมอ : สังกัดเรียงตาม id จึงให้สังกัดดีมาทีหลัง
        good = BaseAffiliatedCompany.objects.create(name='GOOD')
        BaseCompany.objects.filter(code__in=('MINE_A', 'MINE_B')).update(aff_so=good)
        self.k2m_bad_companies = {'AAA_BAD'}
        for n in range(1, 10):
            self.old_do(self.day(n), f'DO-{n}')
            self.k2m[self.day(n)] = [k2m_row(f'DO-{n}')]
        for _night in range(6):
            self.run_backfill()
        self.assertFalse(DeliveryOrder.objects.filter(sale_order_item=None).exists())
        # วันที่ผูกไม่ครบเลิกลองหลัง 3 ครั้ง ไม่กินโควตาของวันอื่นตลอดไป
        self.assertEqual(self.run_backfill(), 'BackfillDays=0, BackfillError=0')

    def test_response_without_data_is_retried(self):
        from weightapp.sale_order_backfill import backfill
        self.old_do(self.day(1), 'DO-1')
        response = MagicMock()
        response.json.return_value = {'error': 'token expired'}
        with patch('weightapp.sale_order_backfill.requests.get', return_value=response):
            backfill(self.yesterday)
        self.k2m[self.day(1)] = [k2m_row()]
        self.assertEqual(self.run_backfill(), 'BackfillDays=1, BackfillError=0')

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


def make_do(item, doc_no, qty_tot=None, day=date(2026, 12, 10), comp='MINE_A', status='open', qty=100):
    return DeliveryOrder.objects.create(doc_no=doc_no, comp_code=comp, delivery_date=day, status=status,
                                        qty=qty, qty_tot=qty_tot, sale_order_item=item)


class LinkFailureTests(StationMixin, TestCase):

    def test_qty_rounding_over_column_size(self):
        self.assertIsNone(upsert_sale_item('SO-1', 1, '9999999.9996').sale_qty)

    def test_link_error_does_not_block_weighing(self):
        with patch('weightapp.views.upsert_sale_item', side_effect=RuntimeError('boom')), \
                self.assertLogs('weightapp.views', 'ERROR'):
            do = self.weigh()
        self.assertEqual(do.qty_tot, Decimal('10.5'))
        self.assertIsNone(do.sale_order_item)


class SummaryTests(TestCase):
    FROM, TO = date(2026, 12, 1), date(2026, 12, 31)

    def summary(self, comps=('MINE_A',), **kwargs):
        return sale_order_summary(list(comps), kwargs.pop('date_from', self.FROM), kwargs.pop('date_to', self.TO),
                                  **kwargs)

    def item(self, sale_no='SO-001', item_id=101, qty=800, **kwargs):
        return upsert_sale_item(sale_no, item_id, qty, unit_name='ตัน', **kwargs)

    def test_totals_match_k2m_screen(self):
        item = self.item()
        make_do(item, 'DO-1', Decimal('200'))
        make_do(item, 'DO-2', Decimal('146.89'))
        make_do(item, 'DO-3')
        row = self.summary()[0]
        self.assertEqual(row['weighed'], Decimal('346.89'))
        self.assertEqual(row['remaining'], Decimal('453.11'))
        self.assertEqual(row['waiting'], 1)
        self.assertEqual([o['doc_no'] for o in row['orders']], ['DO-3', 'DO-2', 'DO-1'])

    def test_total_includes_other_days_and_mines(self):
        item = self.item()
        make_do(item, 'DO-1', 10)
        make_do(item, 'DO-2', 20, day=date(2026, 10, 1))
        make_do(item, 'DO-3', 30, comp='MINE_B')
        rows = self.summary(date_from=date(2026, 12, 10), date_to=date(2026, 12, 10))
        self.assertEqual([r['weighed'] for r in rows], [60])

    def test_date_range_is_inclusive(self):
        make_do(self.item(), 'DO-1', day=date(2026, 12, 10))
        self.assertEqual(len(self.summary(date_from=date(2026, 12, 10), date_to=date(2026, 12, 10))), 1)
        self.assertEqual(self.summary(date_from=date(2026, 12, 11)), [])
        self.assertEqual(self.summary(date_to=date(2026, 12, 9)), [])

    def test_item_of_other_company_hidden(self):
        make_do(self.item(), 'DO-1', comp='MINE_B')
        self.assertEqual(self.summary(), [])

    def test_same_stone_rows_not_merged(self):
        make_do(self.item(item_id=101, qty=500, product_code='01ST'), 'DO-1', 10)
        make_do(self.item(item_id=105, qty=200, product_code='01ST'), 'DO-2', 20)
        self.assertEqual([(r['sale_item_id'], r['weighed'], r['remaining']) for r in self.summary()],
                         [('101', 10, 490), ('105', 20, 180)])

    def test_over_weighed_is_negative(self):
        make_do(self.item(qty=100), 'DO-1', 120)
        self.assertEqual(self.summary()[0]['remaining'], -20)

    def test_missing_sale_qty(self):
        make_do(self.item(qty=None), 'DO-1', 120)
        self.assertIsNone(self.summary()[0]['remaining'])

    def test_cancelled_do_not_waiting(self):
        item = self.item()
        make_do(item, 'DO-1', status='cancel')
        make_do(item, 'DO-2', 0)
        self.assertEqual(self.summary()[0]['waiting'], 1)

    def test_cancelled_but_weighed_is_counted_and_marked(self):
        # DO2611-000382 : ฝ่ายขายยกเลิกหลังรถชั่งออกไปแล้ว ของส่งไปแล้วจึงต้องนับ
        item = self.item()
        make_do(item, 'DO-1', Decimal('201.77'), status='cancel')
        make_do(item, 'DO-2', Decimal('10'), status='cancelled')
        make_do(item, 'DO-3', status='cancel')
        make_do(item, 'DO-4', Decimal('20'))
        make_do(item, 'DO-5', Decimal('5'), status=None)
        row = self.summary()[0]
        self.assertEqual(row['weighed'], Decimal('236.77'))
        self.assertEqual(row['cancelled_weighed'], 2)
        self.assertEqual([o['status_text'] for o in row['orders']],
                         ['', '', 'ฝ่ายขายยกเลิก', 'ฝ่ายขายยกเลิก แต่ชั่งแล้ว', 'ฝ่ายขายยกเลิก แต่ชั่งแล้ว'])

    def test_order_remaining(self):
        # ติดลบ = ชั่งเกินใบ ; ใบยกเลิก / ไม่รู้จำนวน ไม่มีของค้างส่งให้บอก
        item = self.item()
        make_do(item, 'DO-1', Decimal('4.50'))
        make_do(item, 'DO-2')
        make_do(item, 'DO-3', Decimal('32'))
        make_do(item, 'DO-4', status='cancel')
        make_do(item, 'DO-5', Decimal('4'), status='cancelled')
        make_do(item, 'DO-6', Decimal('4'))
        DeliveryOrder.objects.filter(doc_no__startswith='DO-').update(qty=30)
        DeliveryOrder.objects.filter(doc_no='DO-6').update(qty=None)
        remaining = {o['doc_no']: o['remaining'] for o in self.summary()[0]['orders']}
        self.assertEqual(remaining, {'DO-1': Decimal('25.50'), 'DO-2': 30, 'DO-3': -2,
                                     'DO-4': None, 'DO-5': None, 'DO-6': None})

    def test_newest_delivery_first(self):
        # ใบสั่งขายเดียวกันต้องอยู่ติดกัน แม้หินอีกชนิดส่งล่าสุดก่อนใบสั่งขายอื่น
        make_do(self.item('SO-001', 1), 'DO-1', day=date(2026, 12, 2))
        make_do(self.item('SO-001', 2), 'DO-2', day=date(2026, 12, 20))
        make_do(self.item('SO-001', 1), 'DO-3', day=date(2026, 12, 5))
        make_do(self.item('SO-002', 3), 'DO-4', day=date(2026, 12, 10))
        make_do(self.item('SO-003', 4), 'DO-5', day=date(2026, 12, 10))
        self.assertEqual([(r['sale_no'], [o['doc_no'] for o in r['orders']]) for r in self.summary()],
                         [('SO-001', ['DO-2']), ('SO-001', ['DO-3', 'DO-1']), ('SO-003', ['DO-5']), ('SO-002', ['DO-4'])])

    def test_filters(self):
        make_do(self.item('SO-001', customer_code='C01'), 'DO-1')
        make_do(self.item('SO-002', customer_code='C011'), 'DO-2')
        self.assertEqual([r['sale_no'] for r in self.summary(customer_code='C01')], ['SO-001'])
        self.assertEqual([r['sale_no'] for r in self.summary(sale_no='002')], ['SO-002'])

    def test_query_count_does_not_grow(self):
        for n in range(3):
            make_do(self.item(item_id=n), f'DO-{n}', 1)
        with self.assertNumQueries(2):
            self.assertEqual(len(self.summary()), 3)


class SummaryFromWeighingTests(StationMixin, TestCase):
    """ยอดจากการบันทึกชั่งจริงผ่าน uc_weight_delivery"""

    def weighed(self):
        return sale_order_summary(['MINE_A'], date(2026, 12, 22), date(2026, 12, 22))[0]['weighed']

    def test_cancelled_weight_excluded(self):
        self.weigh()
        self.assertEqual(self.weighed(), Decimal('10.5'))
        self.weigh(is_cancel=True)
        self.assertEqual(self.weighed(), 0)

    def test_unit_q_uses_weight_q(self):
        self.weigh(unit_name='คิว')
        self.assertEqual(self.weighed(), 7)


class SummaryApiTests(TestCase):
    URL = '/saleorder/summary/api/by/comp/'
    PARAMS = {'comp_code': 'MINE_A', 'date_from': '2026-12-01', 'date_to': '2026-12-31'}

    def setUp(self):
        self.api = APIClient()
        self.api.force_authenticate(User.objects.create_user('station'))

    def test_api_requires_login(self):
        self.assertEqual(APIClient().get(self.URL, self.PARAMS).status_code, 401)

    def test_api_bad_params(self):
        for bad in ({'comp_code': ''}, {'date_from': 'abc'}, {'date_from': '2026-02-30'}, {'date_to': ''},
                    {'date_from': '2026-12-31', 'date_to': '2026-12-01'}):
            self.assertEqual(self.api.get(self.URL, {**self.PARAMS, **bad}).status_code, 400, bad)

    def test_api_result(self):
        make_do(upsert_sale_item('SO-001', 101, 800, product_name='หิน 3/8'), 'DO-1', Decimal('346.89'))
        row = self.api.get(self.URL, self.PARAMS).json()['results'][0]
        self.assertEqual(row['sale_no'], 'SO-001')
        self.assertEqual((row['weighed'], row['remaining']), (346.89, 453.11))
        self.assertEqual(row['orders'][0]['delivery_date'], '2026-12-10')

    def test_api_paginates(self):
        for n in range(101):
            make_do(upsert_sale_item(f'SO-{n:03}', n, 1), f'DO-{n}')
        first = self.api.get(self.URL, self.PARAMS).json()
        second = self.api.get(first['next']).json()
        self.assertEqual((len(first['results']), len(second['results']), second['next']), (100, 1, None))
        self.assertEqual(len({r['id'] for r in first['results'] + second['results']}), 101)


# ไม่มี manifest ของ static ตอนเทส (เหมือนเทสหน้าอื่น)
@override_settings(STATICFILES_STORAGE='django.contrib.staticfiles.storage.StaticFilesStorage')
class SummaryPageTests(TestCase):
    RANGE = {'date_from': '2026-12-01', 'date_to': '2026-12-31'}

    def setUp(self):
        mines = [BaseCompany.objects.create(code=c, name=c) for c in ('MINE_A', 'MINE_B')]
        self.user = User.objects.create_user('web', password='pw12345!')
        profile = UserProfile.objects.create(user=self.user)
        profile.company.add(*mines)
        profile.visible.add(BaseVisible.objects.create(name='WeightTable', step=2))

    def login(self, company='MINE_A'):
        self.client.force_login(self.user)
        session = self.client.session
        session['company_code'] = company
        session.save()

    def get(self, **params):
        response = self.client.get(reverse('saleOrderSummary'), {**self.RANGE, **params})
        self.assertEqual(response.status_code, 200)
        return response

    def workbook(self, **params):
        response = self.client.get(reverse('exportExcelSaleOrderSummary'), {**self.RANGE, **params})
        return load_workbook(io.BytesIO(response.content))

    def excel(self, **params):
        response = self.client.get(reverse('exportExcelSaleOrderSummary'), {**self.RANGE, **params})
        self.assertEqual(response.status_code, 200)
        rows = list(load_workbook(io.BytesIO(response.content))['ข้อมูล'].iter_rows(values_only=True))
        head = rows.index(next(r for r in rows if r[0] == 'ใบสั่งขาย'))
        return [dict(zip(rows[head], r)) for r in rows[head + 1:]]

    def test_page_requires_login(self):
        for name in ('saleOrderSummary', 'exportExcelSaleOrderSummary'):
            response = self.client.get(reverse(name))
            self.assertEqual(response.status_code, 302)
            self.assertIn('login', response.url)

    def test_page_shows_selected_company_only(self):
        make_do(upsert_sale_item('SO-AAA', 1, 10), 'DO-1')
        make_do(upsert_sale_item('SO-BBB', 2, 10), 'DO-2', comp='MINE_B')
        self.login()
        response = self.get()
        self.assertContains(response, 'SO-AAA')
        self.assertNotContains(response, 'SO-BBB')
        self.login('ALL')
        self.assertContains(self.get(), 'SO-BBB')

    def test_page_shows_order_remaining(self):
        item = upsert_sale_item('SO-AAA', 1, 5000)
        make_do(item, 'DO-1', Decimal('4.50'))
        make_do(item, 'DO-2', Decimal('1032'))
        DeliveryOrder.objects.filter(sale_order_item=item).update(qty=30)
        self.login()
        response = self.get()
        self.assertContains(response, '<th class="num">คงเหลือ</th>', html=True)
        self.assertContains(response, '<td class="num">25.50</td>', html=True)
        self.assertContains(response, '<td class="num over">-1,002.00</td>', html=True)

    def test_page_and_excel_mark_cancelled_but_weighed(self):
        item = upsert_sale_item('SO-AAA', 1, 10)
        make_do(item, 'DO-1', Decimal('4'), status='cancel')
        make_do(item, 'DO-2', Decimal('1'))
        self.login()
        response = self.get()
        self.assertContains(response, 'ยกเลิกแต่ชั่งแล้ว 1 ใบ')  # แถวชนิดหิน : เห็นโดยไม่ต้องกาง
        self.assertContains(response, 'ฝ่ายขายยกเลิก แต่ชั่งแล้ว')
        self.assertEqual([r['สถานะ'] for r in self.excel()], ['open', 'ฝ่ายขายยกเลิก แต่ชั่งแล้ว'])

    def test_page_and_api_same_totals(self):
        item = upsert_sale_item('SO-001', 101, 800)
        make_do(item, 'DO-1', Decimal('346.89'))
        make_do(item, 'DO-2')
        self.login()
        page = self.get().context['orders'][0]['items'][0]
        api = APIClient()
        api.force_authenticate(self.user)
        row = api.get(SummaryApiTests.URL, SummaryApiTests.PARAMS).json()['results'][0]
        self.assertEqual([float(page[k]) for k in ('weighed', 'remaining', 'waiting')],
                         [row[k] for k in ('weighed', 'remaining', 'waiting')])

    def test_menu_groups_weight_pages(self):
        self.login()
        menu = '<li class="submenu-item active"><a href="%s" class="submenu-link">ยอดตามใบสั่งขาย</a></li>' % reverse('saleOrderSummary')
        response = self.get()
        self.assertContains(response, 'sidebar-item has-sub active', count=1)  # เปิดหน้าในกลุ่มอยู่ แท็บ Weight ต้องกางไว้
        self.assertContains(response, menu, html=True)
        self.assertContains(response, reverse('weightTable'))
        self.assertNotContains(response, reverse('weightMirrorTable'))  # สำรองข้อมูลชั่งเห็นเฉพาะ superuser
        User.objects.filter(pk=self.user.pk).update(is_superuser=True)
        self.assertContains(self.get(), reverse('weightMirrorTable'))

    def test_menu_hides_old_transport_page(self):
        profile = UserProfile.objects.get(user=self.user)
        profile.visible.add(BaseVisible.objects.create(name='Transport', step=3))
        self.login()
        response = self.get()
        self.assertNotContains(response, 'href="%s"' % reverse('viewGasPrice'))
        self.assertContains(response, reverse('viewInternationalFreightRateFuelPrice'))  # กลุ่ม Freight Rate ยังอยู่
        self.assertEqual(self.client.get(reverse('viewGasPrice')).status_code, 200)

    def test_page_percent(self):
        for n, (sale_qty, weighed) in enumerate(((800, '799.9'), (100, '120'), (None, '5'), (0, '5'), (10, None))):
            make_do(upsert_sale_item(f'SO-{n}', n, sale_qty), f'DO-{n}', weighed and Decimal(weighed))
        self.login()
        response = self.get()
        percents = {o['sale_no']: o['items'][0]['percent'] for o in response.context['orders']}
        # ปัดลง : ยังไม่ครบต้องไม่ขึ้น 100% ; ไม่รู้จำนวนที่สั่ง = ไม่มีเปอร์เซ็นต์
        self.assertEqual(percents, {'SO-0': 99, 'SO-1': 120, 'SO-2': None, 'SO-3': None, 'SO-4': 0})
        self.assertContains(response, 'width:100%')  # แถบไม่ยาวเกินกรอบแม้ชั่งเกิน
        self.assertNotContains(response, 'width:120%')
        self.assertContains(response, 'ไม่ทราบจำนวนที่สั่ง', count=1)

    def test_page_keeps_order_on_one_page(self):
        for n in range(26):
            for i in (1, 2):
                make_do(upsert_sale_item(f'SO-{n:03}', i, 10), f'DO-{n}-{i}')
        self.login()
        orders = self.get().context['orders']
        self.assertEqual((len(orders), sum(len(o['items']) for o in orders)), (25, 50))
        self.assertEqual(len(self.get(page=2).context['orders']), 1)

    def test_page_shows_latest_delivery_of_sale_order(self):
        make_do(upsert_sale_item('SO-001', 1, 10), 'DO-1', day=date(2026, 12, 2))
        make_do(upsert_sale_item('SO-001', 2, 10), 'DO-2', day=date(2026, 12, 20))
        self.login()
        self.assertContains(self.get(), 'ส่งล่าสุด 20/12/2026', count=1)
        self.assertNotContains(self.get(), 'ส่งล่าสุด 02/12/2026')

    def test_page_filters_customer_and_sale_no(self):
        make_do(upsert_sale_item('SO-001', 1, 10, customer_code='C01', customer_name='ก'), 'DO-1')
        make_do(upsert_sale_item('SO-002', 2, 10, customer_code='C02', customer_name='ข'), 'DO-2')
        self.login()
        response = self.get(customer='C02')
        self.assertEqual([o['sale_no'] for o in response.context['orders']], ['SO-002'])
        self.assertEqual([c['customer_code'] for c in response.context['customers']], ['C01', 'C02'])
        self.assertEqual([o['sale_no'] for o in self.get(sale_no='001').context['orders']], ['SO-001'])

    def test_page_shows_selected_customer_without_orders(self):
        make_do(upsert_sale_item('SO-001', 1, 10, customer_code='C01', customer_name='ก'), 'DO-1')
        self.login()
        self.assertContains(self.get(customer='C99'), '<option value="C99" selected>C99 </option>', html=True)
        self.assertEqual(self.get(customer='C01').content.decode().count('value="C01"'), 1)

    def test_page_lists_sale_numbers_to_pick(self):
        make_do(upsert_sale_item('SO-001', 1, 10, customer_code='C01', customer_name='ก'), 'DO-1')
        make_do(upsert_sale_item('SO-001', 2, 10, customer_code='C01', customer_name='ก'), 'DO-2')
        make_do(upsert_sale_item('SO-002', 3, 10, customer_code='C02', customer_name='ข'), 'DO-3')
        make_do(upsert_sale_item('SO-BBB', 4, 10), 'DO-4', comp='MINE_B')
        self.login()
        # กรองอยู่ก็ยังเห็นทุกใบ เลือกใบอื่นต่อได้ ; ไม่มีใบซ้ำและไม่มีของบริษัทอื่น
        response = self.get(sale_no='SO-001')
        self.assertEqual([s['sale_no'] for s in response.context['sales']], ['SO-002', 'SO-001'])
        self.assertContains(response, '<option value="SO-001" data-customer="C01" selected>SO-001 ก</option>', html=True)
        # เลขที่ไม่อยู่ในรายการ (ลิงก์เดิมที่ค้นบางส่วน) ยังต้องเห็นว่ากำลังกรองอยู่
        self.assertContains(self.get(sale_no='00'), '<option value="00" data-customer="" selected>00 </option>', html=True)

    def test_excel_data_sheet_starts_under_title(self):
        make_do(upsert_sale_item('SO-001', 101, 500), 'DO-1', 10)
        self.login()
        sheet = self.workbook()['ข้อมูล']
        self.assertEqual((sheet['A2'].value, sheet['A3'].value, sheet.freeze_panes), ('ใบสั่งขาย', 'SO-001', 'A3'))
        self.assertTrue(sheet['A2'].font.bold)
        self.assertEqual((sheet['F3'].number_format, sheet['K3'].number_format), ('#,##0.00', 'dd/mm/yyyy'))

    def test_excel_first_sheet_looks_like_station_report(self):
        stone = upsert_sale_item('SO-001', 1, 100, customer_code='C01', customer_name='ลูกค้า ก', product_name='หิน 3/4', unit_name='ตัน')
        make_do(stone, 'DO-1', Decimal('120'), day=date(2026, 12, 10))
        make_do(stone, 'DO-2', None, day=date(2026, 12, 12))
        make_do(upsert_sale_item('SO-001', 2, None, customer_name='ลูกค้า ก', product_name='หินคลุก'), 'DO-3', Decimal('5'),
                day=date(2026, 12, 2), status='cancel')
        self.login()
        book = self.workbook()
        sheet = book.active
        self.assertEqual(book.sheetnames, ['ยอดตามใบสั่งขาย', 'ข้อมูล'])
        rows = [[c.value for c in row] for row in sheet.iter_rows()]
        self.assertEqual(rows[0][0], 'MINE_A')
        self.assertEqual(rows[1][0], 'รายงานยอดตามใบสั่งขาย  วันที่ส่ง 01/12/2026 - 31/12/2026')
        self.assertEqual(rows[2], ['ใบสั่งขาย / หิน / ใบส่งของ', 'วันที่ส่ง', 'เหมือง', 'จำนวนสั่ง', 'ชั่งแล้ว', 'คงเหลือ', 'ยังไม่ชั่ง (ใบ)'])
        self.assertEqual(rows[3][0], 'SO-001   ลูกค้า ก')  # หัวใบสั่งขายครั้งเดียวต่อใบ
        self.assertEqual(rows[4], ['หิน 3/4 (ตัน)', None, None, 100, 120, -20, 1])
        self.assertEqual([r[0] for r in rows[5:]], ['DO-2', 'DO-1', 'หินคลุก', 'DO-3'])
        self.assertEqual((rows[5][1].date(), rows[6][4]), (date(2026, 12, 12), 120))
        self.assertEqual(rows[7][3:6], [None, 5, None])  # ไม่รู้จำนวนที่สั่ง = ว่าง
        self.assertEqual(rows[8][6], 'ฝ่ายขายยกเลิก แต่ชั่งแล้ว')
        self.assertEqual(sheet['F5'].font.color.rgb, '00FF0000')  # ชั่งเกิน = แดง
        self.assertEqual([r[5] for r in rows[5:]], [100, -20, None, None])  # คงเหลือรายใบ ; ใบยกเลิก = ว่าง
        self.assertEqual((sheet['F6'].font.color.rgb, sheet['F7'].font.color.rgb), ('00696969', '00FF0000'))
        self.assertEqual(sheet['F6'].number_format, '#,##0.00')
        self.assertEqual((sheet['D5'].number_format, sheet['B6'].number_format), ('#,##0.00', 'dd/mm/yyyy'))
        self.assertEqual((sheet.freeze_panes, sheet.print_title_rows.replace('$', '')), ('A4', '1:3'))

    def test_excel_all_companies_heading(self):
        self.login('ALL')
        self.assertEqual(self.workbook().active['A1'].value, 'ทุกบริษัท')

    def test_excel_time_is_linear(self):
        """เดิมไล่หาแถวสุดท้ายใหม่ทุกแถว : 2,000 แถวอ่าน cell หลายล้านครั้ง"""
        from openpyxl.worksheet.worksheet import Worksheet
        item = upsert_sale_item('SO-001', 101, 500)
        for n in range(20):
            make_do(item, f'DO-{n}', 10)
        self.login()
        calls = []
        original = Worksheet.max_row.fget
        with patch.object(Worksheet, 'max_row', property(lambda ws: calls.append(1) or original(ws))):
            self.client.get(reverse('exportExcelSaleOrderSummary'), self.RANGE)
        self.assertLess(len(calls), 20)

    def test_page_bad_date_uses_default(self):
        self.login()
        f = self.get(date_from='abc', date_to='').context['f']
        self.assertEqual((f['date_from'], f['date_to']), (date.today().replace(day=1), date.today()))

    def test_page_empty_message(self):
        self.login()
        self.assertContains(self.get(), 'ไม่พบใบสั่งขายในช่วงวันที่นี้')

    def test_excel_item_total_once(self):
        item = upsert_sale_item('SO-001', 101, 500)
        for n in range(3):
            make_do(item, f'DO-{n}', 10)
        self.login()
        rows = self.excel()
        self.assertEqual(len(rows), 3)
        self.assertEqual(sum(r['สั่ง'] or 0 for r in rows), 500)
        self.assertEqual(sum(r['ชั่งแล้ว (รวม)'] or 0 for r in rows), 30)
        self.assertEqual(sum(r['ชั่งแล้ว (ใบ)'] for r in rows), 30)

    def test_excel_data_sheet_order_remaining(self):
        item = upsert_sale_item('SO-001', 101, 500)
        make_do(item, 'DO-1', Decimal('90'))
        make_do(item, 'DO-2', Decimal('5'), status='cancel')
        self.login()
        self.assertEqual([r['คงเหลือ (ใบ)'] for r in self.excel()], [None, 10])
        self.assertEqual(self.workbook()['ข้อมูล']['O4'].number_format, '#,##0.00')

    def test_excel_formula_text_is_text(self):
        make_do(upsert_sale_item('SO-001', 101, 500, customer_name='=1+1'), 'DO-1')
        self.login()
        make_do(upsert_sale_item('=SO', 102, 500, product_name='=2+2'), '=DO')
        cells = [c for sheet in self.workbook() for r in sheet.iter_rows() for c in r if str(c.value).startswith('=')]
        self.assertEqual({c.value for c in cells}, {'=1+1', '=SO', '=SO   ', '=2+2', '=DO'})
        self.assertEqual({c.data_type for c in cells}, {'s'})
