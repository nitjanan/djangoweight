# -*- coding: utf-8 -*-
"""issue #137 : บัญชีแบ่งนามที่จ่าย แล้วออกไฟล์บัญชีทีละนาม

กติกา (ตามที่บัญชีทำจริง : ดูจากใบปะหน้าเหมือง ไม่ได้ดูรายเที่ยว)
  - แถวทีม = เส้นทาง × หิน(ช่วงน้ำหนัก) × ทีม แบบใบปะหน้า ของทุกต้นทางทั้งเดือน (ทำจากแท็บที่เห็นทุกต้นทางเท่านั้น)
  - เป้า = นามไหนจ่ายหินชนิดไหนกี่ตัน (ได้มาก่อน) แล้วแบ่งแถวทีมจากกองกลางให้ครบเป้า
  - ปกติเลือกนามให้ทั้งแถว · แถวเดียวแบ่งให้หลายนามได้โดยกรอกตัน · ไม่ได้เลือก = ค้าง stock
  - ห้ามเกินตันของแถว / เกินเป้า / เลือกหินที่ไม่มีเป้า · นามที่ยังไม่ครบเป้าออกไฟล์ไม่ได้
  - ไฟล์ของนาม : เที่ยวของแถวที่รับ น้ำหนักจริง · แถวที่แบ่ง เขียนสัดส่วนลง AD ให้ชีตสรุปคูณเอง
    หัวเอกสารเป็นชื่อนาม · สรุปจ่ายรถร่วมหักค่าน้ำมันทั้งเดือนของทีมจากชีต oil (สูตรของ template)
"""
import io
import json
from unittest import mock
from datetime import date
from decimal import Decimal
from urllib.parse import quote

import openpyxl
from django.contrib.auth.models import User
from django.core.cache import cache
from django.test import TestCase, override_settings

from weightapp import views
from weightapp.models import (BaseBusiness, BaseCompany, BaseCompanyMapBaseCustomer, BaseCustomer,
                              BaseWeightStation, BaseWeightType, ExportDocumentPayerAllocation,
                              ExportDocumentPayerRowAllocation, INTERNATIONAL_FREIGHT_RATE_FIRST_DATE,
                              InternationalFreightRate, InternationalFreightRateTeam, UserProfile, Weight)

MONTH = date(2026, 8, 1)
STONE_2 = 'หิน 2 นิ้ว'
STONE_6 = 'หิน 6 นิ้ว'
OWN_PORT = 'ท่าเรือสุราษฎร์'
OTHER_PORT = 'ท่าเรือบริษัทอื่น'


@override_settings(STATICFILES_STORAGE='django.contrib.staticfiles.storage.StaticFilesStorage')
class PayerAllocationTests(TestCase):

    @classmethod
    def setUpTestData(cls):
        BaseBusiness.objects.create(id=1, name='ขายหินในประเทศ')
        BaseBusiness.objects.create(id=views.EXPORT_DOC_OWN_PORT_BIZ_ID, name='ขายหินส่งออก')
        BaseWeightType.objects.create(id=views.EXPORT_DOC_OTHER_PORT_WEIGHT_TYPE_ID, name='ขาย')
        cls.mine = BaseCompany.objects.create(name='ศิลาชัย', code='SLC', biz_id=1)
        cls.creative = BaseCompany.objects.create(name='ครีเอทีฟ', code='CTM', biz_id=1)
        port = BaseCompany.objects.create(name='ท่าเรือสุราษฏร์', code='STPS',
                                          biz_id=views.EXPORT_DOC_OWN_PORT_BIZ_ID)
        BaseCompany.objects.create(name='ร้อยเกาะ', code='ROI')   # ผู้รับเงิน : ไม่ใช่นามที่จ่าย
        for sid, company in (('W1A', cls.mine), ('P1V', port)):
            BaseWeightStation.objects.create(
                id=sid, company=company, weight_type_id=views.EXPORT_DOC_OTHER_PORT_WEIGHT_TYPE_ID)
        maps = {}
        for code, name, company in (('06-V-011', 'ศิลาชัยสุราษฎร์', cls.mine),
                                    ('06-V-013', OWN_PORT, port),
                                    ('06-V-900', OTHER_PORT, None)):
            BaseCustomer.objects.create(customer_id=code, customer_name=name)
            maps[code] = BaseCompanyMapBaseCustomer.objects.create(
                name=name, base_customer_id=code, base_company=company, is_export_destination=True)
        for dest in ('06-V-013', '06-V-900'):
            InternationalFreightRate.objects.create(origin=maps['06-V-011'], destination=maps[dest],
                                                    effective_date=INTERNATIONAL_FREIGHT_RATE_FIRST_DATE)
        # แถวทีม 3 แถว (ทีม A ทั้งหมด) :
        #   ศิลาชัย -> ท่าเรือสุราษฎร์ หิน 2 นิ้ว 44.260 (ใบท่าเรือ ปลายทางน้อยกว่า)
        #   ศิลาชัย -> ท่าเรือบริษัทอื่น หิน 2 นิ้ว 41.500 · หิน 6 นิ้ว 29.500
        cls.trip(10, 'P1V', '06-V-011', STONE_2, '44.260', '44.380')
        cls.trip(30, 'W1A', '06-V-900', STONE_2, '42.000', '41.500')
        cls.trip(31, 'W1A', '06-V-900', STONE_6, '30.000', '29.500')

        cls.user = User.objects.create_user('acc', 'a@t.com', 'pw12345!')
        UserProfile.objects.create(user=cls.user).company.add(
            *BaseCompany.objects.filter(code__in=('ROI', 'SLC')))

    @staticmethod
    def trip(weight_id, bws_id, customer_id, stone, weight_total, origin_weight):
        Weight.objects.create(
            weight_id=weight_id, date=date(2026, 8, 10), bws_id=bws_id, customer_id=customer_id,
            customer_name=BaseCustomer.objects.get(pk=customer_id).customer_name,
            carry_type_name=views.EXPORT_DOC_CARRY_TYPE, is_cancel=False, car_team_name='ทีม A',
            car_registration_name='83-2751', doc_id=str(weight_id), stone_type_name=stone,
            weight_total=Decimal(weight_total), origin_weight=Decimal(origin_weight))

    def setUp(self):
        cache.clear()
        self.client.force_login(self.user)
        self.useTab('ROI')

    def useTab(self, code):
        session = self.client.session
        session['company_code'] = code
        session.save()

    def page(self):
        return self.client.get('/exportDocument/payer/old/', {'month': '2026-08'})

    def plan(self):
        return self.page().context['plan']

    @staticmethod
    def team_rows(plan):
        """{(ปลายทาง, หิน): แถวทีม}"""
        return {(r['destination'], r['stone']): r
                for g in plan['groups'] for p in g['products'] for r in p['rows']}

    def save(self, modes=None, splits=None, targets=None):
        """modes = {(ปลายทาง, หิน): บริษัท | 'split'} · splits = {((ปลายทาง, หิน), บริษัท): ตัน}
        targets = {(บริษัท, หิน): ตัน} · แถวที่ไม่ได้ระบุ = ค้าง stock"""
        plan = self.plan()
        data = {'month': '2026-08'}
        for i, s in enumerate(plan['stones']):
            data['stone-%d' % i] = s['stone']
            for (company, stone), tons in (targets or {}).items():
                if stone == s['stone']:
                    data['target-%d-%d' % (company.id, i)] = tons
        for where, row in self.team_rows(plan).items():
            data['row-%d' % row['index']] = row['key']
            mode = (modes or {}).get(where)
            data['mode-%d' % row['index']] = (mode if isinstance(mode, str) else
                                              str(mode.id) if mode else '')
        for (where, company), tons in (splits or {}).items():
            data['split-%d-%d' % (company.id, self.team_rows(plan)[where]['index'])] = tons
        return self.client.post('/exportDocument/payer/old/', data, follow=True)

    def targets(self):
        """เป้า : ศิลาชัย หิน 2 นิ้ว 64.26 · ครีเอทีฟ หิน 2 นิ้ว 21.5"""
        return {(self.mine, STONE_2): '64.26', (self.creative, STONE_2): '21.5'}

    def allocate(self):
        """ศิลาชัย : ท่าเรือเราทั้งแถว 44.26 + แบ่งแถวท่าเรือบริษัทอื่นหิน 2 นิ้ว 20 ตัน = ครบเป้า 64.26
        ครีเอทีฟ : อีก 21.5 ตัน = ครบเป้า · หิน 6 นิ้ว ค้าง stock"""
        return self.save(modes={(OWN_PORT, STONE_2): self.mine, (OTHER_PORT, STONE_2): 'split'},
                         splits={((OTHER_PORT, STONE_2), self.mine): '20',
                                 ((OTHER_PORT, STONE_2), self.creative): '21.5'},
                         targets=self.targets())

    # ---------- หน้าแบ่งนาม ----------

    def test_team_rows_like_mine_cover(self):
        plan = self.plan()
        rows = self.team_rows(plan)
        self.assertEqual({k: (r['trips'], r['tons']) for k, r in rows.items()},
                         {(OWN_PORT, STONE_2): (1, Decimal('44.260')),
                          (OTHER_PORT, STONE_2): (1, Decimal('41.500')),
                          (OTHER_PORT, STONE_6): (1, Decimal('29.500'))})
        self.assertEqual([g['label'] for g in plan['groups']],
                         ['ศิลาชัยสุราษฎร์-ท่าเรือบริษัทอื่น', 'ศิลาชัยสุราษฎร์-ท่าเรือสุราษฎร์'])
        self.assertTrue(all(r['team'] == 'ทีม A' and r['mode'] == '' for r in rows.values()))
        self.assertEqual([(s['stone'], s['tons'], s['stock']) for s in plan['stones']],
                         [(STONE_2, Decimal('85.760'), Decimal('85.760')),
                          (STONE_6, Decimal('29.500'), Decimal('29.500'))])
        names = [c['name'] for c in plan['companies']]
        self.assertIn('ครีเอทีฟ', names)
        self.assertNotIn('ร้อยเกาะ', names)
        self.assertTrue(plan['can_export'])

    def test_team_rows_know_origin_company(self):
        """ปุ่มแบ่งอัตโนมัติให้นามได้แถวจากต้นทางของตัวเองก่อน : แถวต้องรู้บริษัทเจ้าของต้นทาง
        ทั้งเที่ยวที่ชั่งที่เหมือง (W1A) และที่ท่าเรือ (P1V) ต้นทาง = ศิลาชัยสุราษฎร์ ของบริษัทศิลาชัย"""
        page = self.page()
        rows = self.team_rows(page.context['plan'])
        self.assertEqual({k: r['origin_company_id'] for k, r in rows.items()},
                         {k: self.mine.id for k in rows})
        self.assertEqual(page.content.decode('utf-8').count('data-origin-company="%d"' % self.mine.id), 3)

    def test_tab_not_in_user_profile_is_refused(self):
        """ปลอมแท็บร้อยเกาะใน session (setSessionCompany รับรหัสอะไรก็ได้) : ดู / บันทึก / ออกไฟล์ไม่ได้"""
        other = User.objects.create_user('mine2', 'b@t.com', 'pw12345!')
        UserProfile.objects.create(user=other).company.add(self.mine)
        self.client.force_login(other)
        self.useTab('ROI')
        self.assertEqual(self.page().status_code, 403)
        response = self.client.post('/exportDocument/payer/old/', {
            'month': '2026-08', 'stone-0': STONE_2, 'target-%d-0' % self.mine.id: '10'})
        self.assertEqual(response.status_code, 403)
        self.assertFalse(ExportDocumentPayerAllocation.objects.exists())
        self.assertEqual(self.download(self.mine).status_code, 403)

    def test_mine_tab_cannot_allocate(self):
        """ยอดต้องเป็นของทุกต้นทาง แท็บเหมืองเห็นไม่ครบ"""
        self.useTab('SLC')
        page = self.page()
        self.assertIsNone(page.context['plan'])
        self.assertIn('แท็บ <strong>ร้อยเกาะ</strong>', page.content.decode('utf-8'))

    def test_whole_row_and_split_then_edit(self):
        self.allocate()
        saved = {(a.destination, a.company_id): a.tons
                 for a in ExportDocumentPayerRowAllocation.objects.filter(month=MONTH)}
        self.assertEqual(saved, {(OWN_PORT, self.mine.id): None,
                                 (OTHER_PORT, self.mine.id): Decimal('20.000'),
                                 (OTHER_PORT, self.creative.id): Decimal('21.500')})
        plan = self.plan()
        rows = self.team_rows(plan)
        self.assertEqual(rows[(OWN_PORT, STONE_2)]['mode'], str(self.mine.id))
        self.assertEqual(rows[(OTHER_PORT, STONE_2)]['mode'], views.EXPORT_DOC_PAYER_SPLIT)
        self.assertEqual(rows[(OTHER_PORT, STONE_6)]['stock'], Decimal('29.500'))
        stone2 = plan['stones'][0]
        chosen = {c['company_id']: c['chosen'] for c in stone2['cells']}
        self.assertEqual(chosen[self.mine.id], Decimal('64.260'))     # 44.260 ทั้งแถว + 20
        self.assertEqual(chosen[self.creative.id], Decimal('21.500'))
        self.assertEqual(stone2['stock'], Decimal('0'))
        self.assertEqual(plan['stones'][1]['stock'], Decimal('29.500'))

        self.assertTrue(all(c['complete'] for c in plan['companies'] if c['id'] in (self.mine.id, self.creative.id)))

        # แก้ : แถวที่แบ่งไว้ให้ครีเอทีฟทั้งแถว (เป้า 41.5) · ท่าเรือเรากลับเป็นค้าง stock
        self.save(modes={(OTHER_PORT, STONE_2): self.creative}, targets={(self.creative, STONE_2): '41.5'})
        saved = {(a.destination, a.company_id): a.tons
                 for a in ExportDocumentPayerRowAllocation.objects.filter(month=MONTH)}
        self.assertEqual(saved, {(OTHER_PORT, self.creative.id): None})
        self.assertEqual(ExportDocumentPayerRowAllocation.objects.get().updated_by, self.user)

    def test_split_over_row_is_rejected(self):
        response = self.save(modes={(OTHER_PORT, STONE_2): 'split'},
                             splits={((OTHER_PORT, STONE_2), self.mine): '30',
                                     ((OTHER_PORT, STONE_2), self.creative): '20'},
                             targets={(self.mine, STONE_2): '30', (self.creative, STONE_2): '20'})
        self.assertIn('เกินยอดของแถว', response.content.decode('utf-8'))
        self.assertFalse(ExportDocumentPayerRowAllocation.objects.exists())

    def test_bad_input_saves_nothing(self):
        self.save(modes={(OWN_PORT, STONE_2): self.mine}, targets={(self.mine, STONE_2): '-1'})
        self.save(modes={(OTHER_PORT, STONE_2): 'split'}, splits={((OTHER_PORT, STONE_2), self.mine): 'abc'})
        self.assertFalse(ExportDocumentPayerRowAllocation.objects.exists())
        self.assertFalse(ExportDocumentPayerAllocation.objects.exists())

    def test_targets_compare_with_chosen_rows(self):
        self.save(modes={(OWN_PORT, STONE_2): self.mine},
                  targets={(self.mine, STONE_2): '50', (self.creative, STONE_6): '29.5'})
        target = ExportDocumentPayerAllocation.objects.get(month=MONTH, company=self.mine)
        self.assertEqual((target.stone_type_name, target.tons, target.updated_by),
                         (STONE_2, Decimal('50.000'), self.user))
        plan = self.plan()
        cell = next(c for c in plan['stones'][0]['cells'] if c['company_id'] == self.mine.id)
        self.assertEqual((cell['target'], cell['chosen'], cell['status'], cell['gap']),
                         (Decimal('50.000'), Decimal('44.260'), 'short', Decimal('5.740')))
        # มีเป้าแต่ยังไม่ครบ : ติ๊กเป็นนามของเดือนนี้ แต่ออกไฟล์ไม่ได้
        companies = {c['id']: c for c in plan['companies']}
        self.assertEqual((companies[self.mine.id]['complete'], companies[self.mine.id]['problems']),
                         (False, [STONE_2]))
        self.assertEqual((companies[self.creative.id]['selected'], companies[self.creative.id]['tons']),
                         (True, Decimal('0')))
        self.assertTrue(plan['can_export'])      # ยังไม่ครบไม่ได้ผิด แค่นามนั้นยังออกไฟล์ไม่ได้
        self.assertIn('ยังแบ่งไม่ครบเป้า', self.download(self.mine).content.decode('utf-8'))

    def test_rows_need_a_target(self):
        response = self.save(modes={(OWN_PORT, STONE_2): self.mine})
        self.assertIn('ยังไม่ได้ตั้งเป้า', response.content.decode('utf-8'))
        self.assertFalse(ExportDocumentPayerRowAllocation.objects.exists())

    def test_rows_cannot_go_over_target(self):
        """เป้าศิลาชัย 50 : ท่าเรือเรา 44.26 + บริษัทอื่น 41.5 ทั้งแถว = 85.76 เกินเป้า"""
        response = self.save(modes={(OWN_PORT, STONE_2): self.mine, (OTHER_PORT, STONE_2): self.mine},
                             targets={(self.mine, STONE_2): '50'})
        self.assertIn('เกินเป้า', response.content.decode('utf-8'))
        self.assertFalse(ExportDocumentPayerRowAllocation.objects.exists())
        # แบ่งแถวที่สองเอาแค่ที่ขาด 5.74 = ครบเป้าพอดี ออกไฟล์ได้
        self.save(modes={(OWN_PORT, STONE_2): self.mine, (OTHER_PORT, STONE_2): 'split'},
                  splits={((OTHER_PORT, STONE_2), self.mine): '5.74'},
                  targets={(self.mine, STONE_2): '50'})
        mine = next(c for c in self.plan()['companies'] if c['id'] == self.mine.id)
        self.assertEqual((mine['tons'], mine['complete']), (Decimal('50.000'), True))
        self.assertEqual(self.download(self.mine)['Content-Type'],
                         'application/vnd.openxmlformats-officedocument.spreadsheetml.sheet')

    def test_export_page_links_payer_page_only_in_sees_all_tab(self):
        html = self.client.get('/exportDocument/', {'month': '2026-08'}).content.decode('utf-8')
        self.assertIn('/exportDocument/payer/?month=2026-08', html)
        self.useTab('SLC')
        html = self.client.get('/exportDocument/', {'month': '2026-08'}).content.decode('utf-8')
        self.assertNotIn('/exportDocument/payer/?month=', html)

    # ---------- ไฟล์ของนาม ----------

    def download(self, company):
        return self.client.get('/exportDocument/payer/excel/', {'month': '2026-08', 'company': company.id})

    def trip_cells(self, wb):
        """{เลขที่ชั่ง: (J นน.ต้นทาง, K นน.ปลายทาง, สัดส่วน)}
        สัดส่วน = ค่าที่สูตร AD หาได้จากชีตซ่อน สัดส่วนนาม ด้วยคีย์ของแถว (None = ทั้งเที่ยว)"""
        ws = wb['บันทึกรายเที่ยว']
        table = {}
        if views.EXPORT_DOC_PAYER_SHARE_SHEET in wb.sheetnames:
            shares = wb[views.EXPORT_DOC_PAYER_SHARE_SHEET]
            self.assertEqual(shares.sheet_state, 'hidden')
            table = {shares.cell(row=r, column=1).value: shares.cell(row=r, column=2).value
                     for r in range(2, shares.max_row + 1)}
        first = views.EXPORT_DOC_FIRST_DATA_ROW
        out = {}
        for row in range(first, first + 10):
            doc = ws.cell(row=row, column=9).value
            if doc:
                ad = ws.cell(row=row, column=views.EXPORT_DOC_PAYER_SHARE_COL).value
                if ad is not None:
                    self.assertIn('VLOOKUP($I%d&"|"&$B%d&"|"&$F%d' % (row, row, row), ad)
                key = views._exportDocumentPayerShareKey(doc, ws.cell(row=row, column=2).value,
                                                         ws.cell(row=row, column=6).value)
                out[doc] = (ws.cell(row=row, column=10).value, ws.cell(row=row, column=11).value,
                            table.get(key))
        return out

    def test_sort_filters_on_list_sheets_only(self):
        """ปุ่มกรอง / เรียงเฉพาะชีตที่เรียงแล้วยอดไม่เพี้ยน · ปะหน้า / รายการมาตรฐาน ไม่ใส่"""
        self.allocate()
        wb = openpyxl.load_workbook(io.BytesIO(self.download(self.mine).content))
        self.assertTrue(wb[views.EXPORT_DOC_EXPRESS_SHEET].auto_filter.ref.startswith('A4:I'))
        self.assertEqual(wb['บันทึกรายเที่ยว'].auto_filter.ref, 'A5:M10005')
        # สรุปจ่ายรถร่วม : กรองได้ มีคอลัมน์ P ทีม ทุกแถว (คอลัมน์ช่วย R-BE ยังซ่อน)
        pay = wb['สรุปจ่ายรถร่วม']
        self.assertEqual((pay.auto_filter.ref, pay['P2'].value), ('A4:Q704', 'ทีม'))
        self.assertEqual(pay['P704'].value, '=IF($AD704="","",IF($AF704="",$A704,$AF704))')
        self.assertFalse(pay.column_dimensions['P'].hidden)
        self.assertEqual([(d.min, d.max) for d in pay.column_dimensions.values() if d.min > 16 and d.hidden], [(18, 57)])
        # คอลัมน์ A ปนชื่อทีมกับเส้นทาง : ไม่มีปุ่มกรอง ใช้คอลัมน์ Q แทน (คอลัมน์ช่วยเดิมของ Q ย้ายไป BB)
        self.assertEqual([(c.colId, c.hiddenButton) for c in pay.auto_filter.filterColumn], [(0, True)])
        self.assertEqual((pay['Q2'].value, pay['Q5'].value),
                         ('ต้นทาง-ปลายทาง', '=IF($AD5="D",INDEX($AY$5:$AY$404,$AC5),"")'))
        self.assertIn('MATCH(1,', pay['BB5'].value)
        self.assertEqual(pay['W5'].value, '=IF($V5="","",INDEX($BB$5:$BB$404,$V5))')
        for name in ('ปะหน้าจ่ายรถร่วม', 'สรุปหน้าเหมือง', 'รายการมาตรฐาน', 'oil'):
            self.assertIsNone(wb[name].auto_filter.ref, name)
        # คำนวณค่าขนส่ง : ชุดข้อมูลนี้ไม่มีชุดราคา (สัญญาไม่มีแถวทีม) -> ไม่มีปุ่ม สูตรคงเดิม
        # กรณีมีชุดราคาดู test_rate_sheet_sort_filter_needs_unique_rows_in_formula_range
        calc = wb[views.EXPORT_DOC_RATE_SHEET]
        self.assertIsNone(calc.auto_filter.ref)
        self.assertTrue(str(calc['R204'].value).startswith('='))

    def test_rate_sheet_sort_filter_needs_unique_rows_in_formula_range(self):
        """คีย์ซ้ำ / แถวเกินช่วงสูตร = เรียงแล้วยอดเปลี่ยน : ไม่ใส่ปุ่ม คงสูตรไว้"""
        wb = openpyxl.Workbook()
        ws = wb.active
        ws['R204'] = '=1'
        row = {'team': 'ทีม A', 'origin': 'ต้นทาง', 'destination': 'ปลายทาง', 'weight_carried': '0-35', 'stone': STONE_2}
        self.assertFalse(views._exportDocumentRateSheetSortFilter(ws, [row, dict(row)]))
        many = [dict(row, team='ทีม %03d' % i) for i in range(views.EXPORT_DOC_RATE_MAX_ROWS + 1)]
        self.assertFalse(views._exportDocumentRateSheetSortFilter(ws, many))
        self.assertIsNone(ws.auto_filter.ref)
        self.assertEqual(ws['R204'].value, '=1')
        self.assertTrue(views._exportDocumentRateSheetSortFilter(ws, many[:3]))
        self.assertEqual(ws.auto_filter.ref, 'A4:R7')
        self.assertIsNone(ws['R204'].value)

    def test_payer_file_keeps_real_weights(self):
        self.allocate()
        response = self.download(self.mine)
        self.assertEqual(response['Content-Type'],
                         'application/vnd.openxmlformats-officedocument.spreadsheetml.sheet')
        wb = openpyxl.load_workbook(io.BytesIO(response.content))
        self.assertEqual(wb['บันทึกรายเที่ยว']['F3'].value, 'ศิลาชัย')   # หัวปะหน้า / สรุปจ่าย ดึงจากช่องนี้
        cells = self.trip_cells(wb)
        self.assertEqual(set(cells), {'10', '30'})      # หิน 6 นิ้วค้าง stock ไม่อยู่ในไฟล์
        # น้ำหนักจริงทุกเที่ยว ไม่คูณสัดส่วน (เดิม 005062 กลายเป็น 0.00 / 0.22)
        self.assertEqual(cells['10'][:2], (44.38, 44.26))
        self.assertEqual(cells['30'][:2], (42.0, 41.5))
        self.assertIsNone(cells['10'][2])                         # ทั้งแถว = ไม่มีสัดส่วน
        self.assertAlmostEqual(cells['30'][2], 20 / 41.5)        # แบ่ง 20 จาก 41.5 ตัน

        # ชีตสรุปรวมจากคอลัมน์ช่วย AE / AF (= ค่าจริง × สัดส่วน) ของ template v22
        trip = wb['บันทึกรายเที่ยว']
        self.assertEqual(trip['AF6'].value, '=IF($M6="","",IF($AD6="",$M6,$M6*$AD6))')
        pay = wb['สรุปจ่ายรถร่วม']
        self.assertIn('บันทึกรายเที่ยว!$AF$6:$AF$10005', pay['AU5'].value)
        self.assertIn('บันทึกรายเที่ยว!$AE$6:$AE$10005', pay['AR5'].value)
        calc = wb['คำนวณค่าขนส่ง']
        self.assertIn('บันทึกรายเที่ยว!$AF$6:$AF$10005', calc['R5'].value)
        self.assertFalse([c.coordinate for row in calc.iter_rows(min_col=views.EXPORT_DOC_FUEL_TABLE_FIRST_COL + 5)
                          for c in row if c.value is not None])   # ไม่มีอะไรต่อท้ายตารางน้ำมัน X
        self.assertIn('oil', wb.sheetnames)
        # หักค่าน้ำมัน : สูตรของ template ยังอยู่ ช่อง "หักค่าใช้จ่าย" ดึงยอดรวมของทีมจากชีต oil
        for row in (views.EXPORT_DOC_PAY_FIRST_ROW, views.EXPORT_DOC_PAY_LAST_ROW):
            self.assertEqual(pay.cell(row=row, column=views.EXPORT_DOC_PAY_OIL_COL).value,
                             '=IF($AD{r}<>"T",0,ROUND(SUMIF(oil!$B$4:$B$63,$AF{r},oil!$AE$4:$AE$63),2))'
                             .format(r=row))

    def test_team_in_many_payers_warns_double_oil(self):
        """ชีต oil = น้ำมันทั้งเดือนของทีม : ทีมที่แบ่งให้หลายนามโดนหักเต็มทุกไฟล์ หน้าเว็บต้องเตือน"""
        self.assertEqual(self.plan()['multi_payer_teams'], [])
        self.allocate()     # ทีม A : ศิลาชัย + ครีเอทีฟ
        page = self.page()
        self.assertEqual(page.context['plan']['multi_payer_teams'],
                         [{'team': 'ทีม A', 'names': ['ครีเอทีฟ', 'ศิลาชัย']}])
        self.assertContains(page, 'payer-oil-multi')

    def test_other_payer_gets_its_split_only(self):
        self.allocate()
        wb = openpyxl.load_workbook(io.BytesIO(self.download(self.creative).content))
        cells = self.trip_cells(wb)
        self.assertEqual(set(cells), {'30'})
        self.assertEqual(cells['30'][:2], (42.0, 41.5))
        self.assertAlmostEqual(cells['30'][2], 21.5 / 41.5)
        self.assertEqual(wb['บันทึกรายเที่ยว']['F3'].value, 'ครีเอทีฟ')

    def test_all_payers_file_joins_every_payer(self):
        """รวมทุกนาม : ทุกแถวที่แบ่งให้นามแล้ว · แถวที่แบ่ง 2 นามจนครบ = ทั้งแถว · ค้าง stock ไม่อยู่"""
        self.allocate()
        plan = self.plan()
        a = plan['all_payers']
        self.assertEqual((a['show'], a['complete'], a['tons'], a['names']),
                         (True, True, Decimal('85.760'), ['ศิลาชัย', 'ครีเอทีฟ']))
        self.assertEqual(sum(g['tons'] for g in a['credit_groups']), Decimal('85.760'))
        self.assertIn('company=all', self.page().content.decode('utf-8'))
        response = self.client.get('/exportDocument/payer/excel/', {'month': '2026-08', 'company': 'all'})
        self.assertIn(quote('นามรวมทุกนาม'), response['Content-Disposition'])
        wb = openpyxl.load_workbook(io.BytesIO(response.content))
        self.assertEqual(wb['บันทึกรายเที่ยว']['F3'].value, 'รวมทุกนาม')
        cells = self.trip_cells(wb)
        self.assertEqual(set(cells), {'10', '30'})
        self.assertIsNone(cells['10'][2])
        self.assertIsNone(cells['30'][2])          # 20 + 21.5 = ครบแถว 41.5

    def test_all_payers_file_needs_every_payer_complete(self):
        self.save(modes={(OWN_PORT, STONE_2): self.mine},
                  targets={(self.mine, STONE_2): '44.26', (self.creative, STONE_6): '29.5'})
        a = self.plan()['all_payers']
        self.assertEqual((a['show'], a['complete']), (True, False))
        response = self.client.get('/exportDocument/payer/excel/', {'month': '2026-08', 'company': 'all'})
        self.assertIn('ครีเอทีฟ', response.content.decode('utf-8'))
        self.assertIn('แบ่งไม่ครบเป้า', response.content.decode('utf-8'))

    def test_hardcoded_payers_without_company_rows(self):
        """โชคพนาไมนิ่ง / โชคพนา2512 : เลือกเป็นนามได้ทั้งที่ไม่มีแถวในตารางบริษัท (id ติดลบ)
        เป้า + ทั้งแถว + แบ่งหลายนาม บันทึกได้ · ไฟล์ใช้ชื่อนามนั้นทั้งหัวเอกสารและชื่อไฟล์"""
        extra = {p.name: p for p in views._exportDocumentPayerCompanies() if p.id < 0}
        self.assertEqual(list(extra), ['โชคพนาไมนิ่ง', 'โชคพนา2512'])
        self.assertFalse(BaseCompany.objects.filter(name__in=list(extra)).exists())
        mining, chokpana = extra['โชคพนาไมนิ่ง'], extra['โชคพนา2512']
        html = self.page().content.decode('utf-8')
        self.assertIn('id="payer-%d"' % mining.id, html)
        self.assertIn('โชคพนา2512', html)

        self.save(modes={(OWN_PORT, STONE_2): mining, (OTHER_PORT, STONE_2): 'split'},
                  splits={((OTHER_PORT, STONE_2), chokpana): '41.5'},
                  targets={(mining, STONE_2): '44.26', (chokpana, STONE_2): '41.5'})
        saved = {(a.destination, a.company_id): a.tons
                 for a in ExportDocumentPayerRowAllocation.objects.filter(month=MONTH)}
        self.assertEqual(saved, {(OWN_PORT, mining.id): None, (OTHER_PORT, chokpana.id): Decimal('41.500')})
        plan = self.plan()
        self.assertEqual(self.team_rows(plan)[(OWN_PORT, STONE_2)]['mode'], str(mining.id))
        companies = {c['id']: c for c in plan['companies']}
        self.assertTrue(companies[mining.id]['complete'] and companies[chokpana.id]['complete'])

        response = self.download(chokpana)
        self.assertIn(quote('นามโชคพนา2512'), response['Content-Disposition'])
        wb = openpyxl.load_workbook(io.BytesIO(response.content))
        self.assertEqual(wb['บันทึกรายเที่ยว']['F3'].value, 'โชคพนา2512')
        self.assertEqual(set(self.trip_cells(wb)), {'30'})

    def test_payer_without_rows_has_no_file(self):
        self.allocate()
        response = self.download(BaseCompany.objects.get(code='STPS'))
        self.assertIn('ยังแบ่งไม่ครบเป้า', response.content.decode('utf-8'))

    def test_over_after_data_change_blocks_export(self):
        """บันทึกไว้แล้วข้อมูลชั่งเปลี่ยน จนตันที่แบ่งเกินยอดของแถว : ห้ามออกไฟล์จนกว่าจะแก้"""
        row = self.team_rows(self.plan())[(OTHER_PORT, STONE_2)]
        ExportDocumentPayerRowAllocation.objects.create(
            month=MONTH, row_key=row['key'], origin=row['origin'], destination=row['destination'],
            stone_type_name=row['stone'], team=row['team'], company=self.mine, tons=Decimal('50'))
        plan = self.plan()
        self.assertEqual(plan['over_rows'], 1)
        self.assertFalse(plan['can_export'])
        self.assertIn('เกินยอดจริง', self.download(self.mine).content.decode('utf-8'))

    def test_split_shares_add_up_to_row(self):
        self.allocate()
        plan_rows = views._exportDocumentPayerTeamRows(
            views._exportDocumentRows(Weight.objects.filter(weight_id__in=[10, 30, 31])
                                      .select_related('bws', 'bws__company')))
        allocs = list(ExportDocumentPayerRowAllocation.objects.filter(month=MONTH))
        mine = views._exportDocumentPayerShares(plan_rows, allocs, {self.mine.id})
        creative = views._exportDocumentPayerShares(plan_rows, allocs, {self.creative.id})
        split_key = next(k for k, v in creative.items())
        self.assertAlmostEqual(float(mine[split_key] + creative[split_key]), 1.0)
        self.assertEqual(len([v for v in mine.values() if v is None]), 1)   # แถวท่าเรือเรา ทั้งแถว
        # รวมทุกนาม : แถวที่แบ่ง 2 นามจนครบแถว = ทั้งแถว
        both = views._exportDocumentPayerShares(plan_rows, allocs, {self.mine.id, self.creative.id})
        self.assertIsNone(both[split_key])
        self.assertEqual(set(both), set(mine) | set(creative))

    def test_credit_from_contract_groups_and_files(self):
        """เครดิตของทีม = เงื่อนไขการชำระเงินในสัญญาของเส้นทางนั้น (แถวทุกทีม team = None ใช้กับทีมที่ไม่มีแถวของตัวเอง)
        ไฟล์ของนามแยกตามเครดิตได้ เครดิตน้อยก่อน ไม่ระบุท้ายสุด + ไฟล์รวม"""
        other = InternationalFreightRate.objects.get(destination__name=OTHER_PORT)
        InternationalFreightRateTeam.objects.create(international_freight_rate=other, team=None, credit_days=15)
        self.allocate()
        plan = self.plan()
        rows = self.team_rows(plan)
        self.assertEqual(rows[(OTHER_PORT, STONE_2)]['credit_label'], 'เครดิต 15 วัน')
        self.assertEqual(rows[(OWN_PORT, STONE_2)]['credit_label'], 'ไม่ระบุเครดิต')
        self.assertEqual([f['param'] for f in plan['filter_credits']], ['15', 'none'])
        mine = next(c for c in plan['companies'] if c['id'] == self.mine.id)
        self.assertEqual([(g['param'], g['tons']) for g in mine['credit_groups']],
                         [('15', Decimal('20.000')), ('none', Decimal('44.260'))])

        def docs(credit):
            response = self.client.get('/exportDocument/payer/excel/',
                                       {'month': '2026-08', 'company': self.mine.id, 'credit': credit})
            return response, set(self.trip_cells(openpyxl.load_workbook(io.BytesIO(response.content))))
        response, found = docs('15')
        self.assertEqual(found, {'30'})
        self.assertIn(quote('เครดิต15วัน'), response['Content-Disposition'])
        self.assertEqual(docs('none')[1], {'10'})
        self.assertEqual(set(self.trip_cells(openpyxl.load_workbook(
            io.BytesIO(self.download(self.mine).content)))), {'10', '30'})   # รวมทั้งหมด
        self.assertIn('ยังไม่ได้รับแถวทีมไหน', self.client.get(
            '/exportDocument/payer/excel/', {'month': '2026-08', 'company': self.mine.id, 'credit': '30'}
        ).content.decode('utf-8'))

    def test_mine_summary_sheet_reads_like_cover(self):
        """ชีตสรุปหน้าเหมืองแบบใบปะหน้า แทนชีต สรุปเหมือง เดิมของ template · รวมตามส่วนที่นามนี้รับ"""
        self.allocate()
        wb = openpyxl.load_workbook(io.BytesIO(self.download(self.mine).content))
        self.assertNotIn('สรุปเหมือง', wb.sheetnames)
        ws = wb['สรุปหน้าเหมือง']
        self.assertIn('ผู้อำนวยการฝ่ายผลิต', ws['A4'].value)
        labels = [ws.cell(row=r, column=1).value for r in range(7, 21)]
        self.assertEqual(labels[:4], ['ต้นทาง - ปลายทาง / สินค้า / ทีม',
                                      'ศิลาชัยสุราษฎร์-ท่าเรือบริษัทอื่น', STONE_2, 'ทีม A'])
        self.assertIn('ผลรวมทั้งหมด', labels)
        cond = ("'บันทึกรายเที่ยว'!$B$6:$B$10005,\"ศิลาชัยสุราษฎร์\","
                "'บันทึกรายเที่ยว'!$C$6:$C$10005,\"ท่าเรือบริษัทอื่น\","
                "'บันทึกรายเที่ยว'!$D$6:$D$10005,\"หิน 2 นิ้ว\","
                "'บันทึกรายเที่ยว'!$E$6:$E$10005,\"\"")
        self.assertEqual(ws.cell(row=9, column=2).value,
                         "=ROUND(SUMIFS('บันทึกรายเที่ยว'!$AE$6:$AE$10005,%s),0)" % cond)
        self.assertEqual(ws.cell(row=9, column=6).value,
                         "=SUMIFS('บันทึกรายเที่ยว'!$AF$6:$AF$10005,%s)" % cond)
        self.assertNotIn('"สรุปเหมือง"', wb['บันทึกรายเที่ยว']['A4'].value)
        # หัวน้ำหนักมี (ตัน) แบบใบสรุปหน้าเหมือง · ยังไม่บันทึกลำดับที่ออก = เว้นจุดไว้เขียนเอง
        self.assertEqual([ws.cell(row=7, column=c).value for c in range(3, 7)],
                         ['นน.ต้นทาง (ตัน)', 'นน.ปลายทาง (ตัน)', 'นน.ส่วนต่าง (ตัน)', 'นน.จ่ายค่าบรรทุก (ตัน)'])
        self.assertTrue(ws['A1'].value.startswith('ที่ ....'))

    def test_mine_summary_sheet_uses_saved_cover_numbers(self):
        """ลำดับที่ออกที่หน้าเหมืองบันทึกไว้ (ขั้น ④) ขึ้นในชีตสรุปหน้าเหมืองของไฟล์บัญชีด้วย
        บรรทัด ที่ = เลขทุกเส้นในไฟล์ · แถวชื่อเส้นทางต่อท้าย (ที่ xx) ของเส้นนั้น"""
        from weightapp.models import ExportDocumentCoverNumber
        ExportDocumentCoverNumber.objects.create(
            month=date(2026, 8, 1), origin='ศิลาชัยสุราษฎร์', destination='ท่าเรือบริษัทอื่น',
            doc_no='ศช 15/2569', doc_date=date(2026, 9, 3))
        self.allocate()
        ws = openpyxl.load_workbook(io.BytesIO(self.download(self.mine).content))['สรุปหน้าเหมือง']
        self.assertEqual(ws['A1'].value, 'ที่ ศช 15/2569')
        self.assertEqual(ws['D2'].value, 'วันที่ 3 กันยายน 2569')
        self.assertEqual(ws['A8'].value, 'ศิลาชัยสุราษฎร์-ท่าเรือบริษัทอื่น (ที่ ศช 15/2569)')

    def test_cover_numbers_join_routes_and_skip_mixed_dates(self):
        """หลายเส้นทางในไฟล์เดียว : ที่ = ต่อกันด้วย "," (เส้นที่ยังไม่บันทึกข้ามไป) · วันที่ต่างกัน = เว้นจุด"""
        saved = {('ก', 'X'): mock.Mock(doc_no='1/69', doc_date=date(2026, 9, 1)),
                 ('ก', 'Y'): mock.Mock(doc_no='2/69', doc_date=date(2026, 9, 2)),
                 ('ข', 'X'): mock.Mock(doc_no='', doc_date=None)}
        no_line, date_line, per_route = views._exportDocumentMineCoverNumbers(
            [('ก', 'X'), ('ก', 'Y'), ('ข', 'X'), ('ค', 'X')], saved)
        self.assertEqual(no_line, 'ที่ 1/69, 2/69')
        self.assertTrue(date_line.startswith('วันที่ ....'))
        self.assertEqual(per_route, {('ก', 'X'): 'ที่ 1/69', ('ก', 'Y'): 'ที่ 2/69'})

    # ---------- หน้าหลัก : แบ่งนามแบบการ์ด ----------

    ORIGIN = 'ศิลาชัยสุราษฎร์'

    def card_post(self, cards, action='preview', basis='origin', source=None):
        """cards = [{'origin', 'teams': {(ปลายทาง, หิน)}, 'lines': [(บริษัท, kind, ตัน)]}]
        ติ๊กทีมตามชื่อเส้น (ข้อมูลทดสอบมีทีมเดียวต่อเส้น) · prev = origin ให้ระบบเก็บค่าที่ติ๊กไว้
        source = แหล่งใบชั่ง (ไม่ส่ง = แหล่งที่บันทึกไว้ / แบบเดิม)"""
        index = self.team_index(basis, source)
        data = {'month': '2026-08', 'basis': basis, 'cards': len(cards), 'action': action}
        if source:
            data['source'] = source
        for n, card in enumerate(cards):
            data['card-%d-origin' % n] = card['origin']
            data['card-%d-prev' % n] = card['origin']
            for where in card.get('teams', ()):
                data['use-%d-%d' % (n, index[where])] = '1'
            for where, line_index in card.get('pins', {}).items():
                data['pin-%d-%d' % (n, index[where])] = str(line_index)
            for i, line in enumerate(card.get('lines', ())):
                company, kind, tons = line[:3]
                stones = line[3] if len(line) > 3 else []
                data['stone-%d-%d' % (n, i)] = [stones] if isinstance(stones, str) else list(stones)
                data['payer-%d-%d' % (n, i)] = company.id
                data['kind-%d-%d' % (n, i)] = kind
                data['tons-%d-%d' % (n, i)] = tons
                if len(line) > 4:   # ตันรายหิน {หิน: ตัน}
                    data['stons-%d-%d' % (n, i)] = json.dumps(line[4], ensure_ascii=False)
        return self.client.post('/exportDocument/payer/', data, follow=True)

    def team_index(self, basis='origin', source=None):
        """{(ปลายทาง, หิน): index ของทีม} จากการ์ดที่เพิ่งเลือกต้นทาง"""
        data = {'month': '2026-08', 'basis': basis, 'cards': 1, 'card-0-origin': self.ORIGIN, 'action': 'refresh'}
        if source:
            data['source'] = source
        response = self.client.post('/exportDocument/payer/', data)
        card = response.context['plan']['cards'][0]
        return {(r['destination'], p['stone']): t['index']
                for r in card['routes'] for p in r['products'] for t in p['teams']}

    def test_card_page_starts_empty_and_adds_cards(self):
        response = self.client.get('/exportDocument/payer/', {'month': '2026-08'})
        self.assertEqual(response.status_code, 200)
        plan = response.context['plan']
        self.assertEqual(plan['cards'], [])
        self.assertEqual([o['name'] for o in plan['overview']], [self.ORIGIN])
        added = self.client.post('/exportDocument/payer/', {'month': '2026-08', 'cards': 0, 'action': 'add'})
        self.assertEqual(len(added.context['plan']['cards']), 1)
        self.assertEqual(added.context['plan']['cards'][0]['origin'], '')

    def test_card_origin_shows_every_route_and_team_unticked(self):
        response = self.client.post('/exportDocument/payer/', {
            'month': '2026-08', 'cards': 1, 'card-0-origin': self.ORIGIN, 'action': 'refresh', 'basis': 'origin'})
        card = response.context['plan']['cards'][0]
        self.assertEqual({(r['destination'], p['stone']) for r in card['routes'] for p in r['products']},
                         {(OWN_PORT, STONE_2), (OTHER_PORT, STONE_2), (OTHER_PORT, STONE_6)})
        self.assertTrue(all(t['checked'] for r in card['routes'] for p in r['products'] for t in p['teams']))
        self.assertTrue(all(t['pin'] is None for r in card['routes'] for p in r['products'] for t in p['teams']))
        # นับ นน.ต้นทาง : ใบเหมือง weight_total = ต้นทาง
        tons = {(r['destination'], p['stone']): p['tons'] for r in card['routes'] for p in r['products']}
        self.assertEqual(tons[(OTHER_PORT, STONE_2)], Decimal('42.000'))

    def test_card_shows_all_three_weights_whatever_basis(self):
        """ตารางการ์ดโชว์ นน.ต้นทาง / ปลายทาง / น้อยสุด ครบทุกแบบ · ตันที่ใช้แบ่งตามตัวเลือก "นับตันด้วย" เท่านั้น"""
        seen = []
        for basis in ('origin', 'dest', 'pay'):
            response = self.client.post('/exportDocument/payer/', {
                'month': '2026-08', 'cards': 1, 'card-0-origin': self.ORIGIN, 'action': 'refresh', 'basis': basis})
            for head in ('นน.ต้นทาง</th>', 'นน.ปลายทาง</th>', 'นน.น้อยสุด</th>'):
                self.assertContains(response, head)
            card = response.context['plan']['cards'][0]
            products = {(r['destination'], p['stone']): p for r in card['routes'] for p in r['products']}
            product = products[(OTHER_PORT, STONE_2)]
            self.assertEqual(product['tons'], product['weights'][basis])
            self.assertEqual(card['used_tons'], card['used_weights'][basis])
            for name, total in card['used_weights'].items():
                self.assertEqual(total, sum(t['weights'][name] for p in products.values() for t in p['teams']))
            seen.append(product['weights'])
        self.assertEqual(seen[0]['origin'], Decimal('42.000'))
        self.assertEqual(seen[0]['pay'], Decimal('41.500'))
        self.assertEqual(seen[0], seen[1])
        self.assertEqual(seen[0], seen[2])

    def test_card_split_by_tons_then_rest_and_save(self):
        cards = [{'origin': self.ORIGIN, 'pins': {(OWN_PORT, STONE_2): 1},
                  'lines': [(self.creative, 'tons', '21', [STONE_2]), (self.mine, 'rest', '', [STONE_2])]}]
        preview = self.card_post(cards)
        self.assertEqual(preview.context['plan']['errors'], [])
        self.assertFalse(ExportDocumentPayerRowAllocation.objects.exists())   # คำนวณเฉย ๆ ไม่บันทึก
        overview = preview.context['plan']['overview'][0]
        self.assertEqual(overview['left'], Decimal('30.000'))   # หิน 6 นิ้ว ไม่อยู่การ์ดไหน = ค้าง
        self.card_post(cards, action='save')
        rows = {(a.destination, a.company_id): a.tons for a in ExportDocumentPayerRowAllocation.objects.all()}
        # แถวท่าเรือบริษัทอื่น 42 ตันต้นทาง ตัดครึ่ง : นน.จ่าย 41.5 แบ่ง 21/42 กับ 21/42
        self.assertEqual(rows, {(OWN_PORT, self.mine.id): None,
                                (OTHER_PORT, self.mine.id): Decimal('20.750'),
                                (OTHER_PORT, self.creative.id): Decimal('20.750')})
        targets = {(a.company_id, a.stone_type_name): a.tons for a in ExportDocumentPayerAllocation.objects.all()}
        self.assertEqual(targets, {(self.mine.id, STONE_2): Decimal('65.010'),
                                   (self.creative.id, STONE_2): Decimal('20.750')})
        # หน้าแบ่งนามเดิมเห็นผลแล้ว และออกไฟล์ของนามได้ (ครบเป้าพอดี)
        self.assertEqual(self.page().status_code, 200)
        self.assertEqual(self.download(self.creative).status_code, 200)

    def test_card_bad_input_saves_nothing(self):
        team = {(OTHER_PORT, STONE_2)}
        for cards in ([{'origin': self.ORIGIN, 'teams': team, 'lines': [(self.mine, 'tons', '')]}],      # ไม่กรอกตัน
                      [{'origin': self.ORIGIN, 'teams': team,
                        'lines': [(self.mine, 'rest', ''), (self.mine, 'tons', '5')]}],                    # นามซ้ำ
                      [{'origin': self.ORIGIN, 'pins': {(OTHER_PORT, STONE_2): 2},
                        'lines': [(self.mine, 'all', '')]}],                                               # ติ๊กให้บรรทัดว่าง
                      [{'origin': self.ORIGIN, 'teams': team, 'lines': [(self.mine, 'all', '')]},
                       {'origin': self.ORIGIN, 'teams': team, 'lines': [(self.creative, 'all', '')]}]):   # ต้นทางซ้ำการ์ด
            result = self.card_post(cards, action='save')
            self.assertTrue(result.context['plan']['errors'])
            self.assertFalse(ExportDocumentPayerRowAllocation.objects.exists())

    def test_card_change_origin_clears_ticks_and_remove_card(self):
        index = self.team_index()
        data = {'month': '2026-08', 'cards': 2, 'action': 'remove-0',
                'card-0-origin': self.ORIGIN, 'card-0-prev': self.ORIGIN,
                'card-1-origin': self.ORIGIN, 'card-1-prev': '',
                'payer-1-0': self.mine.id, 'kind-1-0': 'all',
                'pin-1-%d' % index[(OTHER_PORT, STONE_2)]: '0'}
        cards = self.client.post('/exportDocument/payer/', data).context['plan']['cards']
        self.assertEqual(len(cards), 1)
        self.assertEqual(cards[0]['number'], 1)
        self.assertTrue(all(t['pin'] is None for r in cards[0]['routes'] for p in r['products'] for t in p['teams']))

    def test_group_allocate_low_credit_first_and_splits_crossing_row(self):
        rows = [{'key': k, 'basis_tons': Decimal(t)} for k, t in (('cash', '6'), ('c30', '8'), ('none', '5'))]
        lines = [{'payer': 1, 'kind': 'tons', 'tons': Decimal('10')}, {'payer': 2, 'kind': 'tons', 'tons': Decimal('3')}]
        pieces, unassigned, short = views._exportDocumentPayerGroupAllocate({'rows': rows}, lines)
        self.assertEqual([(r['key'], p, t) for r, p, t in pieces],
                         [('cash', 1, Decimal('6')), ('c30', 1, Decimal('4')), ('c30', 2, Decimal('3'))])
        self.assertEqual((unassigned, short), (Decimal('6'), Decimal('0')))   # c30 เหลือ 1 + none 5

    def test_card_line_picks_stone(self):
        """การ์ดเดียวติ๊กทั้งหิน 2 นิ้ว และ 6 นิ้ว ของท่าเรือบริษัทอื่น · ครีเอทีฟ รับเฉพาะหิน 6 นิ้ว · ศิลาชัย ที่เหลือ"""
        cards = [{'origin': self.ORIGIN, 'teams': {(OTHER_PORT, STONE_2), (OTHER_PORT, STONE_6)},
                  'lines': [(self.mine, 'rest', ''), (self.creative, 'all', '', STONE_6)]}]
        plan = self.card_post(cards).context['plan']
        self.assertEqual(plan['errors'], [])
        given = {key: [p for p, _t in alloc] for key, alloc in plan['allocations'].items()}
        by_stone = {}
        for card in plan['cards']:
            for piece in card['pieces']:
                by_stone[piece['row']['stone']] = [x['name'] for x in piece['parts']]
        self.assertEqual(by_stone, {STONE_2: ['ศิลาชัย'], STONE_6: ['ครีเอทีฟ']})
        self.assertEqual(len(given), 3)
        # หินที่ต้นทางนี้ไม่มี = error
        bad = [{'origin': self.ORIGIN, 'teams': {(OTHER_PORT, STONE_2)},
                'lines': [(self.mine, 'all', '', 'หินที่ไม่มี')]}]
        self.assertTrue(self.card_post(bad).context['plan']['errors'])

    def test_card_line_picks_many_stones(self):
        """1 นามรับได้หลายหิน : ครีเอทีฟ ตามตัน 50 จากหิน 2 นิ้ว + 6 นิ้ว · ศิลาชัย ที่เหลือ"""
        cards = [{'origin': self.ORIGIN, 'teams': {(OTHER_PORT, STONE_2), (OTHER_PORT, STONE_6)},
                  'lines': [(self.creative, 'tons', '50', [STONE_2, STONE_6]), (self.mine, 'rest', '')]}]
        plan = self.card_post(cards).context['plan']
        self.assertEqual(plan['errors'], [])
        payers = {p['name']: p['tons'] for p in plan['payers']}
        total = plan['cards'][0]['used_tons']
        self.assertEqual(payers, {'ครีเอทีฟ': Decimal('50'), 'ศิลาชัย': total - 50})
        # นามเดียวกัน 2 บรรทัดที่หินทับกัน = error
        bad = [{'origin': self.ORIGIN, 'lines': [(self.mine, 'tons', '5', [STONE_2]), (self.mine, 'rest', '')]}]
        self.assertTrue(self.card_post(bad).context['plan']['errors'])

    def test_card_pin_team_to_payer(self):
        """ระบุทีมให้นามเอง : ทีมหิน 6 นิ้ว (30) ให้ศิลาชัย 50 ตัน -> ศิลาชัยเอาหิน 2 นิ้วเพิ่มแค่ 20"""
        teams = {(OTHER_PORT, STONE_2), (OTHER_PORT, STONE_6)}
        cards = [{'origin': self.ORIGIN, 'teams': teams, 'pins': {(OTHER_PORT, STONE_6): 0},
                  'lines': [(self.mine, 'tons', '50'), (self.creative, 'rest', '')]}]
        plan = self.card_post(cards).context['plan']
        self.assertEqual(plan['errors'], [])
        payers = {p['name']: p['tons'] for p in plan['payers']}
        total = plan['cards'][0]['used_tons']
        self.assertEqual(payers, {'ศิลาชัย': Decimal('50'), 'ครีเอทีฟ': total - 50})
        by_stone = {piece['row']['stone']: [x['name'] for x in piece['parts']]
                    for card in plan['cards'] for piece in card['pieces']}
        self.assertEqual(by_stone[STONE_6], ['ศิลาชัย'])
        # ทีมที่ระบุเกินตันที่กรอก / ทีมอยู่นอกหินของบรรทัด / บรรทัดไม่มีนาม = error
        for pins, lines in (({(OTHER_PORT, STONE_2): 0}, [(self.mine, 'tons', '30'), (self.creative, 'rest', '')]),
                            ({(OTHER_PORT, STONE_2): 0}, [(self.mine, 'all', '', [STONE_6]), (self.creative, 'rest', '')]),
                            ({(OTHER_PORT, STONE_2): 3}, [(self.mine, 'rest', '')])):
            bad = [{'origin': self.ORIGIN, 'teams': teams, 'pins': pins, 'lines': lines}]
            self.assertTrue(self.card_post(bad).context['plan']['errors'], pins)

    def test_card_team_split_to_many_payers(self):
        """ทีมเดียวแบ่งหลายนาม : แถว 42 ตัน ศิลาชัย 20 / ครีเอทีฟ 10 / ที่เหลือ 12 · บันทึกแล้วเปิดใหม่กลับมาครบ"""
        index = self.team_index()[(OTHER_PORT, STONE_2)]
        third = next(c for c in views._exportDocumentPayerCompanies() if c.id not in (self.mine.id, self.creative.id))

        def post(splits, action='preview', pin=None, third_kind='rest', third_tons=''):
            data = {'month': '2026-08', 'basis': 'origin', 'cards': 1, 'action': action,
                    'card-0-origin': self.ORIGIN, 'card-0-prev': self.ORIGIN,
                    'card-0-dest': OTHER_PORT, 'card-0-prevdest': OTHER_PORT,
                    'card-0-stone': STONE_2, 'card-0-prevstone': STONE_2,
                    'payer-0-0': self.mine.id, 'kind-0-0': 'tons', 'tons-0-0': '20',
                    'payer-0-1': self.creative.id, 'kind-0-1': 'tons', 'tons-0-1': '10',
                    'payer-0-2': third.id, 'kind-0-2': third_kind, 'tons-0-2': third_tons,
                    'splits-0': json.dumps({index: splits})}
            if pin is not None:
                data['pin-0-%d' % index] = pin
            return self.client.post('/exportDocument/payer/', data).context['plan']

        want = {'ศิลาชัย': Decimal('20'), 'ครีเอทีฟ': Decimal('10'), third.name: Decimal('12')}
        # ที่เหลือของทีม : ไหลไปนาม "ที่เหลือ" เอง หรือติ๊กให้นามที่กรอกตันก็ได้
        for kwargs in ({}, {'pin': 2}, {'pin': 2, 'third_kind': 'tons', 'third_tons': '12'}):
            plan = post({0: '20', 1: '10'}, **kwargs)
            self.assertEqual(plan['errors'], [])
            self.assertEqual({x['name']: x['tons'] for x in plan['cards'][0]['pieces'][0]['parts']}, want, kwargs)
        # นามที่กรอกตันไว้ไม่ได้ส่วนที่เหลือซ้ำ : ไม่มีใครรับ = ค้าง
        plan = post({0: '20', 1: '10', 2: '5'}, pin=2)
        self.assertEqual((plan['errors'], plan['cards'][0]['unassigned']), ([], Decimal('7.000')))
        # แบ่งเกินที่ทีมวิ่ง / ให้บรรทัดที่ไม่มีนาม = error
        self.assertTrue(post({0: '20', 1: '10', 2: '15'})['errors'])
        self.assertTrue(post({0: '20', 5: '10'})['errors'])
        self.assertFalse(ExportDocumentPayerRowAllocation.objects.exists())
        # บันทึก : รวมทุกนาม = นน.จ่ายของแถวพอดี (41.5) ไม่เกินเพราะเศษปัด
        saved = post({0: '20', 1: '10'}, action='save')
        rows = {a.company_id: a.tons for a in ExportDocumentPayerRowAllocation.objects.all()}
        self.assertEqual(set(rows), {self.mine.id, self.creative.id, third.id})
        self.assertEqual(sum(rows.values()), Decimal('41.500'))
        response = self.client.get('/exportDocument/payer/', {'month': '2026-08', 'basis': 'origin'})
        self.assertEqual(response.context['plan']['allocations'], saved['allocations'])
        self.assertEqual(response.context['plan']['cards'][0]['splits'],
                         {index: {0: Decimal('20.000'), 1: Decimal('10.000')}})
        self.assertEqual(response.context['export_plan']['over_rows'], 0)

    def test_card_shows_lower_weight_and_converts_saved_cards(self):
        """ค่าเริ่มต้นนับ นน.น้อยสุดของแต่ละเที่ยว (= จ่ายค่าบรรทุก 41.5) · การ์ดที่บันทึกแบบต้นทาง (42) แปลงตันให้ ไม่ดึงทีมอื่นมาเพิ่ม"""
        where = (OTHER_PORT, STONE_2)
        index = self.team_index()[where]
        data = {'month': '2026-08', 'basis': 'origin', 'cards': 1, 'action': 'save',
                'card-0-origin': self.ORIGIN, 'card-0-prev': self.ORIGIN,
                'payer-0-0': self.mine.id, 'kind-0-0': 'tons', 'tons-0-0': '20', 'stone-0-0': [STONE_2],
                'stons-0-0': json.dumps({STONE_2: '20'}),
                'payer-0-1': self.creative.id, 'kind-0-1': 'tons', 'tons-0-1': '22',
                'splits-0': json.dumps({index: {0: '20', 1: '22'}})}
        self.assertEqual(self.client.post('/exportDocument/payer/', data).context['plan']['errors'], [])
        response = self.client.get('/exportDocument/payer/', {'month': '2026-08'})
        self.assertEqual(response.context['basis'], 'pay')
        plan = response.context['plan']
        self.assertEqual((plan['errors'], len(plan['cards'][0]['pieces'])), ([], 1))
        team = next(t for r in plan['cards'][0]['routes'] for p in r['products'] for t in p['teams'] if t['index'] == index)
        self.assertEqual((team['tons'], team['splits']), (Decimal('41.5'), {0: Decimal('20.000'), 1: Decimal('21.500')}))
        lines = plan['cards'][0]['lines']
        self.assertEqual([(l['tons'], l['stone_tons']) for l in lines[:2]],
                         [(Decimal('20.000'), {STONE_2: '20.000'}), (Decimal('21.500'), {})])

    def test_card_per_route(self):
        """1 การ์ด = 1 เส้นทาง : แต่ละเส้นแบ่งนามของตัวเอง · ชนการ์ดทุกเส้นทางของต้นทางเดียวกันไม่ได้"""
        base = {'month': '2026-08', 'basis': 'origin'}
        page = self.client.post('/exportDocument/payer/', dict(base, cards=0, action='refresh'))
        routes = page.context['plan']['overview'][0]['routes']
        by_dest = {r['destination']: r for r in routes}
        added = self.client.post('/exportDocument/payer/',
                                 dict(base, cards=0, action=by_dest[OWN_PORT]['add'])).context['plan']['cards']
        self.assertEqual([(c['origin'], c['dest']) for c in added], [(self.ORIGIN, OWN_PORT)])
        self.assertEqual({r['destination'] for r in added[0]['routes']}, {OWN_PORT})

        def post(cards):
            data = dict(base, cards=len(cards), action='preview')
            for n, (dest, payer) in enumerate(cards):
                data.update({'card-%d-origin' % n: self.ORIGIN, 'card-%d-prev' % n: self.ORIGIN,
                             'card-%d-dest' % n: dest, 'card-%d-prevdest' % n: dest,
                             'payer-%d-0' % n: payer.id, 'kind-%d-0' % n: 'rest'})
            return self.client.post('/exportDocument/payer/', data).context['plan']

        plan = post([(OWN_PORT, self.mine), (OTHER_PORT, self.creative)])
        self.assertEqual(plan['errors'], [])
        given = {}
        for card in plan['cards']:
            for piece in card['pieces']:
                given.setdefault(piece['row']['destination'], set()).update(x['name'] for x in piece['parts'])
        self.assertEqual(given, {OWN_PORT: {'ศิลาชัย'}, OTHER_PORT: {'ครีเอทีฟ'}})
        overview = {r['destination']: r for r in plan['overview'][0]['routes']}
        self.assertEqual({d: (r['card'], r['left']) for d, r in overview.items()},
                         {OWN_PORT: (1, Decimal('0')), OTHER_PORT: (2, Decimal('0'))})
        # การ์ดทุกเส้นทาง (ปลายทางว่าง) ชนกับการ์ดเส้นทาง
        clash = post([(OWN_PORT, self.mine), ('', self.creative)])
        self.assertEqual(clash['cards'][1]['dup_of'], 1)
        self.assertTrue(clash['errors'])

    def test_card_filter_by_stone(self):
        """กรองหินในการ์ด : การ์ดคิดเฉพาะทีมของหินนั้น · หินเดียวกันของเส้นเดียวกันอยู่ได้การ์ดเดียว"""
        base = {'month': '2026-08', 'basis': 'origin'}

        def post(cards):
            data = dict(base, cards=len(cards), action='preview')
            for n, (dest, stone, payer) in enumerate(cards):
                data.update({'card-%d-origin' % n: self.ORIGIN, 'card-%d-prev' % n: self.ORIGIN,
                             'card-%d-dest' % n: dest, 'card-%d-prevdest' % n: dest,
                             'card-%d-stone' % n: stone, 'card-%d-prevstone' % n: stone,
                             'payer-%d-0' % n: payer.id, 'kind-%d-0' % n: 'rest'})
            return self.client.post('/exportDocument/payer/', data).context['plan']

        plan = post([('', STONE_2, self.mine)])
        self.assertEqual(plan['errors'], [])
        card = plan['cards'][0]
        self.assertEqual({p['stone'] for r in card['routes'] for p in r['products']}, {STONE_2})
        self.assertEqual({piece['row']['stone'] for piece in card['pieces']}, {STONE_2})
        # หินที่ยังไม่มีการ์ด กดเพิ่มจากภาพรวมได้ · หินที่มีการ์ดแล้วชี้ไปการ์ดนั้น
        items = [st for r in plan['overview'][0]['routes'] for st in r['stone_items']]
        self.assertTrue(all(st['card'] == 1 for st in items if st['label'] == STONE_2))
        self.assertTrue(all(st['card'] is None for st in items if st['label'] != STONE_2))
        other = next(st for st in items if st['card'] is None)
        added = self.client.post('/exportDocument/payer/', dict(base, cards=0, action=other['add']))
        self.assertEqual(added.context['plan']['cards'][0]['stone'], other['label'])
        # การ์ดทุกหินของต้นทางเดียวกันทับการ์ดหิน
        clash = post([('', STONE_2, self.mine), ('', '', self.creative)])
        self.assertEqual(clash['cards'][1]['dup_of'], 1)

    def filter_post(self, card, dest, stone='', action='refresh', payer=None):
        """ส่งฟอร์มของการ์ดที่แสดงอยู่ แบบเปลี่ยนตัวกรองเป็น dest / stone · payer = ใส่นามรับที่เหลือก่อนส่ง"""
        data = {'month': '2026-08', 'basis': 'origin', 'cards': 1, 'action': action,
                'card-0-origin': card['origin'], 'card-0-prev': card['origin'],
                'card-0-dest': dest, 'card-0-prevdest': card['dest'],
                'card-0-stone': stone, 'card-0-prevstone': card['stone'],
                'picks-0': card['picks_json'], 'splits-0': card['splits_json']}
        for i, line in enumerate(card['lines']):
            data.update({'payer-0-%d' % i: line['raw_payer'], 'kind-0-%d' % i: line['kind'],
                         'tons-0-%d' % i: line['raw_tons'], 'stone-0-%d' % i: line['stones'],
                         'stons-0-%d' % i: line['stone_tons_json']})
        for index, pin in card['pins'].items():
            data['pin-0-%d' % index] = pin
        if payer:
            data.update({'payer-0-0': payer.id, 'kind-0-0': 'rest'})
        return self.client.post('/exportDocument/payer/', data).context['plan']

    def start_card(self):
        return self.client.post('/exportDocument/payer/', {
            'month': '2026-08', 'basis': 'origin', 'cards': 1, 'action': 'refresh',
            'card-0-origin': self.ORIGIN}).context['plan']['cards'][0]

    def test_card_filter_shows_only_its_teams_and_all_shows_everything(self):
        """ปลายทาง / หิน เป็นตัวกรอง : นามที่เลือกไม่ตามไปเส้นอื่น กลับมา "ทุกเส้นทาง" ติ๊กครบทุกเส้น · บันทึกได้ครบไม่ว่าเปิดเส้นไหน"""
        def seen(plan):
            """{(ปลายทาง, หิน): นามที่ติ๊ก} ของทีมที่แสดงอยู่"""
            card = plan['cards'][0]
            return {(r['destination'], p['stone']): card['lines'][t['pin']]['payer']
                    for r in card['routes'] for p in r['products'] for t in p['teams'] if t['pin'] is not None}
        payers = lambda plan: [l['payer'] for l in plan['cards'][0]['lines'] if l['payer']]
        plan = self.filter_post(self.start_card(), OWN_PORT)
        plan = self.filter_post(plan['cards'][0], OTHER_PORT, payer=self.mine)   # แบ่งเส้นแรก แล้วเปลี่ยนไปอีกเส้น
        self.assertEqual((payers(plan), len(plan['cards']), plan['errors']), ([], 1, []))
        self.assertEqual(plan['cards'][0]['picked_dests'], {OWN_PORT})
        plan = self.filter_post(plan['cards'][0], '', payer=self.creative)       # แบ่งเส้นสอง แล้วดูทุกเส้น
        self.assertEqual((payers(plan), plan['errors']), ([self.mine.id, self.creative.id], []))
        everything = {(OWN_PORT, STONE_2): self.mine.id, (OTHER_PORT, STONE_2): self.creative.id,
                      (OTHER_PORT, STONE_6): self.creative.id}
        self.assertEqual(seen(plan), everything)
        self.assertEqual(plan['overview'][0]['left'], Decimal('0'))
        self.assertEqual(sum(l['tons'] for l in plan['cards'][0]['lines'] if l['tons']), plan['overview'][0]['tons'])
        one = self.filter_post(plan['cards'][0], OTHER_PORT, STONE_2)
        self.assertEqual(seen(one), {(OTHER_PORT, STONE_2): self.creative.id})
        self.assertEqual(one['allocations'], plan['allocations'])                # ทีมนอกตัวกรองยังนับครบ
        saved = self.filter_post(one['cards'][0], OTHER_PORT, STONE_2, action='save')
        self.assertEqual(saved['errors'], [])
        rows = {(a.destination, a.company_id) for a in ExportDocumentPayerRowAllocation.objects.all()}
        self.assertEqual(rows, {(OWN_PORT, self.mine.id), (OTHER_PORT, self.creative.id)})
        for basis in ('origin', 'pay'):
            again = self.client.get('/exportDocument/payer/', {'month': '2026-08', 'basis': basis}).context['plan']
            self.assertEqual((len(again['cards']), again['errors']), (1, []))
            self.assertEqual(again['allocations'], saved['allocations'])
        again = self.client.get('/exportDocument/payer/', {'month': '2026-08', 'basis': 'origin'}).context['plan']
        self.assertEqual(seen(self.filter_post(again['cards'][0], '')), everything)

    def test_card_filter_edit_one_route_after_all_routes(self):
        """แบ่ง "ทุกเส้นทาง" ไว้ก่อน แล้วเปลี่ยนนามในเส้นเดียว : เปลี่ยนเฉพาะเส้นนั้น · ทีมที่แบ่งหลายนามยังแบ่งเหมือนเดิม"""
        card = self.start_card()
        index = self.team_index()[(OTHER_PORT, STONE_2)]
        card['lines'][1].update(raw_payer=str(self.creative.id), kind='tons', raw_tons='12')
        card['splits_json'] = json.dumps({index: {1: '12'}})
        plan = self.filter_post(card, OWN_PORT, payer=self.mine)
        self.assertEqual([l['payer'] for l in plan['cards'][0]['lines'] if l['payer']], [self.mine.id])
        plan = self.filter_post(plan['cards'][0], '', payer=self.creative)
        self.assertEqual(plan['errors'], [])
        got = {}
        for piece in plan['cards'][0]['pieces']:
            got[(piece['row']['destination'], piece['row']['stone'])] = {x['name']: x['tons'] for x in piece['parts']}
        self.assertEqual(set(got[(OWN_PORT, STONE_2)]), {'ครีเอทีฟ'})
        self.assertEqual(got[(OTHER_PORT, STONE_2)], {'ศิลาชัย': Decimal('30.000'), 'ครีเอทีฟ': Decimal('12.000')})
        self.assertEqual(set(got[(OTHER_PORT, STONE_6)]), {'ศิลาชัย'})

    def test_card_one_per_origin(self):
        """ต้นทางที่มีการ์ดแล้วเลือกซ้ำในการ์ดอื่นไม่ได้ · "แบ่งเส้นนี้" ของต้นทางนั้น = เปลี่ยนตัวกรองการ์ดเดิม นามที่เลือกไว้ไม่หาย"""
        page = {'month': '2026-08', 'basis': 'origin'}
        blank = self.client.post('/exportDocument/payer/', dict(page, cards=0, action='refresh')).context['plan']
        self.assertTrue(blank['can_add'])
        card = self.filter_post(self.start_card(), OWN_PORT)['cards'][0]
        add = {r['destination']: r['add'] for r in blank['overview'][0]['routes']}[OTHER_PORT]
        plan = self.filter_post(card, OWN_PORT, action=add, payer=self.mine)
        self.assertEqual([(c['origin'], c['dest'], c['picked_dests']) for c in plan['cards']],
                         [(self.ORIGIN, OTHER_PORT, {OWN_PORT})])
        self.assertEqual(plan['can_add'], len(plan['overview']) > 1)
        html = self.client.post('/exportDocument/payer/', dict(page, **{
            'cards': 2, 'action': 'refresh', 'card-0-origin': self.ORIGIN, 'card-0-prev': self.ORIGIN})).content.decode()
        self.assertEqual(html.count('<option value="%s" disabled>' % self.ORIGIN), 1)   # การ์ด 2 เท่านั้น

    def test_card_line_takes_stone_from_one_route(self):
        """การ์ดทุกเส้นทาง : นามเลือกหินของเส้นเดียวได้ เส้นอื่นที่มีหินเดียวกันไม่โดน · ชื่อหินเฉย ๆ (ของเดิม) = ทุกเส้น"""
        slot = views._exportDocumentPayerSlot(OTHER_PORT, STONE_2)
        data = {'month': '2026-08', 'basis': 'origin', 'cards': 1, 'action': 'save', 'card-0-origin': self.ORIGIN,
                'card-0-prev': self.ORIGIN, 'payer-0-0': self.mine.id, 'kind-0-0': 'rest', 'stone-0-0': [slot],
                'stons-0-0': json.dumps({slot: 'rest'})}
        taken = lambda plan: {(p['row']['destination'], p['row']['stone']) for p in plan['cards'][0]['pieces']}
        plan = self.client.post('/exportDocument/payer/', data).context['plan']
        self.assertEqual((plan['errors'], taken(plan)), ([], {(OTHER_PORT, STONE_2)}))
        for basis in ('origin', 'pay'):
            again = self.client.get('/exportDocument/payer/', {'month': '2026-08', 'basis': basis}).context['plan']
            self.assertEqual((again['errors'], taken(again)), ([], {(OTHER_PORT, STONE_2)}))
            self.assertEqual(again['cards'][0]['lines'][0]['slots'], [slot])
        old = self.client.post('/exportDocument/payer/', dict(data, action='preview', **{
            'stone-0-0': [STONE_2], 'stons-0-0': json.dumps({STONE_2: 'rest'})})).context['plan']
        self.assertEqual(taken(old), {(OWN_PORT, STONE_2), (OTHER_PORT, STONE_2)})
        self.assertEqual(set(old['cards'][0]['lines'][0]['slots']),
                         {views._exportDocumentPayerSlot(d, STONE_2) for d in (OWN_PORT, OTHER_PORT)})

    def test_card_saved_summary(self):
        """สรุปที่บันทึกไว้ : ต้นทาง -> ปลายทาง -> หิน -> นาม · เส้นที่ยังไม่ได้แบ่งนับแยก · ยังไม่บันทึก = ไม่ขึ้น"""
        post = {'month': '2026-08', 'basis': 'origin', 'cards': 1, 'card-0-origin': self.ORIGIN, 'card-0-prev': self.ORIGIN,
                'card-0-dest': OWN_PORT, 'card-0-prevdest': OWN_PORT, 'payer-0-0': self.mine.id, 'kind-0-0': 'rest'}
        get = lambda action: self.client.post('/exportDocument/payer/', dict(post, action=action))
        before = get('preview').context['export_plan']['summary']
        self.assertEqual((before['origins'], before['tons']), ([], Decimal('0')))
        response = get('save')
        summary = response.context['export_plan']['summary']
        self.assertEqual([(o['name'], o['span'], [(r['destination'], [(s['label'], [p['name'] for p in s['payers']])
                                                                      for s in r['stones']]) for r in o['routes']])
                          for o in summary['origins']],
                         [(self.ORIGIN, 1, [(OWN_PORT, [(STONE_2, ['ศิลาชัย'])])])])
        self.assertEqual(summary['left_routes'], before['left_routes'] - 1)
        self.assertEqual(summary['tons'] + summary['left_tons'], before['left_tons'])
        self.assertContains(response, 'id="saved-summary"')

    def test_card_picks_bad_json_is_ignored(self):
        bad = ('x', '5', '[1, ["a"]]', json.dumps([[self.ORIGIN, OWN_PORT, 'ไม่มี', 'ไม่มี', {'1': None}]]))
        for raw in bad:
            response = self.client.post('/exportDocument/payer/', {
                'month': '2026-08', 'cards': 1, 'action': 'refresh', 'card-0-origin': self.ORIGIN,
                'card-0-prev': self.ORIGIN, 'picks-0': raw})
            self.assertEqual((response.status_code, response.context['plan']['errors']), (200, []))

    def test_card_save_then_reopen_restores_cards(self):
        """กดบันทึกแล้วเปิดหน้าใหม่ (GET) : การ์ด นาม หิน และทีมที่ติ๊กกลับมาครบ"""
        from weightapp.models import ExportDocumentPayerCardSet
        cards = [{'origin': self.ORIGIN, 'pins': {(OWN_PORT, STONE_2): 1},
                  'lines': [(self.creative, 'tons', '21', [STONE_2], {STONE_2: '21', 'ไม่มีหินนี้': '5'}),
                            (self.mine, 'rest', '', [STONE_2])]}]
        saved_plan = self.card_post(cards, action='save').context['plan']
        self.assertEqual(saved_plan['errors'], [])
        self.assertEqual(ExportDocumentPayerCardSet.objects.count(), 1)
        response = self.client.get('/exportDocument/payer/', {'month': '2026-08', 'basis': 'origin'})
        self.assertIsNotNone(response.context['saved_cards'])
        plan = response.context['plan']
        self.assertEqual(plan['errors'], [])
        self.assertEqual(len(plan['cards']), 1)
        card = plan['cards'][0]
        self.assertEqual(card['origin'], self.ORIGIN)
        used = [(l['payer'], l['kind'], l['raw_tons'], l['stones']) for l in card['lines'] if l['payer'] is not None]
        self.assertEqual(used, [(self.creative.id, 'tons', '21', [STONE_2]), (self.mine.id, 'rest', '', [STONE_2])])
        # ตันรายหินกลับมาด้วย (หินที่ไม่ได้ติ๊กในบรรทัดถูกตัดทิ้ง)
        self.assertEqual([l['stone_tons'] for l in card['lines'] if l['payer'] is not None], [{STONE_2: '21'}, {}])
        pins = {(r['destination'], p['stone']): t['pin'] for r in card['routes'] for p in r['products']
                for t in p['teams'] if t['pin'] is not None}
        self.assertEqual(pins, {(OWN_PORT, STONE_2): 1})
        self.assertEqual(plan['allocations'], saved_plan['allocations'])
        # บันทึกซ้ำ = เขียนทับชุดเดิมของเดือนนั้น
        self.card_post(cards, action='save')
        self.assertEqual(ExportDocumentPayerCardSet.objects.count(), 1)

    def test_card_save_then_reopen_keeps_route_and_stone(self):
        """การ์ดรายเส้นทาง / รายหิน : บันทึกแล้วเปิดหน้าใหม่ การ์ดไม่หาย ปลายทาง หิน นาม กลับมาครบ"""
        data = {'month': '2026-08', 'basis': 'origin', 'cards': 2, 'action': 'save'}
        for n, (dest, stone, payer) in enumerate([(OWN_PORT, '', self.mine), (OTHER_PORT, STONE_2, self.creative)]):
            data.update({'card-%d-origin' % n: self.ORIGIN, 'card-%d-prev' % n: self.ORIGIN,
                         'card-%d-dest' % n: dest, 'card-%d-prevdest' % n: dest,
                         'card-%d-stone' % n: stone, 'card-%d-prevstone' % n: stone,
                         'payer-%d-0' % n: payer.id, 'kind-%d-0' % n: 'rest'})
        saved = self.client.post('/exportDocument/payer/', data).context['plan']
        self.assertEqual(saved['errors'], [])
        reopened = self.client.get('/exportDocument/payer/', {'month': '2026-08', 'basis': 'origin'}).context['plan']
        self.assertEqual(reopened['errors'], [])
        self.assertEqual([(c['origin'], c['dest'], c['stone'], [l['payer'] for l in c['lines'] if l['payer']])
                          for c in reopened['cards']],
                         [(self.ORIGIN, OWN_PORT, '', [self.mine.id]),
                          (self.ORIGIN, OTHER_PORT, STONE_2, [self.creative.id])])
        self.assertEqual(reopened['allocations'], saved['allocations'])

    # ---------- แหล่งใบชั่ง ----------
    # ข้อมูลทดสอบ : เที่ยว 10 เป็นใบท่าเรือ (P1V) ของเหมืองที่มีตาชั่ง (W1A) จึงหายไปในแหล่ง "เหมืองต้นทาง"
    # (ไม่มีใบเหมืองคู่ของมันในข้อมูลชุดนี้) ส่วนเที่ยว 30, 31 ไปท่าเรือบริษัทอื่น อยู่ทุกแหล่ง

    def card_routes(self, response):
        return {(r['destination'], p['stone']) for c in response.context['plan']['cards']
                for r in c['routes'] for p in r['products']}

    def test_card_source_default_is_old_rule_and_is_saved(self):
        from weightapp.models import ExportDocumentPayerCardSet
        page = self.client.get('/exportDocument/payer/', {'month': '2026-08'})
        self.assertEqual((page.context['source'], page.context['saved_source']), (views.EXPORT_DOC_SOURCE_DEDUP, ''))
        self.assertContains(page, '<option value="dedup" selected>1. เที่ยวตัดใบซ้ำ</option>', html=False)
        self.assertNotContains(page, 'source-changed')
        self.card_post([{'origin': self.ORIGIN, 'lines': [(self.mine, 'rest', '')]}], action='save')
        self.assertEqual(ExportDocumentPayerCardSet.objects.get().data['source'], views.EXPORT_DOC_SOURCE_DEDUP)

    def test_card_mine_source_changes_the_trips(self):
        """แหล่งเหมืองต้นทาง : ใบท่าเรือของเหมืองที่มีตาชั่งถูกตัด เส้นท่าเรือเรา (เที่ยว 10) หายจากการ์ด"""
        refresh = {'month': '2026-08', 'cards': 1, 'card-0-origin': self.ORIGIN, 'action': 'refresh'}
        dedup = self.client.post('/exportDocument/payer/', refresh)
        mine = self.client.post('/exportDocument/payer/', dict(refresh, source=views.EXPORT_DOC_SOURCE_MINE))
        self.assertIn((OWN_PORT, STONE_2), self.card_routes(dedup))
        self.assertEqual(self.card_routes(mine), {(OTHER_PORT, STONE_2), (OTHER_PORT, STONE_6)})
        self.assertContains(mine, '<input type="hidden" name="source" value="mine">', html=False)

    def test_card_save_with_source_then_files_and_old_page_follow_it(self):
        """บันทึกด้วยแหล่งเหมืองต้นทาง : เปิดหน้าใหม่ได้แหล่งเดิม ไฟล์ของนาม / หน้าแบบเดิม ใช้แหล่งนี้ และบอกแหล่งไว้"""
        from weightapp.models import ExportDocumentPayerCardSet
        mine_source = views.EXPORT_DOC_SOURCE_MINE
        saved = self.card_post([{'origin': self.ORIGIN, 'lines': [(self.mine, 'rest', '')]}],
                               action='save', source=mine_source)
        self.assertEqual(saved.context['plan']['errors'], [])
        self.assertEqual(ExportDocumentPayerCardSet.objects.get().data['source'], mine_source)
        self.assertEqual({a.destination for a in ExportDocumentPayerRowAllocation.objects.all()}, {OTHER_PORT})

        reopened = self.client.get('/exportDocument/payer/', {'month': '2026-08'})
        self.assertEqual((reopened.context['source'], reopened.context['saved_source']), (mine_source, mine_source))
        self.assertContains(reopened, '(แหล่งเหมืองต้นทาง)')
        self.assertContains(reopened, 'ไฟล์ทุกปุ่มด้านล่างออกตามแหล่งใบชั่ง <strong>เหมืองต้นทาง</strong>')

        response = self.download(self.mine)
        self.assertEqual(response.status_code, 200)
        self.assertIn(quote('แหล่งเหมืองต้นทาง'), response['Content-Disposition'])
        wb = openpyxl.load_workbook(io.BytesIO(response.content))
        self.assertEqual(wb['บันทึกรายเที่ยว'][views.EXPORT_DOC_PAYER_SOURCE_CELL].value, 'แหล่งใบชั่ง: เหมืองต้นทาง')
        self.assertEqual(set(self.trip_cells(wb)), {'30', '31'})

        old = self.page()
        self.assertEqual(old.context['trip_count'], 2)
        self.assertContains(old, 'เหมืองต้นทาง</strong> ตามที่บันทึกไว้')
        self.assertContains(old, 'ไฟล์ทุกปุ่มด้านล่างออกตามแหล่งใบชั่ง <strong>เหมืองต้นทาง</strong>')

    def test_card_viewing_another_source_warns_and_files_keep_saved_source(self):
        """บันทึกด้วยแบบเดิม แล้วเปิดดูแหล่งอื่น : เตือน · การ์ดหลุดทีมที่ไม่มีในแหล่งนั้น · ไฟล์ยังออกตามที่บันทึก"""
        self.card_post([{'origin': self.ORIGIN, 'lines': [(self.mine, 'rest', '')]}], action='save')
        view = self.client.get('/exportDocument/payer/', {'month': '2026-08', 'source': views.EXPORT_DOC_SOURCE_MINE})
        self.assertEqual(view.context['plan']['errors'], [])
        self.assertContains(view, 'source-changed')
        self.assertContains(view, 'เดิมบันทึกไว้ด้วยแหล่ง เที่ยวตัดใบซ้ำ')
        # กล่องปุ่มไฟล์บอกแหล่งที่บันทึก ไม่ใช่แหล่งที่กำลังดู
        self.assertContains(view, 'ไฟล์ทุกปุ่มด้านล่างออกตามแหล่งใบชั่ง <strong>เที่ยวตัดใบซ้ำ</strong>')
        self.assertNotIn((OWN_PORT, STONE_2), self.card_routes(view))
        # สรุปที่บันทึก / ไฟล์ = แบบเดิม : เส้นท่าเรือเรายังอยู่
        summary = view.context['export_plan']['summary']
        self.assertIn(OWN_PORT, [r['destination'] for o in summary['origins'] for r in o['routes']])
        response = self.download(self.mine)
        self.assertNotIn(quote('แหล่ง'), response['Content-Disposition'])
        wb = openpyxl.load_workbook(io.BytesIO(response.content))
        self.assertIsNone(wb['บันทึกรายเที่ยว'][views.EXPORT_DOC_PAYER_SOURCE_CELL].value)
        self.assertIn('10', self.trip_cells(wb))
