# -*- coding: utf-8 -*-
"""Export ตารางใหญ่จากหน้า admin แบบเร็ว และทยอยส่งไฟล์ออกไประหว่างสร้าง

ของเดิม (django-import-export) ช้าเพราะ
  1. ดึง foreign key ทีละแถว : 3 query ต่อแถว
  2. เก็บทุกแถว และทุกเซลล์ของ Excel ไว้ในหน่วยความจำ เสร็จทั้งไฟล์แล้วค่อยเริ่มส่ง จึง timeout
ที่นี่ใช้รหัส foreign key ที่มีอยู่ในแถวแล้ว (ไม่ query เพิ่ม) ดึงทีละก้อน และส่งออกไปทีละก้อน
ค่าในไฟล์ตรงกับของเดิม นำกลับมา Import ได้เหมือนเดิม
"""
import csv
import io
import zipfile
from decimal import Decimal
from functools import lru_cache
from xml.sax.saxutils import escape

from django.db import models
from openpyxl.cell.cell import ILLEGAL_CHARACTERS_RE
from openpyxl.utils import get_column_letter

CHUNK_SIZE = 2000
# Excel รับได้ 1,048,576 แถวต่อชีต แต่ zip แบบส่งไปสร้างไปรับได้ไม่เกิน 2 GB ต่อชีต (ก่อนบีบอัด)
# จึงขึ้นชีตใหม่ก่อนถึงเพดานนั้น
ROWS_PER_SHEET = 400000

def _xml_text(value):
    """ตัดอักขระที่ XML ไม่รับ (ถ้าหลุดเข้าไป Excel จะฟ้องว่าไฟล์เสีย) แล้ว escape"""
    text = ILLEGAL_CHARACTERS_RE.sub('', str(value))
    return escape(text.replace('\ufffe', '').replace('\uffff', ''))


def export_headers(resource):
    return [str(h) for h in resource.get_export_headers()]


def ordered_pks(queryset):
    """รหัสทุกแถวตามลำดับที่เรียงอยู่ (MySQL ส่งผลทั้งก้อนมาทีเดียว จึงดึงแค่รหัสก่อน ไม่ดึงทั้งแถว)"""
    return list(queryset.values_list('pk', flat=True))


def iter_rows(resource, model, pks):
    """แถวข้อมูลที่แปลงค่าแบบเดียวกับ resource.export() ใช้ได้กับ resource ที่ทุกช่องเป็นช่องของ model ตรงๆ"""
    names, renders = [], []
    for field in resource.get_export_fields():
        model_field = model._meta.get_field(field.attribute)
        names.append(model_field.attname)
        if model_field.is_relation:
            renders.append(None)  # attname คือรหัสอยู่แล้ว
        elif isinstance(model_field, (models.DateField, models.TimeField, models.BooleanField)):
            # วันที่ / เวลา / สถานะ ซ้ำกันเยอะ จำผลที่แปลงแล้วไว้
            renders.append(lru_cache(maxsize=4096)(field.widget.render))
        elif isinstance(model_field, (models.CharField, models.TextField)):
            renders.append(None)
        else:
            renders.append(field.widget.render)

    for start in range(0, len(pks), CHUNK_SIZE):
        chunk = pks[start:start + CHUNK_SIZE]
        found = {row[0]: row[1:] for row in
                 model._base_manager.filter(pk__in=chunk).order_by().values_list('pk', *names)}
        for pk in chunk:
            row = found.get(pk)
            if row is None:  # ถูกลบไประหว่าง export
                continue
            yield ['' if value is None else render(value) if render else value
                   for value, render in zip(row, renders)]


def _batches(rows, size=CHUNK_SIZE):
    batch = []
    for row in rows:
        batch.append(row)
        if len(batch) == size:
            yield batch
            batch = []
    if batch:
        yield batch


def stream_csv(headers, rows):
    """BOM นำหน้าให้ Excel เปิดแล้วภาษาไทยไม่เพี้ยน"""
    buffer = io.StringIO()
    writer = csv.writer(buffer)
    writer.writerow(headers)
    yield b'\xef\xbb\xbf' + buffer.getvalue().encode('utf-8')
    for batch in _batches(rows):
        buffer.seek(0)
        buffer.truncate()
        writer.writerows(batch)
        yield buffer.getvalue().encode('utf-8')


class _Pipe:
    """ปลายทางให้ ZipFile เขียนลง แล้วหยิบส่งออกทีละก้อน (ไม่มี tell/seek ZipFile จึงเขียนแบบ stream)"""
    def __init__(self):
        self.parts = []

    def write(self, data):
        self.parts.append(bytes(data))
        return len(data)

    def flush(self):
        pass

    def take(self):
        data = b''.join(self.parts)
        self.parts = []
        return data


_XML = '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>\n'
_MAIN = 'http://schemas.openxmlformats.org/spreadsheetml/2006/main'
_REL = 'http://schemas.openxmlformats.org/officeDocument/2006/relationships'
_PKG = 'http://schemas.openxmlformats.org/package/2006'
_TYPE = 'application/vnd.openxmlformats-officedocument.spreadsheetml'
_STYLES = (
    _XML + '<styleSheet xmlns="%s"><fonts count="2"><font><sz val="11"/><name val="Calibri"/></font>'
    '<font><b/><sz val="11"/><name val="Calibri"/></font></fonts>'
    '<fills count="2"><fill><patternFill patternType="none"/></fill><fill><patternFill patternType="gray125"/></fill></fills>'
    '<borders count="1"><border><left/><right/><top/><bottom/><diagonal/></border></borders>'
    '<cellStyleXfs count="1"><xf numFmtId="0" fontId="0" fillId="0" borderId="0"/></cellStyleXfs>'
    '<cellXfs count="2"><xf numFmtId="0" fontId="0" fillId="0" borderId="0" xfId="0"/>'
    '<xf numFmtId="0" fontId="1" fillId="0" borderId="0" xfId="0" applyFont="1"/></cellXfs>'
    '<cellStyles count="1"><cellStyle name="Normal" xfId="0" builtinId="0"/></cellStyles></styleSheet>' % _MAIN)


def _row_xml(number, row, letters, style=''):
    cells = []
    for letter, value in zip(letters, row):
        if value == '':
            continue
        if isinstance(value, (int, float, Decimal)):
            cells.append('<c r="%s%d"%s><v>%s</v></c>' % (letter, number, style, value))
        else:
            text = _xml_text(value)
            cells.append('<c r="%s%d"%s t="inlineStr"><is><t xml:space="preserve">%s</t></is></c>'
                         % (letter, number, style, text))
    return '<row r="%d">%s</row>' % (number, ''.join(cells))


def stream_xlsx(headers, rows, total, rows_per_sheet=None):
    """สร้าง .xlsx แล้วส่งออกระหว่างสร้าง total = จำนวนแถว ใช้บอกขนาดชีต"""
    rows_per_sheet = rows_per_sheet or ROWS_PER_SHEET
    letters = [get_column_letter(i) for i in range(1, len(headers) + 1)]
    sheet_count = max(1, -(-total // rows_per_sheet))
    numbers = range(1, sheet_count + 1)
    pipe = _Pipe()
    rows = iter(rows)

    # compresslevel 1 : ไฟล์ใหญ่ขึ้นเล็กน้อย แต่เร็วกว่าค่าปกติมาก
    with zipfile.ZipFile(pipe, 'w', zipfile.ZIP_DEFLATED, compresslevel=1) as archive:
        archive.writestr('[Content_Types].xml', _XML + (
            '<Types xmlns="%s/content-types">'
            '<Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/>'
            '<Default Extension="xml" ContentType="application/xml"/>'
            '<Override PartName="/xl/workbook.xml" ContentType="%s.sheet.main+xml"/>'
            '<Override PartName="/xl/styles.xml" ContentType="%s.styles+xml"/>' % (_PKG, _TYPE, _TYPE)
            + ''.join('<Override PartName="/xl/worksheets/sheet%d.xml" ContentType="%s.worksheet+xml"/>' % (n, _TYPE)
                      for n in numbers) + '</Types>'))
        archive.writestr('_rels/.rels', _XML + (
            '<Relationships xmlns="%s/relationships"><Relationship Id="rId1" Type="%s/officeDocument" '
            'Target="xl/workbook.xml"/></Relationships>' % (_PKG, _REL)))
        archive.writestr('xl/workbook.xml', _XML + (
            '<workbook xmlns="%s" xmlns:r="%s"><sheets>' % (_MAIN, _REL)
            + ''.join('<sheet name="Sheet%d" sheetId="%d" r:id="rId%d"/>' % (n, n, n) for n in numbers)
            + '</sheets></workbook>'))
        archive.writestr('xl/_rels/workbook.xml.rels', _XML + (
            '<Relationships xmlns="%s/relationships">' % _PKG
            + ''.join('<Relationship Id="rId%d" Type="%s/worksheet" Target="worksheets/sheet%d.xml"/>' % (n, _REL, n)
                      for n in numbers)
            + '<Relationship Id="rId%d" Type="%s/styles" Target="styles.xml"/></Relationships>'
            % (sheet_count + 1, _REL)))
        archive.writestr('xl/styles.xml', _STYLES)
        yield pipe.take()

        for n in numbers:
            in_sheet = min(rows_per_sheet, total - (n - 1) * rows_per_sheet)
            with archive.open('xl/worksheets/sheet%d.xml' % n, 'w') as sheet:
                sheet.write((_XML + (
                    '<worksheet xmlns="%s"><dimension ref="A1:%s%d"/><sheetViews><sheetView workbookViewId="0"%s>'
                    '<pane ySplit="1" topLeftCell="A2" activePane="bottomLeft" state="frozen"/>'
                    '</sheetView></sheetViews><sheetData>'
                    % (_MAIN, letters[-1], in_sheet + 1, ' tabSelected="1"' if n == 1 else '')
                    + _row_xml(1, headers, letters, ' s="1"'))).encode('utf-8'))
                written = 0
                lines = []
                while written < in_sheet:
                    row = next(rows, None)
                    if row is None:
                        break
                    written += 1
                    lines.append(_row_xml(written + 1, row, letters))
                    if len(lines) == CHUNK_SIZE:
                        sheet.write(''.join(lines).encode('utf-8'))
                        lines = []
                        yield pipe.take()
                sheet.write((''.join(lines) + '</sheetData></worksheet>').encode('utf-8'))
            yield pipe.take()
    yield pipe.take()
