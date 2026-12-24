# -*- coding: utf-8 -*-
"""หน้า "สำรองข้อมูลชั่ง" (weight/mirror/) : views_weight_mirror_page.py"""
from datetime import date
from io import BytesIO

import openpyxl
from django.contrib.auth.models import User
from django.db import connection
from django.http import QueryDict
from django.test import TestCase, override_settings
from django.test.utils import CaptureQueriesContext
from django.urls import reverse

from weightapp.models import (BaseCompany, BaseMill, BaseSite, BaseVisible, BaseWeightStation, BaseWeightType, UserProfile, Weight,
                              WeightMirror,
                              WeightMirrorStationConfig)


# ไม่มี manifest ของ static ตอนเทส (เหมือนเทสหน้าอื่นใน tests.py)
@override_settings(STATICFILES_STORAGE='django.contrib.staticfiles.storage.StaticFilesStorage')
class WeightMirrorPageTests(TestCase):

    def setUp(self):
        self.slc = BaseCompany.objects.create(code='MPA', name='บริษัท A')
        self.other = BaseCompany.objects.create(code='MPB', name='บริษัท B')
        BaseWeightStation.objects.create(id='A1V', company=self.slc)
        BaseWeightStation.objects.create(id='B1V', company=self.other)
        self.tab = BaseVisible.objects.create(name='WeightTable', step=2)

        self.mirror('A1V', 'MPA', 101, {'เลขที่เอกสาร': '000101', 'ทะเบียนรถ': 'กข-1234', 'ลูกค้า': 'ลูกค้าหนึ่ง',
                                        'น้ำหนักสินค้า': '12.340'})
        self.mirror('A1V', 'MPA', 102, {'เลขที่เอกสาร': '000102', 'ทะเบียนรถ': 'คง-5678', 'ลูกค้า': 'ลูกค้าสอง'},
                    action='D', is_deleted=True)
        # ตาชั่งใหม่ที่ยังไม่มีใน base_weight_station : เห็นตาม mine_code
        self.mirror('A9V', 'MPA', 901, {'เลขที่เอกสาร': '000901'})
        # ของบริษัทอื่น : ต้องไม่เห็น
        self.mirror('B1V', 'MPB', 201, {'เลขที่เอกสาร': '000201', 'ทะเบียนรถ': 'กข-1234'})
        WeightMirrorStationConfig.objects.create(station_code='A1V', enabled=True, tier='A')

    def mirror(self, station, mine, row_id, payload, action='U', is_deleted=False):
        WeightMirror.objects.create(comp_code=mine, mine_code=mine, station_code=station, table_name='weight',
                                    row_id=str(row_id), action=action, payload=payload, is_deleted=is_deleted,
                                    record_date=date(2026, 12, 20))

    def login(self, superuser):
        make = User.objects.create_superuser if superuser else User.objects.create_user
        user = make(username='su' if superuser else 'normal', password='pw12345!')
        profile = UserProfile.objects.create(user=user)
        profile.company.add(self.slc, self.other)
        profile.visible.add(self.tab)
        self.client.login(username=user.username, password='pw12345!')
        session = self.client.session
        session['company_code'] = 'MPA'
        session.save()

    def get(self, **params):
        return self.client.get(reverse('weightMirrorTable'), params)

    def test_superuser_sees_company_rows_only(self):
        self.login(superuser=True)
        response = self.get()
        self.assertEqual(response.status_code, 200)
        self.assertEqual(sorted(r['row_id'] for r in response.context['rows']), ['101', '102', '901'])
        self.assertEqual([s['station_code'] for s in response.context['stations']], ['A1V', 'A9V'])
        self.assertContains(response, 'สำรองข้อมูลชั่ง')

    def test_station_summary_has_schedule_status(self):
        self.login(superuser=True)
        stations = {s['station_code']: s for s in self.get().context['stations']}
        self.assertEqual((stations['A1V']['total'], stations['A1V']['deleted']), (2, 1))
        self.assertEqual((stations['A1V']['status'], stations['A1V']['interval']), ('ยังไม่เคยส่ง', 5))
        self.assertEqual(stations['A9V']['status'], 'ไม่มีตาราง')

    def test_filters(self):
        self.login(superuser=True)
        ids = lambda **p: sorted(r['row_id'] for r in self.get(**p).context['rows'])
        self.assertEqual(ids(station='A9V'), ['901'])
        self.assertEqual(ids(q='กข-1234'), ['101'])          # ทะเบียนเดียวกันของบริษัทอื่นไม่ติดมา
        self.assertEqual(ids(q='102'), ['102'])               # weight_id
        self.assertEqual(ids(q='ลูกค้าสอง'), ['102'])
        self.assertEqual(ids(deleted='hide'), ['101', '901'])
        self.assertEqual(ids(deleted='only'), ['102'])
        self.assertEqual(ids(action='D'), ['102'])
        self.assertEqual(ids(date_from='2026-12-21'), [])
        self.assertEqual(ids(date_from='2026-12-20', date_to='2026-12-20'), ['101', '102', '901'])

    def test_payload_for_detail_window(self):
        self.login(superuser=True)
        response = self.get(q='101')
        row = response.context['rows'][0]
        self.assertEqual(response.context['payloads'][str(row['id'])]['น้ำหนักสินค้า'], '12.340')
        self.assertContains(response, 'id="wm-payloads"')

    def test_menu_shown_to_superuser(self):
        self.login(superuser=True)
        self.assertContains(self.get(), reverse('weightMirrorTable'))

    def test_normal_user_gets_403_and_no_menu(self):
        self.login(superuser=False)
        self.assertEqual(self.get().status_code, 403)
        self.assertNotContains(self.client.get(reverse('weightTable')), reverse('weightMirrorTable'))

    def test_login_required(self):
        response = self.get()
        self.assertEqual(response.status_code, 302)
        self.assertIn(reverse('login'), response['Location'])


class WeightMirrorDetailFieldTests(TestCase):
    """ชื่อเรียกช่องในหน้าต่างรายละเอียด = ชื่อคอลัมน์หน้า Weight Table"""

    def test_labels_follow_weight_table(self):
        from weightapp.views_weight_mirror_page import DETAIL_FIELDS
        labels = dict(DETAIL_FIELDS)
        self.assertEqual(labels['น้ำหนักรถ'], 'น้ำหนักเข้า')
        self.assertEqual(labels['น้ำหนักรวม'], 'น้ำหนักออก')
        self.assertEqual(labels['น้ำหนักสินค้า'], 'น้ำหนักสุทธิ')
        self.assertEqual(labels['คนขับ'], 'ผู้ขับ')
        self.assertEqual(labels['โรงโม่'], 'ต้นทาง')
        self.assertEqual(labels['หน้างาน'], 'ปลายทาง')
        self.assertEqual(labels['base_weight_station_name'], 'lc.')
        self.assertEqual(labels['รหัสลูกค้า'], 'รหัสลูกค้า')
        # ลำดับตามคอลัมน์ Weight Table : เลขที่เอกสาร, เลขที่ใบส่งของ, วันที่ ...
        self.assertEqual([k for k, _ in DETAIL_FIELDS[:3]], ['เลขที่เอกสาร', 'do_doc_no', 'วันที่'])

    def test_mapping_points_to_real_weight_fields(self):
        from weightapp.models import Weight
        from weightapp.views_weight_mirror_page import LOCAL_TO_SERVER
        names = {f.name for f in Weight._meta.get_fields()}
        self.assertEqual([s for s in LOCAL_TO_SERVER.values() if s not in names], [])

    def test_detail_fields_sent_to_page(self):
        user = User.objects.create_superuser(username='su2', password='pw12345!')
        company = BaseCompany.objects.create(code='MPC', name='C')
        UserProfile.objects.create(user=user).company.add(company)
        self.client.login(username='su2', password='pw12345!')
        session = self.client.session
        session['company_code'] = 'MPC'
        session.save()
        with self.settings(STATICFILES_STORAGE='django.contrib.staticfiles.storage.StaticFilesStorage'):
            response = self.client.get(reverse('weightMirrorTable'))
        # json_script เขียนภาษาไทยเป็น \\uXXXX : อ่านกลับเป็น JSON แล้วเทียบ
        import json, re
        raw = re.search(r'<script id="wm-fields" type="application/json">(.*?)</script>',
                        response.content.decode('utf-8'), re.S).group(1)
        self.assertIn(['น้ำหนักรถ', 'น้ำหนักเข้า'], json.loads(raw))


@override_settings(STATICFILES_STORAGE='django.contrib.staticfiles.storage.StaticFilesStorage')
class WeightTableStationTests(TestCase):
    """แถบตาชั่งบนหน้า Weight Table : กดแล้วกรองตารางเฉพาะตาชั่งนั้น (?bws=)"""

    def setUp(self):
        self.a = BaseCompany.objects.create(code='MPA', name='บริษัท A')
        self.b = BaseCompany.objects.create(code='MPB', name='บริษัท B')
        kind = BaseWeightType.objects.create(name='ขาย')
        for sid, comp in (('A1V', self.a), ('A1A', self.a), ('B1V', self.b)):
            BaseWeightStation.objects.create(id=sid, company=comp, weight_type=kind)
        # A1V กับ A1A ใช้ lc. เดียวกัน : ต้องแยกกันด้วย bws
        for wid, sid in ((1, 'A1V'), (2, 'A1A'), (3, 'B1V')):
            Weight.objects.create(weight_id=wid, date=date(2026, 12, 20), bws_id=sid, base_weight_station_name='A1')
        Weight.objects.create(weight_id=4, date=date(2026, 12, 21), bws_id='A1V', base_weight_station_name='A1')
        self.tab = BaseVisible.objects.create(name='WeightTable', step=2)
        WeightMirrorStationConfig.objects.create(station_code='A1V', enabled=False)

    def login(self, superuser=True):
        make = User.objects.create_superuser if superuser else User.objects.create_user
        user = make(username='u', password='pw12345!')
        profile = UserProfile.objects.create(user=user)
        profile.company.add(self.a)
        profile.visible.add(self.tab)
        self.client.login(username='u', password='pw12345!')
        session = self.client.session
        session['company_code'] = 'MPA'
        session.save()

    def get(self, **params):
        return self.client.get(reverse('weightTable'), params)

    def ids(self, **params):
        return sorted(w['weight_id'] for w in self.get(**params).context['weight'])

    def test_filter_by_station(self):
        self.login()
        self.assertEqual(self.ids(), [1, 2, 4])
        self.assertEqual(self.ids(bws='A1V'), [1, 4])
        self.assertEqual(self.ids(bws='A1V', end_created='2026-12-20'), [1])
        self.assertEqual(self.ids(bws='a1'), [1, 2, 4])     # พิมพ์แค่บางส่วน = ทุกเครื่องที่ตรง

    def test_chips_show_company_stations_and_mirror_status(self):
        self.login()
        chips = {c['code']: c for c in self.get().context['stations']}
        self.assertEqual(sorted(chips), ['A1A', 'A1V'])
        self.assertEqual(chips['A1V']['status'], 'ปิด')
        self.assertEqual(chips['A1A']['status'], 'ไม่มีตาราง')

    def test_chip_link_keeps_other_filters_and_drops_page(self):
        self.login()
        params = {'customer_name': 'ก', 'page': '2', 'edited': '1'}
        chip = {c['code']: c for c in self.get(**params).context['stations']}['A1V']
        self.assertEqual(QueryDict(chip['query']).dict(), {'customer_name': 'ก', 'bws': 'A1V'})
        # กดตัวที่เลือกอยู่ซ้ำ = ยกเลิก
        chip = {c['code']: c for c in self.get(bws='A1V', customer_name='ก').context['stations']}['A1V']
        self.assertTrue(chip['active'])
        self.assertEqual(QueryDict(chip['query']).dict(), {'customer_name': 'ก'})

    def test_station_of_other_company_is_dropped(self):
        """เลือกตาชั่งไว้แล้วเปลี่ยนบริษัท : เดิมตารางว่าง และไม่มีปุ่มตาชั่งนั้นให้กดเอาออก"""
        self.login()
        url = reverse('weightTable')
        response = self.client.get(url, {'customer_name': 'ก', 'bws': 'B1V', 'page': '3', 'edited': '1'})
        self.assertEqual(response.status_code, 302)
        path, _, query = response.url.partition('?')
        self.assertEqual((path, QueryDict(query).dict()), (url, {'customer_name': 'ก'}))
        self.assertRedirects(self.client.get(url, {'bws': 'B1V'}), url)

    def test_lc_field_and_chip_work_together(self):
        self.login()
        Weight.objects.filter(weight_id=2).update(base_weight_station_name='A2')
        self.assertEqual(self.ids(lc='A1'), [1, 4])
        self.assertEqual(self.ids(lc='a'), [1, 2, 4])
        self.assertEqual(self.ids(lc='A1', bws='A1A'), [])
        response = self.get(lc='A1', bws='A1V')
        self.assertEqual(response.context['filter'].form['lc'].label, 'lc.')
        self.assertContains(response, 'name="lc" value="A1"')
        # กด "กรอง" แล้วตาชั่งที่เลือกจากแถบต้องยังอยู่
        self.assertContains(response, '<input type="hidden" name="bws" value="A1V">', html=True)
        self.assertNotContains(self.get(), 'name="bws"')

    def test_normal_user_sees_own_company_chips(self):
        self.login(superuser=False)
        response = self.get()
        self.assertContains(response, 'class="wt-stations"')
        self.assertEqual([c['code'] for c in response.context['stations']], ['A1A', 'A1V'])
        self.assertEqual(self.ids(bws='A1V'), [1, 4])

    def test_table_shows_bws_not_lc(self):
        self.login()
        response = self.get(bws='A1A')
        self.assertContains(response, '<td class="nowrap wt-col-lc" data-label="ตาชั่ง">A1A</td>', html=True)
        self.assertContains(response, '<span class="wt-compact-only wt-sub">A1A</span>', html=True)

    def test_excel_shows_station_code(self):
        self.login()
        response = self.client.get(reverse('exportExcelWeightTable'), {'bws': 'A1A'})
        data = b''.join(response.streaming_content) if response.streaming else response.content
        rows = list(openpyxl.load_workbook(BytesIO(data)).active.iter_rows(values_only=True))
        self.assertNotIn('lc.', rows[0])
        self.assertEqual([r[rows[0].index('ตาชั่ง')] for r in rows[1:]], ['A1A'])

    def test_report_buttons_all_there(self):
        self.login()
        html = self.get(customer_name='ก').content.decode()
        for name in ('wtb', 'wt', 'sd', 'sm', 'ts'):       # id ที่ script ดาวน์โหลดใช้
            self.assertIn('id="%s_download-btn"' % name, html)
        for name in ('exportWeightFixBug', 'exportWeightHistoryFixBug'):
            self.assertIn('href="%s?customer_name=' % reverse(name), html)

    def test_page_loads_fast_queries_and_short_pager(self):
        """ฐานจริงมีเป็นล้านแถว : นับและเรียงโดยไม่ join ตารางอื่น แล้วดึงรายละเอียดเฉพาะ 10 แถวของหน้า"""
        self.login()
        Weight.objects.bulk_create(Weight(weight_id=n, date=date(2026, 11, 1), bws_id='A1V') for n in range(1000, 1300))
        with CaptureQueriesContext(connection) as queries:
            response = self.get(page='15')
        weight_sql = [q['sql'] for q in queries if 'FROM `weight` ' in q['sql'] or q['sql'].endswith('FROM `weight`')]
        self.assertTrue(weight_sql)
        for sql in weight_sql:
            self.assertTrue(' JOIN ' not in sql or '`weight`.`weight_id` IN (' in sql, sql[:200])
        self.assertEqual([w['weight_id'] for w in response.context['weight']], list(range(1137, 1147)))
        self.assertEqual(list(response.context['page_window']), list(range(11, 20)))
        self.assertEqual(response.context['weight'].paginator.count, 303)

    def test_filter_by_mill_and_site(self):
        """ค้นตามชื่อที่เห็นในตาราง : ชื่อจาก base_mill / base_site ; ปลายทางที่ไม่มีรหัสใช้ชื่อที่พิมพ์ไว้"""
        self.login()
        BaseMill.objects.create(mill_id='M1', mill_name='โรงโม่ 1')
        BaseMill.objects.create(mill_id='M2', mill_name='กองสต็อก')
        BaseSite.objects.create(base_site_id='S1', base_site_name='ท่าเรือ')
        Weight.objects.filter(weight_id=1).update(mill_id='M1', mill_name='ชื่อเก่า', site_id='S1', site_name='ชื่อเก่า')
        Weight.objects.filter(weight_id=2).update(mill_id='M2', site_name='ท่าเรือ บ้านดอน')
        Weight.objects.filter(weight_id=3).update(mill_id='M1', site_id='S1')      # บริษัทอื่น
        self.assertEqual(self.ids(mill_name='โรงโม่'), [1])
        self.assertEqual(self.ids(site_name='ท่าเรือ'), [1, 2])
        self.assertEqual(self.ids(mill_name='กอง', site_name='ท่าเรือ'), [2])
        self.assertEqual(self.ids(mill_name='ชื่อเก่า'), [])
        self.assertEqual(self.ids(site_name='ชื่อเก่า'), [])
        html = self.get(mill_name='โรงโม่').content.decode()
        for text in ('name="mill_name" value="โรงโม่"', 'name="site_name"', '<option value="กองสต็อก">', '<option value="ท่าเรือ">'):
            self.assertIn(text, html)
