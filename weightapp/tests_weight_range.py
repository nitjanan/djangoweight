# -*- coding: utf-8 -*-
"""หน้า จัดการช่วงน้ำหนัก (views_weight_range.py)"""
from decimal import Decimal

from django.contrib.auth.models import Permission, User
from django.test import TestCase, override_settings
from django.urls import reverse

from weightapp.models import (BaseCompany, BaseCompanyMapBaseCustomer, CarryingweightRate,
                              InternationalFreightRate, InternationalFreightRateTeam, UserProfile)


# ปิด whitenoise manifest ใน test เพราะไม่ได้รัน collectstatic
@override_settings(STATICFILES_STORAGE='django.contrib.staticfiles.storage.StaticFilesStorage')
class WeightRangePageTests(TestCase):

    @classmethod
    def setUpTestData(cls):
        cls.company = BaseCompany.objects.create(name='ศิลาชัย', code='SLC')
        cls.used = CarryingweightRate.objects.create(name='0-35', description='น้ำหนัก 0 ถึง 35 ตัน',
                                                     min_weight=0, max_weight=35)
        cls.free = CarryingweightRate.objects.create(name='40.01 ขึ้นไป', description='น้ำหนัก 40.01 ขึ้นไป',
                                                     min_weight=Decimal('40.01'), max_weight=9999999)
        place = BaseCompanyMapBaseCustomer.objects.create(name='ศิลาชัย', base_company=cls.company)
        rate = InternationalFreightRate.objects.create(origin=place, destination=place)
        cls.price = InternationalFreightRateTeam.objects.create(international_freight_rate=rate,
                                                                weight_carried=cls.used)

    def setUp(self):
        self.login('editor', 'change_carryingweightrate', 'delete_carryingweightrate')

    def login(self, username, *perms):
        user = User.objects.create_user(username, username + '@t.com', 'pw12345!')
        UserProfile.objects.create(user=user).company.add(self.company)
        user.user_permissions.add(*Permission.objects.filter(codename__in=perms))
        self.client.force_login(user)
        session = self.client.session
        session['company_code'] = 'SLC'
        session['company'] = 'ศิลาชัย'
        session.save()

    def create(self, **data):
        return self.client.post(reverse('createWeightRange'), data)

    # ---------- สิทธิ์ ----------

    def test_pages_need_permission(self):
        self.login('viewer')
        for url in (reverse('settingWeightRange'), reverse('createWeightRange'),
                    reverse('editWeightRange', args=[self.free.id]),
                    reverse('deleteWeightRange', args=[self.free.id])):
            self.assertEqual(self.client.get(url).status_code, 403, url)

    def test_links_shown_only_with_permission(self):
        pages = (reverse('viewInternationalFreightRate'), reverse('createInternationalFreightRate'))
        link = 'href="%s"' % reverse('settingWeightRange')
        for page in pages:
            self.assertContains(self.client.get(page), link)
        self.login('viewer')
        for page in pages:
            self.assertNotContains(self.client.get(page), link)

    # ---------- เพิ่ม ----------

    def test_create_fills_texts_from_range(self):
        for low, high, name, description in (
                ('35.01', '40', '35.01-40', 'น้ำหนัก 35.01 ถึง 40 ตัน'),
                ('50.01', '', '50.01 ขึ้นไป', 'น้ำหนัก 50.01 ตันขึ้นไป'),
                ('0', '', 'เหมาทุกน้ำหนัก', 'เหมาทุกน้ำหนัก')):
            self.assertRedirects(self.create(min_weight=low, max_weight=high), reverse('settingWeightRange'))
            self.assertEqual(CarryingweightRate.objects.get(name=name).description, description)
        self.assertEqual(CarryingweightRate.objects.get(name='50.01 ขึ้นไป').max_weight, Decimal('999999.99'))

    def test_new_range_is_in_rate_form_choices(self):
        self.create(min_weight='35.01', max_weight='40')
        choices = self.client.get(reverse('weightRangeChoices')).json()
        self.assertIn('น้ำหนัก 35.01 ถึง 40 ตัน', [c[1] for c in choices])

    def test_create_rejects_bad_ranges(self):
        count = CarryingweightRate.objects.count()
        for data in ({'min_weight': '40', 'max_weight': '35'}, {'min_weight': '-1', 'max_weight': '35'},
                     {'min_weight': '', 'max_weight': '35'},
                     {'min_weight': '0', 'max_weight': '35', 'name': 'ชื่ออื่น'},      # ช่วงซ้ำ
                     {'min_weight': '40.01', 'max_weight': '', 'name': 'ชื่ออื่น'},    # ซ้ำแบบขึ้นไป
                     {'min_weight': '0', 'max_weight': '20', 'name': '0-35'}):        # ชื่อซ้ำ
            response = self.create(**data)
            self.assertEqual(response.status_code, 200, data)
            self.assertTrue(response.context['form'].errors, data)
        self.assertEqual(CarryingweightRate.objects.count(), count)

    # ---------- แก้ไข ----------

    def test_used_range_only_text_changes(self):
        self.client.post(reverse('editWeightRange', args=[self.used.id]),
                         {'description': 'ไม่เกิน 35 ตัน', 'name': 'x', 'min_weight': '5', 'max_weight': '9'})
        self.used.refresh_from_db()
        self.assertEqual((self.used.description, self.used.name, self.used.min_weight, self.used.max_weight),
                         ('ไม่เกิน 35 ตัน', '0-35', Decimal('0'), Decimal('35')))

    def test_free_range_can_change(self):
        url = reverse('editWeightRange', args=[self.free.id])
        self.assertIsNone(self.client.get(url).context['form'].initial['max_weight'])
        self.client.post(url, {'min_weight': '41', 'max_weight': '45'})
        self.free.refresh_from_db()
        self.assertEqual((self.free.name, self.free.max_weight), ('41-45', Decimal('45')))

    # ---------- ลบ ----------

    def test_used_range_cannot_be_deleted(self):
        response = self.client.post(reverse('deleteWeightRange', args=[self.used.id]))
        self.assertContains(response, 'ลบไม่ได้')
        self.assertTrue(InternationalFreightRateTeam.objects.filter(id=self.price.id).exists())

    def test_free_range_can_be_deleted(self):
        self.client.post(reverse('deleteWeightRange', args=[self.free.id]))
        self.assertFalse(CarryingweightRate.objects.filter(id=self.free.id).exists())
