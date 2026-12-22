# -*- coding: utf-8 -*-
"""ทยอยผูกใบส่งของเก่ากับใบสั่งขาย เรียกท้าย get_api_delivery_order_3_30am() ทุกคืน

ใบเก่าถูกดึงมาก่อนที่ระบบจะเก็บ saleNo / saleItemId จึงต้องดึง k2m ของวันนั้นซ้ำ
เติมเฉพาะ sale_order_item ไม่ทับข้อมูลอื่น และไม่สร้างใบส่งของใหม่
"""
import logging
from datetime import date, timedelta

import requests
from django.db.models import Min, Q
from django.utils import timezone

from weightapp.models import DeliveryOrder, SaleOrderBackfillDay
from weightapp.sale_order import sale_item_from_k2m

logger = logging.getLogger(__name__)

MAX_DAYS_PER_RUN = 7
DAYS_BEFORE_START = 60
MAX_TRIES = 3  # บางบริษัทดึงไม่ได้ซ้ำ ๆ : เลิกลองวันนั้น ไม่ให้กินโควตาของวันอื่นตลอดไป


class K2MUnavailable(Exception):
    """ดึงไม่ได้เลยสักบริษัท"""


def link_day(delivery_date):
    """ผูกใบที่ยังไม่ผูกของวันนั้น ; True เมื่อดึง k2m ครบทุกหน้าทุกบริษัท

    บริษัทที่ดึงไม่ได้ไม่กระทบบริษัทอื่น ; ดึงไม่ได้ทุกบริษัท throw K2MUnavailable
    """
    from weightapp.views import get_k2m_api_token, get_k2m_api_url, k2m_mines_by_aff

    url = get_k2m_api_url()
    headers = {'Authorization': f'Bearer {get_k2m_api_token()}', 'Accept': 'application/json'}
    companies = k2m_mines_by_aff()
    failed = 0
    for company, aff_mines in companies.items():
        try:
            page = 1
            while True:
                response = requests.get(url, headers=headers, timeout=30, params={
                    'company': company, 'deliveryDate': delivery_date.strftime('%Y-%m-%d'), 'page': page})
                response.raise_for_status()
                # ไม่มี data = k2m ตอบ error มาด้วย HTTP 200 : ให้ throw ไม่ใช่นับว่าไม่มีข้อมูล
                rows = response.json()['data']
                if not rows:
                    break
                for row in rows:
                    _link_row(row, delivery_date, aff_mines)
                page += 1
        except Exception:
            logger.exception('link sale order items failed for %s %s', company, delivery_date)
            failed += 1
    if companies and failed == len(companies):
        raise K2MUnavailable()
    return failed == 0


def _link_row(row, delivery_date, aff_mines):
    # หาด้วยเลขที่ DO ในทุกเหมืองของสังกัด ไม่ใช้ mine_code ของ k2m
    # เพราะใบเก่ามี mine_code ว่าง หรือไม่ตรงกับเหมืองที่บันทึกไว้
    unlinked = DeliveryOrder.objects.filter(
        doc_no=row.get('docNo'), comp_code__in=aff_mines, delivery_date=delivery_date, sale_order_item=None)
    if not unlinked.exists():
        return
    item = sale_item_from_k2m(row)
    if item:
        unlinked.update(sale_order_item=item)


def _start_date():
    """วันที่เริ่มใช้ = วันแรกที่ดึง k2m มาผูกได้"""
    first = SaleOrderBackfillDay.objects.aggregate(first=Min('created_at'))['first']
    if first is None:
        return date.today()
    return (timezone.localtime(first) if timezone.is_aware(first) else first).date()


def backfill(previous_day):
    """ผูกวันเก่าที่ยังไม่เคยทำ จากใหม่ไปเก่า รอบละไม่เกิน MAX_DAYS_PER_RUN วัน"""
    days = list(
        DeliveryOrder.objects
        .filter(sale_order_item=None, delivery_date__lt=previous_day,
                delivery_date__gte=_start_date() - timedelta(days=DAYS_BEFORE_START))
        .exclude(delivery_date__in=SaleOrderBackfillDay.objects
                 .filter(Q(is_done=True) | Q(tries__gte=MAX_TRIES)).values('delivery_date'))
        .order_by('-delivery_date').values_list('delivery_date', flat=True).distinct()[:MAX_DAYS_PER_RUN]
    )
    done = errors = 0
    for day in days:
        try:
            complete = link_day(day)
        except K2MUnavailable:
            # k2m น่าจะล่ม : หยุดรอบนี้ ไม่นับเป็นการลองของวันนั้น รอบถัดไปทำต่อ
            errors += 1
            break
        record, _ = SaleOrderBackfillDay.objects.get_or_create(delivery_date=day)
        record.is_done = complete
        record.tries += 1
        record.save()
        if complete:
            done += 1
        else:
            errors += 1
    return f'BackfillDays={done}, BackfillError={errors}'
