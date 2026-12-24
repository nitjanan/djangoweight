import os
from decimal import Decimal
from django.contrib.auth import models
from django.contrib.auth.models import User
from django import forms
from django.db.models import fields, Q
from django.db import models
from django.db.models.fields.related import ManyToManyField
from django.forms import fields, widgets, CheckboxSelectMultiple
from django.contrib.auth.forms import UserCreationForm
from weightapp.models import  Production, ProductionLossItem, BaseLossType, ProductionGoal, StoneEstimate, StoneEstimateItem, Weight, BaseSite, BaseMill, BaseStoneType, BaseStoneColor, BaseCustomer, BaseCarRegistration, BaseDriver, BaseScoop, BaseTransport, BaseMill, BaseScoop, BaseCarTeam, BaseCar, BaseDriver, BaseCarRegistration, BaseJobType, BaseCustomerSite, BaseCompany, BaseWeightType, Stock, StockStone, StockStoneItem, SetPatternCode, ApproveWeight, GasPrice, PortStock, PortStockStone, PortStockStoneItem, ProductionMachineItem, LoadingRate, LoadingRateLoc, LoadingRateItem
from django.utils.translation import gettext_lazy as _
from django.forms import (formset_factory, modelformset_factory, inlineformset_factory, BaseModelFormSet, Select)
import string
from django.forms.widgets import TimeInput
from django.forms.models import BaseInlineFormSet

from django.forms.widgets import TextInput
from django.utils.dateparse import parse_duration
import re
from django_select2 import forms as s2forms
from django_select2.forms import ModelSelect2Widget

class CompanyCodeNameChoiceField(forms.ModelChoiceField):
    #แสดง "รหัส - ชื่อ" ในตัวเลือก company แต่ค่าที่บันทึกยังเป็น id เดิม
    def label_from_instance(self, obj):
        code = (obj.code or '').strip()
        name = (obj.name or '').strip()
        if code and name:
            return f"{code} - {name}"
        return code or name or str(obj.pk)

#new check error id
def has_only_en(name):
    char_set = string.ascii_letters + string.digits + "-"
    return all((True if x in char_set else False for x in name))

class DurationInput(TextInput):

    def _format_value(self, value):
        duration = parse_duration(value)

        seconds = duration.seconds

        minutes = seconds // 60
        seconds = seconds % 60

        minutes = minutes % 60

        return '{:02d}:{:02d}'.format(minutes, seconds)

class WeightStockForm(forms.ModelForm):
    class Meta:
       model = Weight
       fields = ('mill_name',)
       widgets = {
        }
       labels = {
            'mill_name': _('โรงโม่'),
       }
       
class ProductionForm(forms.ModelForm):
    def __init__(self,request,*args,**kwargs):
        super (ProductionForm,self).__init__(*args,**kwargs)
        self.fields['site'] = forms.ModelChoiceField(label='ปลายทาง', queryset =  BaseSite.objects.filter(weight_type = 2, s_comp__code =  request.session['company_code']))
    
    class Meta:
       model = Production
       fields = ('company','created', 'site', 'line_type', 'goal','plan_start_time','plan_end_time','run_start_time','run_end_time','mile_run_start_time','mile_run_end_time','note', 'actual_start_time', 'actual_end_time')
       widgets = {
        'created': forms.DateInput(attrs={'class':'form-control','size': 3 , 'placeholder':'Select a date', 'type':'date'}),
        'plan_start_time': forms.TimeInput(format='%H:%M', attrs={'class':'form-control', 'type': 'time','required': 'true'}),
        'plan_end_time': forms.TimeInput(format='%H:%M', attrs={'class':'form-control', 'type': 'time','required': 'true'}),
        'run_start_time': forms.TimeInput(format='%H:%M', attrs={'class':'form-control', 'type': 'time','required': 'true'}),
        'run_end_time': forms.TimeInput(format='%H:%M', attrs={'class':'form-control', 'type': 'time','required': 'true'}),
        'actual_start_time': forms.TimeInput(format='%H:%M', attrs={'class':'form-control', 'type': 'time','required': 'true'}),
        'actual_end_time': forms.TimeInput(format='%H:%M', attrs={'class':'form-control', 'type': 'time','required': 'true'}),
        'note': forms.Textarea(attrs={'class':'form-control','rows':2, 'cols':15}),
        'company' : forms.HiddenInput(),
        }
       labels = {
            'created': _('วันที่ผลิต'),
            'site': _('ปลายทาง'),
            'line_type': _('Line'),
            'goal': _('เป้าต่อวัน (ตัน)'),
            'plan_start_time': _('ชั่วโมงตามแผน (เริ่ม)'),
            'plan_end_time': _('ชั่วโมงตามแผน (สิ้นสุด)'),
            'run_start_time': _('ชั่วโมงเดินเครื่อง (เริ่ม)'),
            'run_end_time': _('ชั่วโมงเดินเครื่อง (สิ้นสุด)'),
            'mile_run_start_time': _('เลขไมล์ (เริ่ม)'),
            'mile_run_end_time': _('เลขไมล์ (สิ้นสุด)'),
            'actual_start_time': _('กำหนดจริง (เริ่ม)'),
            'actual_end_time': _('กำหนดจริง (สิ้นสุด)'),
            'note': _('หมายเหตุ'),
       }

class ProductionModelForm(forms.ModelForm):
    site = forms.ModelChoiceField(label='ปลายทาง', queryset = BaseSite.objects.filter(weight_type = 2))

    class Meta:
        model = Production
        fields = ('created','site', 'line_type', 'goal','plan_start_time','plan_end_time','run_start_time','run_end_time','note', 'actual_start_time', 'actual_end_time')
        labels = {
                'created': _('วันที่สร้าง'),
                'site': _('ปลายทาง'),
                'line_type': _('Line'),
                'goal': _('เป้าต่อวัน (ตัน)'),
                'plan_start_time': _('ชั่วโมงตามแผน (เริ่ม)'),
                'plan_end_time': _('ชั่วโมงตามแผน (สิ้นสุด)'),
                'run_start_time': _('ชั่วโมงเดินเครื่อง (เริ่ม)'),
                'run_end_time': _('ชั่วโมงเดินเครื่อง (สิ้นสุด)'),
                'actual_start_time': _('กำหนดจริง (เริ่ม)'),
                'actual_end_time': _('กำหนดจริง (สิ้นสุด)'),
                'note': _('หมายเหตุ'),
        }
        widgets = {
            'created': forms.DateInput(attrs={'class':'form-control','size': 3 , 'placeholder':'Select a date', 'type':'date'}),
            'plan_start_time': forms.TimeInput(attrs={'class':'form-control', 'type': 'time'}),
            'plan_end_time': forms.TimeInput(attrs={'class':'form-control', 'type': 'time'}),
            'run_start_time': forms.TimeInput(attrs={'class':'form-control', 'type': 'time'}),
            'run_end_time': forms.TimeInput(attrs={'class':'form-control', 'type': 'time'}),
            'actual_start_time': forms.TimeInput(attrs={'class':'form-control', 'type': 'time'}),
            'actual_end_time': forms.TimeInput(attrs={'class':'form-control', 'type': 'time'}),
            'note': forms.Textarea(attrs={'class':'form-control','rows':2, 'cols':15}),
        }

ProductionFormset = formset_factory(ProductionForm)
ProductionModelFormset = modelformset_factory(
    Production,
    fields=('created', 'line_type', 'goal','plan_start_time','plan_end_time','run_start_time','run_end_time', 'note', 'actual_start_time', 'actual_end_time'),
    extra=1,
        widgets = {
            'created': forms.DateInput(attrs={'class':'form-control','size': 3 , 'placeholder':'Select a date', 'type':'date'}),
            'plan_start_time': forms.TimeInput(attrs={'class':'form-control', 'type': 'time'}),
            'plan_end_time': forms.TimeInput(attrs={'class':'form-control', 'type': 'time'}),
            'run_start_time': forms.TimeInput(attrs={'class':'form-control', 'type': 'time'}),
            'run_end_time': forms.TimeInput(attrs={'class':'form-control', 'type': 'time'}),
            'actual_start_time': forms.TimeInput(attrs={'class':'form-control', 'type': 'time'}),
            'actual_end_time': forms.TimeInput(attrs={'class':'form-control', 'type': 'time'}),
            'note': forms.Textarea(attrs={'class':'form-control','rows':2, 'cols':15}),
        }
)

class ProductionLossItemForm(forms.ModelForm):
    class Meta:
       model = ProductionLossItem
       fields = ('loss_type', 'loss_time',)
       widgets = {
        'loss_time': forms.TimeInput(attrs={'class':'form-control', 'type': 'time'}),
        }

#form set create
'''
ProductionLossItemFormset = formset_factory(ProductionLossItemForm)
ProductionLossItemModelFormset = modelformset_factory(
    ProductionLossItem,
    fields=('loss_type', 'loss_time',),
    extra=1,
    can_delete=True,
    widgets={
        'loss_time': forms.TimeInput(attrs={'class':'form-control', 'type': 'time'}),
    }
)
'''

#ใช้จากหน้า view แล้ว (ProductionLossItemFormSet)
ProductionLossItemFormset = forms.modelformset_factory(
    ProductionLossItem,
    fields=('loss_type', 'loss_time'),
    extra= len(BaseLossType.objects.all()),  # Number of empty forms to display
    widgets={
        'loss_time': forms.TimeInput(format='%H:%M',attrs={'class':'form-control', 'type': 'time'}),
    }
)

ProductionLossItemInlineFormset = inlineformset_factory(
    Production,
    ProductionLossItem,
    form=ProductionLossItemForm,
    fields=('mc_type', 'loss_type', 'loss_time'),
    widgets = {
        'loss_time': forms.TimeInput(format='%H:%M', attrs={'class':'form-control', 'type': 'time'}),
    },
    extra=15,
)

class ProductionMachineItemForm(forms.ModelForm):
    class Meta:
       model = ProductionMachineItem
       fields = ('mc_type', 'mile_start', 'mile_end',)
       widgets = {
        }
       
ProductionMachineItemInlineFormset = inlineformset_factory(
    Production,
    ProductionMachineItem,
    form=ProductionMachineItemForm,
    fields=('mc_type', 'mile_start', 'mile_end'),
    widgets = {
    },
    extra=5,
)


class ProductionGoalForm(forms.ModelForm):
    pk_goal = forms.IntegerField(widget = forms.HiddenInput(), required = False)
    class Meta:
       model = ProductionGoal
       fields = ('accumulated_goal','pk_goal', 'company')
       widgets = {
        'company' : forms.HiddenInput(),
        }
       labels = {
            'accumulated_goal': _('เป้าที่คาดการณ์ของเดือนนี้'),
       }

#เปอร์เซ็นคาดการณ์คำนวณหินเบอร์
class StoneEstimateForm(forms.ModelForm):
    def __init__(self,request,*args,**kwargs):
        super (StoneEstimateForm,self).__init__(*args,**kwargs)
        self.fields['site'] = forms.ModelChoiceField(label='ปลายทาง', queryset =  BaseSite.objects.filter(weight_type = 2, s_comp__code =  request.session['company_code']))

    is_pass = forms.BooleanField(
        label="สถานะการส่งไปโม่ต่อ",
        required=False
    )
    class Meta:
       model = StoneEstimate
       fields = ('created', 'site', 'company', 'topup', 'other', 'scale', 'total', 'is_pass')
       widgets = {
        'created': forms.DateInput(attrs={'class':'form-control','size': 3 , 'placeholder':'Select a date', 'type':'date'}),
        'company' : forms.HiddenInput(),
        }
       labels = {
            'created': _('วันที่ประมาณการณ์'),
            'site': _('ปลายทาง'),
       }

class StoneEstimateItemForm(forms.ModelForm):
    class Meta:
        model = StoneEstimateItem
        fields = ('stone_type', 'percent', 'qty', 'site_id', 'qty_site', 'nd_site_id', 'nd_qty_site', 'total')

    def __init__(self, *args, **kwargs):
        company_code = kwargs.pop('company_code', None)
        super().__init__(*args, **kwargs)

        if company_code:
            site_qs = BaseSite.objects.filter(weight_type=2, s_comp__code=company_code)
            self.fields['site_id'].widget = Select(
                choices=[('', '---------')] + [(str(site.base_site_id), site.base_site_name) for site in site_qs]
            )
            self.fields['nd_site_id'].widget = Select(
                choices=[('', '---------')] + [(str(site.base_site_id), site.base_site_name) for site in site_qs]
            )

            #dropdown เลือกชนิดหินให้โชว์ชนิดหินที่ is_stone_estimate = True ทั้งหมด
            self.fields['stone_type'].queryset = BaseStoneType.objects.filter(is_stone_estimate=True)

#เปอร์เซ็นคาดการณ์คำนวณหินเบอร์
StoneEstimateItemInlineFormset = inlineformset_factory(
    StoneEstimate,
    StoneEstimateItem,
    form=StoneEstimateItemForm,
    fields=('stone_type', 'percent', 'qty', 'site_id', 'qty_site', 'nd_site_id', 'nd_qty_site', 'total'),
    extra=1,
)

class WeightForm(forms.ModelForm):

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        if self.instance and self.instance.stone_type_id:
            self.fields['stone_type'].queryset = BaseStoneType.objects.filter(
                Q(inactive=False) | Q(pk=self.instance.stone_type_id)
            )
        else:
            self.fields['stone_type'].queryset = BaseStoneType.objects.filter(inactive=False)

    ''' hidden
    mill_name = forms.ModelChoiceField(label='โรงโม่', queryset = BaseMill.objects.all())
    stone_type_name = forms.ModelChoiceField(label='ชนิดหิน', queryset = BaseStoneType.objects.all())
    scoop_name = forms.ModelChoiceField(label='ชื่อผู้ตัก', queryset = BaseScoop.objects.all())
    '''

    stone_color = forms.ModelChoiceField(label='สีของหิน', queryset = BaseStoneColor.objects.all(), required=False)
    transport = forms.ModelChoiceField(label='ขนส่ง', queryset = BaseTransport.objects.all() , required=False)

    mill = forms.ModelChoiceField(label='ต้นทาง', queryset = BaseMill.objects.filter(Q(weight_type = 1) | Q(weight_type = 3)), required=False)

    class Meta:
       model = Weight
       fields = ('date', 'doc_id', 'do_doc_no', 'car_registration', 'car_registration_name', 'province','driver','driver_name', 'customer','customer_name','site','site_name','mill','mill_name','stone_type', 'stone_type_name', 'stone_desc', 'transport','carry_type_name', 'car_team', 'car_team_name', 'stone_color', 'scoop', 'scoop_name', 'note', 'weight_in', 'weight_out', 'weight_total', 'q', 'price_per_ton', 'vat', 'amount', 'amount_vat', 'oil_content', 'pay', 'clean_type', 'vat_type', 'is_s', 'is_cancel')
       widgets = {
        'date': forms.DateInput(attrs={'class':'form-control','size': 3 , 'placeholder':'Select a date', 'type':'date'}),
        'site_name' : forms.HiddenInput(),
        'site' : forms.HiddenInput(),
        'carry_type_name': forms.HiddenInput(),
        'pay': forms.HiddenInput(),
        'clean_type': forms.HiddenInput(),
        'vat_type': forms.HiddenInput(),
        'mill_name': forms.HiddenInput(),
        'stone_type_name': forms.HiddenInput(),
        'scoop_name': forms.HiddenInput(),
        'car_team': forms.HiddenInput(),
        'car_team_name': forms.HiddenInput(),
        'is_s': forms.CheckboxInput(attrs={'style':'width:20px;height:20px;'}),
        'is_cancel': forms.CheckboxInput(attrs={'style':'width:20px;height:20px;'})
        }
       labels = {
            'date': _('วันที่ผลิต'),
            'car_registration': _('รหัสทะเบียนรถ'),
            'car_registration_name': _('ทะเบียนรถ'),
            'province': _('ทะเบียน'),
            'driver': _('รหัสคนขับ'),
            'driver_name': _('ชื่อคนขับ'),
            'customer_name': _('ชื่อลูกค้า'),
            'mill': _('รหัสโรงโม่'),
            'mill_name': _('ชื่อโรงโม่'),
            'stone_type_name': _('ชื่อหิน'),
            'stone_desc': _('รายละเอียดหิน'),
            'transport': _('ขนส่ง'),
       }

class WeightStockForm(forms.ModelForm):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        if self.instance and self.instance.stone_type_id:
            self.fields['stone_type'].queryset = BaseStoneType.objects.filter(
                Q(inactive=False) | Q(pk=self.instance.stone_type_id)
            )
        else:
            self.fields['stone_type'].queryset = BaseStoneType.objects.filter(inactive=False)

    customer = forms.ModelChoiceField(label='ลูกค้า', queryset = BaseCustomer.objects.filter(Q(weight_type = 2) | Q(weight_type = 3)), required=False)
    mill = forms.ModelChoiceField(label='ต้นทาง', queryset = BaseMill.objects.filter(Q(weight_type = 2) | Q(weight_type = 3)), required=False)
    site = forms.ModelChoiceField(label='ปลายทาง', queryset = BaseSite.objects.filter(Q(weight_type = 2) | Q(weight_type = 3)), required=False)

    class Meta:
       model = Weight
       fields = ('date', 'doc_id', 'car_registration', 'car_registration_name','driver','driver_name', 'customer','customer_name','mill','mill_name','stone_type','stone_type_name', 'stone_desc', 'scoop', 'scoop_name', 'weight_in', 'weight_out', 'weight_total', 'site', 'site_name', 'note', 'is_cancel')
       widgets = {
        'date': forms.DateInput(attrs={'class':'form-control','size': 3 , 'placeholder':'Select a date', 'type':'date'}),
        'customer_name': forms.HiddenInput(),
        'mill_name': forms.HiddenInput(),
        'stone_type_name': forms.HiddenInput(),
        'car_registration_name': forms.HiddenInput(),
        'driver_name': forms.HiddenInput(),
        'scoop_name': forms.HiddenInput(),
        'site_name': forms.HiddenInput(),
       }
       labels = {
            'date': _('วันที่ผลิต'),
            'car_registration': _('รหัสทะเบียนรถ'),
            'car_registration_name': _('ทะเบียนรถ'),
            'province': _('ทะเบียน'),
            'driver': _('รหัสคนขับ'),
            'driver_name': _('ชื่อคนขับ'),
            'customer_name': _('ชื่อลูกค้า'),
            'mill': _('รหัสโรงโม่'),
            'mill_name': _('ชื่อโรงโม่'),
            'stone_type_name': _('ชื่อหิน'),
            'stone_desc': _('รายละเอียดหิน'),
       }

class WeightPortForm(forms.ModelForm):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        if self.instance and self.instance.stone_type_id:
            self.fields['stone_type'].queryset = BaseStoneType.objects.filter(
                Q(inactive=False) | Q(pk=self.instance.stone_type_id)
            )
        else:
            self.fields['stone_type'].queryset = BaseStoneType.objects.filter(inactive=False)

    stone_color = forms.ModelChoiceField(label='สีของหิน', queryset = BaseStoneColor.objects.all(), required=False)
    transport = forms.ModelChoiceField(label='ขนส่ง', queryset = BaseTransport.objects.all() , required=False)

    mill = forms.ModelChoiceField(label='ต้นทาง', queryset = BaseMill.objects.filter(weight_type = 4), required=False)
    site = forms.ModelChoiceField(label='ปลายทาง', queryset = BaseSite.objects.filter(weight_type = 4), required=False)

    class Meta:
       model = Weight
       fields = ('date', 'doc_id', 'car_registration', 'car_registration_name', 'province','driver','driver_name', 'customer','customer_name','site','site_name','mill','mill_name','stone_type', 'stone_type_name', 'stone_desc', 'transport','carry_type_name', 'car_team', 'car_team_name', 'stone_color', 'scoop', 'scoop_name', 'note', 'weight_in', 'weight_out', 'weight_total', 'q', 'price_per_ton', 'vat', 'amount', 'amount_vat', 'oil_content', 'pay', 'clean_type', 'vat_type', 'is_s', 'is_cancel', 'origin_weight', 'origin_q', 'line_type')
       widgets = {
        'date': forms.DateInput(attrs={'class':'form-control','size': 3 , 'placeholder':'Select a date', 'type':'date'}),
        'site_name': forms.HiddenInput(),
        'carry_type_name': forms.HiddenInput(),
        'pay': forms.HiddenInput(),
        'line_type': forms.HiddenInput(),
        'clean_type': forms.HiddenInput(),
        'vat_type': forms.HiddenInput(),
        'mill_name': forms.HiddenInput(),
        'stone_type_name': forms.HiddenInput(),
        'scoop_name': forms.HiddenInput(),
        'car_team': forms.HiddenInput(),
        'car_team_name': forms.HiddenInput(),
        'is_s': forms.CheckboxInput(attrs={'style':'width:20px;height:20px;'}),
        'is_cancel': forms.CheckboxInput(attrs={'style':'width:20px;height:20px;'})
        }
       labels = {
            'date': _('วันที่ผลิต'),
            'car_registration': _('รหัสทะเบียนรถ'),
            'car_registration_name': _('ทะเบียนรถ'),
            'province': _('ทะเบียน'),
            'driver': _('รหัสคนขับ'),
            'driver_name': _('ชื่อคนขับ'),
            'customer_name': _('ชื่อลูกค้า'),
            'mill': _('รหัสโรงโม่'),
            'mill_name': _('ชื่อโรงโม่'),
            'stone_type_name': _('ชื่อหิน'),
            'stone_desc': _('รายละเอียดหิน'),
            'transport': _('ขนส่ง'),
       }

class NoExactDuplicateNameMixin:
    """กันบันทึกข้อมูลพื้นฐานที่ "ชื่อตรงกัน" กับรายการอื่นที่มีอยู่แล้ว (หน้าเพิ่ม / แก้ไข ทุกหน้า setting base)

    ใช้เกณฑ์เดียวกับกล่องเสนอชื่อคล้าย (weightapp/views_similar_base.py) : ตัดคำนำหน้านิติบุคคล ช่องว่าง เครื่องหมายแล้วเทียบ
    หน้าแก้ไข : ไม่เทียบกับตัวเอง และถ้าไม่ได้เปลี่ยนชื่อ จะบันทึกได้ (ข้อมูลเก่าที่ชื่อซ้ำอยู่แล้วยังแก้ช่องอื่นได้)
    ตั้ง similar_model_key = ชื่อ model ใน SIMILAR_BASE_MODELS
    ใช้ _post_clean แทน clean เพราะฟอร์มลูกหลายตัวมี clean() ของตัวเองที่ไม่ได้เรียก super
    """
    similar_model_key = None

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        # เก็บรหัสเดิมไว้ก่อน construct_instance เขียนทับ (กรณีหน้าแก้ไขเปลี่ยนรหัส)
        self._original_pk = None if self.instance._state.adding else self.instance.pk

    def _post_clean(self):
        super()._post_clean()
        from weightapp.views_similar_base import SIMILAR_BASE_MODELS, findSimilarBase, normalizeBaseName
        name_field = SIMILAR_BASE_MODELS[self.similar_model_key][2]
        name = (self.cleaned_data.get(name_field) or '').strip()
        if not name or name_field in self.errors:
            return
        if self._original_pk is not None:
            old_name = self.initial.get(name_field) or ''
            if normalizeBaseName(old_name) == normalizeBaseName(name):
                return
        exact = [r for r in findSimilarBase(self.similar_model_key, name, exclude=self._original_pk) if r['exact']]
        if exact:
            dup = exact[0]
            self.add_error(name_field, 'มีข้อมูลชื่อนี้อยู่แล้วในระบบ (รหัส %s : %s) ไม่สามารถบันทึกได้ กรุณาใช้ข้อมูลเดิม หรือเปลี่ยนชื่อ'
                           % (dup['id'], dup['name']))


class BaseMillForm(NoExactDuplicateNameMixin, forms.ModelForm):
    similar_model_key = 'BaseMill'
    class Meta:
       model = BaseMill
       fields = ('mill_id' , 'mill_name', 'weight_type', 'mill_source', 'user_created')
       widgets = {
           'user_created': forms.HiddenInput(),
        }
       labels = {
            'mill_id': _('รหัสต้นทาง'),
            'mill_name': _('ชื่อต้นทาง'),
       }

    def clean_name_field(self):
        name_field = self.cleaned_data.get('mill_name')
        if name_field:
            name_field = name_field.strip()  # Remove spaces from the beginning and end
        return name_field
    
    def clean(self):
        cleaned_data = self.cleaned_data
        id = cleaned_data.get('mill_id')
        hoen = has_only_en(id)

        spc = SetPatternCode.objects.get(m_name = 'BaseMill')
        fm = str(spc.end) + spc.pattern

        if not hoen: #เช็คตัวอักษรภาษาไทยในรหัส
            raise forms.ValidationError(u"รหัสต้นทางผิด ("+ str(id) +") มีตัวอักษรภาษาไทยหรือช่องว่าง ไม่สามารถบันทึกได้ กรุณาใส่รหัสใหม่")
        elif not id or len(id) != len(fm) or not id.endswith(spc.pattern):
            raise forms.ValidationError(u"รหัสควรมี  format '"+ fm +"' กรุณาเปลี่ยนรหัสใหม่.")
        return cleaned_data
    
    def save(self, commit=True):
        instance = super().save(commit=False)
        instance.mill_id = instance.mill_id.upper().replace(" ", "")

        if commit:
            instance.save()

        return instance

class BaseJobTypeForm(NoExactDuplicateNameMixin, forms.ModelForm):
    similar_model_key = 'BaseJobType'
    class Meta:
       model = BaseJobType
       fields = ('base_job_type_id' , 'base_job_type_name', 'user_created')
       widgets = {
           'user_created': forms.HiddenInput(),
        }
       labels = {
            'base_job_type_id': _('รหัสประเภทงานของลูกค้า'),
            'base_job_type_name': _('ชื่อประเภทงานของลูกค้า'),
       }

    def clean_name_field(self):
        name_field = self.cleaned_data.get('base_job_type_name')
        if name_field:
            name_field = name_field.strip()  # Remove spaces from the beginning and end
        return name_field
    
    def clean(self):
        cleaned_data = self.cleaned_data
        id = cleaned_data.get('base_job_type_id')
        hoen = has_only_en(id)

        if not hoen: #เช็คตัวอักษรภาษาไทยในรหัส
            raise forms.ValidationError(u"รหัสประเภทงานผิด ("+ str(id) +") มีตัวอักษรภาษาไทยหรือช่องว่าง ไม่สามารถบันทึกได้ กรุณาใส่รหัสใหม่")
        return cleaned_data
    
    def save(self, commit=True):
        instance = super().save(commit=False)
        instance.base_job_type_id = instance.base_job_type_id.upper().replace(" ", "")

        if commit:
            instance.save()

        return instance


class BaseStoneTypeForm(NoExactDuplicateNameMixin, forms.ModelForm):
    similar_model_key = 'BaseStoneType'
    inactive = forms.TypedChoiceField(
        label='สถานะ',
        choices=((False, 'เปิดใช้งาน'), (True, 'ปิดการใช้งาน')),
        coerce=lambda value: value == 'True',
    )

    class Meta:
       model = BaseStoneType
       fields = ('base_stone_type_id' , 'base_stone_type_name', 'cal_q', 'inactive', 'user_created')
       widgets = {
           'user_created': forms.HiddenInput(),
        }
       labels = {
            'base_stone_type_id': _('รหัสหิน'),
            'base_stone_type_name': _('ชื่อหิน'),
       }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        # หน้าเพิ่ม : หินใหม่เปิดใช้งานเสมอ ช่องสถานะมีเฉพาะหน้าแก้ไข
        if self.instance._state.adding:
            del self.fields['inactive']

    def clean_name_field(self):
        name_field = self.cleaned_data.get('base_stone_type_name')
        if name_field:
            name_field = name_field.strip()  # Remove spaces from the beginning and end
        return name_field
    
    def clean(self):
        cleaned_data = self.cleaned_data
        id = cleaned_data.get('base_stone_type_id')
        hoen = has_only_en(id)

        original_id = self.instance.pk
        code_unchanged = original_id is not None and id and id.upper().replace(" ", "") == original_id

        if not code_unchanged:
            spc = SetPatternCode.objects.get(m_name = 'BaseStoneType')
            fm = str(spc.end) + spc.pattern

            if not hoen: #เช็คตัวอักษรภาษาไทยในรหัส
                raise forms.ValidationError(u"รหัสหินผิด ("+ str(id) +") มีตัวอักษรภาษาไทยหรือช่องว่าง ไม่สามารถบันทึกได้ กรุณาใส่รหัสใหม่")
            elif not id or len(id) != len(fm) or not id.endswith(spc.pattern):
                raise forms.ValidationError(u"รหัสควรมี  format '"+ fm +"' กรุณาเปลี่ยนรหัสใหม่.")
        return cleaned_data
    
    def save(self, commit=True):
        instance = super().save(commit=False)
        instance.base_stone_type_id = instance.base_stone_type_id.upper().replace(" ", "")

        if commit:
            instance.save()

        return instance

class BaseScoopForm(NoExactDuplicateNameMixin, forms.ModelForm):
    similar_model_key = 'BaseScoop'
    class Meta:
       model = BaseScoop
       fields = ('scoop_id' , 'scoop_name', 'company', 'user_created')
       widgets = {
           'user_created': forms.HiddenInput(),
        }
       labels = {
            'scoop_id': _('รหัสผู้ตัก'),
            'scoop_name': _('ชื่อผู้ตัก'),
            'company': _('บริษัท'),
       }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        old_field = self.fields['company']
        self.fields['company'] = CompanyCodeNameChoiceField(
            queryset = old_field.queryset.exclude(code='ALL'),
            label = old_field.label,
            required = old_field.required,
            widget = old_field.widget,
        )

    def clean_name_field(self):
        name_field = self.cleaned_data.get('scoop_name')
        if name_field:
            name_field = name_field.strip()  # Remove spaces from the beginning and end
        return name_field
    
    def clean(self):
        cleaned_data = self.cleaned_data
        id = cleaned_data.get('scoop_id')
        hoen = has_only_en(id)

        original_id = self.instance.pk
        code_unchanged = original_id is not None and id and id.upper().replace(" ", "") == original_id

        if not code_unchanged:
            spc = SetPatternCode.objects.get(m_name = 'BaseScoop')
            fm = str(spc.end) + spc.pattern

            if not hoen: #เช็คตัวอักษรภาษาไทยในรหัส
                raise forms.ValidationError(u"รหัสผู้ตักผิด ("+ str(id) +") มีตัวอักษรภาษาไทยหรือช่องว่าง ไม่สามารถบันทึกได้ กรุณาใส่รหัสใหม่")
            elif not id or len(id) != len(fm) or not id.endswith(spc.pattern):
                raise forms.ValidationError(u"รหัสควรมี  format '"+ fm +"' กรุณาเปลี่ยนรหัสใหม่.")
        return cleaned_data

    def save(self, commit=True):
        instance = super().save(commit=False)
        instance.scoop_id = instance.scoop_id.upper().replace(" ", "")

        if commit:
            instance.save()

        return instance

class BaseCarTeamForm(NoExactDuplicateNameMixin, forms.ModelForm):
    similar_model_key = 'BaseCarTeam'
    class Meta:
       model = BaseCarTeam
       fields = ('car_team_id' , 'car_team_name', 'user_created') #, 'oil_customer_id'
       widgets = {
            'user_created': forms.HiddenInput(),
        }
       labels = {
            'car_team_id': _('รหัสทีม'),
            'car_team_name': _('ชื่อทีม'),
       }

    def clean_name_field(self):
        name_field = self.cleaned_data.get('car_team_name')
        if name_field:
            name_field = name_field.strip()  # Remove spaces from the beginning and end
        return name_field
    
    def clean(self):
        cleaned_data = self.cleaned_data
        #id รxx
        id = cleaned_data.get('car_team_id')
        #oil_id 92-V-xxx
        oil_id = cleaned_data.get('oil_customer_id')
        pattern = re.compile(r'^92-V-\d{3}$')

        original_id = self.instance.pk
        code_unchanged = original_id is not None and id and id.replace(" ", "") == original_id

        if not code_unchanged:
            spc = SetPatternCode.objects.get(m_name = 'BaseCarTeam')
            fm =  spc.pattern + str(spc.end)

            if not id or len(id) != len(fm) or not id.startswith(spc.pattern):
                raise forms.ValidationError(u"รหัสควรมี  format '"+ fm +"' กรุณาเปลี่ยนรหัสใหม่.")
        ''' ปิดรหัสลูกค้าน้ำมัน 10/06/2569
        if not oil_id or not pattern.match(oil_id):
            raise forms.ValidationError(u"รหัสลูกค้าน้ำมันควรมี  format '92-V-xxx' กรุณาเปลี่ยนรหัสใหม่.")        
        '''
        return cleaned_data
    
    def save(self, commit=True):
        instance = super().save(commit=False)
        instance.car_team_id = instance.car_team_id.replace(" ", "")

        if commit:
            instance.save()

        return instance

class BaseCarForm(NoExactDuplicateNameMixin, forms.ModelForm):
    similar_model_key = 'BaseCar'
    class Meta:
       model = BaseCar
       fields = ('base_car_team', 'car_id' , 'car_name', 'user_created')
       widgets = {
           'user_created': forms.HiddenInput(),
        }
       labels = {
            'car_id': _('รหัสรถร่วม'),
            'car_name': _('ชื่อรถร่วม'),
            'base_car_team': _('ทีม'),
       }
    
    def clean_name_field(self):
        name_field = self.cleaned_data.get('car_name')
        if name_field:
            name_field = name_field.strip()  # Remove spaces from the beginning and end
        return name_field
    
    def clean(self):
        cleaned_data = self.cleaned_data
        bct = cleaned_data.get('base_car_team')
        id = cleaned_data.get('car_id')

        original_id = self.instance.pk
        code_unchanged = original_id is not None and id and id.upper().replace(" ", "") == original_id

        if not code_unchanged and bct:
            spc = SetPatternCode.objects.get(m_name = 'BaseCar')
            fm =  str(bct.car_team_id) + spc.pattern + str(spc.end)

            if not id or len(id) != len(fm) or not id.startswith(bct.car_team_id):
                raise forms.ValidationError(u"รหัสควรมี  format '"+ fm +"' กรุณาเปลี่ยนรหัสใหม่.")
        return cleaned_data

    def save(self, commit=True):
        instance = super().save(commit=False)
        instance.car_id = instance.car_id.upper().replace(" ", "")

        if commit:
            instance.save()

        return instance

class BaseSiteForm(NoExactDuplicateNameMixin, forms.ModelForm):
    similar_model_key = 'BaseSite'
    class Meta:
       model = BaseSite
       fields = ('base_site_id' , 'base_site_name', 'weight_type', 'user_created', 'store')
       widgets = {
            'user_created': forms.HiddenInput(),
        }
       labels = {
            'base_site_id': _('รหัสปลายทาง'),
            'base_site_name': _('ชื่อปลายทาง'),
            'store': _('การจัดเก็บของท่าเรือ'),
       }

    def clean_name_field(self):
        name_field = self.cleaned_data.get('base_site_name')
        if name_field:
            name_field = name_field.strip()  # Remove spaces from the beginning and end
        return name_field
    
    def clean(self):
        cleaned_data = self.cleaned_data
        id = cleaned_data.get('base_site_id')
        hoen = has_only_en(id)

        spc = SetPatternCode.objects.get(m_name = 'BaseSite')
        fm = str(spc.end) + spc.pattern

        if not hoen: #เช็คตัวอักษรภาษาไทยในรหัส
            raise forms.ValidationError(u"รหัสปลายทางผิด ("+ str(id) +") มีตัวอักษรภาษาไทยหรือช่องว่าง ไม่สามารถบันทึกได้ กรุณาใส่รหัสใหม่")
        elif not id or len(id) != len(fm) or not id.endswith(spc.pattern):
            raise forms.ValidationError(u"รหัสควรมี  format '"+ fm +"' กรุณาเปลี่ยนรหัสใหม่.")
        return cleaned_data

    def save(self, commit=True):
        instance = super().save(commit=False)
        instance.base_site_id = instance.base_site_id.upper().replace(" ", "")

        if commit:
            instance.save()

        return instance

class BaseCustomerForm(NoExactDuplicateNameMixin, forms.ModelForm):
    similar_model_key = 'BaseCustomer'
    customer_name = forms.CharField(label='ชื่อลูกค้า', required=True)
    weight_type = forms.ModelChoiceField(label='ชนิดเครื่องชั่ง', queryset = BaseWeightType.objects.filter(Q(id = 1) | Q(id = 2)))
    base_job_type = forms.ModelChoiceField(label='ประเภทงานของลูกค้า', queryset = BaseJobType.objects.filter(~Q(base_job_type_id = '10') & ~Q(base_job_type_id = '90')), required = False) # 10 = อนุเคราะห์, 90 = ลูกค้าน้ำมัน ใช้ตั้งรหัสลูกค้าน้ำมันในทีม
    
    class Meta:
       model = BaseCustomer
       fields = ('weight_type', 'base_vat_type', 'base_job_type', 'customer_id', 'customer_name' , 'address', 'send_to', 'user_created')
       widgets = {
           'user_created': forms.HiddenInput(),
        }
       labels = {
            'customer_id': _('รหัสลูกค้า'),
            'customer_name': _('ชื่อลูกค้า'),
            'address': _('ที่อยู่'),
            'send_to': _('ส่งที่'),
            'customer_type': _('ประเภทลูกค้า'),
            'base_vat_type': _('ชนิดvat'),
            'base_job_type': _('ประเภทงานของลูกค้า'),
            'weight_type': _('ชนิดเครื่องชั่ง'),
       }

    def clean_name_field(self):
        name_field = self.cleaned_data.get('customer_name')
        if name_field:
            name_field = name_field.strip()  # Remove spaces from the beginning and end
        return name_field
    
    def clean(self):
        cleaned_data = self.cleaned_data
        id = cleaned_data.get('customer_id')
        hoen = has_only_en(id)

        pattern1 = re.compile(r'^\d{2}RM$')
        pattern2 = re.compile(r'^\d{2}-V-\d{3}$')

        if not hoen: #เช็คตัวอักษรภาษาไทยในรหัส
            raise forms.ValidationError(u"รหัสลูกค้าผิด ("+ str(id) +") มีตัวอักษรภาษาไทยหรือช่องว่าง ไม่สามารถบันทึกได้ กรุณาใส่รหัสใหม่")
        elif not id or not (pattern1.match(id) or pattern2.match(id)):
            raise forms.ValidationError(u"รหัสควรมี  format 'xx-V-xxx' หรือ 'xxRM' (e.g., 01-V-001, 01RM) กรุณาเปลี่ยนรหัสใหม่.")
        return cleaned_data

    def save(self, commit=True):
        instance = super().save(commit=False)
        instance.customer_id = instance.customer_id.upper().replace(" ", "")

        if commit:
            instance.save()

        return instance
    
class BaseCustomerSiteForm(forms.ModelForm):
    class Meta:
       model = BaseCustomerSite
       fields = ('customer' , 'site', 'user_created')
       widgets = {
            'customer': forms.HiddenInput(),
            'site': forms.HiddenInput(),
            'user_created': forms.HiddenInput(),
        }
       labels = {
            'customer': _('ลูกค้า'),
            'site': _('ปลายทาง'),
       }


class BaseDriverForm(NoExactDuplicateNameMixin, forms.ModelForm):
    similar_model_key = 'BaseDriver'
    class Meta:
        model = BaseDriver
        fields = ('driver_id', 'driver_name' ,'company', 'user_created')
        widgets = {
            'user_created': forms.HiddenInput(),
        }
        labels = {
            'driver_id': _('รหัสผู้ขับ'),
            'driver_name': _('ชื่อผู้ขับ'),
            'company': _('บริษัท'),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        old_field = self.fields['company']
        self.fields['company'] = CompanyCodeNameChoiceField(
            queryset = old_field.queryset.exclude(code='ALL'),
            label = old_field.label,
            required = old_field.required,
            widget = old_field.widget,
        )

    def clean_name_field(self):
        name_field = self.cleaned_data.get('driver_name')
        if name_field:
            name_field = name_field.strip()  # Remove spaces from the beginning and end
        return name_field
    
    def clean(self):
        cleaned_data = self.cleaned_data
        id = cleaned_data.get('driver_id')
        hoen = has_only_en(id)

        original_id = self.instance.pk
        code_unchanged = original_id is not None and id and id.upper().replace(" ", "") == original_id

        if not code_unchanged:
            spc = SetPatternCode.objects.get(m_name = 'BaseDriver')
            fm = str(spc.end) + spc.pattern

            if not hoen: #เช็คตัวอักษรภาษาไทยในรหัส
                raise forms.ValidationError(u"รหัสผู้ขับผิด ("+ str(id) +") มีตัวอักษรภาษาไทยหรือช่องว่าง ไม่สามารถบันทึกได้ กรุณาใส่รหัสใหม่")
            elif not id or len(id) != len(fm) or not id.endswith(spc.pattern):
                raise forms.ValidationError(u"รหัสควรมี  format '"+ fm +"' กรุณาเปลี่ยนรหัสใหม่.")
        return cleaned_data

    def save(self, commit=True):
        instance = super().save(commit=False)
        instance.driver_id = instance.driver_id.upper().replace(" ", "")

        if commit:
            instance.save()

        return instance


# iterable 
CT_CHOICES =( 
    ("สิบล้อ", "สิบล้อ"), 
    ("จีน", "จีน"),
) 

class BaseCarRegistrationForm(NoExactDuplicateNameMixin, forms.ModelForm):
    similar_model_key = 'BaseCarRegistration'
    car_type = forms.ChoiceField(choices = CT_CHOICES)

    class Meta:
        model = BaseCarRegistration
        fields = ('car_registration_id', 'car_registration_name' ,'car_type','company', 'user_created')
        widgets = {
	        'user_created': forms.HiddenInput(),
        }
        labels = {
            'car_registration_id': _('รหัสทะเบียนรถ'),
            'car_registration_name': _('ชื่อทะเบียนรถ'),
            'car_type': _('ประเภทรถ'),
            'company': _('บริษัท'),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        old_field = self.fields['company']
        self.fields['company'] = CompanyCodeNameChoiceField(
            queryset = old_field.queryset.exclude(code='ALL'),
            label = old_field.label,
            required = old_field.required,
            widget = old_field.widget,
        )

    def clean_name_field(self):
        name_field = self.cleaned_data.get('car_registration_name')
        if name_field:
            name_field = name_field.strip()  # Remove spaces from the beginning and end
        return name_field
    
    def clean(self):
        cleaned_data = self.cleaned_data
        id = cleaned_data.get('car_registration_id')
        hoen = has_only_en(id)

        spc = SetPatternCode.objects.get(m_name = 'BaseCarRegistration')
        fm = str(spc.end) + spc.pattern

        if not hoen: #เช็คตัวอักษรภาษาไทยในรหัส
            raise forms.ValidationError(u"รหัสทะเบียนรถผิด ("+ str(id) +") มีตัวอักษรภาษาไทยหรือช่องว่าง ไม่สามารถบันทึกได้ กรุณาใส่รหัสใหม่")
        elif not id or len(id) != len(fm) or not id.endswith(spc.pattern):
            raise forms.ValidationError(u"รหัสควรมี  format '"+ fm +"' กรุณาเปลี่ยนรหัสใหม่.")
        return cleaned_data

    def save(self, commit=True):
        instance = super().save(commit=False)
        instance.car_registration_id = instance.car_registration_id.upper().replace(" ", "")

        if commit:
            instance.save()

        return instance

#stock    
class StockForm(forms.ModelForm):

    class Meta:
       model = Stock
       fields = ('created', 'company')
       widgets = {
        'created': forms.DateInput(attrs={'class':'form-control','size': 3 , 'placeholder':'Select a date', 'type':'date'}),
        'company': forms.HiddenInput(),
        }
       labels = {
            'created': _('วันที่ stock'),
       }

#ชนิดหินและจำนวนหินทั้งหมดใน stock
class StockStoneForm(forms.ModelForm):
    stone = forms.ModelChoiceField(label='ชนิดหิน', queryset=BaseStoneType.objects.all(), required=True)
    class Meta:
       model = StockStone
       fields = ('stone', 'total', 'stk', 'note')
       widgets = {
           'note': forms.TextInput(attrs={'class':'form-control', 'placeholder':'หมายเหตุ'}),
        }
       labels = {
            'stone': _('ชนิดหิน'),
            'total': _('total stock'),
            'note': _('หมายเหตุ'),
       }

#ที่มาของ stock และจำนวนหินใน stock
class StockStoneItemForm(forms.ModelForm):
    class Meta:
       model = StockStoneItem
       fields=('source', 'quantity')
       widgets = {
        }

#ที่มาของ stock และจำนวนหินใน stock
StockStoneItemInlineFormset = inlineformset_factory(
    StockStone,
    StockStoneItem,
    form=StockStoneItemForm,
    fields=('source', 'quantity'),
    widgets = { 
    },
    extra=0,
)

#เก็บสถานะตรวจสอบแล้ว weight by date
class ApproveWeightForm(forms.ModelForm):
    #stone = forms.ModelChoiceField(label='ชนิดหิน', queryset = BaseStoneType.objects.all(), required=True)
    class Meta:
       model = ApproveWeight
       fields = ('company', 'date', 'is_approve')
       widgets = {

        }
       labels = {
            'company': _('บริษัท'),
            'date': _('รายการชั่งวันที่'),
            'is_approve': _('สถานะการตวจสอบ'),
       }

#ราคาน้ำมัน
class GasPriceForm(forms.ModelForm):
    #stone = forms.ModelChoiceField(label='ชนิดหิน', queryset = BaseStoneType.objects.all(), required=True)
    class Meta:
       model = GasPrice
       fields = ('created', 'sell', 'company') #เอาราคาทุนน้ำมัน ออกก่อน 13/02/2025
       widgets = {
        'created': forms.DateInput(attrs={'class':'form-control','size': 3 , 'placeholder':'Select a date', 'type':'date'}),
        'company': forms.HiddenInput(),
        }
       labels = {
            'created': _('ชนิดหิน'),
            'sell': _('ราคาขาย'),
            'company': _('บริษัท'),
       }


#stock    
class PortStockForm(forms.ModelForm):

    class Meta:
       model = PortStock
       fields = ('created', 'company')
       widgets = {
        'created': forms.DateInput(attrs={'class':'form-control','size': 3 , 'placeholder':'Select a date', 'type':'date'}),
        'company': forms.HiddenInput(),
        }
       labels = {
            'created': _('วันที่ stock'),
       }

#ชนิดหินและจำนวนหินทั้งหมดใน stock
class PortStockStoneForm(forms.ModelForm):
    #stone = forms.ModelChoiceField(label='ชนิดหิน', queryset = BaseStoneType.objects.all(), required=True)
    class Meta:
       model = PortStockStone
       fields = ('stone', 'total', 'ps')
       widgets = {
            'total': forms.HiddenInput(),
        }
       labels = {
            'stone': _('ชนิดหิน'),
            'total': _('total stock'),
       }

#ที่มาของ stock และจำนวนหินใน stock
class PortStockStoneItemForm(forms.ModelForm):
    class Meta:
       model = PortStockStoneItem
       fields=('cus', 'quoted', 'receive', 'pay', 'total')
       widgets = {
        }

#ที่มาของ stock และจำนวนหินใน stock
PortStockStoneItemInlineFormset = inlineformset_factory(
    PortStockStone,
    PortStockStoneItem,
    form=PortStockStoneItemForm,
    fields=('cus', 'quoted', 'receive', 'pay', 'loss', 'other', 'sell_cus', 'total'),
    widgets = {
    },
    extra=1,
    can_delete=True,
)

#LoadingRate   
class LoadingRateForm(forms.ModelForm):

    class Meta:
       model = LoadingRate
       fields = ('date_start_rate', 'company')
       widgets = {
        'date_start_rate': forms.DateInput(attrs={'class':'form-control','size': 3 , 'placeholder':'Select a date', 'type':'date'}),
        'company': forms.HiddenInput(),
        }
       labels = {
            'date_start_rate': _('วันที่เริ่มใช้เรทราคา'),
       }

#ชนิดหินและจำนวนหินทั้งหมดใน stock
class LoadingRateLocForm(forms.ModelForm):
    def __init__(self,request,*args,**kwargs):
        super (LoadingRateLocForm,self).__init__(*args,**kwargs)
        id_mill = Weight.objects.filter(bws__company__code =  request.session['company_code']).values_list('mill__mill_id', flat=True)
        id_site = Weight.objects.filter(bws__company__code =  request.session['company_code']).values_list('site__base_site_id', flat=True)
        self.fields['mill'] = forms.ModelChoiceField(label='ต้นทาง', queryset =  BaseMill.objects.filter(mill_id__in = id_mill), required=False)
        self.fields['site'] = forms.ModelChoiceField(label='ปลายทาง', queryset =  BaseSite.objects.filter(base_site_id__in = id_site), required=False)

    weight_type = forms.ModelChoiceField(label='เครื่องชั่ง', queryset = BaseWeightType.objects.filter(Q(id = 1) | Q(id = 2)), required=False)
    class Meta:
       model = LoadingRateLoc
       fields = ( 'Lr', 'mill', 'site', 'weight_type')
       widgets = {

        }
       labels = {
            'mill': _('รหัสต้นทาง'),
            'site': _('รหัสปลายทาง'),
            'weight_type': _('เครื่องชั่ง'),
       }

class LoadingRateItemForm(forms.ModelForm):
    class Meta:
       model = LoadingRateItem
       fields=('wt_range', 'tru_scoop', 'tru_shipp', 'chi_scoop', 'chi_shipp', 'bh_tru_scoop', 'bh_chi_scoop')
       widgets = {
        }

LoadingRateItemInlineFormset = inlineformset_factory(
    LoadingRateLoc,
    LoadingRateItem,
    form=LoadingRateItemForm,
    fields=('wt_range', 'tru_scoop', 'tru_shipp', 'chi_scoop', 'chi_shipp', 'bh_tru_scoop', 'bh_chi_scoop'),
    widgets = { 
    },
    extra=0,
)


############ จัดการต้นทาง / ปลายทาง (ตาราง base_company_map_base_customer) ############
from django.core.exceptions import ValidationError
from weightapp.models import BaseCompanyMapBaseCustomer, BaseCompanyMapCustomerAlias, CarryingweightRate


def customerChoiceLabel(customer):
    return '%s - %s' % (customer.customer_id, (customer.customer_name or '').strip())


def limitCustomerChoices(form, field_name='base_customer'):
    """ช่องลูกค้า render แค่ตัวที่เลือกอยู่ ตัวอื่นค้นผ่าน API (select2 แบบ ajax)

    ลูกค้ามีหลายพันราย ถ้า render ทุกตัว ทุกแถวของรหัสสำรองจะพ่วง option ไปหลายพันตัว
    หน้าจะหนักมาก การตรวจค่าที่ส่งมายังใช้ queryset เต็มของ field เหมือนเดิม
    """
    field = form.fields[field_name]
    if form.is_bound:
        value = form.data.get(form.add_prefix(field_name)) or None
    else:
        value = form.initial.get(field_name)
    choices = [('', '---------')]
    if value:
        customer = BaseCustomer.objects.filter(pk=value).first()
        if customer is not None:
            choices.append((customer.pk, customerChoiceLabel(customer)))
    field.widget.choices = choices


class CompanyMapForm(forms.ModelForm):
    base_company = CompanyCodeNameChoiceField(
        queryset=BaseCompany.objects.order_by('code'), required=False, label='บริษัท',
        help_text='ต้นทางที่เป็นเหมือง/ท่าเรือของบริษัทในเครือ ให้เลือกบริษัท')
    base_customer = forms.ModelChoiceField(
        queryset=BaseCustomer.objects.all(), required=False, label='รหัสลูกค้า (รหัสหลัก)',
        widget=forms.Select(attrs={'class': 'form-select js-customer-search'}),
        help_text='ปลายทางที่เป็นลูกค้า ให้เลือกรหัสลูกค้า หน้า /exportDocument/ จับเที่ยวด้วยรหัสนี้')

    class Meta:
        model = BaseCompanyMapBaseCustomer
        fields = ('name', 'base_company', 'base_customer', 'oi_soc_code',
                  'is_export_destination', 'is_domestic_destination', 'use_mine_ticket')
        labels = {'name': 'ชื่อ'}
        help_texts = {
            'use_mine_ticket': 'ใช้กับแถวท่าเรือของเราเท่านั้น ติ๊กแล้วเที่ยวที่ไปท่าเรือนี้นับจากใบเหมืองต้นทาง '
                               'ไม่ใช้ใบชั่งของท่าเรือ (นน.ปลายทางต้องกรอกเองในไฟล์กรอก) '
                               'เอาติ๊กออก = กลับไปนับใบท่าเรือแบบเดิม มีผลทุกเดือนทันที',
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        limitCustomerChoices(self)

    def clean(self):
        cleaned = super().clean()
        company = cleaned.get('base_company')
        customer = cleaned.get('base_customer')
        if company is None and customer is None:
            raise ValidationError('ต้องเลือกบริษัทหรือรหัสลูกค้าอย่างน้อย 1 อย่าง')

        # หน้า /exportDocument/ จับเที่ยวด้วยรหัสลูกค้า แถวที่ติ๊กปลายทางแต่ไม่มีรหัสจะไม่มีเที่ยวเข้าเลย
        if customer is None and (cleaned.get('is_export_destination')
                                 or cleaned.get('is_domestic_destination')):
            self.add_error('base_customer', 'ติ๊กใช้เป็นปลายทางแล้ว ต้องเลือกรหัสลูกค้าด้วย')

        # รหัสลูกค้า 1 ตัวอยู่ได้แถวเดียว unique_together (บริษัท, ลูกค้า) ของตารางกันไม่ได้
        # ตอนบริษัทว่าง เพราะ MySQL ถือว่าค่าว่างไม่ซ้ำกัน จึงต้องเช็คเอง
        # (กรณีเป็นรหัสสำรองของแถวอื่น model.clean() เช็คให้แล้ว)
        if customer is not None:
            owner = (BaseCompanyMapBaseCustomer.objects
                     .filter(base_customer=customer).exclude(pk=self.instance.pk).first())
            if owner is not None:
                self.add_error('base_customer', 'รหัสนี้เป็นรหัสหลักของ "%s" อยู่แล้ว' % owner.name)
        return cleaned


class WeightRangeForm(forms.ModelForm):
    """ช่วงน้ำหนักในใบราคาค่าขนส่ง (dropdown "ประเภทการแบกน้ำหนัก")

    locked = มีราคาใช้ช่วงนี้อยู่ เหลือให้แก้แค่ข้อความใน dropdown ดูเหตุผลใน views_weight_range.py
    """
    # ช่วง "ขึ้นไป" เก็บน้ำหนักสูงสุดเป็นเลขนี้
    OPEN_MAX = Decimal('999999.99')

    min_weight = forms.DecimalField(label='ตั้งแต่ (ตัน)', min_value=0, max_digits=8, decimal_places=2)
    max_weight = forms.DecimalField(label='ถึง (ตัน)', min_value=0, max_digits=8, decimal_places=2,
                                    required=False, help_text='เว้นว่าง = ขึ้นไป ไม่จำกัด')
    description = forms.CharField(label='ข้อความใน dropdown', max_length=255, required=False,
                                  help_text='เว้นว่าง = ตั้งให้ตามช่วง เช่น น้ำหนัก 35.01 ถึง 40 ตัน')
    name = forms.CharField(label='ชื่อสั้น (ใช้ในไฟล์ Excel)', max_length=100, required=False,
                           help_text='เว้นว่าง = ตั้งให้ตามช่วง เช่น 35.01-40')

    class Meta:
        model = CarryingweightRate
        fields = ('min_weight', 'max_weight', 'description', 'name')

    def __init__(self, *args, locked=False, **kwargs):
        super().__init__(*args, **kwargs)
        self.locked = locked
        if locked:
            for field in ('min_weight', 'max_weight', 'name'):
                del self.fields[field]
            self.fields['description'].required = True
            self.fields['description'].help_text = ''
        elif self.instance.pk and self.instance.max_weight >= self.OPEN_MAX:
            self.initial['max_weight'] = None

    def clean(self):
        cleaned = super().clean()
        if self.locked or 'min_weight' not in cleaned or 'max_weight' not in cleaned:
            return cleaned

        low, high = cleaned['min_weight'], cleaned['max_weight']
        if high is None:
            high = cleaned['max_weight'] = self.OPEN_MAX
        is_open = high >= self.OPEN_MAX
        if high <= low:
            self.add_error('max_weight', 'ต้องมากกว่าน้ำหนักเริ่มต้น')
            return cleaned

        others = CarryingweightRate.objects.exclude(pk=self.instance.pk)
        same = others.filter(min_weight=low)
        same = same.filter(max_weight__gte=self.OPEN_MAX) if is_open else same.filter(max_weight=high)
        same = same.first()
        if same is not None:
            raise ValidationError('มีช่วงนี้อยู่แล้ว: %s' % same.description)

        def text(value):
            return '{:f}'.format(value.quantize(Decimal('0.01'))).rstrip('0').rstrip('.')

        if is_open and low == 0:
            auto_name = auto_description = 'เหมาทุกน้ำหนัก'
        elif is_open:
            auto_name = '%s ขึ้นไป' % text(low)
            auto_description = 'น้ำหนัก %s ตันขึ้นไป' % text(low)
        else:
            auto_name = '%s-%s' % (text(low), text(high))
            auto_description = 'น้ำหนัก %s ถึง %s ตัน' % (text(low), text(high))
        cleaned['name'] = cleaned.get('name') or auto_name
        cleaned['description'] = cleaned.get('description') or auto_description

        # ไฟล์ Excel จับราคาด้วยชื่อ ชื่อซ้ำ = สองช่วงปนกัน
        if others.filter(name=cleaned['name']).exists():
            self.add_error('name', 'มีชื่อ "%s" อยู่แล้ว' % cleaned['name'])
        return cleaned


class CompanyMapAliasForm(forms.ModelForm):
    base_customer = forms.ModelChoiceField(
        queryset=BaseCustomer.objects.all(), label='รหัสลูกค้าสำรอง',
        widget=forms.Select(attrs={'class': 'form-select js-customer-search'}))

    class Meta:
        model = BaseCompanyMapCustomerAlias
        fields = ('base_customer',)

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        limitCustomerChoices(self)

    def clean_base_customer(self):
        # เช็คเองก่อน validate_unique ของ Django ซึ่งขึ้นแค่ว่า "มีอยู่แล้ว" ไม่บอกว่าอยู่แถวไหน
        # field ที่ error ตรงนี้ Django จะข้ามการเช็ค unique ไปเอง ข้อความจึงไม่ขึ้นซ้ำสองอัน
        customer = self.cleaned_data['base_customer']
        other = (BaseCompanyMapCustomerAlias.objects.filter(base_customer=customer)
                 .exclude(pk=self.instance.pk).select_related('map_row').first())
        if other is not None:
            raise ValidationError('รหัสนี้เป็นรหัสลูกค้าสำรองของ "%s" อยู่แล้ว' % other.map_row.name)
        return customer


class BaseCompanyMapAliasFormSet(BaseInlineFormSet):
    def clean(self):
        # เช็คซ้ำในฟอร์มเดียวกันก่อน super().clean() (validate_unique ของ Django)
        # ซึ่งขึ้นข้อความกลาง ๆ ว่า "ข้อมูลซ้ำซ้อนใน base_customer" ไม่บอกว่ารหัสไหน
        seen = set()
        for form in self.forms:
            if not hasattr(form, 'cleaned_data') or form.cleaned_data.get('DELETE'):
                continue
            customer = form.cleaned_data.get('base_customer')
            if customer is None:
                continue
            if customer.pk in seen:
                raise ValidationError('รหัสสำรอง %s ใส่ซ้ำกัน' % customer.pk)
            seen.add(customer.pk)
        super().clean()

    def keptCustomerIds(self):
        """รหัสสำรองที่จะเหลืออยู่หลังบันทึก (ไม่รวมแถวที่ติ๊กลบ / แถวว่าง)"""
        return {form.cleaned_data['base_customer'].pk for form in self.forms
                if getattr(form, 'cleaned_data', None)
                and form.cleaned_data.get('base_customer') is not None
                and not form.cleaned_data.get('DELETE')}


CompanyMapAliasFormSet = inlineformset_factory(
    BaseCompanyMapBaseCustomer,
    BaseCompanyMapCustomerAlias,
    form=CompanyMapAliasForm,
    formset=BaseCompanyMapAliasFormSet,
    fields=('base_customer',),
    extra=0,
    can_delete=True,
)
