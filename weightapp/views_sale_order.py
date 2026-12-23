# -*- coding: utf-8 -*-
"""ยอดตามใบสั่งขาย : หน้าเว็บ, Excel และ API สำหรับรายงานในโปรแกรมตาชั่ง

การคำนวณอยู่ใน sale_order.sale_order_summary() ที่เดียว
"""
from datetime import date
from itertools import groupby

import openpyxl
from django.contrib.auth.decorators import login_required
from django.core.paginator import Paginator
from django.http import HttpResponse
from django.shortcuts import redirect, render
from django.utils.dateparse import parse_date
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response

from openpyxl.styles import Alignment, Font, PatternFill

from weightapp.sale_order import sale_items_in_range, sale_order_summary
from weightapp.views import SmallResultsSetPagination, findCompanyIn

PAGE_SIZE = 25  # ใบสั่งขายต่อหน้า

EXCEL_COLUMNS = (
    # (หัวคอลัมน์, ความกว้าง)
    ('ใบสั่งขาย', 18), ('ลูกค้า', 34), ('รหัสหิน', 10), ('ชนิดหิน', 24), ('หน่วย', 8), ('สั่ง', 13),
    ('ชั่งแล้ว (รวม)', 14), ('คงเหลือ', 13), ('ยังไม่ชั่ง (ใบ)', 14), ('ใบส่งของ', 18), ('วันที่ส่ง', 12),
    ('เหมือง', 10), ('จำนวนใบส่งของ', 15), ('ชั่งแล้ว (ใบ)', 13), ('สถานะ', 24),
)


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


def _filters(request):
    """ตัวกรองของหน้าเว็บ/Excel ; วันที่ว่างหรือผิดใช้วันที่ 1 ของเดือนนี้ถึงวันนี้"""
    today = date.today()
    date_from = _date(request.GET.get('date_from')) or today.replace(day=1)
    date_to = _date(request.GET.get('date_to')) or today
    if date_from > date_to:
        date_from, date_to = date_to, date_from
    return {
        'date_from': date_from,
        'date_to': date_to,
        'customer': (request.GET.get('customer') or '').strip(),
        'sale_no': (request.GET.get('sale_no') or '').strip(),
    }


def _summary(codes, f):
    return sale_order_summary(codes, f['date_from'], f['date_to'], customer_code=f['customer'], sale_no=f['sale_no'])


def _percent(item):
    """ชั่งแล้วกี่ % ของที่สั่ง ปัดลง (ยังไม่ครบต้องไม่ขึ้น 100) ; ไม่รู้จำนวนที่สั่งคืน None"""
    return int(item['weighed'] * 100 / item['sale_qty']) if item['sale_qty'] else None


@login_required(login_url='login')
def saleOrderSummary(request):
    try:
        active = request.session['company_code']
        codes = [c['code'] for c in findCompanyIn(request)]
    except Exception:
        return redirect('logout')

    f = _filters(request)
    orders = []
    for sale_no, items in groupby(_summary(codes, f), key=lambda r: r['sale_no']):
        items = list(items)
        for item in items:
            item['percent'] = _percent(item)
        orders.append({'sale_no': sale_no, 'customer_code': items[0]['customer_code'],
                       'customer_name': items[0]['customer_name'], 'items': items})
    page = Paginator(orders, PAGE_SIZE).get_page(request.GET.get('page'))
    customers = list(sale_items_in_range(codes, f['date_from'], f['date_to'])
                 .exclude(customer_code=None).order_by('customer_code')
                 .values('customer_code', 'customer_name').distinct())
    # ลูกค้าที่เลือกไม่มีใบในช่วงนี้ : ยังต้องเห็นว่ากำลังกรองอยู่
    if f['customer'] and all(c['customer_code'] != f['customer'] for c in customers):
        customers.insert(0, {'customer_code': f['customer'], 'customer_name': ''})
    sales = {}
    for row in (sale_items_in_range(codes, f['date_from'], f['date_to']).order_by('-sale_no')
                .values('sale_no', 'customer_code', 'customer_name').distinct()):
        sales.setdefault(row['sale_no'], row)
    sales = list(sales.values())
    if f['sale_no'] and all(s['sale_no'] != f['sale_no'] for s in sales):
        sales.insert(0, {'sale_no': f['sale_no'], 'customer_code': '', 'customer_name': ''})
    query = request.GET.copy()
    query.pop('page', None)

    return render(request, 'weight/saleOrderSummary.html', {
        'page': page,
        'orders': page.object_list,
        'customers': customers,
        'sales': sales,
        'f': f,
        'query': query.urlencode(),
        'saleOrderSummary_page': 'active',
        active: 'active',
    })


@login_required(login_url='login')
def exportExcelSaleOrderSummary(request):
    """1 แถวต่อใบส่งของ ; ค่าระดับ item อยู่แถวแรกของ item เท่านั้น รวมคอลัมน์แล้วจึงไม่ซ้ำ"""
    try:
        codes = [c['code'] for c in findCompanyIn(request)]
    except Exception:
        return redirect('logout')

    f = _filters(request)
    workbook = openpyxl.Workbook()
    sheet = workbook.active
    sheet.title = 'ยอดตามใบสั่งขาย'
    sheet['A1'] = f"ยอดตามใบสั่งขาย วันที่ส่ง {f['date_from']:%d/%m/%Y} - {f['date_to']:%d/%m/%Y}"
    sheet['A1'].font = Font(bold=True, size=14)
    sheet.append([title for title, _width in EXCEL_COLUMNS])
    for cell, (_title, width) in zip(sheet[2], EXCEL_COLUMNS):
        cell.font = Font(bold=True)
        cell.fill = PatternFill('solid', fgColor='DCE6F1')
        cell.alignment = Alignment(horizontal='center')
        sheet.column_dimensions[cell.column_letter].width = width
    sheet.freeze_panes = 'A3'

    row = 2
    for item in _summary(codes, f):
        customer = ' '.join(filter(None, (item['customer_code'], item['customer_name'])))
        for i, do in enumerate(item['orders']):
            totals = ([item['sale_qty'], item['weighed'], item['remaining'], item['waiting']] if i == 0 else [None] * 4)
            sheet.append([item['sale_no'], customer, item['product_code'], item['product_name'], item['unit_name'],
                          *totals, do['doc_no'], do['delivery_date'], do['comp_code'], do['qty'], do['weighed'],
                          do['status_text'] or do['status']])
            row += 1  # ไม่ใช้ sheet.max_row : ไล่ทุก cell ทุกครั้ง ไฟล์ใหญ่จะช้ามาก
            for column in range(1, len(EXCEL_COLUMNS) + 1):
                cell = sheet.cell(row=row, column=column)
                if isinstance(cell.value, str):
                    cell.data_type = 's'  # ข้อความที่ขึ้นต้นด้วย = ต้องไม่กลายเป็นสูตร
                elif cell.column in (6, 7, 8, 13, 14):
                    cell.number_format = '#,##0.00'
                elif cell.column == 11:
                    cell.number_format = 'dd/mm/yyyy'

    response = HttpResponse(content_type='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet')
    response['Content-Disposition'] = (
        f"attachment; filename=sale_order_{f['date_from']:%Y%m%d}_{f['date_to']:%Y%m%d}.xlsx")
    workbook.save(response)
    return response
