# -*- coding: utf-8 -*-
"""หน้า /exportDocument/ : แหล่งใบชั่ง (?source=) ของเที่ยวที่ไปท่าเรือเรา

เที่ยวไปท่าเรือเรามี 2 ใบ (ใบเหมือง + ใบท่าเรือ) เลือกได้ว่าจะนับใบไหน
  1. เที่ยวตัดใบซ้ำ (dedup) : แบบเดิม หลังวันเปิดใช้ตาชั่งนับใบท่าเรือ ก่อนหน้านั้นนับใบเหมือง
  2. เหมืองต้นทาง (mine)   : นับใบเหมือง ตัดใบท่าเรือ (เว้นต้นทางที่ไม่มีตาชั่งในระบบ ซึ่งมีแต่ใบท่าเรือ)
  3. แค่ท่าเรือ (port)     : นับใบท่าเรือ ตัดใบเหมืองที่ไปท่าเรือเราทุกใบ
ทุกแบบ : เที่ยวไปท่าเรือบริษัทอื่นนับใบเหมือง, ท่าเรือ -> ท่าเรือ ตัดทิ้ง

ใช้ข้อมูลชุดเดียวกับ ExportDocumentCaseTests (import เป็นโมดูล เทสต์ของคลาสนั้นจะได้ไม่รันซ้ำในไฟล์นี้)
  1, 2   ใบท่าเรือใบแรกของ P1V / K1V (= วันเปิดใช้ตาชั่ง)  10  ใบท่าเรือปกติ
  11, 12 ท่าเรือ -> ท่าเรือ
  20, 23 ใบเหมืองไปท่าเรือเรา หลังเปิดใช้   21, 22 ใบเหมืองไปท่าเรือเรา ก่อนเปิดใช้
  30     ใบเหมืองไปท่าเรือบริษัทอื่น
"""
import os
from datetime import date
from decimal import Decimal

from django.contrib.auth.models import User
from django.core.cache import cache
from django.test import RequestFactory, SimpleTestCase, TestCase, override_settings
from django.urls import NoReverseMatch, Resolver404, resolve, reverse

from weightapp import tests_export_document_case as case_tests
from weightapp import views
from weightapp.models import (BaseCompany, BaseCompanyMapBaseCustomer, BaseCompanyMapCustomerAlias,
                              BaseCustomer, UserProfile, Weight)

DEDUP = views.EXPORT_DOC_SOURCE_DEDUP
MINE = views.EXPORT_DOC_SOURCE_MINE
PORT = views.EXPORT_DOC_SOURCE_PORT


class ExportDocumentSourceTests(TestCase):

    setUpTestData = classmethod(case_tests.ExportDocumentCaseTests.setUpTestData.__func__)
    trip = staticmethod(case_tests.ExportDocumentCaseTests.trip)

    def setUp(self):
        # วันเปิดใช้และรายชื่อเดือนถูก cache ไว้ ต้องล้างทุกเทสต์
        cache.clear()

    def querySet(self, params=None, **get):
        request = RequestFactory().get('/exportDocument/', get)
        request.session = {'company_code': 'ROI'}
        return views._exportDocumentQuerySet(request, params)

    def baseIds(self, **get):
        _, filters, _ = self.querySet(**get)
        return set(filters['base_qs'].values_list('weight_id', flat=True))

    # ---------- ใบไหนเข้ารายงาน ----------

    def test_default_source_is_the_old_rule(self):
        _, filters, _ = self.querySet()
        self.assertEqual(filters['selected_source'], DEDUP)
        self.assertEqual(self.baseIds(), {1, 2, 10, 21, 22, 30})
        self.assertEqual(self.baseIds(source=DEDUP), {1, 2, 10, 21, 22, 30})

    def test_unknown_source_falls_back_to_the_old_rule(self):
        _, filters, _ = self.querySet(source='xyz')
        self.assertEqual(filters['selected_source'], DEDUP)
        self.assertEqual(self.baseIds(source='xyz'), {1, 2, 10, 21, 22, 30})

    def test_mine_source_keeps_every_mine_ticket_and_drops_port_tickets(self):
        """ใบเหมืองไปท่าเรือเรากลับมาทั้งก่อนและหลังวันเปิดใช้ ใบท่าเรือของเหมืองนี้ (มีตาชั่ง W1A) ถูกตัด"""
        self.assertEqual(self.baseIds(source=MINE), {20, 21, 22, 23, 30})

    def test_port_source_keeps_only_port_tickets(self):
        """ใบเหมืองที่ไปท่าเรือเราถูกตัดทุกใบ แม้ก่อนวันเปิดใช้ ใบไปท่าเรือบริษัทอื่น (30) ยังอยู่"""
        self.assertEqual(self.baseIds(source=PORT), {1, 2, 10, 30})

    def test_port_to_port_is_dropped_in_every_source(self):
        for source in (DEDUP, MINE, PORT):
            with self.subTest(source=source):
                cache.clear()
                self.assertFalse({11, 12} & self.baseIds(source=source))

    def test_mine_source_keeps_port_ticket_of_origin_without_scale(self):
        """ต้นทางที่ไม่มีตาชั่งในระบบเรา มีแต่ใบท่าเรือ : ถ้าตัดทิ้ง เที่ยวจะหายไปเลย"""
        outside = BaseCompany.objects.create(name='เหมืองบริษัทอื่น', code='OUT', biz_id=1)
        BaseCustomer.objects.create(customer_id='06-V-500', customer_name='เหมืองบริษัทอื่น')
        BaseCompanyMapBaseCustomer.objects.create(name='เหมืองบริษัทอื่น', base_customer_id='06-V-500',
                                                  base_company=outside)
        self.trip(40, date(2026, 8, 11), 'P1V', '06-V-500', '40.000', '40.100')
        self.assertIn(40, self.baseIds(source=MINE))

    def test_mine_source_drops_port_ticket_using_origin_alias_code(self):
        """ท่าเรือใส่รหัสลูกค้าสำรองของเหมือง ก็ยังเป็นเหมืองที่มีตาชั่ง ต้องตัดเหมือนรหัสหลัก"""
        BaseCustomer.objects.create(customer_id='77-V-011', customer_name='ศิลาชัย (รหัสสำรอง)')
        BaseCompanyMapCustomerAlias.objects.create(base_customer_id='77-V-011',
                                                   map_row=self.map_rows['06-V-011'])
        self.trip(41, date(2026, 8, 11), 'P1V', '77-V-011', '40.000', '40.100')
        self.assertNotIn(41, self.baseIds(source=MINE))
        cache.clear()
        self.assertIn(41, self.baseIds(source=DEDUP))

    def test_mine_ticket_in_mine_source_is_own_port_case_weighed_at_mine(self):
        """ใบเหมืองที่ไปท่าเรือเรา : เคสลงท่าเรือเรา น้ำหนักต้นทางมาจากตาชั่งเหมือง"""
        qs, filters, _ = self.querySet(month='2026-08', source=MINE)
        rows = {r['weight_id']: r for r in views._exportDocumentRows(
            qs, filters['own_port_bws'], filters['own_port_customers'])}
        self.assertEqual(set(rows), {20, 23, 30})
        self.assertEqual(rows[20]['case'], views.EXPORT_DOC_CASE_OWN_PORT)
        self.assertEqual(rows[20]['weighed_at'], views.EXPORT_DOC_WEIGHED_AT_MINE)
        self.assertEqual(rows[20]['origin_weight'], Decimal('44.380'))
        self.assertIsNone(rows[20]['dest_weight'])

    def test_switching_source_does_not_reuse_cached_month_list(self):
        """รายชื่อเดือน cache ไว้ต่อแหล่ง : แบบ 3 ไม่มีใบเดือน มิ.ย. 2025 (มีแต่ใบเหมือง id 21)"""
        _, _, months = self.querySet()
        self.assertIn('2025-06', months)
        _, _, months = self.querySet(source=PORT)
        self.assertNotIn('2025-06', months)

    def test_scope_with_own_params_ignores_source_on_screen(self):
        """หน้าแบ่งนาม / ใบปะหน้า ส่ง params เอง (มีแค่เดือน) : ใช้แบบเดิมเสมอ ไม่ตามแหล่งบนจอ"""
        _, filters, _ = self.querySet(params={'month': '2026-08'}, source=MINE)
        self.assertEqual(filters['selected_source'], DEDUP)

    # ---------- ตัวกรองห้ามขัดกัน ----------

    def test_station_case_counts_follow_the_table_rules(self):
        """เดือน ส.ค. 2026 แบบเดิม : P1V มีแต่เที่ยวลงท่าเรือเรา (10) W1A มีแต่ลงท่าเรือบริษัทอื่น (30)"""
        _, filters, _ = self.querySet(month='2026-08')
        self.assertEqual(filters['station_case_counts'], {
            'P1V': {views.EXPORT_DOC_CASE_OWN_PORT: 1, views.EXPORT_DOC_CASE_OTHER_PORT: 0},
            'W1A': {views.EXPORT_DOC_CASE_OWN_PORT: 0, views.EXPORT_DOC_CASE_OTHER_PORT: 1},
        })

    def test_station_case_counts_follow_the_source(self):
        """แบบเหมืองต้นทาง : ใบเหมืองไปท่าเรือเรา (20, 23) ย้ายมาอยู่ที่ W1A ส่วน P1V ไม่เหลือเที่ยว"""
        _, filters, _ = self.querySet(month='2026-08', source=MINE)
        self.assertEqual(filters['station_case_counts'], {
            'W1A': {views.EXPORT_DOC_CASE_OWN_PORT: 2, views.EXPORT_DOC_CASE_OTHER_PORT: 1},
        })

    def test_conflicting_station_and_case_drops_the_case(self):
        """ตาชั่งท่าเรือ + ลงท่าเรือบริษัทอื่น ได้ 0 เที่ยวเสมอ : ไม่กรองเคสให้ แล้วบอกเหตุผล"""
        qs, filters, _ = self.querySet(month='2026-08', bws='P1V', case=views.EXPORT_DOC_CASE_OTHER_PORT)
        self.assertEqual(filters['selected_case'], '')
        self.assertIn('P1V', filters['filter_conflict'])
        self.assertEqual(set(qs.values_list('weight_id', flat=True)), {10})

    def test_matching_station_and_case_is_kept(self):
        qs, filters, _ = self.querySet(month='2026-08', bws='W1A', case=views.EXPORT_DOC_CASE_OTHER_PORT)
        self.assertEqual(filters['selected_case'], views.EXPORT_DOC_CASE_OTHER_PORT)
        self.assertEqual(filters['filter_conflict'], '')
        self.assertEqual(set(qs.values_list('weight_id', flat=True)), {30})

    def test_other_port_case_ignores_the_source(self):
        """ลงท่าเรือบริษัทอื่นมีแต่ใบเหมือง แหล่งใบชั่งไม่มีผล : ถือเป็นแบบเดิม (ไม่ขึ้นแถบเตือน / ชื่อไฟล์)"""
        qs, filters, _ = self.querySet(month='2026-08', source=PORT, case=views.EXPORT_DOC_CASE_OTHER_PORT)
        self.assertEqual(filters['selected_source'], DEDUP)
        self.assertEqual(set(qs.values_list('weight_id', flat=True)), {30})

    # ---------- หน้าเว็บ ----------

    def page(self, **get):
        user = User.objects.create_user('acc', 'acc@t.com', 'pw12345!')
        UserProfile.objects.create(user=user)
        self.client.force_login(user)
        session = self.client.session
        session['company_code'] = 'ROI'
        session.save()
        return self.client.get('/exportDocument/', get)

    @override_settings(STATICFILES_STORAGE='django.contrib.staticfiles.storage.StaticFilesStorage')
    def test_page_offers_source_and_buttons_carry_it(self):
        page = self.page(month='2026-08', source=MINE)
        self.assertEqual({r['weight_id'] for r in page.context['rows']}, {20, 23, 30})
        html = page.content.decode('utf-8')
        self.assertIn('name="source"', html)
        self.assertIn('<option value="%s" selected>2. เหมืองต้นทาง</option>' % MINE, html)
        self.assertIn('export-source-alert', html)
        # ปุ่ม Excel ทุกปุ่มพ่วงแหล่งไปด้วย
        for url in ('/exportDocument/mineSummary/', '/exportDocument/edit/excel/'):
            self.assertRegex(html, r'href="%s\?[^"]*source=%s' % (url, MINE))
        # ปุ่มไฟล์บัญชี (สรุปจ่าย / ปะหน้า) ข้างตัวกรองเอาออกแล้ว ไฟล์บัญชีออกจากหน้าแบ่งนาม
        self.assertNotIn('href="/exportDocument/excel/', html)

    @override_settings(STATICFILES_STORAGE='django.contrib.staticfiles.storage.StaticFilesStorage')
    def test_page_default_source_has_no_warning(self):
        page = self.page(month='2026-08')
        self.assertEqual({r['weight_id'] for r in page.context['rows']}, {10, 30})
        html = page.content.decode('utf-8')
        self.assertIn('<option value="%s" selected>1. เที่ยวตัดใบซ้ำ</option>' % DEDUP, html)
        self.assertNotIn('export-source-alert', html)
        # จำนวนเที่ยวต่อตาชั่ง / เคส ส่งให้ JS ปิดตัวเลือกที่ขัดกัน
        self.assertIn('id="station-case-counts"', html)
        self.assertNotIn('export-filter-conflict', html)

    @override_settings(STATICFILES_STORAGE='django.contrib.staticfiles.storage.StaticFilesStorage')
    def test_page_explains_a_conflicting_filter(self):
        page = self.page(month='2026-08', bws='P1V', case=views.EXPORT_DOC_CASE_OTHER_PORT)
        self.assertEqual({r['weight_id'] for r in page.context['rows']}, {10})
        self.assertIn('export-filter-conflict', page.content.decode('utf-8'))

    # ---------- ไฟล์ Excel ----------

    def test_file_name_tells_the_source_except_default(self):
        self.assertEqual(views._exportDocumentSourceFilePart({'selected_source': DEDUP}), '')
        self.assertEqual(views._exportDocumentSourceFilePart({}), '')
        self.assertEqual(views._exportDocumentSourceFilePart({'selected_source': MINE}), ' แหล่งเหมืองต้นทาง')
        self.assertEqual(views._exportDocumentSourceFilePart({'selected_source': PORT}), ' แหล่งแค่ท่าเรือ')

    def test_mine_summary_index_tells_the_source(self):
        qs, filters, _ = self.querySet(month='2026-08', source=MINE)
        rows = views._exportDocumentRows(qs, filters['own_port_bws'], filters['own_port_customers'])
        wb = views._mineSummaryWorkbook(rows, 'สิงหาคม 2569', {}, views._exportDocumentSourceNote(filters))
        self.assertEqual(wb[views.MINE_SUMMARY_INDEX_SHEET]['A3'].value, 'แหล่งใบชั่ง : เหมืองต้นทาง')
        wb = views._mineSummaryWorkbook(rows, 'สิงหาคม 2569', {}, '')
        self.assertIsNone(wb[views.MINE_SUMMARY_INDEX_SHEET]['A3'].value)


    # ---------- ท่าเรือที่ติ๊ก "ยึดใบเหมือง" (ตาราง map) ----------
    # senior 12/2569 : ข้อมูลปลายทางของท่าเรือกระบี่เชื่อไม่ได้ ให้เที่ยวที่ไปกระบี่นับใบเหมืองแทน
    # ติ๊กไว้ = ใช้ใบเหมือง, เอาติ๊กออก = กลับเป็นแบบเดิม มีผลเฉพาะแบบเที่ยวตัดใบซ้ำ

    def tickKrabi(self, on=True):
        row = self.map_rows['06-V-018']
        row.use_mine_ticket = on
        row.save()
        cache.clear()

    def test_ticked_port_counts_mine_tickets_instead(self):
        """กระบี่ : ใบท่าเรือ (2) ถูกตัด ใบเหมืองหลังวันเปิดใช้ (23) กลับมา ส่วนสุราษฎร์ยังเหมือนเดิม (10 อยู่ 20 ถูกตัด)"""
        self.tickKrabi()
        self.assertEqual(self.baseIds(), {1, 10, 21, 22, 23, 30})

    def test_untick_goes_back_to_the_old_rule(self):
        self.tickKrabi()
        self.tickKrabi(on=False)
        self.assertEqual(self.baseIds(), {1, 2, 10, 21, 22, 30})

    def test_tick_works_with_alias_code_of_the_port(self):
        """เหมืองใส่รหัสลูกค้าสำรองของกระบี่ : ก็ยังเป็นเที่ยวไปกระบี่ ใบเหมืองต้องถูกนับ"""
        BaseCustomer.objects.create(customer_id='77-V-018', customer_name='กระบี่ (รหัสสำรอง)')
        BaseCompanyMapCustomerAlias.objects.create(base_customer_id='77-V-018',
                                                   map_row=self.map_rows['06-V-018'])
        self.trip(42, date(2026, 8, 21), 'W1A', '77-V-018', '43.000', None)
        cache.clear()
        self.assertNotIn(42, self.baseIds())
        self.tickKrabi()
        self.assertIn(42, self.baseIds())

    def test_ticked_port_keeps_ticket_of_origin_without_scale(self):
        """ต้นทางที่ไม่มีตาชั่งในระบบ มีแต่ใบท่าเรือ : ตัดทิ้งแล้วเที่ยวจะหายไปเลย"""
        outside = BaseCompany.objects.create(name='เหมืองบริษัทอื่น', code='OUT', biz_id=1)
        BaseCustomer.objects.create(customer_id='06-V-500', customer_name='เหมืองบริษัทอื่น')
        BaseCompanyMapBaseCustomer.objects.create(name='เหมืองบริษัทอื่น', base_customer_id='06-V-500',
                                                  base_company=outside)
        self.trip(43, date(2026, 8, 11), 'K1V', '06-V-500', '40.000', '40.100')
        self.tickKrabi()
        self.assertIn(43, self.baseIds())

    def test_tick_does_not_change_mine_or_port_source(self):
        self.tickKrabi()
        self.assertEqual(self.baseIds(source=MINE), {20, 21, 22, 23, 30})
        self.assertEqual(self.baseIds(source=PORT), {1, 2, 10, 30})

    def test_tick_on_a_mine_row_does_nothing(self):
        """ธงมีผลเฉพาะแถวท่าเรือของเรา ติ๊กที่แถวเหมืองโดยไม่ตั้งใจต้องไม่ทำให้อะไรเปลี่ยน"""
        row = self.map_rows['06-V-011']
        row.use_mine_ticket = True
        row.save()
        cache.clear()
        self.assertEqual(self.baseIds(), {1, 2, 10, 21, 22, 30})

    def test_ticked_mine_ticket_is_weighed_at_mine(self):
        """ใบเหมืองไปกระบี่ : น้ำหนักต้นทางมาจากตาชั่งเหมือง นน.ปลายทางว่างไว้ให้หน้าเหมืองกรอก"""
        self.tickKrabi()
        qs, filters, _ = self.querySet(month='2026-08')
        rows = {r['weight_id']: r for r in views._exportDocumentRows(
            qs, filters['own_port_bws'], filters['own_port_customers'])}
        self.assertEqual(rows[23]['case'], views.EXPORT_DOC_CASE_OWN_PORT)
        self.assertEqual(rows[23]['weighed_at'], views.EXPORT_DOC_WEIGHED_AT_MINE)
        self.assertEqual(rows[23]['origin_weight'], Decimal('43.500'))
        self.assertIsNone(rows[23]['dest_weight'])

    def test_month_list_follows_the_tick_without_waiting_for_cache(self):
        """ก.ค. 2026 มีแต่ใบท่าเรือกระบี่ (2) : ติ๊กแล้วเดือนนี้ต้องหายจาก dropdown ทันที ไม่ค้าง cache 10 นาที"""
        _, _, months = self.querySet()
        self.assertIn('2026-07', months)
        row = self.map_rows['06-V-018']
        row.use_mine_ticket = True
        row.save()
        _, _, months = self.querySet()
        self.assertNotIn('2026-07', months)


class DayApprovalRemovedTests(SimpleTestCase):
    """เอาฟีเจอร์ "ตรวจและอนุมัติเที่ยวรายวัน" ออกแล้ว (ผู้ใช้สั่ง 11 ธ.ค. 2569) : พอเลือกแหล่งใบชั่งได้
    หน้าอนุมัตินับจากแบบ 1 อย่างเดียว ชุดเที่ยวไม่ตรงกับที่หน้าเหมือง / หน้าแบ่งนามดู จึงตัดทิ้งทั้งหน้า
    ตาราง ExportDocumentDayApproval ยังอยู่ใน db (ไม่ลบข้อมูลเก่า) แต่ไม่มีโค้ดไหนอ่าน / เขียนแล้ว"""

    def test_urls_are_gone(self):
        for name in ('viewExportDocumentApproval', 'exportDocumentApproveDay'):
            with self.assertRaises(NoReverseMatch):
                reverse(name)
        for url in ('/exportDocument/approval/', '/exportDocument/approveDay/'):
            with self.assertRaises(Resolver404):
                resolve(url)

    def test_pages_have_no_approval_step(self):
        base = os.path.join(os.path.dirname(views.__file__), 'templates', 'exportDocument')
        for name in ('viewExportDocument.html', 'payerExportDocument.html', 'payerGroupExportDocument.html'):
            with open(os.path.join(base, name), encoding='utf-8') as f:
                text = f.read()
            self.assertNotIn('ตรวจและอนุมัติเที่ยวรายวัน', text, name)
            self.assertNotIn('ยังไม่อนุมัติ', text, name)
        self.assertFalse(hasattr(views, 'viewExportDocumentApproval'))
