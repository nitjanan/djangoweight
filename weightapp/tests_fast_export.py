# -*- coding: utf-8 -*-
"""Export หน้า /admin/weightapp/weight/ แบบเร็ว (weightapp/fast_export.py)"""
import io
from datetime import date, time
from decimal import Decimal

import openpyxl
from django.contrib.auth.models import Permission, User
from django.test import TestCase, override_settings
from import_export import resources
from import_export.formats import base_formats

from weightapp import fast_export
from weightapp.admin import WeightAdmin, WeightResource
from weightapp.models import BaseCustomer, BaseWeightStation, Weight

URL = '/admin/weightapp/weight/'


@override_settings(STATICFILES_STORAGE='django.contrib.staticfiles.storage.StaticFilesStorage')
class FastExportTests(TestCase):

    @classmethod
    def setUpTestData(cls):
        station = BaseWeightStation.objects.create(id='W1V')
        customer = BaseCustomer.objects.create(customer_id='01-A', customer_name='ลูกค้า')
        Weight.objects.create(weight_id=1, date=date(2026, 9, 1), time_in=time(7, 5), bws=station, customer=customer,
                              customer_name='บจก. <ก> & "ข"', doc_id='000123', weight_total=Decimal('29.850'),
                              note='บรรทัด1\nบรรทัด2, \x01จบ ', is_s=True, sack=0)
        Weight.objects.create(weight_id=2)
        Weight.objects.create(weight_id=3, date=date(2026, 9, 3), oil_cost=Decimal('0.0000'), do_doc_no='X')

    def setUp(self):
        # id=1 : การ Import บันทึกประวัติเป็นผู้ใช้ id 1 เสมอ (save_weight_history)
        self.client.force_login(User.objects.create_superuser('admin', 'a@t.com', 'pw12345!', id=1))

    def download(self, format_class, query=''):
        index = WeightAdmin.formats.index(format_class)
        response = self.client.post(URL + 'export/' + query, {'file_format': str(index)})
        self.assertEqual(response.status_code, 200)
        self.assertTrue(response.streaming)
        return b''.join(response.streaming_content)

    def test_same_values_as_the_library(self):
        slow = resources.ModelResource.export(WeightResource(), Weight.objects.all())
        fast = WeightResource().export(Weight.objects.all())
        self.assertEqual(fast.headers, slow.headers)
        self.assertEqual([tuple(r) for r in fast], [tuple(r) for r in slow])

    def test_csv_matches_and_has_bom(self):
        body = self.download(base_formats.CSV)
        self.assertTrue(body.startswith(b'\xef\xbb\xbf'))
        slow = resources.ModelResource.export(WeightResource(), Weight.objects.all())
        self.assertEqual(body.decode('utf-8-sig'), base_formats.CSV().export_data(slow))

    def test_xlsx_values(self):
        sheet = openpyxl.load_workbook(io.BytesIO(self.download(base_formats.XLSX))).active
        rows = list(sheet.values)
        self.assertEqual(len(rows), 4)
        row = dict(zip(rows[0], rows[1]))
        self.assertEqual(row['doc_id'], '000123')
        self.assertEqual(row['customer'], '01-A')
        self.assertEqual(row['customer_name'], 'บจก. <ก> & "ข"')
        self.assertEqual(row['note'], 'บรรทัด1\nบรรทัด2, จบ ')
        self.assertEqual((row['weight_total'], row['sack'], row['is_s'], row['date']), (29.85, 0, '1', '2026-09-01'))

    def test_files_can_be_imported_back(self):
        for format_class in (base_formats.XLSX, base_formats.CSV):
            body = self.download(format_class)
            if format_class is base_formats.CSV:
                body = body.decode(WeightAdmin.from_encoding)
            dataset = format_class().create_dataset(body)
            self.assertEqual(dataset.headers[0], 'weight_id')
            result = WeightResource().import_data(dataset, dry_run=True)
            self.assertFalse(result.has_errors() or result.has_validation_errors())
            self.assertEqual(len(dataset), 3)

    def test_order_and_filter_follow_the_page(self):
        body = self.download(base_formats.CSV, '?o=-1').decode('utf-8-sig')
        self.assertLess(body.index('\n3,'), body.index('\n2,'))
        self.assertEqual(self.download(base_formats.CSV, '?bws__id__istartswith=W9').count(b'\r\n'), 1)
        empty = openpyxl.load_workbook(io.BytesIO(self.download(base_formats.XLSX, '?bws__id__istartswith=W9')))
        self.assertEqual(empty.active.max_row, 1)

    def test_export_needs_view_permission(self):
        staff = User.objects.create_user('staff', 's@t.com', 'pw12345!', is_staff=True)
        self.client.force_login(staff)
        self.assertEqual(self.client.get(URL + 'export/').status_code, 403)
        for index in range(len(WeightAdmin.formats)):  # ทั้งฟอร์แมตที่ทยอยส่ง และที่ใช้ของเดิม
            response = self.client.post(URL + 'export/', {'file_format': str(index)})
            self.assertEqual(response.status_code, 403)

        staff.user_permissions.add(Permission.objects.get(codename='view_weight', content_type__app_label='weightapp'))
        self.assertEqual(self.client.get(URL + 'export/').status_code, 200)
        self.assertIn(b'000123', self.download(base_formats.CSV))

    def test_query_count_does_not_grow_per_row(self):
        pks = fast_export.ordered_pks(Weight.objects.all())
        with self.assertNumQueries(1):
            list(fast_export.iter_rows(WeightResource(), Weight, pks))

    def test_xlsx_drops_characters_xml_rejects(self):
        illegal = ''.join(map(chr, [*range(0, 9), 11, 12, *range(14, 32), 0xFFFE, 0xFFFF]))
        body = b''.join(fast_export.stream_xlsx(['a'], [['ก' + illegal + '\t<ข>']], 1))
        self.assertEqual(openpyxl.load_workbook(io.BytesIO(body)).active['A2'].value, 'ก\t<ข>')

    def test_splits_sheets(self):
        body = b''.join(fast_export.stream_xlsx(['a', 'b'], [[i, ''] for i in range(5)], 5, rows_per_sheet=2))
        book = openpyxl.load_workbook(io.BytesIO(body))
        self.assertEqual([[r[0] for r in s.values] for s in book], [['a', 0, 1], ['a', 2, 3], ['a', 4]])
