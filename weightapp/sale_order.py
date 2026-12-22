# -*- coding: utf-8 -*-
"""ใบสั่งขาย : สร้าง item จากข้อมูล k2m / ตาชั่ง และคำนวณยอด

หน้าเว็บ, Excel และ API ของตาชั่งใช้ฟังก์ชันในไฟล์นี้ร่วมกัน ตัวเลขทุกที่จึงตรงกัน
"""
from decimal import Decimal, InvalidOperation

from weightapp.models import SaleOrderItem

DETAIL_FIELDS = ('product_code', 'product_name', 'unit_name', 'customer_code', 'customer_name')
_MAX_QTY = Decimal(10) ** 7  # sale_qty = numeric(10,3)


def _text(value):
    return '' if value is None else str(value).strip()


def _max_length(field):
    return SaleOrderItem._meta.get_field(field).max_length


def _qty(value):
    """จำนวนที่สั่ง ; ว่าง / ไม่ใช่ตัวเลข / เกินขนาดคอลัมน์ คืน None"""
    try:
        qty = Decimal(_text(value))
    except InvalidOperation:
        return None
    if not qty.is_finite() or abs(qty) >= _MAX_QTY:
        return None
    return qty


def upsert_sale_item(sale_no, sale_item_id, sale_qty=None, **details):
    """คืน item ของ (sale_no, sale_item_id) สร้างให้ถ้ายังไม่มี ; ไม่มีเลขใดเลขหนึ่งคืน None

    ข้อมูลใบสั่งขายแก้ไม่ได้ที่ k2m จึงไม่ทับค่าที่มีแล้ว เติมเฉพาะช่องที่ยังว่าง
    ค่าที่ผิดรูปแบบต้องไม่ throw เพราะเรียกระหว่างบันทึกรายการชั่ง
    """
    sale_no, sale_item_id = _text(sale_no), _text(sale_item_id)
    if not sale_no or not sale_item_id:
        return None
    if len(sale_no) > _max_length('sale_no') or len(sale_item_id) > _max_length('sale_item_id'):
        return None

    values = {f: _text(details.get(f))[:_max_length(f)] or None for f in DETAIL_FIELDS}
    values['sale_qty'] = _qty(sale_qty)

    item, created = SaleOrderItem.objects.get_or_create(
        sale_no=sale_no, sale_item_id=sale_item_id, defaults=values)
    if not created:
        blanks = [f for f, v in values.items() if v is not None and getattr(item, f) in (None, '')]
        if blanks:
            for f in blanks:
                setattr(item, f, values[f])
            item.save(update_fields=blanks)
    return item


def sale_item_from_k2m(row):
    """item ของแถวใบส่งของจาก k2m API"""
    return upsert_sale_item(
        row.get('saleNo'), row.get('saleItemId'), row.get('saleQty'),
        product_code=row.get('productCode'), product_name=row.get('productName'), unit_name=row.get('unitName'),
        customer_code=row.get('customerCode'), customer_name=row.get('customerName'),
    )
