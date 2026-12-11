# -*- coding: utf-8 -*-
"""API ยอดตันรายเดือนต่อบริษัทและชนิดตาชั่ง อ่านอย่างเดียว

fleet-dashboard ใช้เป็นตัวหารของค่าซ่อมบำรุง (บาท/ตัน) ในหน้า Machine Maintenance:
- เหมือง (ยิปซัม/หิน) ใช้ตาชั่งโรงโม่ weight_type = 2 (ยอดผลิต เหมือนหน้าแรกของ webweight)
- ท่าเรือ ใช้ตาชั่งขาย weight_type = 1 (ไม่มีบันทึกการผลิต)
ส่งทั้งสองชนิดของทุกบริษัท ฝั่งที่ดึงเลือกเองว่าแห่งไหนใช้ชนิดไหน
บริษัท = บริษัทเจ้าของตาชั่ง (bws.company) ไม่นับรายการที่ยกเลิก
ตาชั่งผลิตแยกตาม mill_name (บ่อ/แหล่งต้นทาง) ด้วย เพราะบางบริษัทมีหลายเหมือง
เช่น TYM รวมเหมืองเสี่ยอ้อ ("บ่อทุ่งใหญ่มิเนอรัล(เสี่ยอ้อ)") ตาชั่งขาย mill = "" (ชื่อปลายทางหลากหลาย)

/tonnage/api/trucks/between/: ตันและเที่ยวรายเดือนต่อทะเบียนรถที่ขึ้นตาชั่งผลิต (weight_type = 2)
fleet-dashboard ใช้ดูว่ารถบรรทุกทำงานอยู่บริษัทไหนแต่ละเดือน (ประวัติย้ายเครื่อง) และคิดลิตร/ตันของรถ
"""
from datetime import date

from django.db.models import Count, Sum
from django.db.models.functions import TruncMonth
from rest_framework import status
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response

from weightapp.models import Weight

MAX_RANGE_DAYS = 400
MILL = 2  # ชนิดตาชั่งผลิต (BaseWeightType.id)


def _date_range(start_date, end_date):
    """(start, end, None) หรือ (None, None, Response 400)"""
    try:
        start, end = date.fromisoformat(start_date), date.fromisoformat(end_date)
    except ValueError:
        detail = 'วันที่ต้องเป็นรูปแบบ YYYY-MM-DD'
    else:
        if start > end:
            detail = 'วันเริ่มต้องไม่เกินวันสิ้นสุด'
        elif (end - start).days > MAX_RANGE_DAYS:
            detail = f'ดึงได้ครั้งละไม่เกิน {MAX_RANGE_DAYS} วัน'
        else:
            return start, end, None
    return None, None, Response({'detail': detail}, status=status.HTTP_400_BAD_REQUEST)


@api_view(['GET'])
@permission_classes([IsAuthenticated])
def tonnageMonthlyBetween(request, start_date, end_date):
    start, end, error = _date_range(start_date, end_date)
    if error:
        return error

    base = (
        Weight.objects.filter(
            date__range=(start, end), is_cancel=False,
            bws__company__isnull=False, bws__weight_type__isnull=False,
        )
        .annotate(month=TruncMonth('date'))
    )
    keys = ['month', 'bws__company__code', 'bws__weight_type']
    sell = base.exclude(bws__weight_type=MILL).values(*keys)
    mill = base.filter(bws__weight_type=MILL).values(*keys, 'mill_name')
    # mill ว่าง/NULL/ช่องว่างต่างกันรวมเป็นแถวเดียว (ฝั่ง dashboard มี unique ต่อ เดือน/บริษัท/ชนิด/mill)
    totals = {}
    for qs in (sell, mill):
        for r in qs.annotate(tons=Sum('weight_total'), tickets=Count('weight_id')).order_by():
            key = (r['month'].isoformat(), r['bws__company__code'], r['bws__weight_type'],
                   ' '.join((r.get('mill_name') or '').split()))
            total = totals.setdefault(key, [0.0, 0])
            total[0] += float(r['tons'] or 0)
            total[1] += r['tickets']
    return Response([
        {'month': m, 'company': c, 'weight_type': t, 'mill': mill_name,
         'tons': round(tons, 3), 'tickets': tickets}
        for (m, c, t, mill_name), (tons, tickets) in sorted(totals.items())
    ])


@api_view(['GET'])
@permission_classes([IsAuthenticated])
def truckTonnageMonthlyBetween(request, start_date, end_date):
    """ตันและเที่ยวรายเดือนต่อบริษัทเจ้าของตาชั่ง/ทะเบียนรถ เฉพาะตาชั่งผลิต ไม่นับรายการยกเลิก

    ทะเบียน = car_registration_name ตัดช่องว่างออก ("82- 1254" กับ "82-1254" เป็นคันเดียวกัน)
    """
    start, end, error = _date_range(start_date, end_date)
    if error:
        return error
    rows = (
        Weight.objects.filter(
            date__range=(start, end), is_cancel=False, bws__weight_type=MILL,
            bws__company__isnull=False,
        )
        .exclude(car_registration_name__isnull=True)
        .annotate(month=TruncMonth('date'))
        .values('month', 'bws__company__code', 'car_registration_name')
        .annotate(tons=Sum('weight_total'), tickets=Count('weight_id'))
        .order_by()
    )
    totals = {}
    for r in rows:
        plate = ''.join((r['car_registration_name'] or '').split())
        if not plate:
            continue
        total = totals.setdefault((r['month'].isoformat(), r['bws__company__code'], plate), [0.0, 0])
        total[0] += float(r['tons'] or 0)
        total[1] += r['tickets']
    return Response([
        {'month': m, 'company': c, 'plate': plate, 'tons': round(tons, 3), 'tickets': tickets}
        for (m, c, plate), (tons, tickets) in sorted(totals.items())
    ])
