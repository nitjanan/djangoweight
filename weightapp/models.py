from django.core.serializers.json import DjangoJSONEncoder
from django.db import models
from django.core.exceptions import ValidationError
from django.core.cache import cache
from django.db.models import Q, F, CheckConstraint
from django.forms import forms
from django.utils.translation import gettext_lazy as _
from django.utils import timezone
from datetime import timedelta, datetime
from django.contrib.auth.models import Group, User
from django.db.models.signals import pre_save
from django.dispatch import receiver
import datetime
import hashlib
import base64
import re
from django.apps import apps

def hash_password_sha1(password):
    sha1_bytes = hashlib.sha1(password.encode('ascii')).digest()
    return base64.b64encode(sha1_bytes).decode('ascii')

def default_userscale_permission():
    return hash_password_sha1('weight')

# ผลลัพธ์ของ hash_password_sha1 = base64 ของ SHA1 (20 bytes) ยาว 28 ตัวอักษรเสมอ ลงท้าย '='
_SHA1_B64_RE = re.compile(r'^[A-Za-z0-9+/]{27}=$')

def is_sha1_b64(value):
    return bool(value) and bool(_SHA1_B64_RE.match(value))

def get_first_name(self):
    return self.first_name
User.add_to_class("__str__", get_first_name)

class BaseVisible(models.Model):
    name = models.CharField(max_length=255,unique=True, verbose_name="ชื่อแท็บการใช้งาน")
    step = models.IntegerField(blank = True, null = True, verbose_name="ลำดับแท็ปการใช้งาน")

    class Meta:
        db_table = 'base_visible'
        ordering=('id',)
        verbose_name = 'แท็บการใช้งาน'
        verbose_name_plural = 'ข้อมูลแท็บการใช้งาน'
    
    def __str__(self):
        return str(self.name)

class BaseBusiness(models.Model):
    name = models.CharField(blank=True, null=True, max_length=120, verbose_name="ชื่อประเภทธุรกิจ")
    class Meta:
        db_table = 'base_biz'
        verbose_name = 'ประเภทธุรกิจ'
        verbose_name_plural = 'ข้อมูลประเภทธุรกิจ'

    def __str__(self):
        return self.name

# บริษัทที่ออกใบสั่งขาย (สังกัด): name = ค่าที่ส่งเป็น k2m company (ผูกกับเหมืองผ่าน BaseCompany.aff_so)
class BaseAffiliatedCompany(models.Model):
    name = models.CharField(max_length=255,unique=True, verbose_name="โค้ดบริษัท")
    name_sh = models.CharField(max_length=255, blank=True, null = True, verbose_name="ชื่อบริษัทย่อ")
    name_th = models.CharField(max_length=255, blank=True, null = True, verbose_name="ชื่อบริษัทไทย")
    name_eng = models.CharField(max_length=255, blank=True, null = True, verbose_name="ชื่อบริษัทอังกฤษ")

    class Meta:
        db_table = 'BaseAffiliatedCompany'
        ordering=('id',)
        verbose_name = 'สังกัดบริษัท'
        verbose_name_plural = 'ข้อมูลสังกัดบริษัท'
    
    def __str__(self):
        return self.name
    
class BaseCompany(models.Model):
    name = models.CharField(blank=True, null=True, max_length=120, verbose_name="ชื่อบริษัท")
    code = models.CharField(blank=True, null=True, max_length=120, verbose_name="โค้ดบริษัท")
    biz = models.ForeignKey(BaseBusiness, on_delete=models.CASCADE, blank = True, null = True, verbose_name="ประเภทธุรกิจ")
    step = models.IntegerField(blank = True, null = True, verbose_name="ลำดับแท็ปบริษัท")
    # code   = เหมือง = k2m mine_code = DeliveryOrder.comp_code = Windows delivery_order.comp_code / base_api id=2 comp_code
    # aff_so = บริษัทที่ออกใบสั่งขาย = k2m company (ใช้ aff_so.name) ดูตารางเต็มเหนือ insertDeliveryFromApiK2M() ใน views.py
    aff_so = models.ForeignKey(BaseAffiliatedCompany, on_delete=models.CASCADE, blank = True, null = True,related_name='branch_affiliated', verbose_name="นามบริษัทที่ออกใบสั่งขาย")

    class Meta:
        db_table = 'base_comp'
        verbose_name = 'บริษัท'
        verbose_name_plural = 'ข้อมูลบริษัท'

    def __str__(self):
        return self.code
    
#เก็บสถานะตรวจสอบแล้ว weight by date
class ApproveWeight(models.Model):
    company = models.ForeignKey(BaseCompany, on_delete=models.CASCADE, blank = True, null = True, verbose_name="บริษัท")
    date = models.DateField(default = timezone.now, verbose_name="รายการชั่งวันที่") #เก็บรายการชั่งวันที่
    update = models.DateTimeField(default=timezone.now)#เก็บวันเวลาที่แก้ไขอัตโนมัติล่าสุด
    is_approve = models.BooleanField(default=False, verbose_name="สถานะการตวจสอบ") #เก็บสถานะการตวจสอบ

    class Meta:
        db_table = 'approve_weight'
        verbose_name = 'ยืนยันการตรวจสอบรายการชั่ง'
        verbose_name_plural = 'ข้อมูลยืนยันการตรวจสอบรายการชั่ง'

SYMBOL_CHOICES = (
    ('+','+'),
    ('-','-'),
)

class BaseStockSource(models.Model):
    name = models.CharField(blank=True, null=True, max_length=120, verbose_name="ชื่อที่มาของ stock")
    symbol = models.CharField(choices = SYMBOL_CHOICES, blank=True, null=True, max_length=120, verbose_name="เครื่องหมาย (+ หรือ -)")
    step = models.IntegerField(blank = True, null = True, verbose_name="ลำดับ")

    class Meta:
        db_table = 'base_stock_source'
        verbose_name = 'ที่มาของ stock'
        verbose_name_plural = 'ข้อมูลที่มาของ stock'

    def __str__(self):
        return self.name
    
class BaseMillSource(models.Model):
    name = models.CharField(blank=True, null=True, max_length=120, verbose_name="ชื่อที่มาของต้นทาง")

    class Meta:
        db_table = 'base_mill_source'
        verbose_name = 'ที่มาของต้นทาง'
        verbose_name_plural = 'ข้อมูลที่มาของต้นทาง'

    def __str__(self):
        return self.name

#USER PROFILE
class UserProfile(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE,null=True, blank=True, verbose_name="ผู้ใช้")
    visible = models.ManyToManyField(BaseVisible,verbose_name="การมองเห็นแท็ปการใช้งาน")
    company = models.ManyToManyField(BaseCompany,verbose_name="การมองเห็นแท็ปบริษัท")

    class Meta:
        verbose_name = 'ผู้ใช้และตำแหน่งงาน'
        verbose_name_plural = 'ข้อมูลผู้ใช้และตำแหน่งงาน'
        
    def __str__(self):
        return self.user.username
    
class BaseWeightType(models.Model):
    name = models.CharField(blank=True, null=True, max_length=120)
    class Meta:
        db_table = 'base_weight_type'

    def __str__(self):
        return self.name

class BaseMill(models.Model):
    mill_id = models.CharField(primary_key = True, max_length=120, verbose_name="รหัสต้นทาง")
    mill_name = models.CharField(unique=True, blank=True, null=True, max_length=255, verbose_name="ชื่อต้นทาง")
    weight_type = models.ForeignKey(BaseWeightType,on_delete=models.CASCADE, null = True , verbose_name="ประเภทเครื่องชั่ง")
    v_stamp = models.DateTimeField(auto_now=True)
    m_comp = models.ForeignKey(BaseCompany, on_delete=models.CASCADE, blank = True, null = True , verbose_name="โรงโม่ของบริษัท (ต้นทาง)")
    step = models.IntegerField(blank = True, null = True, verbose_name="ลำดับโรงโม่ของบริษัท (ต้นทาง)")
    user_created = models.ForeignKey(User,on_delete=models.CASCADE,blank=True,null=True, verbose_name="ผู้สร้าง")#เก็บผู้สร้าง
    created = models.DateTimeField(default = timezone.now, verbose_name="วันที่สร้าง") #เก็บวันที่สร้าง
    mill_source = models.ForeignKey(BaseMillSource, on_delete=models.CASCADE, blank = True, null = True , verbose_name="ที่มาของต้นทาง")

    class Meta:
        db_table = 'base_mill'
        verbose_name = 'ต้นทาง'
        verbose_name_plural = 'ข้อมูลต้นทาง'

    def __str__(self):
        return self.mill_name

class BaseCarTeam(models.Model):
    car_team_id = models.CharField(primary_key = True, max_length=120, verbose_name="รหัสทีม")
    car_team_name = models.CharField(unique=True, blank=True, null=True, max_length=255, verbose_name="ชื่อทีม")
    v_stamp = models.DateTimeField(auto_now=True)
    user_created = models.ForeignKey(User,on_delete=models.CASCADE,blank=True,null=True, verbose_name="ผู้สร้าง")#เก็บผู้สร้าง
    created = models.DateTimeField(default = timezone.now, verbose_name="วันที่สร้าง") #เก็บวันที่สร้าง
    oil_customer_id = models.CharField(unique=True, blank=True, null=True, max_length=120, verbose_name="รหัสลูกค้าน้ำมัน") #รหัสลูกค้าน้ำมัน
    
    class Meta:
        db_table = 'base_car_team'
        verbose_name = 'ทีม'
        verbose_name_plural = 'ข้อมูลทีม'

    def __str__(self):
        return self.car_team_id + " : " + self.car_team_name
    
class BaseCar(models.Model):
    car_id = models.CharField(primary_key = True, max_length=120, verbose_name="รหัสรถร่วม")
    car_name = models.CharField(blank=True, null=True, max_length=255, verbose_name="ชื่อรถร่วม")
    base_car_team = models.ForeignKey(BaseCarTeam,on_delete=models.CASCADE, null = True, verbose_name="ทีม")
    v_stamp = models.DateTimeField(auto_now=True)
    user_created = models.ForeignKey(User,on_delete=models.CASCADE,blank=True,null=True, verbose_name="ผู้สร้าง")#เก็บผู้สร้าง
    created = models.DateTimeField(default = timezone.now, verbose_name="วันที่สร้าง") #เก็บวันที่สร้าง
    
    class Meta:
        db_table = 'base_car'
        verbose_name = 'รถร่วมและทีม'
        verbose_name_plural = 'ข้อมูลรถร่วมและทีม'
        unique_together = 'car_name', 'base_car_team'

    def __str__(self):
        return self.car_id

class BaseVatType(models.Model):
    base_vat_type_id = models.CharField(primary_key = True, max_length=120, verbose_name="รหัสชนิดvat")
    base_vat_type_name = models.CharField(blank=True, null=True, max_length=255, verbose_name="ชื่อชนิดvat")
    base_vat_type_des = models.CharField(blank=True, null=True, max_length=255, verbose_name="คำอธิบาย")
    
    class Meta:
        db_table = 'base_vat_type'
        verbose_name = 'ชนิดvat'
        verbose_name_plural = 'ข้อมูลชนิดvat'

    def __str__(self):
        return self.base_vat_type_name
    
class BaseJobType(models.Model):
    base_job_type_id = models.CharField(primary_key = True, max_length=120, verbose_name="รหัสประเภทงานของลูกค้า")
    base_job_type_name = models.CharField(unique= True, blank=True, null=True, max_length=255, verbose_name="ชื่อประเภทงานของลูกค้า")
    v_stamp = models.DateTimeField(auto_now=True)
    user_created = models.ForeignKey(User,on_delete=models.CASCADE,blank=True,null=True, verbose_name="ผู้สร้าง")#เก็บผู้สร้าง
    created = models.DateTimeField(default = timezone.now, verbose_name="วันที่สร้าง") #เก็บวันที่สร้าง
    
    class Meta:
        db_table = 'base_job_type'
        verbose_name = 'ประเภทงานของลูกค้า'
        verbose_name_plural = 'ข้อมูลประเภทงานของลูกค้า'
    
    def __str__(self):
        return self.base_job_type_id + " : " + self.base_job_type_name
    
class BaseStoneColor(models.Model):
    name = models.CharField(blank=True, null=True, max_length=120)
    class Meta:
        db_table = 'base_stone_color'

    def __str__(self):
        return self.name
    
class BaseStoneType(models.Model):
    base_stone_type_id = models.CharField(primary_key = True, max_length=120, verbose_name="รหัสหิน")
    base_stone_type_name = models.CharField(unique= True, blank=True, null=True, max_length=255, verbose_name="ชื่อหิน")
    type = models.CharField(blank=True, null=True, max_length=255, verbose_name="ประเภทหิน")
    cal_q = models.CharField(blank=True, null=True, max_length=120, verbose_name="ค่าคำนวณคิว")
    is_stone_estimate = models.BooleanField(default=False, verbose_name="ใช้ในการประมาณการณ์หิน")
    v_stamp = models.DateTimeField(auto_now=True)
    user_created = models.ForeignKey(User,on_delete=models.CASCADE,blank=True,null=True, verbose_name="ผู้สร้าง")#เก็บผู้สร้าง
    created = models.DateTimeField(default = timezone.now, verbose_name="วันที่สร้าง") #เก็บวันที่สร้าง
    inactive = models.BooleanField(default=False, verbose_name="ปิดการใช้งาน")
    
    class Meta:
        db_table = 'base_stone_type'
        verbose_name = 'ชนิดหิน'
        verbose_name_plural = 'ข้อมูลชนิดหิน'

    def __str__(self):
        return self.base_stone_type_name
    
class BaseFertilizer(models.Model):
    fertilizer_id = models.CharField(primary_key = True, max_length=120, verbose_name="รหัสปุ๋ย")
    fertilizer_name = models.CharField(blank=True, null=True, max_length=255, verbose_name="ชื่อปุ๋ย")

    class Meta:
        db_table = 'base_fertilizer'
        verbose_name = 'ปุ๋ย'
        verbose_name_plural = 'ข้อมูลปุ๋ย'

    def __str__(self):
        return self.fertilizer_id
    
class BaseCustomer(models.Model):
    customer_id = models.CharField(primary_key = True, max_length=120, verbose_name="รหัสลูกค้า")
    customer_name = models.CharField(unique=True, blank=True, null=True, max_length=255, verbose_name="ชื่อลูกค้า")
    address = models.CharField(blank=True, null=True, max_length=255, verbose_name="ที่อยู่")
    send_to = models.CharField(blank=True, null=True, max_length=255, verbose_name="ส่งที่")
    customer_type = models.CharField(blank=True, null=True, max_length=255, verbose_name="ประเภทลูกค้า")
    base_vat_type = models.ForeignKey(BaseVatType,on_delete=models.CASCADE, null = True, blank=True, verbose_name="ชนิดvat")
    base_job_type = models.ForeignKey(BaseJobType,on_delete=models.CASCADE, null = True, blank=True, verbose_name="ประเภทงานของลูกค้า")
    weight_type = models.ForeignKey(BaseWeightType,on_delete=models.CASCADE, null = True, verbose_name="ชนิดเครื่องชั่ง")
    is_stone_estimate = models.BooleanField(default=False, verbose_name="ใช้ในการประมาณการณ์หิน")
    v_stamp = models.DateTimeField(auto_now=True)
    is_disable = models.BooleanField(default=False, verbose_name="ปิดการใช้งาน")
    is_port_stock = models.BooleanField(default=False, verbose_name="ใช้ใน stock หินท่าเรือ")
    user_created = models.ForeignKey(User,on_delete=models.CASCADE,blank=True,null=True, verbose_name="ผู้สร้าง")#เก็บผู้สร้าง
    created = models.DateTimeField(default = timezone.now, verbose_name="วันที่สร้าง") #เก็บวันที่สร้าง
    
    class Meta:
        db_table = 'base_customer'
        verbose_name = 'ลูกค้า'
        verbose_name_plural = 'ข้อมูลลูกค้า'

    def __str__(self):
        return self.customer_name

class BaseScoop(models.Model):
    scoop_id = models.CharField(primary_key = True, max_length=120, verbose_name="รหัสผู้ตัก")
    scoop_name = models.CharField(unique=True, blank=True, null=True, max_length=255, verbose_name="ชื่อผู้ตัก")
    v_stamp = models.DateTimeField(auto_now=True)
    company = models.ForeignKey(BaseCompany,on_delete=models.CASCADE, null = True , verbose_name="บริษัท")
    user_created = models.ForeignKey(User,on_delete=models.CASCADE,blank=True,null=True, verbose_name="ผู้สร้าง")#เก็บผู้สร้าง
    created = models.DateTimeField(default = timezone.now, verbose_name="วันที่สร้าง") #เก็บวันที่สร้าง
    
    class Meta:
        db_table = 'base_scoop'
        verbose_name = 'ผู้ตัก'
        verbose_name_plural = 'ข้อมูลผู้ตัก'

    def __str__(self):
        return self.scoop_name
       
class BaseCarRegistration(models.Model):
    car_registration_id = models.CharField(primary_key = True, max_length=120, verbose_name="รหัสทะเบียนรถ")
    car_registration_name = models.CharField(unique=True, blank=True, null=True, max_length=255, verbose_name="ชื่อทะเบียนรถ")
    car_type = models.CharField(blank=True, null=True, max_length=255, verbose_name="ประเภทรถ")
    v_stamp = models.DateTimeField(auto_now=True)
    company = models.ForeignKey(BaseCompany,on_delete=models.CASCADE, null = True , verbose_name="บริษัท")
    user_created = models.ForeignKey(User,on_delete=models.CASCADE,blank=True,null=True, verbose_name="ผู้สร้าง")#เก็บผู้สร้าง
    created = models.DateTimeField(default = timezone.now, verbose_name="วันที่สร้าง") #เก็บวันที่สร้าง
    
    class Meta:
        db_table = 'base_car_registration'
        verbose_name = 'ทะเบียนรถ'
        verbose_name_plural = 'ข้อมูลทะเบียนรถ'

    def __str__(self):
        return self.car_registration_name

class BaseDriver(models.Model):
    driver_id = models.CharField(primary_key = True, max_length=120, verbose_name="รหัสผู้ขับ")
    driver_name = models.CharField(unique= True, blank=True, null=True, max_length=255, verbose_name="ชื่อผู้ขับ")
    v_stamp = models.DateTimeField(auto_now=True)
    company = models.ForeignKey(BaseCompany,on_delete=models.CASCADE, null = True , verbose_name="บริษัท")
    user_created = models.ForeignKey(User,on_delete=models.CASCADE,blank=True,null=True, verbose_name="ผู้สร้าง")#เก็บผู้สร้าง
    created = models.DateTimeField(default = timezone.now, verbose_name="วันที่สร้าง") #เก็บวันที่สร้าง

    class Meta:
        db_table = 'base_driver'
        verbose_name = 'ผู้ขับ'
        verbose_name_plural = 'ข้อมูลผู้ขับ'

    def __str__(self):
        return self.driver_name
    
class BaseSiteStore(models.Model):
    name = models.CharField(blank=True, null=True, max_length=120, verbose_name="การจัดเก็บของปลายทาง")

    class Meta:
        db_table = 'base_site_store'
        verbose_name = 'การจัดเก็บของปลายทาง'
        verbose_name_plural = 'ข้อมูลการจัดเก็บของปลายทาง'

    def __str__(self):
        return self.name

class BaseSite(models.Model):
    base_site_id = models.CharField(primary_key = True, max_length=120, verbose_name="รหัสปลายทาง")
    base_site_name = models.CharField(unique= True, blank=True, null=True, max_length=255, verbose_name="ชื่อปลายทาง")
    weight_type = models.ForeignKey(BaseWeightType,on_delete=models.CASCADE, null = True , verbose_name="ประเภทเครื่องชั่ง")
    v_stamp = models.DateTimeField(auto_now=True)
    s_comp = models.ForeignKey(BaseCompany, on_delete=models.CASCADE, blank = True, null = True , verbose_name="โรงโม่ของบริษัท (ปลายทาง)")
    step = models.IntegerField(blank = True, null = True, verbose_name="ลำดับโรงโม่ของบริษัท (ปลายทาง)")
    target = models.DecimalField(blank=True, null=True, decimal_places=2, max_digits=10 , verbose_name="กำลังการผลิต (Target)")
    user_created = models.ForeignKey(User,on_delete=models.CASCADE,blank=True,null=True, verbose_name="ผู้สร้าง")#เก็บผู้สร้าง
    created = models.DateTimeField(default = timezone.now, verbose_name="วันที่สร้าง") #เก็บวันที่สร้าง
    store = models.ForeignKey(BaseSiteStore, on_delete=models.CASCADE, blank=True, null = True, verbose_name="การจัดเก็บ")
    
    class Meta:
        db_table = 'base_site'
        verbose_name = 'ปลายทาง'
        verbose_name_plural = 'ข้อมูลปลายทาง'

    def __str__(self):
        return self.base_site_name
    
class BaseCustomerSite(models.Model):
    customer = models.ForeignKey(
        BaseCustomer,
        on_delete=models.CASCADE,
        null=True,
        blank=True,
        to_field='customer_id',  # Specify the correct field here
        verbose_name="ลูกค้า"
    )
    site = models.ForeignKey(
        BaseSite,
        on_delete=models.CASCADE,
        null=True,
        blank=True,
        to_field='base_site_id',  # Specify the correct field here
        verbose_name="ปลายทาง"
    )
    v_stamp = models.DateTimeField(auto_now=True)
    user_created = models.ForeignKey(User,on_delete=models.CASCADE,blank=True,null=True, verbose_name="ผู้สร้าง")#เก็บผู้สร้าง
    created = models.DateTimeField(default = timezone.now, verbose_name="วันที่สร้าง") #เก็บวันที่สร้าง

    class Meta:
        db_table = 'base_customer_site'
        ordering=('id',)
        verbose_name = 'ลูกค้าและปลายทาง'
        verbose_name_plural = 'ข้อมูลลูกค้าและปลายทาง'
        unique_together = 'customer', 'site'

    def __str__(self):
        return str(self.customer)
    
#ผูกผู้รับเหมากับบริษัท (ออกรายงานผลิตแยกผู้รับเหมาและชนิดหินเท่านั้น)    
class BaseSEC(models.Model):
    customer = models.ForeignKey(
        BaseCustomer,
        on_delete=models.CASCADE,
        null=True,
        blank=True,
        verbose_name="ผู้รับเหมา"
    )
    company = models.ManyToManyField(
        BaseCompany,
        null=True,
        blank=True,
        verbose_name="บริษัท"
    )

    class Meta:
        db_table = 'base_SEC'
        ordering=('id',)
        verbose_name = 'ผู้รับเหมาและบริษัท'
        verbose_name_plural = 'ข้อมูลผู้รับเหมาและบริษัท'

    def __str__(self):
        return str(self.customer)
                        
class BaseCarryType(models.Model):
    base_carry_type_id = models.CharField(primary_key = True, max_length=120)
    base_carry_type_name = models.CharField(blank=True, null=True, max_length=255)

    class Meta:
        db_table = 'base_carry_type'

    def __str__(self):
        return self.base_carry_type_name
    
class BaseTransport(models.Model):
    base_transport_id = models.CharField(primary_key = True, max_length=120)
    base_transport_name = models.CharField(blank=True, null=True, max_length=255)
    base_carry_type = models.ForeignKey(BaseCarryType,on_delete=models.CASCADE, null = True, blank=True)

    class Meta:
        db_table = 'base_transport'

    def __str__(self):
        return self.base_transport_name

class BaseWeightStation(models.Model):
    id = models.CharField(primary_key = True, max_length=120)
    des = models.CharField(blank=True, null=True,max_length=120)
    weight_type = models.ForeignKey(BaseWeightType,on_delete=models.CASCADE, null = True)
    weight_id_min = models.IntegerField(blank = True, null = True, verbose_name="id น้อยสุดของตาชั่งนี้")
    weight_id_max = models.IntegerField(blank = True, null = True, verbose_name="id มากสุดของตาชั่งนี้")
    vat_type = models.ForeignKey(BaseVatType,on_delete=models.CASCADE, null = True, blank=True)
    company = models.ForeignKey(BaseCompany,on_delete=models.CASCADE, null = True, blank=True)
    depcod = models.CharField(blank=True, null=True, max_length=120)
    sttcod = models.CharField(blank=True, null=True, max_length=120)

    class Meta:
        db_table = 'base_weight_station'
    
    def __str__(self):
        return self.id
    
class Weight(models.Model):
    weight_id = models.IntegerField(primary_key = True)#weight_id primary_key
    date = models.DateField(blank=True, null=True)#วันที่
    date_in = models.DateField(blank=True, null=True)#วันที่ชั่งเข้า
    date_out = models.DateField(blank=True, null=True)#วันที่ชั่งออก
    time_in = models.TimeField(blank=True, null=True)#เวลาชั่งเข้า
    time_out = models.TimeField(blank=True, null=True)#เวลาชั่งออก
    ref_id = models.CharField(blank=True, null=True,max_length=255)#เลขที่ใบตัก
    doc_id =  models.CharField(blank=True, null=True,max_length=255)#เลขที่เอกสาร
    car_registration = models.ForeignKey(BaseCarRegistration,on_delete=models.CASCADE, related_name='weight_car_registration', blank=True, null = True) # iiiiiiiiiiiii รหัสทะเบียนรถ
    car_registration_name = models.CharField(blank=True, null=True,max_length=255)#ทะเบียนรถ
    province = models.CharField(blank=True, null=True,max_length=255)#จังหวัด
    driver = models.ForeignKey(BaseDriver,on_delete=models.CASCADE, related_name='weight_driver', blank=True, null = True) #รหัสคนขับ iiiiiiiiiiiii
    driver_name = models.CharField(blank=True, null=True,max_length=255)#คนขับ
    customer = models.ForeignKey(BaseCustomer,on_delete=models.CASCADE, related_name='weight_customer', blank=True, null = True)#รหัสลูกค้า iiiiiiiiiiiii
    customer_name = models.CharField(blank=True, null=True,max_length=255)#ลูกค้า
    site = models.ForeignKey(BaseSite ,on_delete=models.CASCADE, related_name='weight_site', blank=True, null = True) # iiiiiiiiiiiii
    site_name = models.CharField(blank=True, null=True,max_length=255)#หน้างาน
    mill = models.ForeignKey(BaseMill ,on_delete=models.CASCADE, related_name='weight_mill', blank=True, null = True)#รหัสโรงโม่ iiiiiiiiiiiii
    mill_name = models.CharField(blank=True, null=True,max_length=255)#โรงโม่
    stone_type = models.ForeignKey(BaseStoneType ,on_delete=models.CASCADE, related_name='weight_stone_type', blank=True, null = True)#รหัสหิน  iiiiiiiiiiiii  
    stone_type_name = models.CharField(blank=True, null=True,max_length=255)#ชนิดหิน
    stone_desc = models.CharField(blank=True, null=True,max_length=255)
    pay = models.CharField(blank=True, null=True,max_length=255)#จ่ายเงิน
    scale_id = models.CharField(blank=True, null=True,max_length=255)#รหัสผู้ชั่ง
    scale_name = models.CharField(blank=True, null=True,max_length=255)#ชื่อผู้ชั่ง
    scoop = models.ForeignKey(BaseScoop ,on_delete=models.CASCADE, related_name='weight_scoop', blank=True, null = True)#รหัสผู้ตัก iiiiiiiiiiiii
    scoop_name = models.CharField(blank=True, null=True,max_length=255)#ชื่อผู้ตัก
    approve_id = models.CharField(blank=True, null=True,max_length=255)#รหัสผู้อนุมัติจ่าย
    approve_name = models.CharField(blank=True, null=True,max_length=255)#ชื่อผู้อนุมัติจ่าย
    vat_type = models.CharField(blank=True, null=True,max_length=255)#ชนิดvat
    stone_color = models.CharField(blank=True, null=True,max_length=255)#ประเภทหิน
    car_team = models.ForeignKey(BaseCarTeam ,on_delete=models.CASCADE, related_name='weight_car_team', blank=True, null = True)#รหัสทีม iiiiiiiiiiiii
    car_team_name = models.CharField(blank=True, null=True,max_length=255)#ทีม
    clean_type = models.CharField(blank=True, null=True,max_length=255)#ล้าง
    transport = models.CharField(blank=True, null=True,max_length=255)#ขนส่ง
    note = models.CharField(blank=True, null=True,max_length=255)#หมายเหตุ
    ship_cost = models.CharField(blank=True, null=True,max_length=255)#ค่าขนส่ง
    carry_type_name = models.CharField(blank=True, null=True,max_length=255)#รับเอง-ส่งให้
    line_type = models.CharField(blank=True, null=True,max_length=255)
    bag_type = models.CharField(blank=True, null=True,max_length=255)#bag_type
    '''
    fertilizer = models.ForeignKey(
        BaseFertilizer, 
        on_delete=models.CASCADE, 
        related_name='weight_fertilizer', 
        to_field='fertilizer_id',
        blank=True, 
        null=True
    )    
    '''
    fertilizer_name = models.CharField(blank=True, null=True,max_length=255)#ชนิดปุ๋ย
    pack_weight = models.CharField(blank=True, null=True,max_length=255)#น้ำหนักบรรจุ
    price_per_ton = models.DecimalField(blank=True, null=True, max_digits=10, decimal_places=2)#price_per_ton
    vat = models.DecimalField(blank=True, null=True, decimal_places=2, max_digits=10)
    q = models.DecimalField(blank=True, null=True, decimal_places=2, max_digits=10)#คิว
    amount = models.DecimalField(blank=True, null=True, decimal_places=2, max_digits=20)#จำนวณเงิน
    amount_vat = models.DecimalField(blank=True, null=True, decimal_places=2 , max_digits=20)#จำนวนเงินสุทธิ
    weight_in = models.DecimalField(blank=True, null=True, decimal_places=3, max_digits=10)#weight_in
    weight_out = models.DecimalField(blank=True, null=True, decimal_places=3, max_digits=10)#weight_out
    weight_total = models.DecimalField(blank=True, null=True, decimal_places=3, max_digits=10)#weight_total
    oil_content = models.DecimalField(blank=True, null=True, decimal_places=2, max_digits=10)
    origin_weight = models.DecimalField(blank=True, null=True, decimal_places=3, max_digits=10)
    origin_q = models.DecimalField(blank=True, null=True, decimal_places=2, max_digits=10)
    freight_cost = models.DecimalField(blank=True, null=True, decimal_places=2, max_digits=10)#ค่าบรรทุก
    ton = models.DecimalField(blank=True, null=True, decimal_places=2, max_digits=10)#จำนวนตัน
    sack = models.IntegerField(blank=True, null=True)#จำนวนกระสอบ
    price_up = models.DecimalField(blank=True, null=True, decimal_places=2, max_digits=10)#ค่าขึ้น
    price_down = models.DecimalField(blank=True, null=True, decimal_places=2, max_digits=10)#ค่าลง
    price_up_total = models.DecimalField(blank=True, null=True, decimal_places=2, max_digits=10)#ค่าขึ้นรวม
    price_down_total = models.DecimalField(blank=True, null=True, decimal_places=2, max_digits=10)#ค่าลงรวม
    freight_cost_total = models.DecimalField(blank=True, null=True, decimal_places=2, max_digits=10)#ค่าบรรทุกรวม
    bws = models.ForeignKey(BaseWeightStation,on_delete=models.CASCADE, null = True)
    base_weight_station_name = models.CharField(blank=True, null=True,max_length=255)#lc.
    v_stamp = models.DateTimeField(auto_now=True)

    # export to express
    is_s = models.BooleanField(default=False, verbose_name="สถานะ non vat")#สถานะ non vat
    exp_bill = models.CharField(blank=True, null=True,max_length=255)#บิลขาย
    exp_change = models.CharField(blank=True, null=True,max_length=255)#ปรับปรุง
    exp_remission = models.CharField(blank=True, null=True,max_length=255)#ลดหนี้
    exp_note = models.CharField(blank=True, null=True,max_length=255)#หมายเหตุ
    exp_type = models.CharField(blank=True, null=True,max_length=255)#ประเภทชั่ง
    is_cancel = models.BooleanField(default=False, verbose_name="สถานะยกเลิก")#สถานะยกเลิก
    apw = models.ForeignKey(ApproveWeight, on_delete=models.CASCADE, blank=True, null = True) #ไม่ใช้แล้ว 08-05-2025 ใช้ is_apw แทน
    is_apw = models.BooleanField(default=False, verbose_name="สถานะตรวจสอบรายการชั่งแล้ว")#สถานะตรวจสอบรายการชั่งแล้ว

    #คำนวณราคาน้ำมัน
    oil_cost = models.DecimalField(blank=True, null=True, decimal_places=4, max_digits=10)
    oil_sell = models.DecimalField(blank=True, null=True, decimal_places=4, max_digits=10)
    #อ้างอิงใบส่งของ
    do_doc_no = models.CharField(blank=True, null=True,max_length=120)

    class Meta:
        db_table = 'weight'
        ordering = ["weight_id"]
        indexes = [
            # หน้า export เอกสารกรองด้วย carry_type_name + bws_id + ช่วงวันที่ ทุกครั้ง
            # ไม่มี index ชุดนี้ MySQL จะ full scan ทั้งตาราง (ล้านแถว) ทุก query
            models.Index(fields=['carry_type_name', 'date', 'bws_id'],
                         name='weight_carry_date_bws_idx'),
        ]

class WeightHistory(models.Model):
    date = models.DateField(blank=True, null=True)#วันที่
    date_in = models.DateField(blank=True, null=True)#วันที่ชั่งเข้า
    date_out = models.DateField(blank=True, null=True)#วันที่ชั่งออก
    time_in = models.TimeField(blank=True, null=True)#เวลาชั่งเข้า
    time_out = models.TimeField(blank=True, null=True)#เวลาชั่งออก
    ref_id = models.CharField(blank=True, null=True,max_length=255)#เลขที่ใบตัก
    doc_id =  models.CharField(blank=True, null=True,max_length=255)#เลขที่เอกสาร
    car_registration = models.ForeignKey(BaseCarRegistration,on_delete=models.CASCADE, related_name='weight_history_car_registration', blank=True, null = True) # iiiiiiiiiiiii รหัสทะเบียนรถ
    car_registration_name = models.CharField(blank=True, null=True,max_length=255)#ทะเบียนรถ
    province = models.CharField(blank=True, null=True,max_length=255)#จังหวัด
    driver = models.ForeignKey(BaseDriver,on_delete=models.CASCADE, related_name='weight_history_driver', blank=True, null = True) #รหัสคนขับ iiiiiiiiiiiii
    driver_name = models.CharField(blank=True, null=True,max_length=255)#คนขับ
    customer = models.ForeignKey(BaseCustomer,on_delete=models.CASCADE, related_name='weight_history_customer', blank=True, null = True)#รหัสลูกค้า iiiiiiiiiiiii
    customer_name = models.CharField(blank=True, null=True,max_length=255)#ลูกค้า
    site = models.ForeignKey(BaseSite ,on_delete=models.CASCADE, related_name='weight_history_site', blank=True, null = True)
    site_name = models.CharField(blank=True, null=True,max_length=255)#หน้างาน
    mill = models.ForeignKey(BaseMill ,on_delete=models.CASCADE, related_name='weight_history_mill', blank=True, null = True)#รหัสโรงโม่ iiiiiiiiiiiii
    mill_name = models.CharField(blank=True, null=True,max_length=255)#โรงโม่
    stone_type = models.ForeignKey(BaseStoneType ,on_delete=models.CASCADE, related_name='weight_history_stone_type', blank=True, null = True)#รหัสหิน  iiiiiiiiiiiii
    stone_type_name = models.CharField(blank=True, null=True,max_length=255)#ชนิดหิน
    stone_desc = models.CharField(blank=True, null=True,max_length=255)
    pay = models.CharField(blank=True, null=True,max_length=255)#จ่ายเงิน
    scale_id = models.CharField(blank=True, null=True,max_length=255)#รหัสผู้ชั่ง
    scale_name = models.CharField(blank=True, null=True,max_length=255)#ชื่อผู้ชั่ง
    scoop = models.ForeignKey(BaseScoop ,on_delete=models.CASCADE, related_name='weight_history_scoop', blank=True, null = True)#รหัสผู้ตัก iiiiiiiiiiiii
    scoop_name = models.CharField(blank=True, null=True,max_length=255)#ชื่อผู้ตัก
    approve_id = models.CharField(blank=True, null=True,max_length=255)#รหัสผู้อนุมัติจ่าย
    approve_name = models.CharField(blank=True, null=True,max_length=255)#ชื่อผู้อนุมัติจ่าย
    vat_type = models.CharField(blank=True, null=True,max_length=255)#ชนิดvat
    stone_color = models.CharField(blank=True, null=True,max_length=255)#ประเภทหิน
    car_team = models.ForeignKey(BaseCarTeam ,on_delete=models.CASCADE, related_name='weight_history_car_team', blank=True, null = True)#รหัสทีม iiiiiiiiiiiii
    car_team_name = models.CharField(blank=True, null=True,max_length=255)#ทีม
    clean_type = models.CharField(blank=True, null=True,max_length=255)#ล้าง
    transport = models.CharField(blank=True, null=True,max_length=255)#ขนส่ง
    note = models.CharField(blank=True, null=True,max_length=255)#หมายเหตุ
    ship_cost = models.CharField(blank=True, null=True,max_length=255)#ค่าขนส่ง
    carry_type_name = models.CharField(blank=True, null=True,max_length=255)
    line_type = models.CharField(blank=True, null=True,max_length=255)
    bag_type = models.CharField(blank=True, null=True,max_length=255)#bag_type
    '''
    fertilizer = models.ForeignKey(
        BaseFertilizer, 
        on_delete=models.CASCADE, 
        related_name='weight_history_fertilizer', 
        to_field='fertilizer_id',
        blank=True, 
        null=True
    )    
    '''

    fertilizer_name = models.CharField(blank=True, null=True,max_length=255)#ชนิดปุ๋ย
    pack_weight = models.CharField(blank=True, null=True,max_length=255)#น้ำหนักบรรจุ
    price_per_ton = models.DecimalField(blank=True, null=True, max_digits=10, decimal_places=2)#price_per_ton
    vat = models.DecimalField(blank=True, null=True, decimal_places=2, max_digits=10)
    q = models.DecimalField(blank=True, null=True, decimal_places=2, max_digits=10)#คิว
    amount = models.DecimalField(blank=True, null=True, decimal_places=2, max_digits=20)#จำนวณเงิน
    amount_vat = models.DecimalField(blank=True, null=True, decimal_places=2 , max_digits=20)#จำนวนเงินสุทธิ
    weight_in = models.DecimalField(blank=True, null=True, decimal_places=3, max_digits=10)#weight_in
    weight_out = models.DecimalField(blank=True, null=True, decimal_places=3, max_digits=10)#weight_out
    weight_total = models.DecimalField(blank=True, null=True, decimal_places=3, max_digits=10)#weight_total
    oil_content = models.DecimalField(blank=True, null=True, decimal_places=2, max_digits=10)
    origin_weight = models.DecimalField(blank=True, null=True, decimal_places=3, max_digits=10)
    origin_q = models.DecimalField(blank=True, null=True, decimal_places=2, max_digits=10)
    freight_cost = models.DecimalField(blank=True, null=True, decimal_places=2, max_digits=10)#ค่าบรรทุก
    ton = models.DecimalField(blank=True, null=True, decimal_places=2, max_digits=10)#จำนวนตัน
    sack = models.IntegerField(blank=True, null=True)#จำนวนกระสอบ
    price_up = models.DecimalField(blank=True, null=True, decimal_places=2, max_digits=10)#ค่าขึ้น
    price_down = models.DecimalField(blank=True, null=True, decimal_places=2, max_digits=10)#ค่าลง
    price_up_total = models.DecimalField(blank=True, null=True, decimal_places=2, max_digits=10)#ค่าขึ้นรวม
    price_down_total = models.DecimalField(blank=True, null=True, decimal_places=2, max_digits=10)#ค่าลงรวม
    freight_cost_total = models.DecimalField(blank=True, null=True, decimal_places=2, max_digits=10)#ค่าบรรทุกรวม
    bws = models.ForeignKey(BaseWeightStation,on_delete=models.CASCADE, null = True)
    weight_table = models.ForeignKey(Weight,on_delete=models.CASCADE, null = True)
    update = models.DateTimeField(default=timezone.now)#เก็บวันเวลาที่แก้ไขอัตโนมัติล่าสุด
    user_update = models.ForeignKey(User,on_delete=models.CASCADE,related_name='user_update', blank=True, null=True)
    weight_id = models.IntegerField(blank=True, null=True)
    base_weight_station_name = models.CharField(blank=True, null=True,max_length=255)#lc.
    v_stamp = models.DateTimeField(auto_now=True)
    
    # export to express
    is_s = models.BooleanField(default=False, verbose_name="สถานะ non vat")#สถานะ non vat
    exp_bill = models.CharField(blank=True, null=True,max_length=255)#บิลขาย
    exp_change = models.CharField(blank=True, null=True,max_length=255)#ปรับปรุง
    exp_remission = models.CharField(blank=True, null=True,max_length=255)#ลดหนี้
    exp_note = models.CharField(blank=True, null=True,max_length=255)#หมายเหตุ
    exp_type = models.CharField(blank=True, null=True,max_length=255)#ประเภทชั่ง
    is_cancel = models.BooleanField(default=False, verbose_name="สถานะยกเลิก")#สถานะยกเลิก

    #อ้างอิงใบส่งของ
    do_doc_no = models.CharField(blank=True, null=True,max_length=120)

    class Meta:
        db_table = 'weight_history'
        ordering = ["-id"]
    
    def __str__(self):
        return str(self.weight_id)

@receiver(pre_save, sender=Weight)
def save_weight_history(sender, instance, **kwargs):
    #24/04/2025 ถ้า weight มาจาก Import ให้ใส่ user_update = 1 (นิจนันท์)
    tmp_user_update = None
    if hasattr(instance, '_from_import') and instance._from_import:
        tmp_user_update = 1

    if instance.pk:  # Only if the instance has already been saved (i.e., an update)
        try:
            old_weight = Weight.objects.get(pk=instance.pk)
            tmp_note = None

            #ถ้ารหัสกับชื่อ local และ center ให้เก็บ error 03/03/2025
            if old_weight.mill:
                mill = BaseMill.objects.get(mill_id = old_weight.mill.mill_id)
                center_mill = mill.mill_id + mill.mill_name #รหัสและชื่อบนหน้าเว็บ
                local_mill = old_weight.mill.mill_id + old_weight.mill_name #รหัสและชื่อจากตาชั่ง
                if local_mill != center_mill:
                    tmp_note = "error***" + str(old_weight.mill.mill_id) + str(old_weight.mill_name)

            WeightHistory.objects.create(
                    date = old_weight.date,
                    date_in = old_weight.date_in,
                    date_out = old_weight.date_out,
                    time_in = old_weight.time_in,
                    time_out = old_weight.time_out,
                    ref_id = old_weight.ref_id,
                    doc_id =  old_weight.doc_id,
                    car_registration = old_weight.car_registration,
                    car_registration_name = old_weight.car_registration_name,
                    province = old_weight.province,
                    driver = old_weight.driver,
                    driver_name = old_weight.driver_name,
                    customer = old_weight.customer,
                    customer_name = old_weight.customer_name,
                    site = old_weight.site,
                    site_name = old_weight.site_name,
                    mill = old_weight.mill,
                    mill_name = old_weight.mill_name,
                    stone_type = old_weight.stone_type,
                    stone_type_name = old_weight.stone_type_name,
                    stone_desc = old_weight.stone_desc,
                    pay = old_weight.pay,
                    scale_id = old_weight.scale_id,
                    scale_name = old_weight.scale_name,
                    scoop = old_weight.scoop,
                    scoop_name = old_weight.scoop_name,
                    approve_id = old_weight.approve_id,
                    approve_name = old_weight.approve_name,
                    vat_type = old_weight.vat_type,
                    stone_color = old_weight.stone_color,
                    car_team = old_weight.car_team,
                    car_team_name = old_weight.car_team_name,
                    clean_type = old_weight.clean_type,
                    transport = old_weight.transport,
                    note = old_weight.note,
                    ship_cost = old_weight.ship_cost,
                    carry_type_name = old_weight.carry_type_name,
                    line_type = old_weight.line_type,
                    bag_type = old_weight.bag_type,
                    #fertilizer = old_weight.fertilizer,
                    fertilizer_name = old_weight.fertilizer_name,
                    pack_weight = old_weight.pack_weight,
                    price_per_ton = old_weight.price_per_ton,
                    vat = old_weight.vat,
                    q = old_weight.q,
                    amount = old_weight.amount,
                    amount_vat = old_weight.amount_vat,
                    weight_in = old_weight.weight_in,
                    weight_out = old_weight.weight_out,
                    weight_total = old_weight.weight_total,
                    oil_content = old_weight.oil_content,
                    origin_weight = old_weight.origin_weight,
                    origin_q = old_weight.origin_q,
                    freight_cost = old_weight.freight_cost,
                    ton = old_weight.ton,
                    sack = old_weight.sack,
                    price_up = old_weight.price_up,
                    price_down = old_weight.price_down,
                    price_up_total = old_weight.price_up_total,
                    price_down_total = old_weight.price_down_total,
                    freight_cost_total = old_weight.freight_cost_total,
                    bws = old_weight.bws,
                    weight_id = old_weight.pk,
                    weight_table = old_weight,
                    is_s = old_weight.is_s,
                    is_cancel = old_weight.is_cancel,
                    exp_bill = old_weight.exp_bill,
                    exp_change = old_weight.exp_change,
                    exp_remission = old_weight.exp_remission,
                    exp_note = tmp_note, #ถ้ารหัสกับชื่อ local และ center ให้เก็บ error 03/03/2025
                    exp_type = old_weight.exp_type,
                    user_update_id = tmp_user_update,
                    do_doc_no = old_weight.do_doc_no,
            )
        except Weight.DoesNotExist:
            pass

class BaseLossType(models.Model):
    name = models.CharField(unique=True, blank=True, null=True, max_length=255)
    class Meta:
        db_table = 'base_loss_type'
        ordering = ["id"]

    def __str__(self):
        return self.name
    
class BaseMachineType(models.Model):
    # M = เครื่องจักรหลัก, S = เครื่องจักรรอง ไว้แสดงข้อมูลเท่านั้น
    KIND_CHOICES = [
        ('M', 'main'),
        ('S', 'second'),
    ]
        
    name = models.CharField(unique=True, blank=True, null=True, max_length=255, verbose_name="ชื่อ")
    kind = models.CharField(blank=True, null=True, max_length=1, choices=KIND_CHOICES, verbose_name="ประเภทเครื่องจักร")

    class Meta:
        db_table = 'base_machine_type'
        ordering = ["id"]

    def __str__(self):
        return self.name
    
class BaseLineType(models.Model):
    name = models.CharField(unique=True, blank=True, null=True, max_length=255)
    class Meta:
        db_table = 'base_line_type'

    def __str__(self):
        return self.name

    
class BaseTimeEstimate(models.Model):
    site = models.ForeignKey(BaseSite,on_delete=models.CASCADE, null = True, blank=True)
    time_from = models.TimeField(null = True, blank=True)
    time_to = models.TimeField(null = True, blank=True)
    time_name = models.CharField(blank=True, null=True, max_length=120)

    class Meta:
        db_table = 'base_time_estimate'

    def __str__(self):
        return self.time_name
    
def setDurationTime(duration):
    result = None
    if duration is not None:
        if str(duration).startswith('0:'):
            _ , hours, minutes  = map(int, str(duration).split(':'))
        else:
            hours, minutes, _  = map(int, str(duration).split(':'))
        result = timedelta(hours=hours, minutes=minutes)

    return result

''' อันเก่าคำนวนเวลาผิด
def decimalToTime(deci):
    result = None
    if deci is not None:
        hours, minutes = map(int, str(deci).split('.'))
        minutes = minutes * 6
        result = timedelta(hours=hours, minutes=minutes)
    return result
'''

def decimal_to_time(decimal_hours):
    if decimal_hours is not None:
        total_seconds = float(decimal_hours) * 3600
        
        time_delta = timedelta(seconds = total_seconds)
    return time_delta

def calculatorDiffTime(start_time, end_time):
    difference = None
    if start_time and end_time:
        difference = end_time - start_time
    return difference

#เก็บเป้าสะสมของตามเดือนนั้นๆ ตามโรงโม่และ line
class ProductionGoal(models.Model):
    date = models.DateField(default = timezone.now, verbose_name="วันที่ผลิต")
    accumulated_goal = models.DecimalField(blank=True, null=True, decimal_places=2, max_digits=20)#เป้าสะสมของเดือนปีนั้นๆ
    line_type = models.ForeignKey(BaseLineType,on_delete=models.CASCADE, null = True, blank=True)
    site = models.ForeignKey(BaseSite,on_delete=models.CASCADE, null = True, blank=True, verbose_name="ปลายทาง")
    company = models.ForeignKey(BaseCompany,on_delete=models.CASCADE, null = True , verbose_name="บริษัท")

    class Meta:
        db_table = 'production_goal'

class Production(models.Model):
    site = models.ForeignKey(BaseSite,on_delete=models.CASCADE, null = True, blank=True, verbose_name="ปลายทาง")
    
    line_type = models.ForeignKey(BaseLineType,on_delete=models.CASCADE, null = True, blank=True)

    created = models.DateField(default = timezone.now, verbose_name="วันที่ผลิต") #เก็บวันที่ผลิต
    update = models.DateField(auto_now=True, verbose_name="วันที่อัพเดท") #เก็บวันเวลาที่แก้ไขอัตโนมัติล่าสุด

    goal = models.DecimalField(blank=True, null=True, decimal_places=2, max_digits=20)#เป้าต่อวัน
    accumulated_goal = models.DecimalField(blank=True, null=True, decimal_places=2, max_digits=20)#เป้าสะสม
    
    plan_start_time = models.DurationField(null = True, blank=True)#ชั่วโมงตามแผน (เริ่ม)
    plan_end_time = models.DurationField(null = True, blank=True)#ชั่วโมงตามแผน (สิ้นสุด)
    plan_time = models.DurationField(null = True, blank=True)#ชั่วโมงทำงาน plan_end_time - plan_start_time

    run_start_time = models.DurationField(null = True, blank=True)#ชั่วโมงเดินเครื่อง (เริ่ม)
    run_end_time = models.DurationField(null = True, blank=True)#ชั่วโมงเดินเครื่อง (สิ้นสุด)
    mile_run_start_time = models.DecimalField(blank=True, null=True, decimal_places=2, max_digits=20)#ชั่วโมงเดินเครื่องเลขไมล์(เริ่ม)
    mile_run_end_time = models.DecimalField(blank=True, null=True, decimal_places=2, max_digits=20)#ชั่วโมงเดินเครื่องเลขไมล์(สิ้นสุด)
    run_time = models.DurationField(null = True, blank=True)#ชั่วโมงเดินเครื่อง run_end_time - run_start_time

    actual_start_time = models.DurationField(null = True, blank=True)#กำหนดจริง (เริ่ม)
    actual_end_time = models.DurationField(null = True, blank=True)#กำหนดจริง (สิ้นสุด)
    actual_time = models.DurationField(null = True, blank=True)#กำหนดจริง actual_start_time - actual_end_time

    total_loss_time = models.DurationField(null = True, blank=True)#รวมเวลาในการสูญเสีย
    actual_working_time = models.DurationField(null = True, blank=True)#ชั่วโมงการทำงานจริง

    uncontrol_time = models.DurationField(null = True, blank=True)#รวมเวลาในการสูญเสีย only uncontrol

    production_volume = models.DecimalField(blank=True, null=True, decimal_places=2, max_digits=20)#ยอดผลิต
    accumulated_production_volume = models.DecimalField(blank=True, null=True, decimal_places=2, max_digits=20)#ยอดผลิตสะสม
    
    capacity_per_hour = models.DecimalField(blank=True, null=True, decimal_places=2, max_digits=10)#กำลังการผลิตต่อชั่วโมง
    note = models.TextField(blank=True, null=True)#หมายเหตุ

    pd_goal =  models.ForeignKey(ProductionGoal,on_delete=models.CASCADE, null = True, blank=True)
    company = models.ForeignKey(BaseCompany,on_delete=models.CASCADE, null = True , verbose_name="บริษัท")
    
    '''
    def clean(self):
        if self.plan_start_time > self.plan_end_time:
            raise forms.ValidationError(_('Start plan time should be before end'))
        if self.run_start_time > self.run_end_time:
            raise forms.ValidationError(_('Start run time should be before end'))
        return super().clean()
    '''
    
    def save(self, *args, **kwargs):
        # Convert the timedelta to string and extract the hours and minutes
        self.plan_start_time = setDurationTime(self.plan_start_time)
        self.plan_end_time = setDurationTime(self.plan_end_time)

        self.run_start_time = setDurationTime(self.run_start_time)
        self.run_end_time = setDurationTime(self.run_end_time)

        self.actual_start_time = setDurationTime(self.actual_start_time)
        self.actual_end_time = setDurationTime(self.actual_end_time)

        self.plan_time = calculatorDiffTime(self.plan_start_time, self.plan_end_time)#ชั่วโมงทำงาน
        self.actual_time = calculatorDiffTime(self.actual_start_time, self.actual_end_time)#กำหนดจริง
        if self.run_start_time and self.run_end_time:
            self.run_time = calculatorDiffTime(self.run_start_time, self.run_end_time)#ชั่วโมงเดินเครื่อง
        elif self.mile_run_start_time and self.mile_run_end_time:
            self.run_time = decimal_to_time(calculatorDiffTime(self.mile_run_start_time, self.mile_run_end_time))
        super().save(*args, **kwargs)

    class Meta:
        db_table = 'production'


class ProductionLossItem(models.Model):
    production = models.ForeignKey(Production,on_delete=models.CASCADE, null = True, blank=True)
    loss_type = models.ForeignKey(BaseLossType,on_delete=models.CASCADE, null = True, blank=True)
    mc_type = models.ForeignKey(BaseMachineType,on_delete=models.CASCADE, null = True, blank=True)
    loss_time = models.DurationField(null = True, blank=True)
    
    def save(self, *args, **kwargs):
        #แปลงแค่ตอน create
        if self.pk is not None:
            old_instance = ProductionLossItem.objects.get(pk=self.pk)
            if self.loss_time != old_instance.loss_time:
                self.loss_time = setDurationTime(self.loss_time)
        else:
            self.loss_time = setDurationTime(self.loss_time)

        super().save(*args, **kwargs)

    class Meta:
        db_table = 'production_loss_item'

class ProductionMachineItem(models.Model):
    production = models.ForeignKey(Production,on_delete=models.CASCADE, null = True, blank=True)
    mc_type = models.ForeignKey(BaseMachineType,on_delete=models.CASCADE, null = True, blank=True)
    mile_start = models.DecimalField(blank=True, null=True, decimal_places=2, max_digits=20)
    mile_end = models.DecimalField(blank=True, null=True, decimal_places=2, max_digits=20)
    diff_time = models.DurationField(null = True, blank=True)

    def save(self, *args, **kwargs):
        if self.mile_start and self.mile_end:
            self.diff_time = decimal_to_time(calculatorDiffTime(self.mile_start, self.mile_end))
        super().save(*args, **kwargs)

    class Meta:
        db_table = 'production_machine_item'

#stock
class Stock(models.Model):
    created = models.DateField(default = timezone.now, verbose_name="วันที่ผลิต") #เก็บวันที่ stock
    update = models.DateField(auto_now=True, verbose_name="วันที่อัพเดท") #เก็บวันเวลาที่แก้ไขอัตโนมัติล่าสุด
    company = models.ForeignKey(BaseCompany,on_delete=models.CASCADE, null = True , verbose_name="บริษัท")

    class Meta:
        db_table = 'stock'
    
    def __str__(self):
        return str(self.id)

#ชนิดหินและจำนวนหินทั้งหมดใน stock
class StockStone(models.Model):
    stone = models.ForeignKey(BaseStoneType, on_delete=models.CASCADE, null=True, blank=True, max_length=120, verbose_name="ชนิดหิน", to_field='base_stone_type_id')
    total = models.DecimalField(blank=True, null=True, decimal_places=2, max_digits=10 , verbose_name="รวมทั้งหมด")
    stk = models.ForeignKey(Stock, on_delete=models.CASCADE,null=True, blank=True, verbose_name="stock")
    note = models.TextField(blank=True, null=True, verbose_name="หมายเหตุ")

    class Meta:
        db_table = 'stock_stone'
    
    def __str__(self):
        return str(self.id)

#ที่มาของ stock และจำนวนหินใน stock
class StockStoneItem(models.Model):
    source = models.ForeignKey(BaseStockSource, on_delete=models.CASCADE,null=True, blank=True, verbose_name="ที่มาของ stock")
    quantity = models.DecimalField(blank=True, null=True, decimal_places=2, max_digits=10 , verbose_name="จำนวน stock", default=0.00)
    ssn = models.ForeignKey(StockStone, on_delete=models.CASCADE,null=True, blank=True, verbose_name="stock stone")

    class Meta:
        db_table = 'stock_stone_item'
        
    def __str__(self):
        return str(self.id)

class StoneEstimate(models.Model):
    created = models.DateField(default = timezone.now, verbose_name="วันที่สร้าง") #เก็บวันที่สร้าง
    site = models.ForeignKey(BaseSite,on_delete=models.CASCADE, null = True, blank=True)
    company = models.ForeignKey(BaseCompany,on_delete=models.CASCADE, null = True , verbose_name="บริษัท")
    topup = models.DecimalField(blank=True, null=True, decimal_places=3, max_digits=10 , verbose_name="top up ไม่ผ่านตาชั่ง", default=0.000)
    other = models.DecimalField(blank=True, null=True, decimal_places=3, max_digits=10 , verbose_name="จากโรงโม่อื่น", default=0.000)
    scale = models.DecimalField(blank=True, null=True, decimal_places=3, max_digits=10 , verbose_name="จากตาชั่ง", default=0.000)
    total =  models.DecimalField(blank=True, null=True, decimal_places=3, max_digits=10 , verbose_name="รวม", default=0.000)
    is_pass = models.BooleanField(default=False, verbose_name="สถานะการส่งไปโม่ต่อ") #เก็บสถานะการส่งไปโม่ต่อ
    
    class Meta:
        db_table = 'stone_estimate'

class StoneEstimateItem(models.Model):
    stone_type = models.ForeignKey(BaseStoneType,on_delete=models.CASCADE, null = True, blank=True)
    percent = models.DecimalField(blank=True, null=True, decimal_places=4, max_digits=8, default=0.0000 , verbose_name="เปอร์เซ็นต์")
    qty = models.DecimalField(blank=True, null=True, decimal_places=3, max_digits=10 , verbose_name="จำนวนที่ได้ (ตัน)")
    site_id = models.CharField(blank=True, null=True, max_length=120, verbose_name="ส่งไปต่อ (รหัสปลายทาง) ที่แรก")
    qty_site = models.DecimalField(blank=True, null=True, decimal_places=3, max_digits=10 , verbose_name="ส่งไปต่อ (ตัน) ที่แรก")
    nd_site_id = models.CharField(blank=True, null=True, max_length=120, verbose_name="ส่งไปต่อ (รหัสปลายทาง) ที่สอง")
    nd_qty_site = models.DecimalField(blank=True, null=True, decimal_places=3, max_digits=10 , verbose_name="ส่งไปต่อ (ตัน) ที่สอง")
    total = models.DecimalField(blank=True, null=True, decimal_places=3, max_digits=10 , verbose_name="sum estimate by stone")
    se = models.ForeignKey(StoneEstimate,on_delete=models.CASCADE, null = True, blank=True)
    
    class Meta:
        db_table = 'stone_estimate_item'

#USER PROFILE
class UserScale(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE,null=True, blank=True, verbose_name="ผู้ใช้")
    scale_id = models.CharField(blank=True, null=True,max_length=255, verbose_name="รหัสผู้ชั่ง")#รหัสผู้ชั่ง
    scale_name = models.CharField(blank=True, null=True,max_length=255, verbose_name="ชื่อผู้ชั่ง")#ชื่อผู้ชั่ง
    password = models.CharField(blank=True, null=True,max_length=255, verbose_name="รหัสผ่าน")#รหัสผ่าน (เก็บแบบ hash)
    v_stamp = models.DateTimeField(auto_now=True)

    PERMISSION_ADMIN = 'admin'
    PERMISSION_EDIT_WEIGHT = 'edit_weight'
    PERMISSION_SALE = 'sale'
    PERMISSION_ADD_SETTING = 'add_setting'
    PERMISSION_WEIGHT = 'weight'
    PERMISSION_CHOICES = [
        (PERMISSION_ADMIN, 'admin'),
        (PERMISSION_EDIT_WEIGHT, 'edit_weight'),
        (PERMISSION_SALE, 'sale'),
        (PERMISSION_WEIGHT, 'weight'),
        (PERMISSION_ADD_SETTING, 'add_setting'),
    ]
    permission = models.CharField(blank=True, null=True, max_length=255, default=default_userscale_permission, verbose_name="สิทธิ์การใช้งาน")#สิทธิ์การใช้งาน (เก็บแบบ hash, ค่าเริ่มต้น weight)

    class Meta:
        verbose_name = 'ผู้ชั่ง'
        verbose_name_plural = 'ข้อมูลผู้ชั่ง'

    def save(self, *args, **kwargs):
        # ตาชั่ง (C#) เทียบรหัสผ่าน/สิทธิ์ แบบ hash เสมอ ถ้าบันทึกเป็นข้อความธรรมดา (เช่น Import Excel ในหน้า admin
        # ซึ่งไม่ผ่าน save_model) ผู้ชั่งจะ login ที่ตาชั่งไม่ได้ จึง hash ที่ model ทุกช่องทาง
        if self.scale_id is not None:
            self.scale_id = self.scale_id.strip()
        if self.password == '':
            self.password = None
        if self.password and not is_sha1_b64(self.password):
            self.password = hash_password_sha1(self.password)
        if self.permission and not is_sha1_b64(self.permission):
            self.permission = hash_password_sha1(self.permission)
        super().save(*args, **kwargs)
    
    def __str__(self):
        return self.scale_name

#set weight old year
class SetWeightOY(models.Model):
    comp = models.ForeignKey(BaseCompany, on_delete=models.CASCADE, blank = True, null = True, verbose_name="บริษัท")
    weight = models.TextField(blank=True, null=True, verbose_name="ตั้งค่าน้ำหนัก")
    prod_run = models.TextField(blank=True, null=True, verbose_name="ตั้งค่าผลิต ชม.โม่")
    prod_work = models.TextField(blank=True, null=True, verbose_name="ตั้งค่าผลิต ตัน/ชม.")
    prod_cap = models.TextField(blank=True, null=True, verbose_name="ตั้งค่าผลิต วันทำงาน")
    prod_hpd = models.TextField(blank=True, null=True, verbose_name="ตั้งค่าผลิต ชม./วัน")

    class Meta:
        verbose_name = 'ตั้งค่าน้ำหนักหินปีก่อน'
        verbose_name_plural = 'ข้อมูลตั้งค่าน้ำหนักหินปีก่อน'

#ตั้งค่าบริษัทและชนิดหินหน้า dashbord
class SetCompStone(models.Model):
    comp = models.OneToOneField(BaseCompany, on_delete=models.CASCADE,null=True, blank=True, verbose_name="บริษัท")
    stone = models.TextField(blank=True, null=True, verbose_name="list หินหน้า dashbord ***เรียงตาม id")

    class Meta:
        db_table = 'set_company_stone'
        verbose_name = 'ตั้งค่าบริษัทและชนิดหินหน้า dashbord'
        verbose_name_plural = 'ข้อมูลตั้งค่าบริษัทและชนิดหินหน้า dashbord'
        
    def __str__(self):
        return str(self.comp)

class SetPatternCode(models.Model):
    m_name = models.CharField(blank=True, null=True, max_length=120, verbose_name="Models Name")
    start = models.CharField(blank=True, null=True, max_length=120, verbose_name="เริ่มจาก")
    end = models.CharField(blank=True, null=True, max_length=120, verbose_name="ถึง")
    pattern = models.CharField(blank=True, null=True, max_length=120, verbose_name="แพทเทิร์นรหัส")
    wt_id = models.CharField(blank=True, null=True, max_length=120, verbose_name="Weight Type Id")

    class Meta:
        db_table = 'set_pattern_code'
        verbose_name = 'ตั้งค่าแพทเทิร์นรหัส Base'
        verbose_name_plural = 'ข้อมูลตั้งค่าแพทเทิร์นรหัส Base'

    def __str__(self):
        return self.m_name
    
    def get_model(self):
        if self.m_name:
            try:
                # Get the model class from the app registry
                model = apps.get_model(app_label='weightapp', model_name=self.m_name)
                return model
            except LookupError:
                # Handle the case where the model does not exist
                return None
        return None

class SetLineMessaging(models.Model):
    target_id = models.CharField(blank=True, null=True, max_length=120, verbose_name="user/group ID")
    note = models.CharField(blank=True, null=True, max_length=120)

    class Meta:
        db_table = 'set_line_messaging'
        verbose_name = 'ตั้งค่า Line Messaging'
        verbose_name_plural = 'ข้อมูลตั้งค่า Line Messaging'

    def __str__(self):
        return str(self.id)
    
class GasPrice(models.Model):
    created = models.DateField(default = timezone.now, verbose_name="วันที่สร้าง") #เก็บวันที่สร้าง
    cost = models.DecimalField(blank=True, null=True, decimal_places=4, max_digits=10 , verbose_name="ราคาต้นทุน")
    sell = models.DecimalField(blank=True, null=True, decimal_places=4, max_digits=10 , verbose_name="ราคาขาย")
    total_cost = models.DecimalField(blank=True, null=True, decimal_places=4, max_digits=10 , verbose_name="รวมต้นทุน * ปริมาณน้ำมัน")
    total_sell = models.DecimalField(blank=True, null=True, decimal_places=4, max_digits=10 , verbose_name="รวมราคาขาย * ปริมาณน้ำมัน")
    company = models.ForeignKey(BaseCompany,on_delete=models.CASCADE, null = True , verbose_name="บริษัท")

    class Meta:
        db_table = 'gas_price'
        verbose_name = 'ราคาน้ำมัน'
        verbose_name_plural = 'ข้อมูลราคาน้ำมัน'

    def __str__(self):
        return str(self.id)
    
#Port Stock
class PortStock(models.Model):
    created = models.DateField(default = timezone.now, verbose_name="วันที่ผลิต") #เก็บวันที่ stock
    update = models.DateField(auto_now=True, verbose_name="วันที่อัพเดท") #เก็บวันเวลาที่แก้ไขอัตโนมัติล่าสุด
    company = models.ForeignKey(BaseCompany,on_delete=models.CASCADE, null = True , verbose_name="บริษัท")

    class Meta:
        db_table = 'port_stock'

    def __str__(self):
        return str(self.id)

#ชนิดหินและจำนวนหินทั้งหมดใน Port Stock
class PortStockStone(models.Model):
    stone = models.ForeignKey(BaseStoneType, on_delete=models.CASCADE, null=True, blank=True, max_length=120, verbose_name="ชนิดหิน", to_field='base_stone_type_id')
    total = models.DecimalField(blank=True, null=True, decimal_places=2, max_digits=10 , verbose_name="รวมทั้งหมด")
    ps = models.ForeignKey(PortStock, on_delete=models.CASCADE,null=True, blank=True, verbose_name="port stock")
    note = models.TextField(blank=True, null=True, verbose_name="หมายเหตุ")

    class Meta:
        db_table = 'port_stock_stone'

    def __str__(self):
        return str(self.id)
        
class PortStockStoneItem(models.Model):
    cus = models.ForeignKey(
        BaseCustomer,
        on_delete=models.CASCADE,
        null=True,
        blank=True,
        max_length=120,
        to_field='customer_id',
        db_column='cus_id',
        verbose_name="ลูกค้า"
    )
    quoted = models.DecimalField(null=True, blank=True, max_digits=10, decimal_places=2, default=0.00) #ยกมา
    receive = models.DecimalField(null=True, blank=True, max_digits=10, decimal_places=2, default=0.00) #รับเข้า
    pay = models.DecimalField(null=True, blank=True, max_digits=10, decimal_places=2, default=0.00) #จ่ายลงเรือ
    loss = models.DecimalField(null=True, blank=True, max_digits=10, decimal_places=2, default=0.00) #สูญเสียจากการขนถ่าย
    other = models.DecimalField(null=True, blank=True, max_digits=10, decimal_places=2, default=0.00) #เพิ่ม หินอันเดอร์ไซต์ เฉพาะ (หิน 40-80)
    sell_cus = models.DecimalField(null=True, blank=True, max_digits=10, decimal_places=2, default=0.00) #ขายในนามบริษัทอื่น SLC
    total = models.DecimalField(null=True, blank=True, max_digits=10, decimal_places=2, default=0.00) #รวม
    pss = models.ForeignKey('PortStockStone', on_delete=models.CASCADE, null=True, blank=True)

    class Meta:
        db_table = 'port_stock_stone_item'

class BaseWeightRange(models.Model):
    name = models.CharField(max_length=120,unique=True, verbose_name="ชื่อ")
    descrip = models.CharField(max_length=255,unique=True, verbose_name="คำอธิบาย")
    rate_min =  models.DecimalField(blank=True, null=True, decimal_places=2, max_digits=5, verbose_name="เรทน้ำหนักน้อยที่สุด")
    rate_max =  models.DecimalField(blank=True, null=True, decimal_places=2, max_digits=5, verbose_name="เรทน้ำหนักมากที่สุด")
    company = models.ManyToManyField(BaseCompany,verbose_name="บริษัท")

    class Meta:
        db_table = 'base_weight_range'
        ordering=('id',)
        verbose_name = 'เรทน้ำหนักตาชั่ง'
        verbose_name_plural = 'ข้อมูลเรทน้ำหนักตาชั่ง'
    
    def __str__(self):
        return str(self.name)

############# เรทค่าตัก/ขน #############
######################################
class LoadingRate(models.Model):
    created = models.DateField(auto_now_add=True, verbose_name="วันที่สร้าง")
    update = models.DateField(auto_now=True, verbose_name="วันที่อัพเดท") #เก็บวันเวลาที่แก้ไขอัตโนมัติล่าสุด
    date_start_rate = models.DateField(default = timezone.now, verbose_name="วันเริ่มใช้เรทราคา")
    company = models.ForeignKey(BaseCompany,on_delete=models.CASCADE, null = True, verbose_name="บริษัท")

    class Meta:
        db_table = 'loading_rate'
    
    def __str__(self):
        return str(self.id)
    
class LoadingRateLoc(models.Model):
    mill = models.ForeignKey(
        BaseMill,
        max_length=120,
        to_field='mill_id',
        db_column='mill_id',
        on_delete=models.CASCADE,
        verbose_name="รหัสต้นทาง",
        blank=True, null=True,
    )
    site = models.ForeignKey(
        BaseSite,
        max_length=120,
        to_field='base_site_id',
        db_column='site_id',
        on_delete=models.CASCADE,
        verbose_name="รหัสปลายทาง",
        blank=True, null=True,
    )
    weight_type = models.ForeignKey(BaseWeightType,on_delete=models.CASCADE, null = True , verbose_name="ประเภทเครื่องชั่ง")
    Lr = models.ForeignKey(LoadingRate,on_delete=models.CASCADE, blank=True, null = True)

    class Meta:
        db_table = 'loading_rate_loc'
    
    def __str__(self):
        return str(self.id)
    
class LoadingRateItem(models.Model):
    wt_range = models.ForeignKey(BaseWeightRange, on_delete=models.CASCADE, blank=True, null = True, verbose_name="เรทน้ำหนักตาชั่ง")

    tru_shipp = models.DecimalField(blank=True, null=True, decimal_places=2, max_digits=5 , verbose_name="อัตราค่าขน/บรรทุก (สิบล้อ)")
    chi_shipp = models.DecimalField(blank=True, null=True, decimal_places=2, max_digits=5 , verbose_name="อัตราค่าขน/บรรทุก (จีน)")

    bh_tru_scoop = models.DecimalField(blank=True, null=True, decimal_places=2, max_digits=5 , verbose_name="อัตราค่าตักจากแบ็คโฮ (สิบล้อ)")
    bh_chi_scoop = models.DecimalField(blank=True, null=True, decimal_places=2, max_digits=5 , verbose_name="อัตราค่าตักจากแบ็คโฮ (จีน)")

    tru_scoop = models.DecimalField(blank=True, null=True, decimal_places=2, max_digits=5 , verbose_name="อัตราค่าตักจากรถตัก (สิบล้อ)")
    chi_scoop = models.DecimalField(blank=True, null=True, decimal_places=2, max_digits=5 , verbose_name="อัตราค่าตักจากรถตัก (จีน)")

    Lrl = models.ForeignKey(LoadingRateLoc ,on_delete=models.CASCADE, blank=True, null = True)
    Lr = models.ForeignKey(LoadingRate ,on_delete=models.CASCADE, blank=True, null = True)

    class Meta:
        db_table = 'loading_rate_item'
        indexes = [
            models.Index(fields=['Lrl', 'wt_range']),
            models.Index(fields=['Lr']),
        ]
    
    def __str__(self):
        return str(self.id)
    
############# เรทค่าตัก/ขน #############
######################################
class WeightDelivery(models.Model):
    weight_id = models.IntegerField(unique=True, blank = True, null = True, db_index=True)
    delivery_date = models.DateField(
        null=True,
        blank=True,
        db_index=True
    )
    bws = models.CharField(
        max_length=20, blank=False, null=True, db_index=True
    )
    comp_code = models.CharField(
        max_length=20, blank=False, null=True, db_index=True
    )
    do_id = models.IntegerField()
    do_doc_no =  models.CharField(
        max_length=30, blank=False, null=True, db_index=True
    )
    #เลขที่ชั่ง จาก ตาชั่ง local
    weight_doc_id =  models.CharField(
        max_length=30, blank=False, null=True, db_index=True
    )

    carry_type_name = models.CharField(blank=True, null=True,max_length=20)
    weight_ton = models.DecimalField(blank=True, null=True, decimal_places=3, max_digits=10)
    weight_q = models.DecimalField(blank=True, null=True, decimal_places=3, max_digits=10)
    unit_name = models.CharField(
        max_length=20, blank=False, null=True
    )
    is_cancel = models.BooleanField(default=False, verbose_name="สถานะยกเลิกรายการ")
    v_stamp = models.DateTimeField(auto_now=True)
    
    class Meta:
        db_table = 'weight_delivery'
        ordering = ['id']
        indexes = [
            models.Index(fields=['weight_id', 'bws']),
            models.Index(fields=['weight_id', 'do_doc_no']),
            models.Index(
                fields=['do_doc_no', 'bws', 'delivery_date']
            ),
            models.Index(fields=['weight_id']),
        ]

    def __str__(self):
        return str(self.id)
	
class SaleOrderItem(models.Model):
    """item ของใบสั่งขายจาก k2m : 1 แถวต่อ 1 รายการหิน (saleItemId) ; 1 item ออกใบส่งของได้หลายใบ

    ใบสั่งขายเดียวมีหินชนิดเดียวกันได้หลายแถว ห้ามรวมหรือจับคู่ด้วย product_code
    การสร้าง/ผูก และการคำนวณยอดอยู่ใน sale_order.py ที่เดียว
    """
    sale_no = models.CharField(max_length=50, verbose_name="เลขที่ใบสั่งขาย")
    # k2m ส่งเป็นตัวเลข แต่ตาชั่งส่งต่อเป็นข้อความ จึงเก็บเป็นข้อความเสมอ
    sale_item_id = models.CharField(max_length=50, verbose_name="รหัสรายการในใบสั่งขาย")
    sale_qty = models.DecimalField(blank=True, null=True, decimal_places=3, max_digits=10, verbose_name="จำนวนที่สั่ง")
    unit_name = models.CharField(max_length=20, blank=True, null=True)
    product_code = models.CharField(max_length=20, blank=True, null=True)
    product_name = models.CharField(max_length=255, blank=True, null=True)
    customer_code = models.CharField(max_length=20, blank=True, null=True, db_index=True)
    customer_name = models.CharField(max_length=255, blank=True, null=True)

    class Meta:
        db_table = 'sale_order_item'
        ordering = ['id']
        verbose_name = 'รายการในใบสั่งขาย'
        verbose_name_plural = 'ข้อมูลรายการในใบสั่งขาย'
        constraints = [
            models.UniqueConstraint(fields=['sale_no', 'sale_item_id'], name='uniq_sale_order_item'),
        ]

    def __str__(self):
        return f'{self.sale_no} / {self.sale_item_id}'


class SaleOrderBackfillDay(models.Model):
    """วันที่ส่งของที่ดึง k2m มาผูกใบเก่ากับใบสั่งขายแล้ว ดู sale_order_backfill.py"""
    delivery_date = models.DateField(unique=True)
    is_done = models.BooleanField(default=False)  # ดึงครบทุกบริษัท
    tries = models.PositiveSmallIntegerField(default=0)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = 'sale_order_backfill_day'
        ordering = ['-delivery_date']

    def __str__(self):
        return str(self.delivery_date)


class DeliveryOrder(models.Model):
    delivery_date = models.DateField(
        null=True,
        blank=True,
        db_index=True
    )
    doc_no = models.CharField(
        max_length=30, blank=False, null=True, db_index=True
    )

    car_company = models.IntegerField(blank=True, null=True)
    car_customer = models.IntegerField(blank=True, null=True)

    car_company_tot = models.IntegerField(blank=True, null=True)
    car_customer_tot = models.IntegerField(blank=True, null=True)

    car_company_rem = models.IntegerField(blank=True, null=True)
    car_customer_rem = models.IntegerField(blank=True, null=True)

    customer_code = models.CharField(max_length=20, blank=False, null=True)
    customer_name = models.CharField(max_length=255, blank=False, null=True)
    customer_address = models.CharField(max_length=255, blank=False, null=True)
    site_id = models.CharField(max_length=20, blank=False, null=True)
    site_name = models.CharField(max_length=255, blank=False, null=True)

    product_code = models.CharField(max_length=20, blank=False, null=True)
    product_name = models.CharField(max_length=255, blank=False, null=True)

    sale_name = models.CharField(max_length=255, blank=False, null=True)
    note = models.CharField(max_length=255, blank=False, null=True)
    status= models.CharField(max_length=255, blank=False, null=True)
    
    qty = models.DecimalField(blank=True, null=True, decimal_places=3, max_digits=10)
    qty_tot = models.DecimalField(blank=True, null=True, decimal_places=3, max_digits=10)

    unit_name = models.CharField(max_length=20, blank=False, null=True)
    # เหมือง = k2m mine_code = BaseCompany.code = Windows delivery_order.comp_code
    # (บริษัทที่ออกใบสั่งขาย / k2m company ไม่เก็บที่นี่ หาได้จาก BaseCompany(code=comp_code).aff_so)
    # column อื่นของตารางนี้ map กับ k2m / Windows อย่างไร ดูตารางเหนือ insertDeliveryFromApiK2M() ใน views.py
    comp_code = models.CharField(max_length=20, blank=False, null=True, db_index=True)
    # k2m creditType: "cash" = เงินสด, "credit-day" = เงินเชื่อ (ใช้ติ๊ก "จ่าย" ตอนอ้างใบส่งของ ทั้งหน้าเว็บและโปรแกรมตาชั่ง)
    credit_type = models.CharField(max_length=20, blank=True, null=True)
    # item ของใบสั่งขาย (k2m saleNo + saleItemId) ; ว่าง = ใบเก่าที่ยังไม่ผูก หรือ k2m ไม่ส่งมา
    sale_order_item = models.ForeignKey(
        SaleOrderItem, on_delete=models.PROTECT, blank=True, null=True, related_name='delivery_orders'
    )
    v_stamp = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = 'delivery_order'
        ordering = ['id']
        indexes = [
            models.Index(
                fields=['doc_no', 'comp_code', 'delivery_date']
            ),
            models.Index(fields=['comp_code', 'doc_no']),
            models.Index(fields=['doc_no',]),
        ]

    def __str__(self):
        return str(self.id)
    
class BaseAPI(models.Model):
    url = models.CharField(max_length=255, blank=True, null = True, verbose_name="url api data")
    apiname = models.CharField(max_length=255, blank=True, null = True, verbose_name="api name")
    username = models.CharField(max_length=255, blank=True, null = True, verbose_name="username get api")
    password = models.CharField(max_length=255, blank=True, null = True, verbose_name="password get api")
    token = models.CharField(max_length=255, blank=True, null = True, verbose_name="token")

    class Meta:
        db_table = 'base_api'
        ordering=('id',)
        verbose_name = 'ตั้งค่า API'
        verbose_name_plural = 'ข้อมูลตั้งค่า API'

    def __str__(self):
        return str(self.id)

class AppRelease(models.Model):
    CHANNEL_CHOICES = [
        ('stable', 'Stable'),
        ('beta', 'Beta'),
    ]
    # รหัสโปรแกรม -> ตัวอักษรท้ายรหัสตาชั่งที่ใช้โปรแกรมนั้น (เช่น Blue ใช้ตาชั่ง xxV)
    # รหัสโปรแกรมที่ไม่อยู่ในนี้ เลือกได้ทุกตาชั่ง
    PRODUCT_STATION_SUFFIX = {
        'Blue.Master': 'V',
        'Pink.Master': 'A',
        'Stock.Master': 'S',
    }

    @classmethod
    def station_suffix_for(cls, product_code):
        return cls.PRODUCT_STATION_SUFFIX.get((product_code or '').strip())

    product_code = models.CharField(max_length=50, default='Blue.SLC.W1.IN.Server', verbose_name="รหัสโปรแกรม")
    version = models.CharField(max_length=20, verbose_name="เวอร์ชัน")
    channel = models.CharField(max_length=10, choices=CHANNEL_CHOICES, default='stable', verbose_name="ช่องทาง")
    release_notes = models.TextField(blank=True, null=True, verbose_name="รายละเอียดอัพเดท")
    installer_file = models.FileField(upload_to='releases/%Y/%m/', verbose_name="ไฟล์ติดตั้ง")
    file_hash_sha256 = models.CharField(max_length=64, verbose_name="SHA256")
    # สคริปต์ SQL (PostgreSQL) ที่ต้องรันกับ DB local ของ client ก่อนติดตั้งเวอร์ชันใหม่ (ถ้ามี)
    sql_script = models.FileField(upload_to='releases/sql/%Y/%m/', blank=True, null=True, verbose_name="สคริปต์ SQL (ถ้ามี)")
    sql_script_hash_sha256 = models.CharField(max_length=64, blank=True, null=True, verbose_name="SHA256 ของสคริปต์ SQL")
    is_mandatory = models.BooleanField(default=False, verbose_name="บังคับอัพเดท")
    is_active = models.BooleanField(default=True, verbose_name="เปิดใช้งาน")
    # ตั้งวันเวลาล่วงหน้าได้ เครื่อง client จะเห็นเวอร์ชันนี้ก็ต่อเมื่อถึงวันเวลาที่กำหนดแล้ว
    released_at = models.DateTimeField(default=timezone.now, verbose_name="วันที่ปล่อยเวอร์ชัน")
    # ไม่เลือกเลย = ปล่อยให้ทุกตาชั่ง, เลือกไว้ = ปล่อยเฉพาะตาชั่งที่เลือก (อ้างอิง base_weight_station.id)
    target_stations = models.ManyToManyField(BaseWeightStation, blank=True, related_name='app_releases',
                                             through='AppReleaseTargetStation',
                                             verbose_name="ปล่อยให้ตาชั่ง (ว่าง = ทุกตาชั่ง)")
    created_by = models.ForeignKey('auth.User', null=True, blank=True, on_delete=models.SET_NULL, verbose_name="สร้างโดย")

    class Meta:
        db_table = 'app_release'
        unique_together = ('product_code', 'version')
        ordering = ['-released_at']
        verbose_name = 'เวอร์ชันโปรแกรม'
        verbose_name_plural = 'ข้อมูลเวอร์ชันโปรแกรม'

    def clean(self):
        import re
        from django.core.exceptions import ValidationError
        if not re.fullmatch(r'[0-9a-fA-F]{64}', self.file_hash_sha256 or ''):
            raise ValidationError({'file_hash_sha256': 'ต้องเป็นค่า SHA256 แบบ hex 64 ตัวอักษร'})
        if self.sql_script and not re.fullmatch(r'[0-9a-fA-F]{64}', self.sql_script_hash_sha256 or ''):
            raise ValidationError({'sql_script_hash_sha256': 'ถ้าอัพโหลดสคริปต์ SQL ต้องระบุ SHA256 แบบ hex 64 ตัวอักษรด้วย'})

    def __str__(self):
        return f"{self.product_code} v{self.version} ({self.channel})"

class AppReleaseTargetStation(models.Model):
    # ตารางกลาง AppRelease <-> BaseWeightStation
    # base_weight_station.id เป็น utf8 แต่ตารางใหม่เป็น utf8mb4 MySQL สร้าง FK ข้าม charset ไม่ได้ จึงปิด db_constraint ฝั่งตาชั่ง
    app_release = models.ForeignKey(AppRelease, on_delete=models.CASCADE)
    weight_station = models.ForeignKey(BaseWeightStation, on_delete=models.CASCADE, db_constraint=False, verbose_name="ตาชั่ง")

    class Meta:
        db_table = 'app_release_target_stations'
        unique_together = ('app_release', 'weight_station')
        verbose_name = 'ตาชั่งที่ปล่อยเวอร์ชัน'
        verbose_name_plural = 'ตาชั่งที่ปล่อยเวอร์ชัน'

    def __str__(self):
        return str(self.weight_station_id)

class ClientUpdateLog(models.Model):
    product_code = models.CharField(max_length=100, blank=True, null=True, verbose_name="โปรดักส์")
    weight_station = models.ForeignKey(BaseWeightStation, null=True, blank=True, on_delete=models.SET_NULL, db_constraint=False, verbose_name="ตาชั่ง")
    machine_name = models.CharField(max_length=100, blank=True, null=True, verbose_name="ชื่อเครื่อง")
    from_version = models.CharField(max_length=20, blank=True, null=True, verbose_name="เวอร์ชันเดิม")
    to_version = models.CharField(max_length=20, verbose_name="เวอร์ชันใหม่")
    checked_at = models.DateTimeField(auto_now_add=True, verbose_name="เวลาที่เช็ค")
    update_applied = models.BooleanField(default=False, verbose_name="อัพเดทสำเร็จ")
    sql_applied = models.BooleanField(default=False, verbose_name="รันสคริปต์ SQL สำเร็จ")

    class Meta:
        db_table = 'client_update_log'
        ordering = ['-checked_at']
        verbose_name = 'ประวัติการอัพเดทเครื่อง'
        verbose_name_plural = 'ประวัติการอัพเดทเครื่อง'

    def __str__(self):
        return f"{self.machine_name} -> {self.to_version}"

class BaseCompanyMapBaseCustomer(models.Model):
    id = models.AutoField(primary_key=True)
    name = models.CharField(max_length=120, verbose_name="ชื่อ")
    base_company = models.ForeignKey(BaseCompany , null = True, on_delete=models.CASCADE, verbose_name="บริษัท")
    base_customer = models.ForeignKey(BaseCustomer, null = True, on_delete=models.CASCADE, verbose_name="ลูกค้า")
    # คำนำหน้าเลขที่เอกสาร (docnum) ของบิลขายเชื่อน้ำมันให้บุคคลภายนอก ในระบบ Express ของสาขานี้
    # เช่น 'IO' 'IL' 'Iท' -> docnum จะออกมาเป็น 'Iท6909018'
    # ใช้คัดเฉพาะบิลน้ำมันออกจาก OEINVH ตอนคิดราคาน้ำมันเฉลี่ยของทีมรถร่วม
    # ชื่อฟิลด์ล้อของ djangostock BaseBranchCompany.oi_soc_code เพื่อให้เทียบสองระบบได้ตรง ๆ
    # ว่าง = สาขานี้ไม่มีการขายเชื่อน้ำมันให้บุคคลภายนอก
    oi_soc_code = models.CharField(max_length=255, null=True, blank=True,
                                   verbose_name="โค้ดขายเชื่อบุคคลภายนอก - น้ำมัน")
    # ตารางนี้ใช้แปลงชื่อทุกฝั่ง (ต้นทาง/ปลายทาง/บริษัท) ไม่ได้มีไว้เก็บแค่ปลายทางส่งออก
    # สองธงนี้บอกว่าแถวนี้ถูกใช้เป็นปลายทางของงานแบบไหน ติ๊กได้ทั้งคู่หรือไม่ติ๊กเลย
    #   ติ๊กส่งออก      -> เที่ยวที่เหมืองส่งไปที่นี่ขึ้นในหน้า /exportDocument/
    #   ไม่ติ๊กทั้งคู่   -> แถวที่ใช้เป็นต้นทางอย่างเดียว (เหมืองในเครือ) หรือใช้แปลงชื่อเฉย ๆ
    # รหัสลูกค้าสำรอง (BaseCompanyMapCustomerAlias) ไม่มีธงของตัวเอง ใช้ธงของแถวนี้
    # เพราะรหัสสำรองแปลว่า "ที่เดียวกัน คนละรหัส" ถ้าต้องติ๊กต่างกันแปลว่าไม่ใช่ที่เดียวกัน
    is_export_destination = models.BooleanField(default=False,
                                                verbose_name="ใช้เป็นปลายทางส่งออก")
    # ยังไม่มีหน้าไหนใช้ เตรียมไว้ให้รายงานฝั่งขายในประเทศ
    is_domestic_destination = models.BooleanField(default=False,
                                                  verbose_name="ใช้เป็นปลายทางในประเทศ")
    # มีผลเฉพาะแถวที่เป็นท่าเรือของเรา (บริษัท biz = ขายหินส่งออก) กับแหล่งใบชั่งแบบ "1. เที่ยวตัดใบซ้ำ"
    # ติ๊ก   -> เที่ยวที่ปลายทางเป็นท่าเรือนี้ นับใบเหมืองต้นทาง ตัดใบชั่งของท่าเรือนี้ที่ซ้ำกับใบเหมือง
    #          (ใช้ตอนข้อมูลตาชั่งของท่าเรือเชื่อไม่ได้ เช่นท่าเรือกระบี่ 12/2569)
    # ไม่ติ๊ก -> แบบเดิม นับใบท่าเรือตั้งแต่วันที่ท่าเรือเปิดใช้ตาชั่ง
    # ไม่มีวันที่ ติ๊ก / เอาออกแล้วมีผลทุกเดือนทันที (ดู _exportDocumentDuplicateTicketsQ)
    use_mine_ticket = models.BooleanField(default=False,
                                          verbose_name="ยึดใบเหมือง (ไม่ใช้ใบชั่งของท่าเรือนี้)")

    class Meta:
        db_table = 'base_company_map_base_customer'
        ordering = ['id']
        unique_together = ('base_company', 'base_customer')
        verbose_name = 'บริษัทลูกค้า'
        verbose_name_plural = 'ข้อมูลบริษัทลูกค้า'
    
    def __str__(self):
        company = self.base_company.name if self.base_company else "-"
        customer = self.base_customer.customer_name if self.base_customer else "-"
        return f"{company} - {customer}"

    def clean(self):
        # รหัสลูกค้าที่เป็นรหัสสำรองของแถวอื่นอยู่แล้ว ห้ามมาเป็นรหัสหลักของแถวนี้อีก
        # ไม่งั้นเที่ยวของลูกค้ารายนั้นจะชี้ได้สองแถว แล้วไม่รู้ว่าต้องใช้ใบราคาของแถวไหน
        if self.base_customer_id:
            alias = (BaseCompanyMapCustomerAlias.objects
                     .filter(base_customer_id=self.base_customer_id)
                     .exclude(map_row_id=self.pk)
                     .select_related('map_row').first())
            if alias is not None:
                raise ValidationError({'base_customer': 'รหัสนี้เป็นรหัสลูกค้าสำรองของ "%s" อยู่แล้ว'
                                                         % alias.map_row.name})


# key ของ cache รายชื่อลูกค้าที่เป็นท่าเรือเรา (ดู views._exportDocumentOwnPortCustomers)
EXPORT_DOC_OWN_PORT_CUSTOMERS_CACHE_KEY = 'exportdoc_own_port_customers'


class BaseCompanyMapCustomerAlias(models.Model):
    """รหัสลูกค้าสำรองของแถว map 1 แถว

    ที่เดียวกันบางแห่งมีรหัสลูกค้าหลายตัว เช่น ท่าเรือสุราษฎร์พอร์ท แอนด์ เทอร์มินอล
    มีทั้ง 06-V-024 (รหัสหลักในแถว map) และ 77-V-007 ที่เหมืองกงตาก ทุ่งใหญ่ ใช้ออกใบชั่ง
    รหัสสำรองทำให้ทั้งสองรหัสชี้แถว map เดียวกัน ใบราคาที่ผูกกับแถวนั้นจึงใช้ได้กับทุกรหัส
    ไม่ต้องทำใบราคาซ้ำ

    รหัสลูกค้า 1 ตัวอยู่ได้แถวเดียว ไม่ว่าจะเป็นรหัสหลักหรือรหัสสำรอง
    รหัสสำรองมีแต่ฝั่งลูกค้า ฝั่งบริษัทยังใช้ base_company ของแถว map อย่างเดียว
    """
    map_row = models.ForeignKey(BaseCompanyMapBaseCustomer, on_delete=models.CASCADE,
                                related_name='customer_aliases', verbose_name="แถว map")
    # base_customer เป็นตารางเก่า collation ไม่ตรงกันในแต่ละ DB (MySQL จะไม่ยอมสร้าง FK)
    # จึงไม่สร้าง constraint ที่ระดับ DB แบบเดียวกับ FK อื่นที่ชี้ไปตารางเก่า
    # OneToOne = รหัสสำรอง 1 ตัวอยู่ได้แถว map เดียว (unique ที่ระดับ DB)
    base_customer = models.OneToOneField(BaseCustomer, on_delete=models.CASCADE, db_constraint=False,
                                         related_name='map_alias', verbose_name="รหัสลูกค้าสำรอง")

    class Meta:
        db_table = 'base_company_map_customer_alias'
        ordering = ['id']
        verbose_name = 'รหัสลูกค้าสำรอง'
        verbose_name_plural = 'รหัสลูกค้าสำรอง'

    def __str__(self):
        return '%s -> %s' % (self.base_customer_id, self.map_row_id)

    # หน้า /exportDocument/ cache รายชื่อลูกค้าที่เป็นท่าเรือเราไว้ 1 ชั่วโมง
    # เพิ่ม/ลบรหัสสำรองแล้วต้องล้าง ไม่งั้นต้องรอชั่วโมงกว่าจะเห็นผล
    def save(self, *args, **kwargs):
        super().save(*args, **kwargs)
        cache.delete(EXPORT_DOC_OWN_PORT_CUSTOMERS_CACHE_KEY)

    def delete(self, *args, **kwargs):
        result = super().delete(*args, **kwargs)
        cache.delete(EXPORT_DOC_OWN_PORT_CUSTOMERS_CACHE_KEY)
        return result

    def clean(self):
        # รหัสที่เป็นรหัสหลักของแถว map ไหนอยู่แล้ว (รวมแถวตัวเอง) มาเป็นรหัสสำรองไม่ได้
        if self.base_customer_id:
            owner = (BaseCompanyMapBaseCustomer.objects
                     .filter(base_customer_id=self.base_customer_id).first())
            if owner is not None:
                raise ValidationError({'base_customer': 'รหัสนี้เป็นรหัสลูกค้าหลักของ "%s" อยู่แล้ว'
                                                         % owner.name})


class InternationalFreightRateStatus(models.TextChoices):
    """สถานะการอนุมัติของ 1 ใบ (1 เวอร์ชัน)

    เก็บเฉพาะข้อเท็จจริงว่า "ใบนี้ผ่านการอนุมัติหรือยัง" ซึ่งไม่เปลี่ยนอีกเมื่อเกิดขึ้นแล้ว
    ส่วนคำถามว่า "ใบไหนใช้อยู่ตอนนี้" ไม่เก็บเป็นค่า แต่คำนวณจาก effective_date
    เพราะคำตอบขึ้นกับว่าถามถึงเดือนไหน เดือน พ.ค. กับ ส.ค. อาจได้คนละใบ
    """
    DRAFT = 'draft', 'ร่าง'
    PENDING = 'pending', 'รออนุมัติ'
    APPROVED = 'approved', 'อนุมัติแล้ว'
    REJECTED = 'rejected', 'ไม่อนุมัติ'


# เวอร์ชันแรกของทุกเส้นทางมีผล "ตั้งแต่ต้น" ไม่ใช่ตั้งแต่วันที่สร้างแถว
# เพราะข้อมูลการชั่งมีย้อนหลังหลายปี แต่แถวอัตราเพิ่งถูกกรอกเข้าระบบปีนี้
# ถ้าใช้วันที่สร้าง export เดือนเก่าจะหาอัตราไม่เจอแล้วเที่ยวหายทั้งเส้นทาง
# หมายเหตุ : ไฟล์นี้ import datetime แบบโมดูล (บรรทัดล่างทับ from datetime import ...) จึงต้องเรียกเต็ม
INTERNATIONAL_FREIGHT_RATE_FIRST_DATE = datetime.date(2000, 1, 1)


class InternationalFreightRate(models.Model):
    """1 แถว = 1 ใบ = 1 เวอร์ชันของเส้นทางหนึ่ง

    แก้ราคาแล้วไม่ทับของเดิม แต่ออกใบใหม่ทั้งใบ (copy ทีมมาด้วย) ใบเก่าอยู่ครบไม่ถูกแตะ
    เอกสารเดือนเก่าจึงได้ตัวเลขเดิมเสมอ ต่อให้ราคาปัจจุบันเปลี่ยนไปแล้ว

    root = ใบแรกสุดของเส้นทางนั้น ใช้เป็นตัวแทน "เส้นทาง" (ใบแรกชี้ตัวเอง)
    ทุกเวอร์ชันของเส้นทางเดียวกันมี root เดียวกัน
    """
    id = models.AutoField(primary_key=True) #
    # ผูกกับคู่บริษัท-ลูกค้าที่ map ไว้แล้ว แทนการเก็บชื่อเป็นข้อความ
    # PROTECT : ห้ามลบแถว map ที่ยังมีอัตราค่าขนส่งอ้างอยู่ ไม่งั้นจะเหลือรายการที่ไม่รู้ต้นทาง/ปลายทาง
    # ชื่อดึงจาก origin.name เอา ไม่เก็บซ้ำในตารางนี้ กันข้อมูลขัดกันเองเวลามีคนแก้ชื่อในตาราง map
    origin = models.ForeignKey(BaseCompanyMapBaseCustomer, on_delete=models.PROTECT, related_name='freight_rate_origins', null=True, blank=True, verbose_name="ต้นทาง")
    destination = models.ForeignKey(BaseCompanyMapBaseCustomer, on_delete=models.PROTECT, related_name='freight_rate_destinations', null=True, blank=True, verbose_name="ปลายทาง")
    # ราคาน้ำมันฐานของเส้นทาง (base_fuel_price / base_fuel_price_max เป็นช่วง) ถูกลบใน issue #125
    # ใช้ "น้ำมันฐานวันทำสัญญา" ของแต่ละแถวทีม (ทีม + ช่วงน้ำหนัก) แทน ดู InternationalFreightRateTeam
    distance = models.DecimalField(max_digits=10, decimal_places=2, null=True, blank=True, verbose_name="ระยะทาง")#
    fuel_used_per_trip = models.DecimalField(max_digits=10, decimal_places=2, null=True, blank=True, verbose_name="ใช้น้ำมัน (ลิตร/เที่ยว)")#
    # ราคาน้ำมันเฉลี่ยย้ายไปตาราง InternationalFreightRateFuelPrice เพราะเปลี่ยนทุกเดือน
    # ส่วนค่าปรับตามน้ำมันย้ายไปอยู่รายแถวทีม (ดู InternationalFreightRateTeam) เพราะแต่ละทีม
    # และแต่ละช่วงแบก นน. ต่อรองกันคนละอัตรา เก็บค่าเดียวทั้งใบทำให้กรอกค่าจริงไม่ได้
    # น้ำหนักบรรทุก (payload_weight) ถูกลบทิ้งใน migration 0297 ไม่มีสูตรไหนเคยใช้
    note = models.CharField(max_length=255, null=True, blank=True, verbose_name="หมายเหตุ")#

    # --- การทำเวอร์ชัน ---
    # PROTECT : ห้ามลบใบแรกทิ้งขณะที่ยังมีเวอร์ชันอื่นอ้างอยู่ ไม่งั้นทั้งเส้นทางจะขาดตัวแทน
    # การลบเส้นทางต้องลบทั้งตระกูล (ทุกใบที่ root เดียวกัน) ดูใน API delete
    root = models.ForeignKey('self', on_delete=models.PROTECT, null=True, blank=True,
                             related_name='versions', verbose_name="เส้นทาง (ใบแรกสุด)")
    version = models.IntegerField(default=1, verbose_name="เวอร์ชัน")
    # วันที่เริ่มใช้จริง เป็นวันไหนของเดือนก็ได้ ไม่บังคับวันที่ 1
    # v1 = INTERNATIONAL_FREIGHT_RATE_FIRST_DATE (ตั้งแต่ต้น) · v2 ขึ้นไป = วันที่อนุมัติ
    effective_date = models.DateField(null=True, blank=True, verbose_name="วันที่เริ่มใช้")

    # --- การอนุมัติ ---
    # เฟสนี้ยังไม่เปิดระบบอนุมัติ ทุกใบจึงเป็น approved ทันที
    # พอเปิดเฟส 2 ค่อยเปลี่ยนใบใหม่ให้เริ่มที่ pending แล้วรอผู้บริหารกด
    status = models.CharField(max_length=20, choices=InternationalFreightRateStatus.choices,
                              default=InternationalFreightRateStatus.APPROVED,
                              verbose_name="สถานะ")
    user_created = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True,
                                     related_name='international_freight_rates_created',
                                     verbose_name="ผู้ออกใบ")
    # เวลาที่ส่งขออนุมัติ "ครั้งล่าสุด" ถ้าโดน reject แล้วส่งใหม่ ค่านี้จะทับของเดิม
    # ประวัติครบทุกรอบอยู่ใน InternationalFreightRateApproval ไม่ได้หายไปไหน
    submitted_at = models.DateTimeField(null=True, blank=True, verbose_name="ส่งขออนุมัติเมื่อ")
    approved_by = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True,
                                    related_name='international_freight_rates_approved',
                                    verbose_name="ผู้อนุมัติ")
    approved_at = models.DateTimeField(null=True, blank=True, verbose_name="อนุมัติเมื่อ")

    created_at = models.DateTimeField(default=timezone.now, verbose_name="วันที่สร้าง")
    # ใบที่อนุมัติแล้วจะไม่ถูกแก้อีก ค่านี้จึงมีความหมายเฉพาะช่วงที่ยังเป็นร่าง/รออนุมัติ
    updated_at = models.DateTimeField(auto_now=True, verbose_name="วันที่แก้ไขล่าสุด")

    class Meta:
        db_table = 'international_freight_rate'
        ordering = ['id']
        unique_together = ('root', 'version')
        indexes = [
            models.Index(fields=['root', 'status', '-effective_date', '-id'],
                         name='ifr_root_status_month_idx'),
        ]
        verbose_name = 'อัตราค่าขนส่งไปนอกประเทศ'
        verbose_name_plural = 'อัตราค่าขนส่งไปนอกประเทศ'

    def save(self, *args, **kwargs):
        super().save(*args, **kwargs)
        # ใบแรกของเส้นทางชี้ตัวเอง ต้องรอให้มี id ก่อนถึงจะตั้งได้
        if self.root_id is None:
            self.root_id = self.id
            super().save(update_fields=['root'])

    @classmethod
    def effectiveOn(cls, as_of=None, queryset=None):
        """ใบที่ใช้จริงของทุกเส้นทาง ณ วันที่ที่ระบุ — 1 เส้นทางได้ 1 ใบเท่านั้น

        นี่คือกฎกลางจุดเดียวของทั้งระบบ ห้ามเขียน query หาอัตราเองที่อื่น
        ไม่งั้นจะมีที่ที่หลุดไปใช้ใบที่ยังไม่อนุมัติ หรือใบที่ยังไม่ถึงวันมีผล

        as_of ต้องเป็น "วันที่" ไม่ใช่เดือน เพราะ effective_date เป็นวันไหนก็ได้ของเดือน
        ถ้าส่งวันที่ 1 ของเดือนเข้ามา ใบที่เริ่มใช้กลางเดือนจะยังไม่ถูกเลือก
        as_of = None แปลว่าเอาใบล่าสุดที่อนุมัติแล้ว ไม่สนวันมีผล

        queryset ส่งเข้ามาได้เพื่อใส่ select_related / prefetch_related เพิ่มเอง
        """
        qs = cls.objects.all() if queryset is None else queryset
        qs = qs.filter(status=InternationalFreightRateStatus.APPROVED)
        if as_of is not None:
            qs = qs.filter(effective_date__lte=as_of)

        # ตัดสินด้วย "ลำดับใบ" (id) ไม่ใช่ "วันที่มีผล"
        # ใบที่ออกทีหลังคือคำสั่งล่าสุดของคน จึงต้องชนะเสมอเมื่อถึงวันมีผลแล้ว
        #
        # ถ้าเรียงตาม effective_date จะมีกับดัก : ตั้งวันย้อนหลังในใบล่าสุดแล้วมันไม่มีผล
        # เพราะใบเก่าที่วันใหม่กว่าจะชนะ คนแก้ราคาแล้วงงว่าทำไมระบบไม่เปลี่ยน
        # เช่น v8 วันมีผล 23 ส.ค. / v9 ตั้งย้อนเป็น 1 ส.ค. -> ต้องได้ v9 ไม่ใช่ v8
        by_root = {}
        for rate in qs.order_by('root_id', 'id'):
            by_root[rate.root_id] = rate
        return list(by_root.values())

    def isFirstVersion(self):
        """ใบแรกของเส้นทาง แก้ทับได้เลยไม่ต้องขึ้นเวอร์ชัน ถ้ายังไม่มีใบอื่นตามมา"""
        return self.root_id == self.id

    def __str__(self):
        origin = self.origin.name if self.origin else "-"
        destination = self.destination.name if self.destination else "-"
        return f"{origin} - {destination} (v{self.version})"


class InternationalFreightRateFuelPrice(models.Model):
    """ราคาน้ำมันเฉลี่ย "รายวัน" ของแต่ละบริษัท (base_comp)

    เดิมเก็บเป็นรายเดือนและผูกกับเส้นทาง (root) เปลี่ยนมาเป็นรายวันผูกกับบริษัท เพราะ
    ราคาน้ำมันเป็นของบริษัท ไม่ใช่ของเส้นทาง เส้นทางที่ออกจากบริษัทเดียวกันย่อมใช้ราคาเดียวกัน
    ถ้าเก็บแยกทีละเส้นทางต้องกรอกซ้ำหลายรอบ และมีโอกาสที่ราคาของบริษัทเดียวกันไม่ตรงกัน

    เชื่อกับใบค่าขนส่งตอนเอาไปใช้ด้วยเงื่อนไข
        fuel_price.base_comp_id == international_freight_rate.origin.base_company_id
    (origin เป็นแถวของ base_company_map_base_customer ซึ่งมีคอลัมน์ base_company อยู่แล้ว)

    1 บริษัท ต่อ 1 วัน มีได้แถวเดียว แก้ทับได้ เพราะตารางนี้คือ "ราคาประจำวัน"
    ไม่ใช่ log การแก้ไข ถ้ากรอกผิดก็แก้ให้ถูก ไม่ต้องเก็บค่าที่ผิดไว้
    """
    id = models.AutoField(primary_key=True)
    base_comp = models.ForeignKey(
        BaseCompany, on_delete=models.CASCADE,
        related_name='fuel_prices', verbose_name="บริษัท")

    date = models.DateField(verbose_name="ประจำวันที่")
    average_fuel_price = models.DecimalField(
        max_digits=10, decimal_places=2, verbose_name="ราคาน้ำมันเฉลี่ย (บาท/ลิตร)")

    note = models.CharField(max_length=255, null=True, blank=True, verbose_name="หมายเหตุ")
    created_at = models.DateTimeField(default=timezone.now, verbose_name="วันที่สร้าง")
    updated_at = models.DateTimeField(auto_now=True, verbose_name="วันที่แก้ไขล่าสุด")

    class Meta:
        db_table = 'international_freight_rate_fuel_price'
        # ใหม่ไปเก่า วันเดียวกันเรียงตามบริษัท จะได้อ่านเป็นตารางรายวันได้เลย
        ordering = ['-date', 'base_comp_id']
        # 1 บริษัท 1 วัน = 1 ราคา ให้ฐานข้อมูลกันซ้ำเอง ไม่ต้องหวังพึ่งการตรวจฝั่งหน้าเว็บ
        unique_together = ('base_comp', 'date')
        indexes = [
            models.Index(fields=['base_comp', '-date'], name='ifr_fuel_comp_date_idx'),
        ]
        verbose_name = 'ราคาน้ำมันเฉลี่ยรายวัน'
        verbose_name_plural = 'ราคาน้ำมันเฉลี่ยรายวัน'

    def __str__(self):
        return '%s %s : %s' % (
            self.base_comp.code if self.base_comp_id else '-',
            self.date, self.average_fuel_price)


# class CarryingweightTeam(models.TextChoices):
#     # เก็บลง db เป็นข้อความไทยตรงๆ และแสดงผลเป็นข้อความเดียวกัน
#     weight_carried_1 = "แบก นน.", "แบก นน."
#     weight_carried_2 = "ไม่แบก นน.", "ไม่แบก นน."
#     weight_carried_3 = "ตาม นน.", "ตาม นน."
#     weight_carried_4 = "นน. 35.01-40 ตัน", "นน. 35.01-40 ตัน"
#     weight_carried_5 = "นน. 40.01-50 ตันขึ้นไป", "นน. 40.01-50 ตันขึ้นไป"
#     weight_carried_6 = "น้อยกว่าหรือเท่ากับ 35 ตัน", "น้อยกว่าหรือเท่ากับ 35 ตัน"
#     weight_carried_7 = "น้ำหนัก 35.01-50 ตัน", "น้ำหนัก 35.01-50 ตัน"
#     weight_carried_8 = "นน 50 ตันขึ้นไป", "นน 50 ตันขึ้นไป"
#     weight_carried_9 = "นน 40-50 ตัน", "นน 40-50 ตัน"
#     weight_carried_10 = "เหมาเรทเดียว", "เหมาเรทเดียว"

class CarryingweightRate(models.Model):
    id = models.AutoField(primary_key=True)
    name = models.CharField(_("ชื่อเรท"), max_length=100)
    # weight_carried = models.CharField(_("ประเภทการแบก นน."), max_length=100, choices=CarryingweightTeam.choices)
    description = models.CharField(_("รายละเอียด"), max_length=255)
    min_weight = models.DecimalField(_("น้ำหนักขั้นต่ำ"), max_digits=10, decimal_places=2)
    max_weight = models.DecimalField(_("น้ำหนักสูงสุด"), max_digits=10, decimal_places=2)
    created_at = models.DateTimeField(default=timezone.now, verbose_name="วันที่สร้าง")
    updated_at = models.DateTimeField(auto_now=True, verbose_name="วันที่แก้ไขล่าสุด")
    
    class  Meta:
        db_table = 'carryingweight_rate'
        verbose_name = 'ประเภทการแบกน้ำหนัก'
        verbose_name_plural = 'ประเภทการแบกน้ำหนัก'
        
    def __str__(self):
        return f"{self.name} ({self.min_weight} - {self.max_weight})"
    





class InternationalFreightRateTeam(models.Model):
    id = models.AutoField(primary_key=True)
    international_freight_rate = models.ForeignKey(InternationalFreightRate, on_delete=models.CASCADE, related_name='teams', verbose_name="อัตราค่าขนส่งไปนอกประเทศ")
    # base_car_team เป็นตารางเก่าจาก phpMyAdmin dump คอลัมน์ car_team_id ใช้ collation utf8mb4_general_ci
    # ต่างจาก default ของ DB (utf8mb4_unicode_ci) ที่ Django ใช้สร้างคอลัมน์ใหม่
    # MySQL 8 จะ error 3780 ถ้าสร้าง FK ข้าม collation จึงต้องบังคับ collation ของคอลัมน์ฝั่งนี้ให้ตรงกัน
    # ดู migration 0274 ที่แปลง collation แล้วค่อยสร้าง constraint จริง
    # team = NULL หมายถึง "ทุกทีม" (เคสเหมาเรทเดียวที่ทุกทีมคิดราคาเท่ากัน) เก็บแถวเดียวพอ
    # ถ้าทีมไหนคิดไม่เท่ากัน ค่อยเพิ่มแถวที่ระบุทีมนั้นมาทับ
    # การหาราคา : หาแถวที่ตรงทีมก่อน ไม่เจอค่อย fallback ไปแถว team = NULL
    team = models.ForeignKey(BaseCarTeam, on_delete=models.CASCADE, null=True, blank=True, verbose_name="ทีมขนส่ง (ว่าง = ทุกทีม)")
    # weight_carried = models.CharField(max_length=50, choices=CarryingweightTeam.choices, verbose_name="ประเภทการแบกน้ำหนัก")
    weight_carried = models.ForeignKey(CarryingweightRate, on_delete=models.CASCADE, null=True, blank=True, verbose_name="ประเภทการแบกน้ำหนัก")
    freight_rate = models.DecimalField(max_digits=10, decimal_places=2, null=True, blank=True, verbose_name="ค่าขนส่ง")
    # ย้ายมาจากตัวใบใน migration 0296 : อัตรานี้ต่อรองกันรายทีมและรายช่วงแบก นน.
    # null ได้ที่ระดับ DB เพราะใบเก่าบางใบไม่เคยกรอก แต่ API บังคับกรอกทุกแถวสำหรับใบที่บันทึกใหม่
    # (แบบเดียวกับ freight_rate ที่ null=True แต่หน้าเว็บบังคับ)
    fuel_freight_adjustment = models.DecimalField(max_digits=10, decimal_places=2, null=True, blank=True, verbose_name="ปรับค่าขนส่งตามน้ำมัน (บาท/ตัน ต่อน้ำมัน 1 บาท/ลิตร)")
    discount_per_ton = models.DecimalField(max_digits=10, decimal_places=2, null=True, blank=True, verbose_name="ลดบาท/ตัน")
    # คำนวณอัตโนมัติ = ค่าขนส่ง / ระยะทางของใบ ปัด 2 ตำแหน่ง (ดู serializers._perTonKm)
    freight_rate_per_ton_km = models.DecimalField(max_digits=10, decimal_places=2, null=True, blank=True, verbose_name="ค่าขนส่ง บาท/ตัน/กม.")
    note = models.TextField(null=True, blank=True, verbose_name="หมายเหตุ")
    # เงื่อนไขการชำระเงินเก็บช่องเดียวแบบเดียวกับ paytrm ของ Express (ใบตั้งหนี้ APTRNH)
    # 0 = เงินสด / 1 ขึ้นไป = เครดิตกี่วัน / NULL = ยังไม่ระบุ
    # ไม่แยกช่อง "ประเภท" อีกช่อง เพราะจะเก็บเรื่องเดียวกันซ้ำสองที่แล้วขัดกันได้ (เช่น เครดิต + 0 วัน)
    # แถวเก่าปล่อยเป็น NULL ไม่ตั้ง default เป็นเงินสด เพราะจะเท่ากับระบบยืนยันแทนว่าทีมรับเงินสด
    credit_days = models.PositiveSmallIntegerField(null=True, blank=True, verbose_name="เครดิต (วัน) 0 = เงินสด")
    # ค่าที่ตกลงกันไว้ตอนทำสัญญา เก็บไว้เทียบว่าราคาที่ใช้อยู่ตอนนี้ขยับไปจากสัญญาเท่าไหร่
    # ยังไม่มีสูตรไหนเอาไปคิดเงิน (ตั้งใจ) ถ้าวันหลังจะใช้คิด ต้องมาแก้ที่ไฟล์ export ด้วย
    # ค่าขนส่งตามสัญญาแยกตามช่วงแบก นน. เหมือน freight_rate เพราะสัญญาก็ระบุแยกช่วงอยู่แล้ว
    contract_freight_rate = models.DecimalField(max_digits=10, decimal_places=2, null=True, blank=True,
                                                verbose_name="ค่าขนส่งตามสัญญา (บาท/ตัน)")
    # ราคาน้ำมันวันที่เซ็นสัญญา เก็บรายแถว เพราะทีมเดียวกันคนละช่วงแบก นน. ทำสัญญาคนละวันได้
    # เก็บเป็นค่าเดียว ไม่ใช่ช่วง ต่างจากราคาน้ำมันฐานของใบที่เป็นช่วง
    # น้ำมันฐานวันทำสัญญาเป็น "ช่วง" ได้ เช่น 30.00 - 30.99 (issue #125)
    #   ราคาเฉลี่ยอยู่ในช่วง = ไม่ปรับ / ต่ำกว่าขอบล่าง หรือสูงกว่าขอบบน = ปรับจากขอบที่หลุด
    # ขอบบนว่างได้ = ตกลงเป็นราคาเดียว (ใช้ขอบล่างเป็นทั้งสองขอบ)
    contract_base_fuel_price = models.DecimalField(max_digits=10, decimal_places=2, null=True, blank=True,
                                                   verbose_name="ราคาน้ำมันฐานวันทำสัญญา ขอบล่าง (บาท/ลิตร)")
    contract_base_fuel_price_max = models.DecimalField(max_digits=10, decimal_places=2, null=True, blank=True,
                                                       verbose_name="ราคาน้ำมันฐานวันทำสัญญา ขอบบน (บาท/ลิตร)")
    # วันที่เซ็นสัญญาของแถวนี้ (ทีม + ช่วงแบก นน.) ว่างได้ แถวเก่าปล่อยว่าง ยังไม่ใช้คิดเงิน
    contract_date = models.DateField(null=True, blank=True, verbose_name="วันทำสัญญา")

    class Meta:
        db_table = 'international_freight_rate_team'
        ordering = ['id']
        verbose_name = 'อัตราค่าขนส่งไปนอกประเทศ (ทีม)'
        verbose_name_plural = 'อัตราค่าขนส่งไปนอกประเทศ (ทีม)'

    def __str__(self):
        team_name = self.team.car_team_name if self.team else "ทุกทีม"
        return f"{team_name} - {self.weight_carried}"

    def contractFuelIsSingle(self):
        """ตกลงน้ำมันฐานเป็นราคาเดียวหรือไม่

        หน้ากรอกให้ใส่เลขเดิมทั้งสองช่องเมื่อเป็นราคาเดียว (อ่านง่ายกว่าเว้นขอบบนไว้)
        แต่แถวที่บันทึกตอนกติกายังเป็น "เว้นขอบบน" ยังมี null อยู่ จึงต้องนับทั้งสองแบบ
        ทั้งคู่ให้ผลเท่ากันในสูตรของไฟล์ Excel อยู่แล้ว เพราะสูตรใช้ IF(I="",H,I)
        """
        return (self.contract_base_fuel_price_max is None
                or self.contract_base_fuel_price_max == self.contract_base_fuel_price)

    def contractFuelLabel(self):
        """น้ำมันฐานวันทำสัญญาสำหรับแสดงผล เช่น "30.00 - 30.99" หรือ "30.00" ถ้าตกลงราคาเดียว"""
        if self.contract_base_fuel_price is None:
            return None
        if self.contractFuelIsSingle():
            return '%s' % self.contract_base_fuel_price
        return '%s - %s' % (self.contract_base_fuel_price, self.contract_base_fuel_price_max)

    def paymentTermLabel(self):
        """ข้อความเงื่อนไขการชำระเงินสำหรับแสดงผล คืน None ถ้ายังไม่ระบุ"""
        if self.credit_days is None:
            return None
        if self.credit_days == 0:
            return "เงินสด"
        return f"เครดิต {self.credit_days} วัน"



class InternationalFreightRateApprovalAction(models.TextChoices):
    SUBMIT = 'submit', 'ขออนุมัติ'
    APPROVE = 'approve', 'อนุมัติ'
    REJECT = 'reject', 'ไม่อนุมัติ'


class InternationalFreightRateApproval(models.Model):
    """บทสนทนาการอนุมัติของ 1 ใบ เก็บต่อท้ายทุกครั้ง ไม่ทับของเดิม

    ต้องแยกเป็นตาราง ไม่ใช่คอลัมน์บนใบ เพราะเป็นการคุยไป-กลับหลายรอบ
    (ขอ -> ไม่อนุมัติพร้อมเหตุผล -> แก้แล้วขอใหม่ -> อนุมัติ) คอลัมน์เดียวเก็บได้แค่ครั้งล่าสุด

    ผูกกับ "ใบ" ไม่ใช่เส้นทาง เพราะใบที่ยังไม่อนุมัติแก้ทับในแถวเดิมได้
    บทสนทนาทั้งรอบจึงอยู่ครบในใบเดียว ไม่กระจัดกระจายข้ามเวอร์ชัน
    """
    id = models.AutoField(primary_key=True)
    international_freight_rate = models.ForeignKey(
        InternationalFreightRate, on_delete=models.CASCADE,
        related_name='approvals', verbose_name="ใบอัตราค่าขนส่ง")
    action = models.CharField(max_length=20, choices=InternationalFreightRateApprovalAction.choices,
                              verbose_name="การกระทำ")
    # ไม่บังคับที่ระดับ DB แต่บังคับที่ API : ตอนขออนุมัติกับตอนไม่อนุมัติต้องเขียนเหตุผล
    comment = models.TextField(null=True, blank=True, verbose_name="ความเห็น")
    user = models.ForeignKey(User, on_delete=models.SET_NULL, null=True,
                             related_name='international_freight_rate_approvals',
                             verbose_name="ผู้บันทึก")
    created_at = models.DateTimeField(default=timezone.now, verbose_name="เมื่อ")

    class Meta:
        db_table = 'international_freight_rate_approval'
        # เก่าไปใหม่ อ่านไล่จากบนลงล่างเหมือนแชท
        ordering = ['id']
        indexes = [
            models.Index(fields=['international_freight_rate', 'id'], name='ifr_approval_rate_idx'),
        ]
        verbose_name = 'การอนุมัติอัตราค่าขนส่งไปนอกประเทศ'
        verbose_name_plural = 'การอนุมัติอัตราค่าขนส่งไปนอกประเทศ'

    def __str__(self):
        return "%s : %s" % (self.get_action_display(), self.comment or '-')


# InternationalFreightRateLog ถูกลบทิ้งใน migration 0285
# ตารางนั้นไม่เคยมีโค้ดไหนเขียนหรืออ่าน (0 แถว) และฟิลด์ก็ล้าสมัยไปแล้วหลังเปลี่ยน
# origin/destination เป็น FK และย้าย average_fuel_price ออกไปตารางราคาน้ำมันรายเดือน
# ตอนนี้ InternationalFreightRate เก็บทุกเวอร์ชันไว้ในตัวเองแล้ว จึงไม่ต้องมีตารางประวัติแยก

    def __str__(self):
        return f"Version {self.version} - {self.origin} to {self.destination}"
    

# ---------------------------------------------------------------------------
# ตารางฝั่ง Express (Postgres 'pg_db') — อ่านอย่างเดียว managed = False
#
# ประกาศเฉพาะคอลัมน์ที่ใช้จริง ไม่ต้องยกมาทั้งตาราง เพราะ Django จะ SELECT
# เฉพาะฟิลด์ที่ประกาศไว้ ยกมาครบ ๆ มีแต่จะพังเวลาฝั่งโน้นเพิ่ม/แก้คอลัมน์
# ตัวเต็มอยู่ที่ djangostock stock/models.py (ExOEINVH / ExOEINVD)
#
# กับดักที่ต้องระวัง : คอลัมน์เป็น CHAR ค่าที่ได้จึงมี space ต่อท้ายเสมอ
# ('SLC       ', '92-V-012  ') ต้อง .strip() ก่อนเทียบกับข้อมูลฝั่งเรา
# ---------------------------------------------------------------------------

class ExOEINVH(models.Model):
    """หัวบิลขายเชื่อของ Express — 1 แถว = 1 ใบ

    ที่ใช้ : docnum (เลขที่ใบ) · docdate (วันที่เติม) · cuscod (รหัสลูกค้า = ทีมรถร่วม)
    docnum ไม่ unique ข้ามบริษัท แต่ละบริษัทเดินเลขของตัวเอง คีย์จริงคือ (docnum, comcod)
    """
    recordid = models.AutoField(primary_key=True)
    docnum = models.CharField(max_length=12, null=True, blank=True)
    docdate = models.DateField(null=True, blank=True)
    cuscod = models.CharField(max_length=10, null=True, blank=True)
    cusnam = models.CharField(max_length=60, null=True, blank=True)
    comcod = models.CharField(max_length=10, null=True, blank=True)

    class Meta:
        managed = False
        db_table = 'OEINVH'
        verbose_name = 'Express : หัวบิลขายเชื่อ'
        verbose_name_plural = 'Express : หัวบิลขายเชื่อ'

    def __str__(self):
        return '%s - %s' % (self.docnum, self.cuscod)


class ExOEINVD(models.Model):
    """รายการในบิลขายเชื่อของ Express — 1 แถว = 1 บรรทัดสินค้า

    ที่ใช้ : docnum + seqnum (คู่นี้คือ "การเติม 1 ครั้ง")
             ordqty (ลิตร) · unitpr (ราคา/ลิตร) · trnval (จำนวนเงิน)
    สามตัวหลังใช้กรอก sheet oil ในไฟล์รายงาน ซึ่งเป็นยอดหักค่าน้ำมันของทีมรถร่วม
    """
    recordid = models.AutoField(primary_key=True)
    docnum = models.CharField(max_length=12, null=True, blank=True)
    seqnum = models.IntegerField(null=True, blank=True)
    stkcod = models.CharField(max_length=20, null=True, blank=True)
    stkdes = models.CharField(max_length=60, null=True, blank=True)
    ordqty = models.DecimalField(max_digits=15, decimal_places=2, default=0)
    unitpr = models.DecimalField(max_digits=15, decimal_places=2, default=0)
    trnval = models.DecimalField(max_digits=15, decimal_places=2, default=0)
    comcod = models.CharField(max_length=10, null=True, blank=True)

    class Meta:
        managed = False
        db_table = 'OEINVD'
        verbose_name = 'Express : รายการในบิลขายเชื่อ'
        verbose_name_plural = 'Express : รายการในบิลขายเชื่อ'

    def __str__(self):
        return '%s - %s' % (self.docnum, self.stkcod)


class ExpressFuelBillLine(models.Model):
    """สำเนาบิลเติมน้ำมันของทีมรถร่วม ที่อ่านมาจาก Express ได้สำเร็จครั้งล่าสุด (ตารางของเรา)

    Express อยู่นอกเน็ตเวิร์กเรา ต่อไม่ติดเมื่อไหร่ก็ได้ ถ้าไม่มีสำเนา sheet oil จะว่าง
    แล้วยอดหักค่าน้ำมันของทีมรถร่วมจะเป็น 0 โดยไม่มีใครสังเกต

    อ่าน Express ได้เมื่อไหร่ ระบบเขียนทับสำเนาของเดือนนั้นทั้งก้อน (ดู _exportDocumentSaveFuelSnapshot)
    อ่านไม่ได้ ค่อยหยิบสำเนาล่าสุดมาใช้แทน

    เก็บรหัสดิบ (cuscod / docnum / comcod) ไม่เก็บชื่อทีมหรือชื่อสาขาที่แปลงแล้ว
    ตอนใช้จะแปลงด้วยการผูกรหัสล่าสุด ถ้าวันหลังแก้รหัสทีม สำเนาเก่าก็ยังแปลงตามกติกาใหม่
    เก็บเฉพาะบรรทัดของบิลทีมรถร่วมที่ระบุสาขาได้ตอนอ่าน ซ้ำกันตัดออกแล้วด้วย (docnum, seqnum)
    """
    month = models.DateField(db_index=True, verbose_name="เดือน (วันที่ 1)")
    docnum = models.CharField(max_length=20, verbose_name="เลขที่บิล")
    seqnum = models.IntegerField(null=True, blank=True, verbose_name="ลำดับรายการ")
    docdate = models.DateField(null=True, blank=True, verbose_name="วันที่เติม")
    cuscod = models.CharField(max_length=20, blank=True, default='', verbose_name="รหัสลูกค้า (ทีม)")
    comcod = models.CharField(max_length=10, blank=True, default='', verbose_name="comcod")
    stkdes = models.CharField(max_length=100, blank=True, default='', verbose_name="สินค้า")
    ordqty = models.DecimalField(max_digits=15, decimal_places=2, default=0, verbose_name="ลิตร")
    unitpr = models.DecimalField(max_digits=15, decimal_places=2, default=0, verbose_name="ราคา/ลิตร หน้าปั๊ม")
    trnval = models.DecimalField(max_digits=15, decimal_places=2, default=0, verbose_name="จำนวนเงิน")

    class Meta:
        db_table = 'express_fuel_bill_line'
        unique_together = ('month', 'docnum', 'seqnum')
        verbose_name = 'สำเนาบิลเติมน้ำมันจาก Express'
        verbose_name_plural = 'สำเนาบิลเติมน้ำมันจาก Express'

    def __str__(self):
        return '%s-%s (%s)' % (self.docnum, self.seqnum, self.month)


class ExpressFuelBillSync(models.Model):
    """ประวัติการทำสำเนาบิลของแต่ละเดือน 1 เดือน 1 แถว

    ต้องมีแยกจากตารางบรรทัด เพราะเดือนที่อ่านสำเร็จแต่ไม่มีบิลเลย (0 บรรทัด)
    ต่างจากเดือนที่ยังไม่เคยทำสำเนา ถ้าดูจากตารางบรรทัดอย่างเดียวจะแยกไม่ออก
    ตัวนับเก็บไว้ให้หัว sheet express ตอนใช้สำเนา ยังบอกได้ว่าตอนนั้นเจอบิลกี่ใบ
    """
    month = models.DateField(unique=True, verbose_name="เดือน (วันที่ 1)")
    synced_at = models.DateTimeField(verbose_name="ดึงจาก Express เมื่อ")
    bills = models.PositiveIntegerField(default=0, verbose_name="บิลทั้งหมดที่เจอ")
    no_team = models.PositiveIntegerField(default=0, verbose_name="ไม่ใช่ทีมรถร่วม")
    no_branch = models.PositiveIntegerField(default=0, verbose_name="ระบุสาขาไม่ได้")
    duplicate = models.PositiveIntegerField(default=0, verbose_name="ซ้ำที่ตัดออก")
    lines = models.PositiveIntegerField(default=0, verbose_name="บรรทัดที่เก็บ")

    class Meta:
        db_table = 'express_fuel_bill_sync'
        verbose_name = 'ประวัติสำเนาบิลเติมน้ำมัน'
        verbose_name_plural = 'ประวัติสำเนาบิลเติมน้ำมัน'

    def __str__(self):
        return '%s @ %s' % (self.month, self.synced_at)


class ExportDocumentDayApproval(models.Model):
    """**เลิกใช้แล้ว (11 ธ.ค. 2569)** : เอาหน้า "ตรวจและอนุมัติเที่ยวรายวัน" ออกทั้งหมด ไม่มีโค้ดไหนอ่าน / เขียนตารางนี้แล้ว
    เก็บโมเดลไว้เพื่อไม่ต้องทำ migration ลบตาราง (ข้อมูลเก่าใน production ยังอยู่) ถ้าจะลบจริงค่อยทำ migration แยก

    หน้าเหมืองอนุมัติว่าเที่ยวส่งออกของ "วันหนึ่ง × ต้นทางหนึ่ง" ตรวจแล้วถูกต้อง (หน้า /exportDocument/)

    เก็บแค่การตัดสินใจของคน สถานะ "มีปัญหา / พร้อมอนุมัติ" ไม่เก็บ ระบบคำนวณสดทุกครั้งที่เปิดหน้า
    จะได้ไม่มีวันค้างไม่ตรงกับข้อมูลจริง

    fingerprint = ค่าย่อของเที่ยวทั้งชุดตอนกดอนุมัติ (เลขที่ใบ / น้ำหนัก / ทีม / หิน / ทะเบียน)
    เปิดหน้าครั้งต่อไปคำนวณใหม่แล้วเทียบ ถ้าไม่ตรง = มีคนแก้หลังอนุมัติ -> ต้องตรวจใหม่
    ไม่ต้องไปดักทุกทางที่แก้ใบชั่งได้ (หน้าแก้ใบชั่ง / อัปโหลดไฟล์ นน.ปลายทาง / ...) ซึ่งหลุดง่าย

    ไม่ใช้ Weight.is_apw เพราะนั่นคือ "ตรวจรายการชั่ง" ของหน้า weight table คนละเรื่องกัน
    """
    id = models.AutoField(primary_key=True)
    date = models.DateField(verbose_name="วันที่ของเที่ยว")
    # แถว map ของต้นทาง (ตัวเดียวกับ origin_map_id ในแถวรายเที่ยว) ชื่อในตาราง map ไม่ unique จึงผูกด้วย id
    origin = models.ForeignKey(BaseCompanyMapBaseCustomer, on_delete=models.CASCADE,
                               related_name='export_day_approvals', verbose_name="ต้นทาง")
    trip_count = models.PositiveIntegerField(default=0, verbose_name="จำนวนเที่ยวตอนอนุมัติ")
    fingerprint = models.CharField(max_length=64, verbose_name="ค่าย่อของข้อมูลตอนอนุมัติ")
    approved_by = models.ForeignKey(User, on_delete=models.SET_NULL, null=True,
                                    related_name='export_day_approvals', verbose_name="ผู้อนุมัติ")
    approved_at = models.DateTimeField(default=timezone.now, verbose_name="อนุมัติเมื่อ")

    class Meta:
        db_table = 'export_document_day_approval'
        unique_together = ('date', 'origin')
        verbose_name = 'อนุมัติเที่ยวส่งออกรายวัน'
        verbose_name_plural = 'อนุมัติเที่ยวส่งออกรายวัน'

    def __str__(self):
        return '%s %s' % (self.date, self.origin_id)


class ExportDocumentPayerAllocation(models.Model):
    """เป้าตัน : เดือนนี้บริษัทไหน (นามที่จ่าย) ต้องจ่ายค่าขนส่งของหินชนิดไหนประมาณกี่ตัน (issue #137)

    นามไม่ได้ติดมากับเที่ยว บัญชีตัดสินเองทุกเดือน จึงต้องให้กรอกแล้วเก็บไว้ แก้ได้
    1 แถว = 1 เดือน × 1 บริษัท × 1 ชนิดหิน · เป็นแค่เป้าให้เทียบ ตัวที่ใช้ออกไฟล์จริงคือ
    ExportDocumentPayerRowAllocation (บัญชีหยิบแถวทีมของใบปะหน้าเหมืองให้ใกล้เป้า)
    ชนิดหินเก็บเป็นชื่อ (Weight.stone_type_name) เพราะรายงานส่งออกจับหินด้วยชื่อทั้งหมด
    """
    id = models.AutoField(primary_key=True)
    month = models.DateField(verbose_name="เดือน (วันที่ 1)")
    # db_constraint=False : company_id เก็บนามที่ใส่ตายตัว (id ติดลบ ไม่มีแถวใน base_comp) ได้ด้วย
    # ดู EXPORT_DOC_EXTRA_PAYERS ใน views.py · โค้ดใช้แค่ company_id ห้ามอ่าน .company ของแถวพวกนั้น
    company = models.ForeignKey(BaseCompany, on_delete=models.CASCADE, db_constraint=False,
                                related_name='export_payer_allocations', verbose_name="นามที่จ่าย")
    stone_type_name = models.CharField(max_length=255, blank=True, default='', verbose_name="ชนิดหิน")
    tons = models.DecimalField(max_digits=12, decimal_places=3, verbose_name="ตันที่รับผิดชอบ")
    updated_by = models.ForeignKey(User, on_delete=models.SET_NULL, null=True,
                                   related_name='export_payer_allocations', verbose_name="แก้ไขโดย")
    updated_at = models.DateTimeField(auto_now=True, verbose_name="แก้ไขเมื่อ")

    class Meta:
        db_table = 'export_document_payer_allocation'
        unique_together = ('month', 'company', 'stone_type_name')
        verbose_name = 'แบ่งตันหินให้นามที่จ่าย'
        verbose_name_plural = 'แบ่งตันหินให้นามที่จ่าย'

    def __str__(self):
        return '%s %s %s %s' % (self.month, self.company_id, self.stone_type_name, self.tons)


class ExportDocumentPayerRowAllocation(models.Model):
    """นามที่จ่ายของ "แถวทีม" ในใบปะหน้าเหมือง (เส้นทาง × ชนิดหิน + ช่วงน้ำหนัก × ทีม) ของเดือนหนึ่ง (issue #137)

    บัญชีไม่ได้แบ่งรายเที่ยว : หยิบทั้งแถวทีมให้นามหนึ่ง (tons = None) หรือแบ่งแถวเดียวให้หลายนาม
    โดยกรอกตันของแต่ละนาม (tons = ตันที่นามนี้รับจากแถวนั้น) · แถวที่ไม่มีใครรับ = ค้าง stock

    row_key = sha256 ของ (ต้นทาง, ปลายทาง, ชนิดหิน, ช่วงน้ำหนัก, ทีม) : ชื่อทั้ง 5 ช่องยาวเกินกว่าจะทำ unique index
    บน utf8mb3 ได้ ส่วนชื่อจริงเก็บไว้แสดงผล (เช่น แถวที่เดือนนี้หายไปแล้วหลังแก้ข้อมูล)
    """
    id = models.AutoField(primary_key=True)
    month = models.DateField(verbose_name="เดือน (วันที่ 1)")
    row_key = models.CharField(max_length=64, verbose_name="คีย์แถวทีม")
    origin = models.CharField(max_length=255, blank=True, default='', verbose_name="ต้นทาง")
    destination = models.CharField(max_length=255, blank=True, default='', verbose_name="ปลายทาง")
    stone_type_name = models.CharField(max_length=255, blank=True, default='', verbose_name="ชนิดหิน")
    weight_carried = models.CharField(max_length=255, blank=True, default='', verbose_name="ช่วงน้ำหนักที่แบก")
    team = models.CharField(max_length=255, blank=True, default='', verbose_name="ทีม")
    # db_constraint=False : company_id เก็บนามที่ใส่ตายตัว (id ติดลบ ไม่มีแถวใน base_comp) ได้ด้วย
    # ดู EXPORT_DOC_EXTRA_PAYERS ใน views.py · โค้ดใช้แค่ company_id ห้ามอ่าน .company ของแถวพวกนั้น
    company = models.ForeignKey(BaseCompany, on_delete=models.CASCADE, db_constraint=False,
                                related_name='export_payer_row_allocations', verbose_name="นามที่จ่าย")
    tons = models.DecimalField(max_digits=12, decimal_places=3, null=True, blank=True,
                               verbose_name="ตันที่รับ (ว่าง = ทั้งแถว)")
    updated_by = models.ForeignKey(User, on_delete=models.SET_NULL, null=True,
                                   related_name='export_payer_row_allocations', verbose_name="แก้ไขโดย")
    updated_at = models.DateTimeField(auto_now=True, verbose_name="แก้ไขเมื่อ")

    class Meta:
        db_table = 'export_document_payer_row_allocation'
        unique_together = ('month', 'row_key', 'company')
        verbose_name = 'นามที่จ่ายของแถวทีม'
        verbose_name_plural = 'นามที่จ่ายของแถวทีม'

    def __str__(self):
        return '%s %s %s %s' % (self.month, self.team, self.company_id, self.tons)


class ExportDocumentPayerCardSet(models.Model):
    """การ์ดของหน้า "แบ่งนามแบบการ์ด" ที่บันทึกไว้ของเดือนหนึ่ง (1 เดือน = 1 ชุด) ไว้เปิดกลับมาแก้ต่อ

    ผลการแบ่งจริงที่ใช้ออกไฟล์อยู่ใน ExportDocumentPayerRowAllocation · ตารางนี้เก็บแค่สิ่งที่ผู้ใช้กรอก
    data = {'basis': 'origin' | 'dest' | 'pay',
            'cards': [{'origin': ต้นทาง,
                       'lines': [{'payer': id นาม (str), 'kind': tons/all/rest, 'tons': str, 'stones': [ชื่อหิน]}],
                       'pins': [[ปลายทาง, สินค้า (หิน+ช่วงน้ำหนัก), ทีม, ลำดับบรรทัดนาม]]}]}
    ทีมที่ติ๊กเก็บเป็นชื่อ ไม่ใช่ลำดับแถว ข้อมูลเดือนนั้นเปลี่ยนทีหลังติ๊กก็ไม่เพี้ยน (ทีมที่หายไปก็ข้ามไป)
    """
    id = models.AutoField(primary_key=True)
    month = models.DateField(unique=True, verbose_name="เดือน (วันที่ 1)")
    data = models.JSONField(default=dict, verbose_name="การ์ด")
    updated_by = models.ForeignKey(User, on_delete=models.SET_NULL, null=True,
                                   related_name='export_payer_card_sets', verbose_name="แก้ไขโดย")
    updated_at = models.DateTimeField(auto_now=True, verbose_name="แก้ไขเมื่อ")

    class Meta:
        db_table = 'export_document_payer_card_set'
        verbose_name = 'การ์ดแบ่งนามที่บันทึกไว้'
        verbose_name_plural = 'การ์ดแบ่งนามที่บันทึกไว้'

    def __str__(self):
        return '%s (%d การ์ด)' % (self.month, len((self.data or {}).get('cards') or []))


class ExportDocumentCoverNumber(models.Model):
    """เลขที่หนังสือ / วันที่ ของใบปะหน้าในไฟล์ "ใบสรุปหน้าเหมือง" (1 ใบปะหน้า = ต้นทาง -> ปลายทาง ของเดือนหนึ่ง)

    หน้าเหมืองกรอกเองบนหน้า /exportDocument/ แก้ทับได้ ออกไฟล์แล้วขึ้นที่ช่อง "ที่" / "วันที่" ของใบปะหน้านั้น
    ต้นทาง / ปลายทาง เก็บเป็นชื่อแบบเดียวกับชื่อในใบปะหน้า (ชื่อจากแถวรายเที่ยว) ไม่ผูก id
    """
    id = models.AutoField(primary_key=True)
    month = models.DateField(verbose_name="เดือน (วันที่ 1)")
    origin = models.CharField(max_length=255, verbose_name="ต้นทาง")
    destination = models.CharField(max_length=255, verbose_name="ปลายทาง")
    doc_no = models.CharField(max_length=100, blank=True, default='', verbose_name="ที่ (เลขที่หนังสือ)")
    doc_date = models.DateField(null=True, blank=True, verbose_name="วันที่หนังสือ")
    updated_by = models.ForeignKey(User, on_delete=models.SET_NULL, null=True,
                                   related_name='export_cover_numbers', verbose_name="แก้ไขโดย")
    updated_at = models.DateTimeField(auto_now=True, verbose_name="แก้ไขเมื่อ")

    class Meta:
        db_table = 'export_document_cover_number'
        unique_together = ('month', 'origin', 'destination')
        verbose_name = 'เลขที่ / วันที่ใบปะหน้า'
        verbose_name_plural = 'เลขที่ / วันที่ใบปะหน้า'

    def __str__(self):
        return '%s %s -> %s : %s' % (self.month, self.origin, self.destination, self.doc_no)


class ExportDocumentTripExclusion(models.Model):
    """เที่ยวที่หน้าเหมืองบอกว่า "เป็นเที่ยวในประเทศ ไม่ใช่ส่งออก" (11 ธ.ค. 2569)

    ดูจากใบชั่งอย่างเดียวแยกไม่ได้ว่าหินที่ขนไปท่าเรือเอาไปส่งออกหรือขายในประเทศ
    เที่ยวในประเทศจึงหลุดเข้ารายงานส่งออกได้ หน้าเหมืองเลือก "ในประเทศ" ในคอลัมน์ K ของไฟล์กรอก นน.ปลายทาง
    แล้วอัปโหลด (ขั้น ② หน้า /exportDocument/) ระบบจดไว้ที่นี่ แล้ว _exportDocumentBaseQuerySet ตัดเที่ยวนั้นออก
    ทุกหน้า / ทุกไฟล์ที่อ่านเที่ยวส่งออกจึงไม่นับพร้อมกัน

    ไม่แตะตาราง weight เลย ใบชั่งและประวัติการแก้อยู่ครบ
    เปลี่ยนกลับเป็น "ส่งออก" = is_excluded เป็น False (ไม่ลบแถว จะได้รู้ว่าใครเคยติ๊ก / เปลี่ยนกลับ)
    weight_id เก็บเป็นตัวเลขเฉย ๆ ไม่ผูก FK : ตาราง weight เป็นตารางเก่า ไม่อยากให้ตารางนี้ไปล็อกการแก้ / ลบใบชั่ง
    """
    id = models.AutoField(primary_key=True)
    weight_id = models.IntegerField(unique=True, verbose_name="weight_id ของใบชั่ง")
    is_excluded = models.BooleanField(default=True, verbose_name="ไม่นับในรายงานส่งออก (เป็นเที่ยวในประเทศ)")
    created_by = models.ForeignKey(User, on_delete=models.SET_NULL, null=True,
                                   related_name='export_trip_exclusions_created', verbose_name="ติ๊กครั้งแรกโดย")
    created_at = models.DateTimeField(auto_now_add=True, verbose_name="ติ๊กครั้งแรกเมื่อ")
    updated_by = models.ForeignKey(User, on_delete=models.SET_NULL, null=True,
                                   related_name='export_trip_exclusions_updated', verbose_name="แก้ล่าสุดโดย")
    updated_at = models.DateTimeField(auto_now=True, verbose_name="แก้ล่าสุดเมื่อ")

    class Meta:
        db_table = 'export_document_trip_exclusion'
        verbose_name = 'เที่ยวในประเทศ (ไม่นับในรายงานส่งออก)'
        verbose_name_plural = 'เที่ยวในประเทศ (ไม่นับในรายงานส่งออก)'

    def __str__(self):
        return '%s %s' % (self.weight_id, 'ในประเทศ' if self.is_excluded else 'ส่งออก')


class WeightMirror(models.Model):
    """สำเนาข้อมูลชั่งที่ตาชั่งส่งขึ้นมาตลอดวัน ไว้กู้ local DB ของตาชั่งที่เสีย (ฟ้าผ่า/ไฟดับ)

    ไม่ใช่ข้อมูลจริง ข้อมูลจริงยังมาจากการอัพโหลดตอนเย็น (weight/api/create/) เหมือนเดิม
    รายงานใดๆ ห้ามอ่านจากตารางนี้ ; ตัวส่งฝั่งตาชั่ง = WeightMirrorSync.cs
    ดู views_weight_mirror.py และ docs/weight-mirror-api.md
    """
    ACTION_CHOICES = (('I', 'เพิ่ม'), ('U', 'แก้ไข'), ('D', 'ลบ'))

    comp_code = models.CharField(max_length=20, verbose_name="บริษัท (base_api id=1)")
    mine_code = models.CharField(max_length=20, blank=True, default='', db_index=True,
                                 verbose_name="เหมือง (base_api id=2)")
    # ตาชั่งหลายตัวใช้ comp_code เดียวกัน ตอนกู้ต้องเลือกให้ถูกตัว ไม่งั้นได้รายการของตาชั่งอื่นมาปน
    station_code = models.CharField(max_length=30, blank=True, default='', db_index=True,
                                    verbose_name="ตาชั่ง (base_weight_station id=1)")
    table_name = models.CharField(max_length=50, verbose_name="ตาราง local")
    row_id = models.CharField(max_length=50, verbose_name="id ของแถว (weight_id)")
    action = models.CharField(max_length=1, choices=ACTION_CHOICES)
    rev = models.IntegerField(default=0)
    # ตัวเลขทศนิยมเก็บเป็น string ("12.340") ไม่ให้ศูนย์ท้ายหายตอนกู้กลับ ดู DecimalJSONParser
    payload = models.JSONField(null=True, blank=True, encoder=DjangoJSONEncoder, verbose_name="ข้อมูลทั้งแถว")
    is_deleted = models.BooleanField(default=False)
    record_date = models.DateField(null=True, blank=True, db_index=True, verbose_name="วันที่ชั่ง")
    queued_at = models.DateTimeField(null=True, blank=True, verbose_name="เข้าคิวที่ตาชั่งเมื่อ")
    received_at = models.DateTimeField(auto_now=True, db_index=True, verbose_name="รับเข้าเมื่อ")

    class Meta:
        db_table = 'weight_mirror'
        verbose_name = 'สำเนาข้อมูลชั่ง (กู้ข้อมูลตาชั่ง)'
        verbose_name_plural = 'สำเนาข้อมูลชั่ง (กู้ข้อมูลตาชั่ง)'
        constraints = [
            models.UniqueConstraint(fields=['comp_code', 'table_name', 'row_id'], name='weight_mirror_uq'),
        ]

    def __str__(self):
        return '%s %s:%s (%s)' % (self.comp_code, self.table_name, self.row_id, self.action)


class WeightMirrorStationConfig(models.Model):
    """ตารางเวลาส่งสำเนาของแต่ละตาชั่ง (bws) : เปิด/ปิด, รอบ, วินาทีที่เลื่อน, หยุดพัก

    server ส่งค่านี้กลับไปในคำตอบของ weightmirror/api/bulk/ (คีย์ next) และ weightmirror/api/config/
    กลุ่ม (tier) คำนวณใหม่ทุกคืนจากยอดชั่ง 30 วัน : python manage.py weight_mirror_schedule
    แถว station_code='*' = ค่ารวมทุกตาชั่ง ; ปิดแถวนี้ = ปิดทั้งระบบ
    """
    GLOBAL = '*'
    TIER_CHOICES = (('A', 'A งานเยอะ (5 นาที)'), ('B', 'B งานปานกลาง (10 นาที)'), ('C', 'C งานน้อย (15 นาที)'))

    station_code = models.CharField(max_length=30, unique=True, verbose_name="ตาชั่ง (bws) หรือ * = ทุกตาชั่ง")
    enabled = models.BooleanField(default=False, verbose_name="เปิดส่งสำเนา")
    tier = models.CharField(max_length=1, choices=TIER_CHOICES, default='B', verbose_name="กลุ่ม")
    tier_manual = models.BooleanField(default=False, verbose_name="ล็อกกลุ่มเอง (ไม่คำนวณใหม่ทุกคืน)")
    interval_min = models.PositiveSmallIntegerField(null=True, blank=True,
                                                    verbose_name="รอบ (นาที) ว่าง = ตามกลุ่ม")
    offset_sec = models.PositiveIntegerField(default=0, verbose_name="วินาทีที่เลื่อนในรอบ")
    pause_until = models.DateTimeField(null=True, blank=True, verbose_name="หยุดส่งถึง")
    pause_reason = models.CharField(max_length=200, blank=True, default='', verbose_name="เหตุผลที่หยุด")
    events_per_day = models.PositiveIntegerField(default=0, verbose_name="รายการเข้า/ออกต่อวัน (30 วันล่าสุด)")
    last_seen_at = models.DateTimeField(null=True, blank=True, verbose_name="ส่งมาล่าสุด")
    last_saved = models.PositiveIntegerField(default=0, verbose_name="แถวที่รับครั้งล่าสุด")
    last_pending = models.IntegerField(null=True, blank=True, verbose_name="ค้างในคิวตาชั่ง (ตาชั่งแจ้ง)")
    last_client_error = models.CharField(max_length=500, blank=True, default='', verbose_name="error ล่าสุดที่ตาชั่งแจ้ง")
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = 'weight_mirror_station_config'
        verbose_name = 'ตารางส่งสำเนาข้อมูลชั่ง'
        verbose_name_plural = 'ตารางส่งสำเนาข้อมูลชั่ง'
        ordering = ['station_code']

    def __str__(self):
        return '%s %s' % (self.station_code, self.tier)


class WeightMirrorBatch(models.Model):
    """ชุดที่รับแล้ว (batch_id) กันบันทึกซ้ำเมื่อตาชั่งส่งชุดเดิมซ้ำ ; ลบทิ้งหลัง 7 วันโดย weight_mirror_schedule"""
    batch_id = models.CharField(max_length=80, unique=True)
    station_code = models.CharField(max_length=30, blank=True, default='', db_index=True)
    saved = models.PositiveIntegerField(default=0)
    received_at = models.DateTimeField(auto_now_add=True, db_index=True)

    class Meta:
        db_table = 'weight_mirror_batch'
        verbose_name = 'ชุดสำเนาที่รับแล้ว'
        verbose_name_plural = 'ชุดสำเนาที่รับแล้ว'

    def __str__(self):
        return self.batch_id
