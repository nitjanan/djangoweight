# -*- coding: utf-8 -*-
"""หน้า /exportDocument/ : ติ๊กเที่ยวเป็น "ในประเทศ" ในไฟล์กรอก นน.ปลายทาง (คอลัมน์ K)

เที่ยวในประเทศหลุดเข้ารายงานส่งออกได้ (ใบชั่งบอกไม่ได้ว่าหินไปส่งออกหรือขายในประเทศ)
หน้าเหมืองเลือก "ในประเทศ" ในไฟล์กรอก แล้วอัปโหลดในขั้น ② ระบบจดลง ExportDocumentTripExclusion
แล้วไม่นับเที่ยวนั้นทุกหน้า / ทุกไฟล์ ใบชั่งในตาราง weight ไม่ถูกแตะ เปลี่ยนกลับเป็น "ส่งออก" ได้

ใช้ข้อมูลชุดเดียวกับ ExportDocumentCaseTests : เดือน ส.ค. 2026 มีเที่ยว 10 (ลงท่าเรือเรา) กับ 30 (ลงท่าเรือบริษัทอื่น)
"""
from io import BytesIO

import openpyxl
from django.contrib.auth.models import User
from django.core.cache import cache
from django.test import RequestFactory, TestCase, override_settings

from weightapp import tests_export_document_case as case_tests
from weightapp import views
from weightapp.models import BaseCompany, ExportDocumentTripExclusion, UserProfile, Weight, WeightHistory

DOMESTIC = views.EXPORT_DOC_TRIP_KIND_DOMESTIC
EXPORT = views.EXPORT_DOC_TRIP_KIND_EXPORT
KIND_COL = views.EXPORT_DOC_EDIT_KIND_COL


@override_settings(STATICFILES_STORAGE='django.contrib.staticfiles.storage.StaticFilesStorage')
class ExportTripDomesticTests(TestCase):

    setUpTestData = classmethod(case_tests.ExportDocumentCaseTests.setUpTestData.__func__)
    trip = staticmethod(case_tests.ExportDocumentCaseTests.trip)

    def setUp(self):
        cache.clear()
        self.user = User.objects.create_user('mine', 'mine@t.com', 'pw12345!')
        # อัปโหลด / ยืนยันเช็คว่าแท็บใน session ผูกกับผู้ใช้จริง
        roi, _ = BaseCompany.objects.get_or_create(code='ROI', defaults={'name': 'ร้อยเกาะ', 'biz_id': 1})
        self.profile = UserProfile.objects.create(user=self.user)
        self.profile.company.add(roi)
        self.client.force_login(self.user)
        self.switchTab('ROI')

    def switchTab(self, code):
        session = self.client.session
        session['company_code'] = code
        session.save()

    # ---------- ตัวช่วย ----------

    def querySet(self, params=None, **get):
        request = RequestFactory().get('/exportDocument/', get)
        request.session = {'company_code': 'ROI'}
        return views._exportDocumentQuerySet(request, params)

    def reportIds(self, **get):
        qs, _, _ = self.querySet(**get)
        return set(qs.values_list('weight_id', flat=True))

    def mark(self, weight_id, excluded=True):
        ExportDocumentTripExclusion.objects.update_or_create(
            weight_id=weight_id, defaults={'is_excluded': excluded, 'created_by': self.user})

    def fillFile(self, **get):
        response = self.client.get('/exportDocument/edit/excel/', get)
        self.assertEqual(response.status_code, 200)
        return openpyxl.load_workbook(BytesIO(response.content))

    def rowOf(self, ws, weight_id):
        for r in range(views.EXPORT_DOC_EDIT_FIRST_ROW, ws.max_row + 1):
            if ws.cell(r, 1).value == weight_id:
                return r
        self.fail('ไม่มี weight_id %s ในไฟล์กรอก' % weight_id)

    def upload(self, wb):
        buf = BytesIO()
        wb.save(buf)
        buf.seek(0)
        buf.name = 'trip_edit.xlsx'
        self.client.post('/exportDocument/edit/upload/', {'trip_edit_file': buf})
        return self.client.session.get(views.EXPORT_DOC_EDIT_SESSION_KEY) or {}

    def setKind(self, weight_id, kind, **get):
        wb = self.fillFile(month='2026-08', **get)
        ws = wb[views.EXPORT_DOC_EDIT_SHEET]
        ws.cell(self.rowOf(ws, weight_id), KIND_COL).value = kind
        return self.upload(wb)

    # ---------- ชั้น query ----------

    def test_marked_trip_leaves_every_report_scope(self):
        """ตัดที่ชั้นฐาน : หน้า Export, ใบสรุปหน้าเหมือง / แบ่งนาม (ส่ง params เอง) ไม่นับพร้อมกัน"""
        self.assertEqual(self.reportIds(month='2026-08'), {10, 30})
        self.mark(30)
        cache.clear()
        self.assertEqual(self.reportIds(month='2026-08'), {10})
        qs, filters, _ = self.querySet(params={'month': '2026-08'})
        self.assertEqual(set(qs.values_list('weight_id', flat=True)), {10})
        self.assertNotIn(30, set(filters['base_qs'].values_list('weight_id', flat=True)))
        # ยังเห็นในชุดเที่ยวในประเทศ (กล่องเทา + ท้ายไฟล์กรอก)
        self.assertEqual(set(filters['domestic_qs'].values_list('weight_id', flat=True)), {30})

    def test_domestic_list_follows_the_filters_on_screen(self):
        self.mark(30)
        _, filters, _ = self.querySet(month='2026-07')
        self.assertFalse(filters['domestic_qs'].exists())
        _, filters, _ = self.querySet(month='2026-08', bws='P1V')
        self.assertFalse(filters['domestic_qs'].exists())

    def test_switched_back_trip_counts_again(self):
        self.mark(30)
        self.mark(30, excluded=False)
        self.assertEqual(self.reportIds(month='2026-08'), {10, 30})

    # ---------- ไฟล์กรอก ----------

    def test_fill_file_has_trip_kind_dropdown_prefilled(self):
        self.mark(30)
        ws = self.fillFile(month='2026-08')[views.EXPORT_DOC_EDIT_SHEET]
        self.assertEqual(ws.cell(views.EXPORT_DOC_EDIT_HEADER_ROW, KIND_COL).value, 'ประเภทเที่ยว *เลือกได้')
        # เที่ยวในรายงานขึ้น "ส่งออก" เที่ยวที่ติ๊กไว้อยู่ท้ายไฟล์เป็น "ในประเทศ"
        self.assertEqual(ws.cell(self.rowOf(ws, 10), KIND_COL).value, EXPORT)
        self.assertEqual(self.rowOf(ws, 30), ws.max_row)
        self.assertEqual(ws.cell(ws.max_row, KIND_COL).value, DOMESTIC)
        lists = [dv for dv in ws.data_validations.dataValidation if dv.type == 'list']
        self.assertEqual(len(lists), 1)
        self.assertIn(DOMESTIC, lists[0].formula1)
        self.assertIn('K%d' % views.EXPORT_DOC_EDIT_FIRST_ROW, str(lists[0].sqref))

    def test_missing_only_file_leaves_out_domestic_trips(self):
        """เที่ยว 30 ยังไม่มี นน.ปลายทาง : ก่อนติ๊กอยู่ในไฟล์ "เฉพาะเที่ยวที่ขาด" ติ๊กแล้วไม่ต้องกรอก"""
        ws = self.fillFile(month='2026-08', missing_only='1')[views.EXPORT_DOC_EDIT_SHEET]
        ids = {ws.cell(r, 1).value for r in range(views.EXPORT_DOC_EDIT_FIRST_ROW, ws.max_row + 1)}
        self.assertEqual(ids, {30})
        self.mark(30)
        cache.clear()
        response = self.client.get('/exportDocument/edit/excel/', {'month': '2026-08', 'missing_only': '1'})
        self.assertIn('กรอกครบแล้ว', response.content.decode('utf-8'))

    # ---------- อัปโหลด -> ยืนยัน ----------

    def test_upload_then_confirm_marks_trip_without_touching_weight(self):
        before = Weight.objects.filter(pk=30).values().get()
        history_before = WeightHistory.objects.count()

        pending = self.setKind(30, DOMESTIC)
        self.assertEqual(len(pending['changes']), 1)
        change = pending['changes'][0]
        self.assertEqual(change['weight_id'], 30)
        self.assertTrue(change['domestic'])
        self.assertEqual(change['apply'], {})
        self.assertEqual([(f['label'], f['old']) for f in change['fields']], [('ประเภทเที่ยว', EXPORT)])
        # อัปแล้วยังไม่เขียนอะไร จนกว่าจะกดยืนยัน
        self.assertFalse(ExportDocumentTripExclusion.objects.exists())

        self.client.post('/exportDocument/edit/confirm/')
        exclusion = ExportDocumentTripExclusion.objects.get(weight_id=30)
        self.assertTrue(exclusion.is_excluded)
        self.assertEqual((exclusion.created_by, exclusion.updated_by), (self.user, self.user))
        self.assertEqual(Weight.objects.filter(pk=30).values().get(), before)
        self.assertEqual(WeightHistory.objects.count(), history_before)
        cache.clear()
        self.assertEqual(self.reportIds(month='2026-08'), {10})

    def test_unchanged_kind_is_not_a_change(self):
        pending = self.setKind(30, EXPORT)
        self.assertEqual(pending['changes'], [])
        self.mark(30)
        cache.clear()
        pending = self.setKind(30, DOMESTIC)
        self.assertEqual(pending['changes'], [])

    def test_blank_kind_means_no_change(self):
        self.mark(30)
        cache.clear()
        pending = self.setKind(30, None)
        self.assertEqual(pending['changes'], [])
        self.assertTrue(ExportDocumentTripExclusion.objects.get(weight_id=30).is_excluded)

    def test_switch_back_to_export_from_the_all_trips_file(self):
        self.mark(30)
        cache.clear()
        pending = self.setKind(30, EXPORT)
        self.assertEqual(len(pending['changes']), 1)
        self.assertIs(pending['changes'][0]['domestic'], False)
        self.client.post('/exportDocument/edit/confirm/')
        exclusion = ExportDocumentTripExclusion.objects.get(weight_id=30)
        # ไม่ลบแถว แค่ปิด จะได้รู้ว่าเคยติ๊กแล้วใครเปลี่ยนกลับ
        self.assertFalse(exclusion.is_excluded)
        self.assertEqual(exclusion.updated_by, self.user)
        cache.clear()
        self.assertEqual(self.reportIds(month='2026-08'), {10, 30})

    def test_wrong_kind_text_is_reported(self):
        pending = self.setKind(30, 'ต่างประเทศ')
        self.assertEqual(pending['changes'], [])
        self.assertEqual(pending['error_count'], 1)
        self.assertIn('ประเภทเที่ยว "ต่างประเทศ"', pending['errors'][0])

    def test_old_file_without_column_k_still_uploads(self):
        """ไฟล์ที่โหลดไปก่อนมีคอลัมน์ K : กรอก นน.ปลายทาง อย่างเดียวยังใช้ได้"""
        wb = self.fillFile(month='2026-08')
        ws = wb[views.EXPORT_DOC_EDIT_SHEET]
        for r in range(1, ws.max_row + 1):
            ws.cell(r, KIND_COL).value = None
        ws.cell(self.rowOf(ws, 30), views.EXPORT_DOC_EDIT_DEST_COL).value = 41.5
        pending = self.upload(wb)
        self.assertEqual(len(pending['changes']), 1)
        self.assertIsNone(pending['changes'][0]['domestic'])

    # ---------- หน้าเว็บ ----------

    def test_page_shows_grey_box_and_filter(self):
        self.mark(30)
        page = self.client.get('/exportDocument/', {'month': '2026-08'})
        self.assertEqual(page.context['summary']['domestic_count'], 1)
        self.assertNotIn(30, {r['weight_id'] for r in page.context['rows']})
        html = page.content.decode('utf-8')
        self.assertIn('หน้าเหมืองติ๊กเป็นเที่ยวในประเทศ', html)
        self.assertIn('problem=domestic#trips', html)

        only = self.client.get('/exportDocument/', {'month': '2026-08', 'problem': 'domestic'})
        self.assertEqual({r['weight_id'] for r in only.context['rows']}, {30})
        self.assertTrue(all(r.get('domestic') for r in only.context['rows']))

    def test_page_without_domestic_trips_has_no_box(self):
        page = self.client.get('/exportDocument/', {'month': '2026-08'})
        self.assertEqual(page.context['summary']['domestic_count'], 0)
        self.assertNotIn('หน้าเหมืองติ๊กเป็นเที่ยวในประเทศ', page.content.decode('utf-8'))

    # ---------- แท็บ : แก้ได้เฉพาะเที่ยวในแท็บของตัวเอง ----------

    def test_tab_not_linked_to_user_cannot_upload(self):
        """ใส่รหัสแท็บอะไรลง session ก็ได้ : แท็บที่ไม่ได้ผูกกับผู้ใช้ อ่านไฟล์ไม่ได้เลย"""
        wb = self.fillFile(month='2026-08')
        ws = wb[views.EXPORT_DOC_EDIT_SHEET]
        ws.cell(self.rowOf(ws, 30), KIND_COL).value = DOMESTIC
        self.switchTab('STPS')
        self.assertEqual(self.upload(wb), {})

    def test_trip_outside_the_tab_is_rejected(self):
        """แท็บท่าเรือสุราษฎร์เห็นแค่เที่ยวที่ชั่งที่ P1V : เที่ยว 30 (ชั่งที่เหมือง) ติ๊กไม่ได้"""
        wb = self.fillFile(month='2026-08')
        ws = wb[views.EXPORT_DOC_EDIT_SHEET]
        ws.cell(self.rowOf(ws, 30), KIND_COL).value = DOMESTIC
        ws.cell(self.rowOf(ws, 10), KIND_COL).value = DOMESTIC
        self.profile.company.add(BaseCompany.objects.get(code='STPS'))
        self.switchTab('STPS')
        pending = self.upload(wb)
        self.assertEqual([c['weight_id'] for c in pending['changes']], [10])
        self.assertEqual(pending['error_count'], 1)
        self.assertIn('weight_id 30 ไม่ได้อยู่ในแท็บ', pending['errors'][0])

    def test_confirm_rechecks_the_tab(self):
        """พรีวิวจากแท็บร้อยเกาะ แล้วสลับไปแท็บท่าเรือก่อนกดยืนยัน : เที่ยวนอกแท็บถูกข้าม"""
        self.setKind(30, DOMESTIC)
        self.profile.company.add(BaseCompany.objects.get(code='STPS'))
        self.switchTab('STPS')
        self.client.post('/exportDocument/edit/confirm/')
        self.assertFalse(ExportDocumentTripExclusion.objects.exists())
