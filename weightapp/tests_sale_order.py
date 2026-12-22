# -*- coding: utf-8 -*-
"""ยอดตามใบสั่งขาย : sale_order.py, sale_order_backfill.py, views_sale_order.py"""
from decimal import Decimal

from django.test import TestCase

from weightapp.models import SaleOrderItem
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
