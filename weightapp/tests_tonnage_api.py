from decimal import Decimal

from django.contrib.auth.models import User
from django.test import TestCase
from rest_framework.test import APIClient

from weightapp.models import BaseCompany, BaseWeightStation, BaseWeightType, Weight


class TonnageMonthlyApiTests(TestCase):
    """ยอดตันรายเดือนต่อบริษัทเจ้าของตาชั่ง/ชนิดตาชั่ง ให้ fleet-dashboard คิดบาท/ตัน"""

    def setUp(self):
        self.client = APIClient()
        self.user = User.objects.create_user('fleet', 'f@f.com', 'pw12345!')
        kt = BaseCompany.objects.create(name="กงตาก", code="KT")
        port = BaseCompany.objects.create(name="ท่าเรือกระบี่", code="STPK")
        sell = BaseWeightType.objects.create(id=1, name="ขาย")
        mill = BaseWeightType.objects.create(id=2, name="โรงโม่")
        kt_mill = BaseWeightStation.objects.create(id="KT_MILL", weight_type=mill, company=kt)
        kt_sell = BaseWeightStation.objects.create(id="KT_SELL", weight_type=sell, company=kt)
        port_sell = BaseWeightStation.objects.create(id="P_SELL", weight_type=sell, company=port)
        tickets = [
            (kt_mill, '2026-09-01', '30.250', False), (kt_mill, '2026-09-30', '20.000', False, ''),
            (kt_mill, '2026-09-20', '3.000', False, 'บ่อ(เสี่ยอ้อ)'),
            (kt_mill, '2026-09-15', '99.000', True),  # ยกเลิก ไม่นับ
            (kt_mill, '2026-10-01', '5.000', False), (kt_sell, '2026-09-02', '7.000', False),
            (port_sell, '2026-09-03', '1000.500', False),
            (kt_mill, '2026-11-01', '1.000', False),  # นอกช่วง
        ]
        for n, (bws, day, tons, cancel, *mill) in enumerate(tickets):
            Weight.objects.create(weight_id=9000 + n, bws=bws, date=day, doc_id='D%d' % n,
                                  weight_total=Decimal(tons), is_cancel=cancel,
                                  mill_name=mill[0] if mill else None)

    def get(self, start, end):
        return self.client.get(f'/tonnage/api/between/{start}/{end}/')

    def test_requires_login(self):
        self.assertIn(self.get('2026-09-01', '2026-10-31').status_code, (401, 403))

    def test_monthly_tons_per_company_and_weight_type(self):
        self.client.force_authenticate(self.user)
        res = self.get('2026-09-01', '2026-10-31')
        self.assertEqual(res.status_code, 200)
        self.assertEqual(res.json(), [
            {'month': '2026-09-01', 'company': 'KT', 'weight_type': 1, 'mill': '', 'tons': 7.0,
             'tickets': 1},
            {'month': '2026-09-01', 'company': 'KT', 'weight_type': 2, 'mill': '', 'tons': 50.25,
             'tickets': 2},
            {'month': '2026-09-01', 'company': 'KT', 'weight_type': 2, 'mill': 'บ่อ(เสี่ยอ้อ)',
             'tons': 3.0, 'tickets': 1},
            {'month': '2026-09-01', 'company': 'STPK', 'weight_type': 1, 'mill': '',
             'tons': 1000.5, 'tickets': 1},
            {'month': '2026-10-01', 'company': 'KT', 'weight_type': 2, 'mill': '', 'tons': 5.0,
             'tickets': 1},
        ])

    def test_bad_dates(self):
        self.client.force_authenticate(self.user)
        self.assertEqual(self.get('2026-13-01', '2026-10-31').status_code, 400)
        self.assertEqual(self.get('2026-10-31', '2026-09-01').status_code, 400)
        self.assertEqual(self.get('2025-01-01', '2026-10-31').status_code, 400)


class TruckTonnageMonthlyApiTests(TestCase):
    """ตัน/เที่ยวรายเดือนต่อทะเบียนรถ เฉพาะตาชั่งผลิต"""

    def setUp(self):
        self.client = APIClient()
        self.user = User.objects.create_user('fleet', 'f@f.com', 'pw12345!')
        kt = BaseCompany.objects.create(name="กงตาก", code="KT")
        krd = BaseCompany.objects.create(name="กงตาก 3", code="KRD")
        sell = BaseWeightType.objects.create(id=1, name="ขาย")
        mill = BaseWeightType.objects.create(id=2, name="ผลิต")
        kt_mill = BaseWeightStation.objects.create(id="KT_MILL", weight_type=mill, company=kt)
        krd_mill = BaseWeightStation.objects.create(id="KRD_MILL", weight_type=mill, company=krd)
        kt_sell = BaseWeightStation.objects.create(id="KT_SELL", weight_type=sell, company=kt)
        tickets = [
            (kt_mill, '2026-09-01', '20.000', '82-1254', False),
            (kt_mill, '2026-09-02', '21.500', '82- 1254', False),  # ช่องว่างต่างกัน คันเดียวกัน
            (krd_mill, '2026-09-03', '15.000', '82-1254', False),
            (kt_mill, '2026-09-04', '99.000', '82-1254', True),  # ยกเลิก
            (kt_sell, '2026-09-05', '30.000', '82-1254', False),  # ตาชั่งขาย ไม่นับ
            (kt_mill, '2026-09-06', '10.000', None, False),  # ไม่มีทะเบียน
            (kt_mill, '2026-10-01', '18.000', '70-0001', False),
        ]
        for n, (bws, day, tons, plate, cancel) in enumerate(tickets):
            Weight.objects.create(weight_id=9100 + n, bws=bws, date=day, doc_id='T%d' % n,
                                  weight_total=Decimal(tons), car_registration_name=plate,
                                  is_cancel=cancel)

    def get(self, start, end):
        return self.client.get(f'/tonnage/api/trucks/between/{start}/{end}/')

    def test_requires_login(self):
        self.assertIn(self.get('2026-09-01', '2026-10-31').status_code, (401, 403))

    def test_monthly_tons_per_company_and_plate(self):
        self.client.force_authenticate(self.user)
        res = self.get('2026-09-01', '2026-10-31')
        self.assertEqual(res.status_code, 200)
        self.assertEqual(res.json(), [
            {'month': '2026-09-01', 'company': 'KRD', 'plate': '82-1254', 'tons': 15.0,
             'tickets': 1},
            {'month': '2026-09-01', 'company': 'KT', 'plate': '82-1254', 'tons': 41.5,
             'tickets': 2},
            {'month': '2026-10-01', 'company': 'KT', 'plate': '70-0001', 'tons': 18.0,
             'tickets': 1},
        ])

    def test_bad_dates(self):
        self.client.force_authenticate(self.user)
        self.assertEqual(self.get('2026-10-31', '2026-09-01').status_code, 400)
