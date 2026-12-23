from django.db.models import fields
from django.db.models.fields import DateField
from django.forms.widgets import DateInput, TextInput
import django_filters
from django.db.models import Q
from django_filters import DateFilter
from .models import Weight, BaseWeightType, BaseWeightStation, BaseVatType, BaseMill, BaseLineType, Production, StoneEstimate, BaseStoneType, BaseScoop, BaseCarTeam, BaseCar, BaseSite, BaseCustomer, BaseDriver, BaseCarRegistration, BaseJobType, BaseCustomerSite, Stock, User, UserScale, GasPrice, PortStock, PortStockStone, PortStockStoneItem, LoadingRate, LoadingRateLoc, LoadingRateItem
from .forms import CompanyCodeNameChoiceField
from django_filters.fields import ModelChoiceField as DFModelChoiceField
from django.utils.translation import gettext_lazy as _
from datetime import date

class CompanyCodeNameFilterChoiceField(DFModelChoiceField):
    #แสดง "รหัส - ชื่อ" ในตัวเลือก company ของฟิลเตอร์ แต่ค่าที่ใช้กรองยังเป็น id เดิม
    label_from_instance = CompanyCodeNameChoiceField.label_from_instance

class WeightFilter(django_filters.FilterSet):
    start_created = django_filters.DateFilter(field_name = "date", lookup_expr='gte', widget=DateInput(attrs={'type':'date'}))
    end_created = django_filters.DateFilter(field_name = "date", lookup_expr='lte', widget=DateInput(attrs={'type':'date'}))
    doc_id = django_filters.CharFilter(field_name="doc_id", lookup_expr='icontains')
    do_doc_no = django_filters.CharFilter(field_name="do_doc_no", lookup_expr='icontains')
    customer_name = django_filters.CharFilter(field_name="customer_name", lookup_expr='icontains')
    stone_type_name = django_filters.CharFilter(field_name="stone_type_name", lookup_expr='icontains')
    car_registration_name = django_filters.CharFilter(field_name="car_registration_name", lookup_expr='icontains')
    weight_type =  django_filters.ModelChoiceFilter(field_name="bws__weight_type", queryset= BaseWeightType.objects.all())
    vat_type =  django_filters.ModelChoiceFilter(field_name="bws__vat_type", queryset= BaseVatType.objects.all())
    #ต้นทาง/ปลายทาง ค้นตามชื่อที่เห็นในตาราง (base_mill, base_site) ; list = รายชื่อให้เลือกใน weightTable.html
    mill_name = django_filters.CharFilter(method='filter_mill', widget=TextInput(attrs={'list':'wt-mills', 'autocomplete':'off'}))
    site_name = django_filters.CharFilter(method='filter_site', widget=TextInput(attrs={'list':'wt-sites', 'autocomplete':'off'}))
    scale_name =  django_filters.ModelChoiceFilter(field_name="scale_name", queryset = User.objects.filter(groups__name='scale'))
    lc = django_filters.CharFilter(field_name="base_weight_station_name", lookup_expr='icontains')
    #รหัสตาชั่ง (W1A, W1V) มาจากแถบตาชั่งหน้า Weight Table ; lc. แยกไม่ได้เพราะใช้ชื่อ W1 เหมือนกัน
    bws = django_filters.CharFilter(field_name="bws__id", lookup_expr='icontains')

    #หารหัสจากตารางหลักก่อน จะได้ไม่ต้อง join กับ weight (ล้านแถว)
    def filter_mill(self, queryset, name, value):
        return queryset.filter(mill__in = list(BaseMill.objects.filter(mill_name__icontains = value).values_list('pk', flat=True)))

    def filter_site(self, queryset, name, value):
        sites = list(BaseSite.objects.filter(base_site_name__icontains = value).values_list('pk', flat=True))
        #รายการที่ไม่ได้ผูกปลายทาง ตารางแสดงชื่อที่พิมพ์ไว้ในใบชั่ง
        return queryset.filter(Q(site__in = sites) | Q(site__isnull = True, site_name__icontains = value))

    class Meta:
        model = Weight
        fields = ('doc_id', 'date', )

        #ดึงทุก field
        # fields = '__all__'

WeightFilter.base_filters['doc_id'].label = 'เลขที่ชั่ง'
WeightFilter.base_filters['do_doc_no'].label = 'เลขที่ใบส่งของ'
WeightFilter.base_filters['start_created'].label = 'วันที่'
WeightFilter.base_filters['end_created'].label = 'ถึง'
WeightFilter.base_filters['customer_name'].label = 'ชื่อลูกค้า'
WeightFilter.base_filters['car_registration_name'].label = 'ทะเบียนรถ'
WeightFilter.base_filters['stone_type_name'].label = 'ชนิดหิน'
WeightFilter.base_filters['weight_type'].label = 'ประเภทชั่ง'
WeightFilter.base_filters['vat_type'].label = 'vat'
WeightFilter.base_filters['lc'].label = 'lc.'
WeightFilter.base_filters['bws'].label = 'ตาชั่ง'
WeightFilter.base_filters['mill_name'].label = 'ต้นทาง'
WeightFilter.base_filters['site_name'].label = 'ปลายทาง'
WeightFilter.base_filters['scale_name'].label = 'ผู้ชั่ง'


class ProductionFilter(django_filters.FilterSet):
    start_created = django_filters.DateFilter(field_name = "created", lookup_expr='gte', widget=DateInput(attrs={'type':'date'}))
    end_created = django_filters.DateFilter(field_name = "created", lookup_expr='lte', widget=DateInput(attrs={'type':'date'}))
    site =  django_filters.ModelChoiceFilter(field_name="site", queryset= BaseSite.objects.filter(weight_type = 2))
    line_type =  django_filters.ModelChoiceFilter(field_name="line_type", queryset= BaseLineType.objects.all())

    class Meta:
        model = Production
        fields = ('created', 'site', 'line_type',)

    '''
    def __init__(self, data, *args, **kwargs):
        if not data.get('start_created') and not data.get('end_created'):
            data = data.copy()
            data['start_created'] =  date.today().__str__()
            data['end_created'] =  date.today().__str__()
        super().__init__(data, *args, **kwargs)
    '''

ProductionFilter.base_filters['start_created'].label = 'วันที่'
ProductionFilter.base_filters['end_created'].label = 'ถึง'
ProductionFilter.base_filters['site'].label = 'ปลายทาง'
ProductionFilter.base_filters['line_type'].label = 'Line'

class StockFilter(django_filters.FilterSet):
    start_created = django_filters.DateFilter(field_name = "created", lookup_expr='gte', widget=DateInput(attrs={'type':'date'}))
    end_created = django_filters.DateFilter(field_name = "created", lookup_expr='lte', widget=DateInput(attrs={'type':'date'}))

    class Meta:
        model = Stock
        fields = ('created',)

StockFilter.base_filters['start_created'].label = 'วันที่'
StockFilter.base_filters['end_created'].label = 'ถึง'

class StoneEstimateFilter(django_filters.FilterSet):
    start_created = django_filters.DateFilter(field_name = "created", lookup_expr='gte', widget=DateInput(attrs={'type':'date'}))
    end_created = django_filters.DateFilter(field_name = "created", lookup_expr='lte', widget=DateInput(attrs={'type':'date'}))
    site =  django_filters.ModelChoiceFilter(field_name="site", queryset= BaseSite.objects.filter(weight_type = 2))

    class Meta:
        model = StoneEstimate
        fields = ('created', 'site',)

StoneEstimateFilter.base_filters['start_created'].label = 'วันที่'
StoneEstimateFilter.base_filters['end_created'].label = 'ถึง'
StoneEstimateFilter.base_filters['site'].label = 'ปลายทาง'


class BaseMillFilter(django_filters.FilterSet):
    mill_id = django_filters.CharFilter(field_name="mill_id", lookup_expr='icontains')
    mill_name = django_filters.CharFilter(field_name="mill_name", lookup_expr='icontains')

    class Meta:
        model = BaseMill
        fields = ('mill_id', 'mill_name','weight_type')

BaseMillFilter.base_filters['mill_id'].label = 'รหัสต้นทาง'
BaseMillFilter.base_filters['mill_name'].label = 'ชื่อต้นทาง'
BaseMillFilter.base_filters['weight_type'].label = 'ชนิดเครื่องชั่ง'


class BaseJobTypeFilter(django_filters.FilterSet):
    base_job_type_id = django_filters.CharFilter(field_name="base_job_type_id", lookup_expr='icontains')
    base_job_type_name = django_filters.CharFilter(field_name="base_job_type_name", lookup_expr='icontains')

    class Meta:
        model = BaseJobType
        fields = ('base_job_type_id', 'base_job_type_name',)

BaseJobTypeFilter.base_filters['base_job_type_id'].label = 'รหัสประเภทงานของลูกค้า'
BaseJobTypeFilter.base_filters['base_job_type_name'].label = 'ชื่อประเภทงานของลูกค้า'


class BaseStoneTypeFilter(django_filters.FilterSet):
    base_stone_type_id = django_filters.CharFilter(field_name="base_stone_type_id", lookup_expr='icontains')
    base_stone_type_name = django_filters.CharFilter(field_name="base_stone_type_name", lookup_expr='icontains')

    class Meta:
        model = BaseStoneType
        fields = ('base_stone_type_id', 'base_stone_type_name',)

BaseStoneTypeFilter.base_filters['base_stone_type_id'].label = 'รหัสหิน'
BaseStoneTypeFilter.base_filters['base_stone_type_name'].label = 'ชื่อหิน'


class BaseScoopFilter(django_filters.FilterSet):
    scoop_id = django_filters.CharFilter(field_name="scoop_id", lookup_expr='icontains')
    scoop_name = django_filters.CharFilter(field_name="scoop_name", lookup_expr='icontains')

    class Meta:
        model = BaseScoop
        fields = ('scoop_id', 'scoop_name','company')

BaseScoopFilter.base_filters['scoop_id'].label = 'รหัสผู้ตัก'
BaseScoopFilter.base_filters['scoop_name'].label = 'ชื่อผู้ตัก'
BaseScoopFilter.base_filters['company'].label = 'บริษัท'
BaseScoopFilter.base_filters['company'].field_class = CompanyCodeNameFilterChoiceField
BaseScoopFilter.base_filters['company'].queryset = BaseScoopFilter.base_filters['company'].queryset.exclude(code='ALL')


class BaseCarTeamFilter(django_filters.FilterSet):
    car_team_id = django_filters.CharFilter(field_name="car_team_id", lookup_expr='icontains')
    car_team_name = django_filters.CharFilter(field_name="car_team_name", lookup_expr='icontains')

    class Meta:
        model = BaseCarTeam
        fields = ('car_team_id', 'car_team_name',)

BaseCarTeamFilter.base_filters['car_team_id'].label = 'รหัสทีม'
BaseCarTeamFilter.base_filters['car_team_name'].label = 'ชื่อทีม'

class BaseCarFilter(django_filters.FilterSet):
    car_id = django_filters.CharFilter(field_name="car_id", lookup_expr='icontains')
    car_name = django_filters.CharFilter(field_name="car_name", lookup_expr='icontains')
    base_car_team = django_filters.CharFilter(field_name="base_car_team__car_team_name", lookup_expr='icontains')

    class Meta:
        model = BaseCar
        fields = ('car_id', 'car_name', 'base_car_team')

BaseCarFilter.base_filters['car_id'].label = 'รหัสรถร่วม'
BaseCarFilter.base_filters['car_name'].label = 'ชื่อรถร่วม'
BaseCarFilter.base_filters['base_car_team'].label = 'ทีม'


class BaseSiteFilter(django_filters.FilterSet):
    base_site_id = django_filters.CharFilter(field_name="base_site_id", lookup_expr='icontains')
    base_site_name = django_filters.CharFilter(field_name="base_site_name", lookup_expr='icontains')

    class Meta:
        model = BaseSite
        fields = ('base_site_id', 'base_site_name', 'weight_type')

BaseSiteFilter.base_filters['base_site_id'].label = 'รหัสปลายทาง'
BaseSiteFilter.base_filters['base_site_name'].label = 'ชื่อปลายทาง'
BaseSiteFilter.base_filters['weight_type'].label = 'ชนิดเครื่องชั่ง'


class BaseCustomerFilter(django_filters.FilterSet):
    customer_id = django_filters.CharFilter(field_name="customer_id", lookup_expr='icontains')
    customer_name = django_filters.CharFilter(field_name="customer_name", lookup_expr='icontains')

    class Meta:
        model = BaseCustomer
        fields = ('weight_type',  'customer_id', 'customer_name', 'base_vat_type', 'base_job_type',)

BaseCustomerFilter.base_filters['customer_id'].label = 'รหัสลูกค้า'
BaseCustomerFilter.base_filters['customer_name'].label = 'ชื่อลูกค้า'


class BaseCustomerSiteFilter(django_filters.FilterSet):
    customer = django_filters.CharFilter(field_name="customer__customer_name", lookup_expr='icontains')
    site = django_filters.CharFilter(field_name="site__base_site_name", lookup_expr='icontains')

    class Meta:
        model = BaseCustomerSite
        fields = ('customer', 'site')

BaseCustomerSiteFilter.base_filters['customer'].label = 'ลูกค้า'
BaseCustomerSiteFilter.base_filters['site'].label = 'ปลายทาง'

class BaseDriverFilter(django_filters.FilterSet):
    driver_id = django_filters.CharFilter(field_name="driver_id", lookup_expr='icontains')
    driver_name = django_filters.CharFilter(field_name="driver_name", lookup_expr='icontains')

    class Meta:
        model = BaseDriver
        fields = ('driver_id',  'driver_name', 'company')

BaseDriverFilter.base_filters['driver_id'].label = 'รหัสผู้ขับ'
BaseDriverFilter.base_filters['driver_name'].label = 'ชื่อผู้ขับ'
BaseDriverFilter.base_filters['company'].label = 'บริษัท'
BaseDriverFilter.base_filters['company'].field_class = CompanyCodeNameFilterChoiceField
BaseDriverFilter.base_filters['company'].queryset = BaseDriverFilter.base_filters['company'].queryset.exclude(code='ALL')

class BaseCarRegistrationFilter(django_filters.FilterSet):
    จีน = 'จีน'
    สิบล้อ = 'สิบล้อ'

    CAR_TYPE_CHOICES = [
        (จีน, 'จีน'),
        (สิบล้อ, 'สิบล้อ'),
    ]
        
    car_registration_id = django_filters.CharFilter(field_name="car_registration_id", lookup_expr='icontains')
    car_registration_name = django_filters.CharFilter(field_name="car_registration_name", lookup_expr='icontains')
    car_type = django_filters.ChoiceFilter(field_name='car_type', choices=CAR_TYPE_CHOICES)

    class Meta:
        model = BaseDriver
        fields = ('car_registration_id',  'car_registration_name', 'car_type', 'company')

BaseCarRegistrationFilter.base_filters['car_registration_id'].label = 'รหัสทะเบียนรถ'
BaseCarRegistrationFilter.base_filters['car_registration_name'].label = 'ชื่อทะเบียนรถ'
BaseCarRegistrationFilter.base_filters['car_type'].label = 'ประเภทรถ'
BaseCarRegistrationFilter.base_filters['company'].label = 'บริษัท'
BaseCarRegistrationFilter.base_filters['company'].field_class = CompanyCodeNameFilterChoiceField
BaseCarRegistrationFilter.base_filters['company'].queryset = BaseCarRegistrationFilter.base_filters['company'].queryset.exclude(code='ALL')


class GasPriceFilter(django_filters.FilterSet):
    start_created = django_filters.DateFilter(field_name = "created", lookup_expr='gte', widget=DateInput(attrs={'type':'date'}))
    end_created = django_filters.DateFilter(field_name = "created", lookup_expr='lte', widget=DateInput(attrs={'type':'date'}))

    class Meta:
        model = Production
        fields = ('created',)

GasPriceFilter.base_filters['start_created'].label = 'วันที่'
GasPriceFilter.base_filters['end_created'].label = 'ถึง'

class PortStockFilter(django_filters.FilterSet):
    start_created = django_filters.DateFilter(field_name = "created", lookup_expr='gte', widget=DateInput(attrs={'type':'date'}))
    end_created = django_filters.DateFilter(field_name = "created", lookup_expr='lte', widget=DateInput(attrs={'type':'date'}))

    class Meta:
        model = PortStock
        fields = ('created',)

PortStockFilter.base_filters['start_created'].label = 'วันที่'
PortStockFilter.base_filters['end_created'].label = 'ถึง'

class LoadingRateFilter(django_filters.FilterSet):
    start_created = django_filters.DateFilter(field_name = "date_start_rate", lookup_expr='gte', widget=DateInput(attrs={'type':'date'}))
    end_created = django_filters.DateFilter(field_name = "date_start_rate", lookup_expr='lte', widget=DateInput(attrs={'type':'date'}))

    class Meta:
        model = LoadingRate
        fields = ('date_start_rate',)

LoadingRateFilter.base_filters['start_created'].label = 'วันที่เริ่มเรทราคา/วันที่ชั่ง'
LoadingRateFilter.base_filters['end_created'].label = 'ถึง'
