# -*- coding: utf-8 -*-
"""ยอดตามใบสั่งขาย : sale_order.py, sale_order_backfill.py, views_sale_order.py"""
import json
from datetime import date
from decimal import Decimal
from unittest.mock import MagicMock, patch

from django.test import TestCase

from weightapp.models import (BaseAffiliatedCompany, BaseCompany, BaseWeightStation, DeliveryOrder,
                              SaleOrderItem)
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
