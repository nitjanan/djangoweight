from datetime import timedelta
from decimal import Decimal

from django.contrib.auth.models import User
from django.test import TestCase
from rest_framework.test import APIClient

from weightapp.models import (
    BaseCompany, BaseLineType, BaseLossType, BaseMachineType, BaseSite, BaseWeightStation, BaseWeightType,
    Production, ProductionLossItem, ProductionMachineItem, Weight,
)


class ProductionBetweenApiTests(TestCase):
    """API ให้ fleet-dashboard ดึงข้อมูลปฏิบัติงานการผลิต: เวลาเป็นชั่วโมง มี loss/machine item ติดมาด้วย"""

    def setUp(self):
        self.client = APIClient()
        self.user = User.objects.create_user('fleet', 'f@f.com', 'pw12345!')
        self.company = BaseCompany.objects.create(name="ศิลาชัย", code="SLC")
        self.site = BaseSite.objects.create(
            base_site_id="009PL", base_site_name="โรงโม่ 1 SLC", s_comp=self.company,
            target=Decimal('150.00'))
        self.line = BaseLineType.objects.create(name="Line 1")
        self.jaw = BaseMachineType.objects.create(name="Jaw Crusher", kind='M')
        self.loss_type = BaseLossType.objects.create(name="เครื่องเสีย")

        # save() ของ Production แปลงเวลาจาก "ชม:นาที:วินาที" แล้วคิด plan/run/actual time เอง
        self.pd = Production.objects.create(
            site=self.site, line_type=self.line, company=self.company, created='2026-09-01',
            goal=Decimal('1200'), production_volume=Decimal('1100.50'),
            plan_start_time=timedelta(hours=8), plan_end_time=timedelta(hours=17),
            run_start_time=timedelta(hours=8), run_end_time=timedelta(hours=16, minutes=30),
            actual_start_time=timedelta(hours=8), actual_end_time=timedelta(hours=17),
            total_loss_time=timedelta(hours=1, minutes=30), uncontrol_time=timedelta(minutes=15),
        )
        ProductionLossItem.objects.create(
            production=self.pd, loss_type=self.loss_type, mc_type=self.jaw,
            loss_time=timedelta(hours=1, minutes=15))
        ProductionMachineItem.objects.create(
            production=self.pd, mc_type=self.jaw, mile_start=Decimal('100.00'), mile_end=Decimal('107.50'))
        # ตาชั่งโรงโม่ (weight_type id 2) = ยอดผลิตจริง ตาชั่งขาย (id 1) ไม่นับ
        sell = BaseWeightType.objects.create(id=1, name="ขาย")
        mill = BaseWeightType.objects.create(id=2, name="โรงโม่")
        mill_bws = BaseWeightStation.objects.create(id="BWS_MILL", des="ตาชั่งโรงโม่", weight_type=mill, company=self.company)
        sell_bws = BaseWeightStation.objects.create(id="BWS_SELL", des="ตาชั่งขาย", weight_type=sell, company=self.company)
        for n, (bws, day, tons) in enumerate([(mill_bws, '2026-09-01', '30.250'), (mill_bws, '2026-09-01', '20.000'),
                                              (sell_bws, '2026-09-01', '99.000'), (mill_bws, '2026-09-02', '5.000')]):
            Weight.objects.create(weight_id=5000 + n, bws=bws, site=self.site, date=day, doc_id='D%d' % n,
                                  weight_total=Decimal(tons))
        # อยู่นอกช่วงที่ขอ ต้องไม่ติดมา
        Production.objects.create(site=self.site, line_type=self.line, company=self.company, created='2026-10-01')

    def url(self, start, end):
        return f'/production/api/between/{start}/{end}/'

    def test_requires_login(self):
        res = self.client.get(self.url('2026-09-01', '2026-09-30'))
        self.assertIn(res.status_code, (401, 403))

    def test_returns_production_in_range_with_hours_and_items(self):
        self.client.force_authenticate(self.user)
        res = self.client.get(self.url('2026-09-01', '2026-09-30'))

        self.assertEqual(res.status_code, 200)
        self.assertEqual(len(res.data), 1)
        row = res.data[0]
        self.assertEqual(row['id'], self.pd.id)
        self.assertEqual(row['date'], '2026-09-01')
        self.assertEqual((row['site_id'], row['site_name'], row['company']), ('009PL', 'โรงโม่ 1 SLC', 'SLC'))
        self.assertEqual(row['site_target'], 150.0)
        self.assertEqual(row['line_type'], self.line.id)
        self.assertEqual(row['production_volume'], 1100.5)
        self.assertEqual(row['scale_tons'], 50.25)
        self.assertEqual(row['plan_hours'], 9.0)
        self.assertEqual(row['run_hours'], 8.5)
        self.assertEqual(row['loss_hours'], 1.5)
        self.assertEqual(row['uncontrol_hours'], 0.25)
        self.assertIsNone(row['working_hours'])

        self.assertEqual(row['losses'], [{
            'loss_type': self.loss_type.id, 'loss_type_name': 'เครื่องเสีย',
            'mc_type': self.jaw.id, 'mc_type_name': 'Jaw Crusher', 'mc_kind': 'M', 'hours': 1.25,
        }])
        self.assertEqual(row['machines'], [{
            'mc_type': self.jaw.id, 'mc_type_name': 'Jaw Crusher', 'mc_kind': 'M',
            'mile_start': 100.0, 'mile_end': 107.5, 'hours': 7.5,
        }])

    def test_rejects_bad_dates_and_ranges(self):
        self.client.force_authenticate(self.user)
        for start, end in (('2026-13-01', '2026-12-31'), ('2026-09-30', '2026-09-01'), ('2024-01-01', '2026-01-01')):
            with self.subTest(start=start, end=end):
                self.assertEqual(self.client.get(self.url(start, end)).status_code, 400)
