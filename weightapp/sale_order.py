# -*- coding: utf-8 -*-
"""ใบสั่งขาย : สร้าง item จากข้อมูล k2m / ตาชั่ง และคำนวณยอด

หน้าเว็บ, Excel และ API ของตาชั่งใช้ฟังก์ชันในไฟล์นี้ร่วมกัน ตัวเลขทุกที่จึงตรงกัน
"""
from decimal import Decimal, InvalidOperation

from django.db.models import Prefetch

from weightapp.models import DeliveryOrder, SaleOrderItem

DETAIL_FIELDS = ('product_code', 'product_name', 'unit_name', 'customer_code', 'customer_name')
CANCEL_STATUSES = ('cancel', 'cancelled')
_MAX_QTY = Decimal(10) ** 7  # sale_qty = numeric(10,3)


def _text(value):
    return '' if value is None else str(value).strip()


def _max_length(field):
    return SaleOrderItem._meta.get_field(field).max_length


def _qty(value):
    """จำนวนที่สั่ง ; ว่าง / ไม่ใช่ตัวเลข / เกินขนาดคอลัมน์ คืน None"""
    try:
        qty = Decimal(_text(value)).quantize(Decimal('0.001'))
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


def sale_items_in_range(company_codes, date_from, date_to):
    """item ที่มีใบส่งของของ company_codes ในช่วงวันที่ (รวมวันแรกและวันสุดท้าย)"""
    in_range = DeliveryOrder.objects.filter(
        comp_code__in=company_codes, delivery_date__range=(date_from, date_to), sale_order_item__isnull=False)
    return SaleOrderItem.objects.filter(id__in=in_range.values('sale_order_item'))


def sale_order_summary(company_codes, date_from, date_to, customer_code='', sale_no=''):
    """ยอดของ item ที่มีใบส่งของของ company_codes ในช่วงวันที่ (รวมวันแรกและวันสุดท้าย)

    ช่วงวันที่และบริษัทใช้คัดว่าจะแสดง item ไหนเท่านั้น ยอดรวมใบส่งของทุกวันทุกเหมืองของ item นั้น
    customer_code ตรงทั้งคำ, sale_no ค้นบางส่วน
    เรียงตามวันที่ส่งล่าสุดก่อน ทั้งใบสั่งขาย, item ในใบ และใบส่งของ ; item ของใบสั่งขายเดียวกันอยู่ติดกัน
    """
    items = sale_items_in_range(company_codes, date_from, date_to)
    if customer_code:
        items = items.filter(customer_code=customer_code)
    if sale_no:
        items = items.filter(sale_no__icontains=sale_no)

    orders = DeliveryOrder.objects.order_by('-delivery_date', '-doc_no')
    items = items.order_by('id').prefetch_related(Prefetch('delivery_orders', queryset=orders))
    rows = [_item_summary(item) for item in items]

    latest_of_sale = {}
    for row in rows:
        latest = row['orders'][0]['delivery_date']
        latest_of_sale[row['sale_no']] = max(latest, latest_of_sale.get(row['sale_no'], latest))
    rows.sort(key=lambda r: r['orders'][0]['delivery_date'], reverse=True)
    rows.sort(key=lambda r: (latest_of_sale[r['sale_no']], r['sale_no']), reverse=True)
    return rows


def _status_text(do):
    """ข้อความสถานะของใบที่ฝ่ายขายยกเลิก (หน้าเว็บ, Excel, รายงานตาชั่ง) ; ใบปกติคืน ''

    ใบที่ชั่งไปแล้วก่อนยกเลิกยังนับในยอด เพราะของส่งออกไปแล้ว
    """
    if do.status not in CANCEL_STATUSES:
        return ''
    return 'ฝ่ายขายยกเลิก แต่ชั่งแล้ว' if do.qty_tot else 'ฝ่ายขายยกเลิก'


def _order_remaining(do):
    """คงเหลือของใบส่งของ ; ติดลบ = ชั่งเกินใบ ; ใบยกเลิกหรือไม่รู้จำนวนคืน None"""
    if do.qty is None or do.status in CANCEL_STATUSES:
        return None
    return do.qty - (do.qty_tot or Decimal(0))


def _item_summary(item):
    orders = [{
        'doc_no': do.doc_no,
        'delivery_date': do.delivery_date,
        'comp_code': do.comp_code,
        'qty': do.qty,
        'weighed': do.qty_tot or Decimal(0),
        'remaining': _order_remaining(do),
        'status': do.status,
        'status_text': _status_text(do),
    } for do in item.delivery_orders.all()]
    weighed = sum((o['weighed'] for o in orders), Decimal(0))
    return {
        'id': item.id,
        'sale_no': item.sale_no,
        'sale_item_id': item.sale_item_id,
        'customer_code': item.customer_code,
        'customer_name': item.customer_name,
        'product_code': item.product_code,
        'product_name': item.product_name,
        'unit_name': item.unit_name,
        'sale_qty': item.sale_qty,
        'weighed': weighed,
        # ติดลบ = ชั่งเกินที่สั่ง ; ไม่รู้จำนวนที่สั่ง = ว่าง
        'remaining': None if item.sale_qty is None else item.sale_qty - weighed,
        'waiting': sum(1 for o in orders if o['status'] == 'open' and not o['weighed']),
        'cancelled_weighed': sum(1 for o in orders if o['status'] in CANCEL_STATUSES and o['weighed']),
        'orders': orders,
    }
