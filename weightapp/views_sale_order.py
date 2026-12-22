# -*- coding: utf-8 -*-
"""ยอดตามใบสั่งขาย : API สำหรับรายงานในโปรแกรมตาชั่ง

การคำนวณอยู่ใน sale_order.sale_order_summary() ที่เดียว
"""
from django.utils.dateparse import parse_date
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response

from weightapp.sale_order import sale_order_summary
from weightapp.views import SmallResultsSetPagination


def _date(text):
    """yyyy-mm-dd ; รูปแบบผิดหรือไม่มีวันนั้นจริง (30 ก.พ.) คืน None"""
    try:
        return parse_date((text or '').strip())
    except ValueError:
        return None


@api_view(['GET'])
@permission_classes([IsAuthenticated])
def saleOrderSummaryByComp(request):
    params = request.query_params
    comp_code = (params.get('comp_code') or '').strip()
    date_from, date_to = _date(params.get('date_from')), _date(params.get('date_to'))
    if not comp_code:
        return Response({'detail': 'comp_code is required'}, status=400)
    if not date_from or not date_to or date_from > date_to:
        return Response({'detail': 'date_from / date_to ไม่ถูกต้อง'}, status=400)

    rows = sale_order_summary([comp_code], date_from, date_to,
                              customer_code=(params.get('customer_code') or '').strip(),
                              sale_no=(params.get('sale_no') or '').strip())
    paginator = SmallResultsSetPagination()
    return paginator.get_paginated_response(paginator.paginate_queryset(rows, request))
