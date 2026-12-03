# -*- coding: utf-8 -*-
"""หน้า จัดการช่วงน้ำหนัก : CRUD ตาราง carryingweight_rate (dropdown "ประเภทการแบกน้ำหนัก" ในใบราคาค่าขนส่ง)

เข้าจากปุ่มในหน้า /internationalFreightRate/ และลิงก์ข้างตารางทีมในหน้าเพิ่ม/แก้ไขใบราคา
ช่วงที่มีราคาใช้อยู่ ลบไม่ได้ และแก้ช่วงไม่ได้ (แก้ได้แค่ข้อความใน dropdown) เพราะ
  - FK จากแถวราคาเป็น CASCADE ลบช่วง = ราคาหายไปด้วย
  - ชื่อช่วงและน้ำหนักใช้จับเที่ยวเข้าราคา และใช้อ้างอิงในการแบ่งนามที่บันทึกไว้ แก้แล้วเดือนเก่าเปลี่ยนตาม
"""
from django.contrib import messages
from django.contrib.auth.decorators import login_required, permission_required
from django.db import transaction
from django.db.models import Count
from django.http import JsonResponse
from django.shortcuts import get_object_or_404, redirect, render

from weightapp.forms import WeightRangeForm
from weightapp.models import CarryingweightRate, InternationalFreightRateTeam
from weightapp.views import _ifrWeightCarriedChoices

PERM_CHANGE = 'weightapp.change_carryingweightrate'
PERM_DELETE = 'weightapp.delete_carryingweightrate'


def _priceCount(row):
    """จำนวนแถวราคา (ทุกเวอร์ชันของใบราคา) ที่ใช้ช่วงนี้"""
    return InternationalFreightRateTeam.objects.filter(weight_carried=row).count()


@login_required(login_url='login')
@permission_required(PERM_CHANGE, raise_exception=True)
def settingWeightRange(request):
    active = request.session.get('company_code')
    if not active:
        return redirect('logout')

    rows = list(CarryingweightRate.objects
                .annotate(price_count=Count('internationalfreightrateteam'))
                .order_by('min_weight', 'max_weight', 'id'))
    for row in rows:
        row.is_open_ended = row.max_weight >= WeightRangeForm.OPEN_MAX

    context = {
        'ifr_page': 'active',
        'rows': rows,
        'can_delete': request.user.has_perm(PERM_DELETE),
        active: 'active',
    }
    return render(request, 'internationalFreightRate/weightRange/weightRangeList.html', context)


def _weightRangeForm(request, row=None):
    active = request.session.get('company_code')
    if not active:
        return redirect('logout')

    price_count = _priceCount(row) if row else 0
    form = WeightRangeForm(request.POST or None, instance=row, locked=price_count > 0)
    if request.method == 'POST' and form.is_valid():
        saved = form.save()
        messages.success(request, 'บันทึก "%s" แล้ว' % saved.description)
        return redirect('settingWeightRange')

    context = {
        'ifr_page': 'active',
        'form': form,
        'row': row,
        'text_mode': 'แก้ไข' if row else 'เพิ่ม',
        'price_count': price_count,
        active: 'active',
    }
    return render(request, 'internationalFreightRate/weightRange/weightRangeForm.html', context)


@login_required(login_url='login')
@permission_required(PERM_CHANGE, raise_exception=True)
def createWeightRange(request):
    return _weightRangeForm(request)


@login_required(login_url='login')
@permission_required(PERM_CHANGE, raise_exception=True)
def editWeightRange(request, id):
    return _weightRangeForm(request, get_object_or_404(CarryingweightRate, id=id))


@login_required(login_url='login')
@permission_required(PERM_DELETE, raise_exception=True)
def deleteWeightRange(request, id):
    """GET = หน้ายืนยัน / POST = ลบจริง (เฉพาะช่วงที่ไม่มีราคาใช้อยู่)"""
    active = request.session.get('company_code')
    if not active:
        return redirect('logout')

    if request.method == 'POST':
        with transaction.atomic():
            # ล็อกแถวก่อนนับ กันคนเพิ่มราคาที่ใช้ช่วงนี้เข้ามาระหว่างนับกับลบ (CASCADE จะลบราคาไปด้วย)
            row = get_object_or_404(CarryingweightRate.objects.select_for_update(), id=id)
            if not _priceCount(row):
                row.delete()
                messages.success(request, 'ลบ "%s" แล้ว' % row.description)
                return redirect('settingWeightRange')

    row = get_object_or_404(CarryingweightRate, id=id)
    context = {
        'ifr_page': 'active',
        'row': row,
        'price_count': _priceCount(row),
        active: 'active',
    }
    return render(request, 'internationalFreightRate/weightRange/weightRangeDelete.html', context)


@login_required(login_url='login')
def weightRangeChoices(request):
    """ตัวเลือกล่าสุดของ dropdown ให้หน้าเพิ่ม/แก้ไขใบราคาที่เปิดค้างอยู่ ดึงใหม่โดยไม่ต้องโหลดหน้า"""
    return JsonResponse(_ifrWeightCarriedChoices(), safe=False)
