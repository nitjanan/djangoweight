# -*- coding: utf-8 -*-
"""API ข้อมูลปฏิบัติงานการผลิตของโรงโม่ (production + loss item + machine item) อ่านอย่างเดียว

ระบบ dashboard รถ/เครื่องจักร (fleet-dashboard) ดึงไปคิดต้นทุนต่อตันและเวลาที่เครื่องจักรเสีย
โดยจับคู่ base_site (โรงโม่) กับรถ/เครื่องจักรของฝั่งนั้นเอง

ส่งข้อมูลทุก line ทุกบริษัท ฝั่งที่ดึงต้องเลือกเองว่าจะใช้ line ไหน
(webweight ใช้เวลาจาก line 1 อย่างเดียว เพราะโรงโม่ที่มีหลาย line จะได้เวลาซ้ำ ดู summaryProduction)
เวลาทุกช่องเป็น "ชั่วโมง" ทศนิยม 2 ตำแหน่ง (DurationField เดิมเก็บเป็น microseconds)

ยอดผลิต: ช่อง production_volume ไม่มีใครกรอก (ว่างทุกแถว) ยอดจริงคือน้ำหนักจากตาชั่งโรงโม่
(weight_type = 2) ของปลายทางนั้นวันนั้น เหมือนที่ summaryProduction ใช้ ส่งมาในช่อง scale_tons
ตาชั่งไม่ได้แยก line จึงเป็นค่าเดียวกันทุก line ของโรงโม่/วันเดียวกัน ฝั่งที่ดึงต้องนับจาก line เดียว
"""
from datetime import date

from django.db.models import Prefetch, Sum
from rest_framework import status
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response

from weightapp.models import Production, ProductionLossItem, ProductionMachineItem, Weight

MILL_WEIGHT_TYPE = 2  # ตาชั่งโรงโม่ (base_weight_type)

# กันดึงทีเดียวทั้งฐาน (ข้อมูลผลิตตั้งแต่ปี 2023 รวมหลายหมื่น loss item)
MAX_RANGE_DAYS = 400


def _hours(duration):
    if duration is None:
        return None
    return round(duration.total_seconds() / 3600, 2)


def _number(value):
    return None if value is None else float(value)


def _machine(mc_type):
    if mc_type is None:
        return {'mc_type': None, 'mc_type_name': None, 'mc_kind': None}
    return {'mc_type': mc_type.id, 'mc_type_name': mc_type.name, 'mc_kind': mc_type.kind}


def _production_row(pd, scale_tons):
    site = pd.site
    return {
        'id': pd.id,
        'date': pd.created.isoformat(),
        'site_id': site.base_site_id if site else None,
        'site_name': site.base_site_name if site else None,
        'site_target': _number(site.target) if site else None,
        'company': pd.company.code if pd.company else None,
        'line_type': pd.line_type_id,
        'goal': _number(pd.goal),
        'production_volume': _number(pd.production_volume),
        'scale_tons': _number(scale_tons.get((pd.site_id, pd.created))),
        'capacity_per_hour': _number(pd.capacity_per_hour),
        'plan_hours': _hours(pd.plan_time),
        'run_hours': _hours(pd.run_time),
        'actual_hours': _hours(pd.actual_time),
        'loss_hours': _hours(pd.total_loss_time),
        'uncontrol_hours': _hours(pd.uncontrol_time),
        'working_hours': _hours(pd.actual_working_time),
        'mile_run_start': _number(pd.mile_run_start_time),
        'mile_run_end': _number(pd.mile_run_end_time),
        'losses': [
            {
                'loss_type': item.loss_type_id,
                'loss_type_name': item.loss_type.name if item.loss_type else None,
                **_machine(item.mc_type),
                'hours': _hours(item.loss_time),
            }
            for item in pd.productionlossitem_set.all()
        ],
        'machines': [
            {
                **_machine(item.mc_type),
                'mile_start': _number(item.mile_start),
                'mile_end': _number(item.mile_end),
                'hours': _hours(item.diff_time),
            }
            for item in pd.productionmachineitem_set.all()
        ],
    }


@api_view(['GET'])
@permission_classes([IsAuthenticated])
def productionBetween(request, start_date, end_date):
    try:
        start, end = date.fromisoformat(start_date), date.fromisoformat(end_date)
    except ValueError:
        return Response({'detail': 'วันที่ต้องเป็นรูปแบบ YYYY-MM-DD'}, status=status.HTTP_400_BAD_REQUEST)
    if start > end:
        return Response({'detail': 'วันเริ่มต้องไม่เกินวันสิ้นสุด'}, status=status.HTTP_400_BAD_REQUEST)
    if (end - start).days > MAX_RANGE_DAYS:
        return Response({'detail': f'ดึงได้ครั้งละไม่เกิน {MAX_RANGE_DAYS} วัน'},
                        status=status.HTTP_400_BAD_REQUEST)

    queryset = (
        Production.objects.filter(created__range=(start, end))
        .select_related('site', 'company')
        .prefetch_related(
            Prefetch('productionlossitem_set',
                     queryset=ProductionLossItem.objects.select_related('loss_type', 'mc_type').order_by('id')),
            Prefetch('productionmachineitem_set',
                     queryset=ProductionMachineItem.objects.select_related('mc_type').order_by('id')),
        )
        .order_by('created', 'id')
    )
    tons = (
        Weight.objects.filter(date__range=(start, end), bws__weight_type=MILL_WEIGHT_TYPE,
                              site__in=queryset.values('site'))
        .values('site', 'date').annotate(tons=Sum('weight_total'))
    )
    scale_tons = {(t['site'], t['date']): t['tons'] for t in tons}
    return Response([_production_row(pd, scale_tons) for pd in queryset])
