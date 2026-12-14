from django.shortcuts import render, redirect, get_object_or_404
from django.http import QueryDict, HttpResponse, JsonResponse, HttpResponseRedirect, HttpResponseBadRequest, StreamingHttpResponse, Http404
from django.contrib.auth import authenticate, login, logout
from django.contrib import messages
from django.contrib.auth.decorators import login_required, permission_required
from django.views.decorators.cache import cache_page
from weightapp.models import Weight, Production, BaseLossType, ProductionLossItem, BaseMill, BaseLineType, ProductionGoal, StoneEstimate, StoneEstimateItem, BaseStoneType, BaseTimeEstimate, BaseCustomer, BaseSite, WeightHistory, BaseTransport, BaseCar, BaseScoop, BaseCarTeam, BaseCar, BaseDriver, BaseCarRegistration, BaseJobType, BaseCustomerSite, UserScale, BaseMachineType, BaseCompany, UserProfile, BaseSEC, SetWeightOY, SetCompStone, SetPatternCode, Stock, StockStone, StockStoneItem, BaseStockSource, ApproveWeight, SetLineMessaging, GasPrice, BaseSiteStore, PortStock, PortStockStone, PortStockStoneItem, ProductionMachineItem, BaseWeightRange, LoadingRate, LoadingRateLoc, LoadingRateItem, WeightDelivery, BaseWeightStation, DeliveryOrder, BaseAPI, AppRelease, ClientUpdateLog, BaseCompanyMapBaseCustomer , InternationalFreightRate, InternationalFreightRateTeam, InternationalFreightRateFuelPrice, CarryingweightRate, InternationalFreightRateStatus, INTERNATIONAL_FREIGHT_RATE_FIRST_DATE, InternationalFreightRateApproval, ExOEINVH, ExOEINVD, ExpressFuelBillLine, ExpressFuelBillSync, BaseCompanyMapCustomerAlias, EXPORT_DOC_OWN_PORT_CUSTOMERS_CACHE_KEY, ExportDocumentPayerAllocation, ExportDocumentPayerRowAllocation, ExportDocumentPayerCardSet, ExportDocumentCoverNumber, ExportDocumentTripExclusion
from django.db.models import Sum, Q, Max, Min, Value
from decimal import Decimal, InvalidOperation, ROUND_HALF_UP
from django.views.decorators.cache import cache_control
from django.contrib.auth.forms import AuthenticationForm
from django.core.paginator import Paginator
from weightapp import xlsx_template
from weightapp.views_similar_base import similarBaseContext
from weightapp.views_base_usage import weightUsageContext
from weightapp.base_view_mode import blockSaveInViewMode
from .filters import WeightFilter, ProductionFilter, StoneEstimateFilter, BaseMillFilter, BaseStoneTypeFilter, BaseScoopFilter, BaseCarTeamFilter, BaseCarFilter, BaseSiteFilter, BaseCustomerFilter, BaseDriverFilter, BaseCarRegistrationFilter, BaseJobTypeFilter, BaseCustomerSiteFilter, StockFilter, GasPriceFilter, PortStockFilter, LoadingRateFilter
from .forms import ProductionForm, ProductionLossItemForm, ProductionModelForm, ProductionLossItemFormset, ProductionLossItemInlineFormset, ProductionGoalForm, StoneEstimateForm, StoneEstimateItemForm, StoneEstimateItemInlineFormset, WeightForm, WeightStockForm, BaseMillForm, BaseStoneTypeForm ,BaseScoopForm, BaseCarTeamForm, BaseCarForm, BaseSiteForm, BaseCustomerForm, BaseDriverForm, BaseCarRegistrationForm, BaseJobTypeForm, BaseCustomerSiteForm, StockForm, StockStoneForm, StockStoneItemForm, StockStoneItemInlineFormset, GasPriceForm, WeightPortForm, PortStockForm, PortStockStoneForm, PortStockStoneItemInlineFormset, ProductionMachineItemInlineFormset, LoadingRateForm, LoadingRateLocForm, LoadingRateItemInlineFormset
import xlwt
from django.db.models import Count, Avg
import stripe, logging, datetime
from copy import copy
import openpyxl
from openpyxl.styles import PatternFill, Alignment, Font, Color, NamedStyle, Side, Border
from openpyxl.utils import get_column_letter
from openpyxl.worksheet.datavalidation import DataValidation
from openpyxl.worksheet.dimensions import ColumnDimension
from openpyxl.worksheet.filters import FilterColumn
from openpyxl.cell import WriteOnlyCell
from datetime import date, timedelta, datetime, time
from django.views import generic
from django.forms import formset_factory, modelformset_factory, inlineformset_factory, Select
from django import forms
from django.db.models import Sum, Subquery
import random
from django.db.models.functions import Coalesce, ExtractMonth, ExtractYear, TruncMonth, TruncYear, Least, NullIf
from django.db.models import F, ExpressionWrapper, Case, When, OuterRef, Exists, Prefetch
from django.db import models, transaction
import pandas as pd
import calendar
from collections import Counter, defaultdict, namedtuple, OrderedDict
from re import escape as reescape
from django.db.models import Value as V
from django.db.models.functions import Cast, Concat, Right
from django.contrib.auth.decorators import login_required
from django.core.cache import cache
import logging
from django.utils import timezone as dj_timezone

logger = logging.getLogger(__name__)
from django.urls import reverse
from urllib.parse import quote, urlsplit, urlunsplit, parse_qsl, urlencode
from django.utils.http import url_has_allowed_host_and_scheme
from django.utils import timezone as django_timezone

from rest_framework.decorators import api_view, authentication_classes, permission_classes
from rest_framework import generics, viewsets, permissions, status
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework.request import Request
from rest_framework.renderers import TemplateHTMLRenderer
from rest_framework.authentication import SessionAuthentication, BasicAuthentication
from rest_framework.permissions import IsAuthenticated
from rest_framework.pagination import PageNumberPagination

from weightapp.serializers import _perTonKm
from weightapp.serializers import BaseScoopSerializer, BaseMillSerializer, WeightSerializer, BaseCustomerSerializer, BaseStoneTypeSerializer, BaseCarTeamSerializer, BaseDriverSerializer, BaseCarRegistrationSerializer, BaseCarRegistrationSerializer, BaseCarSerializer, BaseSiteSerializer, BaseCarSerializer, BaseStoneTypeTestSerializer, BaseJobTypeSerializer, SignUpSerializer, BaseCustomerSiteSerializer, CarPartnerSerializer, DeliveryOrderSerializer, WeightDeliverySerializer, K2MDSerializer, AppReleaseSerializer, ClientUpdateLogSerializer, UserScaleSerializer, BaseCompanyMapBaseCustomerSerializer, InternationalFreightRateSerializer, InternationalFreightRateFuelPriceSerializer
from rest_framework.decorators import api_view
from django.contrib.auth.models import User
from django.db import IntegrityError, transaction
from .tokens import create_jwt_pair_for_user
import csv
from io import StringIO
from decimal import Decimal
import ast
import json
import os
import tempfile
from django.conf import settings # calls the object written in settings.py
from django.views.decorators.csrf import csrf_exempt
from linebot import LineBotApi, WebhookHandler
from linebot.exceptions import InvalidSignatureError
from linebot.models import MessageEvent, TextMessage, TextSendMessage
from apscheduler.schedulers.background import BackgroundScheduler
from zoneinfo import ZoneInfo
from apscheduler.triggers.cron import CronTrigger
import requests
from itertools import groupby
from operator import itemgetter
from dateutil.relativedelta import relativedelta
from openpyxl import load_workbook
from io import BytesIO
from openpyxl.workbook.protection import WorkbookProtection
from openpyxl.styles import Protection
import time
import re
import hashlib
from django.utils.http import url_has_allowed_host_and_scheme

line_bot_api = LineBotApi(settings.LINE_CHANNEL_ACCESS_TOKEN)
handler = WebhookHandler(settings.LINE_CHANNEL_SECRET)

''' สำหรับเช็ค UserId, groupId, roomId โดยส่งข้อความไปทาง line ที่มี BOT อยู่
@csrf_exempt
def callback(request):
    if request.method == 'POST':
        body = request.body.decode('utf-8')
        req = json.loads(body)
        print('Full Payload:', json.dumps(req, indent=2))

        intent = req["queryResult"]["intent"]["displayName"]
        # Extract common data
        source = req['originalDetectIntentRequest']['payload']['data']['source']
        source_type = source.get('type')
        user_id = source.get('userId')
        group_id = source.get('groupId') if source_type == 'group' else None
        room_id = source.get('roomId') if source_type == 'room' else None

        # Log context
        print('Source Type:', source_type)
        print('User ID:', user_id)
        print('Group ID:', group_id)
        print('Room ID:', room_id)

        # Handle display name if userId is present
        display_name = None
        if user_id:
            profile = line_bot_api.get_profile(user_id)
            display_name = profile.display_name
            print('Display Name:', display_name)

        # Call reply function
        reply_token = req['originalDetectIntentRequest']['payload']['data']['replyToken']
        text = req['originalDetectIntentRequest']['payload']['data']['message']['text']

        # Call reply function
        reply(intent, text, reply_token, user_id, display_name)

        return JsonResponse({'status': 'OK'})
    return JsonResponse({'error': 'Invalid request method'}, status=405)

def reply(intent, text, reply_token, user_id, display_name):
        weight = (
            Weight.objects.filter(bws__weight_type = 1)
            .values('customer_name')
            .annotate(sum_weight_total=Sum('weight_total'))
            .order_by('-sum_weight_total')[:3]
        )
 
        # Prepare the message text
        messages = []
        for i in weight:
            tmp_text = f"ลูกค้า {i['customer_name']} : {i['sum_weight_total']} ตัน"
            messages.append(tmp_text)

        # Combine messages into a single text
        final_message = "\n".join(messages)

        text_message = TextSendMessage(text = final_message)
        line_bot_api.reply_message(reply_token, text_message)
'''
def split_message(message, max_length=4999):
    return [message[i:i+max_length] for i in range(0, len(message), max_length)]

def send_weight_edit(start_time, end_time, target_user_id):
    today = datetime.today().strftime("วันที่ %d/%m/%Y")
    messages = []
    final_message = ''
    error = ''

    try:
        weight = WeightHistory.objects.filter(
                bws__weight_type=1,
                user_update__isnull=False,
                v_stamp__gte=start_time,
                v_stamp__lt=end_time
        ).values('weight_id', 'doc_id', 'bws__company__name', 'date').annotate(last_v_stamp=Max('v_stamp'))
        
        # Group the data by company name
        grouped_weights = defaultdict(list)
        for i in weight:
            grouped_weights[i['bws__company__name']].append(i)

        for company_name, weights in grouped_weights.items():
            company_message = f"========== {company_name} =========="
            messages.append(company_message)
                
            for idx, i in enumerate(weights, start=1):
                tmp_time = i['date'].strftime("@%d/%m/%Y")
                tmp_text = f"{idx}) เลขที่ {i['doc_id']} {tmp_time}"
                messages.append(tmp_text)

            messages.append("\n")

    except Exception as e:
        error = 'start_time = ' + str(start_time) + ', end_time = ' + str(end_time) + ', error : ' + str(e)

    # Combine messages into a single text
    if messages:
        final_message = "🚨 "+ today + " มีการแก้ไขรายการชั่ง"+ "\n" + "\n".join(messages)
        split_messages = split_message(final_message)
        for msg in split_messages:
            # Send the message
            text_message = TextSendMessage(text=msg)
            line_bot_api.push_message(target_user_id, text_message)
    elif error:
        # Send the message
        text_message = TextSendMessage(text=error)
        line_bot_api.push_message(target_user_id, text_message)
    else:
        final_message = "✅ ไม่มีข้อมูลการแก้ไขรายการชั่งของ " + today
        # Send the message
        text_message = TextSendMessage(text=final_message)
        line_bot_api.push_message(target_user_id, text_message)

#old send_1pm_summary อันใหม่เปลี่ยนเป็น url
def send_line_1pm(request):
    try:
        lm = SetLineMessaging.objects.get(id=1)
        end_time = datetime.now().replace(hour=13, minute=0, second=0, microsecond=0)# Time range: previous day 3:00 PM to today 11:00 AM
        start_time = end_time - timedelta(hours=24)

        if lm.target_id:
            target_user_id = lm.target_id #user/group ID (Line id)
            send_weight_edit(start_time, end_time, target_user_id)

    except SetLineMessaging.DoesNotExist:
        pass

    return HttpResponse("1PM summary sent (or skipped).")


# แยกฟังก์ชันอ่าน url กับ token ออกจากกัน (query เมื่อเรียกใช้งานจริง)
# อย่ารวมเป็นฟังก์ชันเดียวที่คืน password/token ได้ เพราะ CodeQL จะมองว่าข้อมูลที่ได้จาก url เป็นข้อมูลลับไปด้วย
# แล้วแจ้ง py/clear-text-logging-sensitive-data ตอน print ข้อมูล DO
def get_k2m_api_url():
    return BaseAPI.objects.values_list('url', flat=True).get(apiname="k2m_deliver_order")

def get_k2m_api_token():
    return BaseAPI.objects.values_list('token', flat=True).get(apiname="k2m_deliver_order")

# api delivery order from k2m 3:30am
def get_api_delivery_order_3_30am(request):
    previous_day = date.today() - timedelta(days=1)
    result = insertDeliveryFromApiK2M(previous_day)
    return HttpResponse(result)

# ======================================================================================================
# ความสัมพันธ์ของ column ใบ DO ระหว่าง k2m / Django / โปรแกรมตาชั่ง Windows (Blue, Pink)  (do_database.xlsx)
# ------------------------------------------------------------------------------------------------------
#  ความหมาย                 | k2m API (quo01)          | Django                                   | Windows (local DB ตาชั่ง)
# --------------------------|--------------------------|------------------------------------------|------------------------------------------
#  บริษัทที่ออกใบสั่งขาย (สังกัด) | company (query + field)  | BaseCompany.aff_so -> BaseAffiliatedCompany.name | ไม่เก็บ: ถาม Django GET /company/aff/api/by/comp/?comp_code=<เหมือง> -> "aff"
#  เหมือง                    | mine_code                | DeliveryOrder.comp_code (= BaseCompany.code)  | delivery_order.comp_code
#                           |                          | WeightDelivery.comp_code                 | base_api id=2 comp_code = เหมืองของตาชั่งนี้ (กรอง TableDeliveryOrder)
#                           |                          |                                          | base_api id=1 comp_code = เหมืองเดียวกัน (sync กับ Django)
#  เลขที่ DO                  | docNo                    | DeliveryOrder.doc_no                     | delivery_order.doc_no
#  วันที่ส่ง                  | deliveryDate             | DeliveryOrder.delivery_date              | delivery_order.delivery_date
#  หน้างาน                   | deliveryCode (หลัง "___") | DeliveryOrder.site_id                    | delivery_order.site_id
#                           | deliveryLocation         | DeliveryOrder.site_name                  | delivery_order.site_name
#  จำนวนรถ                   | carCompany / carCustomer | DeliveryOrder.car_company / car_customer | delivery_order.car_company / car_customer
#  ลูกค้า                     | customerCode/Name/Address| DeliveryOrder.customer_code/_name/_address | delivery_order.customer_code/_name/_address
#  สินค้า                     | productCode / productName| DeliveryOrder.product_code / product_name | delivery_order.product_code / product_name
#  ปริมาณ                    | qty / unitName           | DeliveryOrder.qty / unit_name            | delivery_order.qty / unit_name
#  อื่น ๆ                     | saleName / note / status | DeliveryOrder.sale_name / note / status  | delivery_order.sale_name / note / status
#  ประเภทการส่ง               | deliveryType             | (ไม่เก็บ)                                 | delivery_order.delivery_type
#  การจ่าย                   | creditType ("cash" = เงินสด, "credit-day" = เงินเชื่อ) | DeliveryOrder.credit_type | delivery_order.credit_type
#                           |                          | ระหว่างวันได้จากตาชั่งส่งมากับ uc_weight_delivery |
# ------------------------------------------------------------------------------------------------------
# k2m ส่ง DO ของทุกเหมืองที่ใช้ "บริษัทที่ออกใบสั่งขาย" เดียวกันมาพร้อมกัน จึงต้องเรียกตาม aff_so แล้วแยกด้วย mine_code
# ฝั่ง Windows ดู DeliveryOrderMine.cs (โค้ดเดียวกันทั้ง Blue และ Pink)
# ======================================================================================================
def insertDeliveryFromApiK2M(delivery_date):
    headers = {
        "Authorization": f"Bearer {get_k2m_api_token()}",
        "Accept": "application/json"
    }

    insert_count = 0
    update_count = 0
    error_count = 0
    skip_count = 0

    # k2m company = BaseCompany.aff_so.name (บริษัทที่ออกใบสั่งขาย), k2m mine_code = BaseCompany.code -> DeliveryOrder.comp_code
    # mines_by_aff: { aff_so.name: [BaseCompany.code, ...] } ใช้เดาเหมืองตอน mine_code ว่าง
    mines_by_aff = defaultdict(list)
    for code, aff_name in (
        BaseCompany.objects
        .filter(aff_so__isnull=False)
        .exclude(aff_so__name='ALL')
        .order_by('aff_so__id', 'id')
        .values_list('code', 'aff_so__name')
    ):
        if code:
            mines_by_aff[aff_name].append(code)

    for company, aff_mines in mines_by_aff.items():

        page = 1

        while True:

            try:

                response = requests.get(
                    get_k2m_api_url(),
                    headers=headers,
                    params={
                        "company": company,
                        "deliveryDate": delivery_date.strftime("%Y-%m-%d"),
                        "page": page
                    },
                    timeout=30
                )

                response.raise_for_status()

                result = response.json()

                # ปรับตาม API จริง
                rows = result.get("data", [])

                if not rows:
                    break

                for row in rows:
                    status = row.get("status")

                    mine_code = resolve_k2m_mine_code(row.get("mine_code"), aff_mines)
                    if not mine_code:
                        # mine_code ว่าง และสังกัดมีหลายเหมือง → ไม่รู้ว่าเป็นของเหมืองไหน ข้ามไป
                        skip_count += 1
                        print(f"SKIP Company={company} DocNo={row.get('docNo')} : no mine_code")
                        continue

                    existing_do = DeliveryOrder.objects.filter(
                        doc_no=row.get("docNo"),
                        comp_code=mine_code,
                        delivery_date=delivery_date
                    ).first()

                    if existing_do:
                        existing_do.status = status
                        existing_do.customer_code = row.get("customerCode")
                        existing_do.customer_name = row.get("customerName")
                        existing_do.customer_address = row.get("customerAddress")
                        delivery_code = row.get("deliveryCode")
                        existing_do.site_id = delivery_code.split("___")[-1] if delivery_code and "___" in delivery_code else delivery_code
                        existing_do.site_name = row.get("deliveryLocation")#diff api
                        existing_do.product_code = row.get("productCode")
                        existing_do.product_name = row.get("productName")
                        existing_do.sale_name = row.get("saleName")
                        existing_do.note = row.get("note")
                        existing_do.unit_name = row.get("unitName")
                        existing_do.credit_type = (row.get("creditType") or "").strip() or existing_do.credit_type
                        existing_do.save()
                        update_count += 1
                    else:
                        car_company_val = row.get("carCompany") or 0
                        car_customer_val = row.get("carCustomer") or 0
                        if status == 'open':
                            car_company_rem = car_company_val
                            car_customer_rem = car_customer_val
                        else:
                            car_company_rem = row.get("carCompany")
                            car_customer_rem = row.get("carCustomer")

                        delivery_code = row.get("deliveryCode")
                        site_id = delivery_code.split("___")[-1] if delivery_code and "___" in delivery_code else delivery_code

                        DeliveryOrder.objects.create(
                            doc_no=row.get("docNo"),
                            comp_code=mine_code,
                            delivery_date=delivery_date,
                            qty=row.get("qty"),
                            car_company=row.get("carCompany"),
                            car_customer=row.get("carCustomer"),
                            car_company_rem=car_company_rem,
                            car_customer_rem=car_customer_rem,
                            customer_code=row.get("customerCode"),
                            customer_name=row.get("customerName"),
                            customer_address=row.get("customerAddress"),
                            site_id=site_id,#diff api
                            site_name=row.get("deliveryLocation"),#diff api
                            product_code=row.get("productCode"),
                            product_name=row.get("productName"),
                            sale_name=row.get("saleName"),
                            note=row.get("note"),
                            status=status,
                            unit_name=row.get("unitName"),
                            credit_type=(row.get("creditType") or "").strip() or None
                        )
                        insert_count += 1

                print(
                    f"Company={company} "
                    f"Page={page} "
                    f"Rows={len(rows)}"
                )

                page += 1

            except Exception as e:

                error_count += 1

                print(
                    f"ERROR Company={company} "
                    f"Page={page} "
                    f"Message={str(e)}"
                )

                break

    return (
        f"Insert={insert_count}, "
        f"Update={update_count}, "
        f"Skip={skip_count}, "
        f"Error={error_count}"
    )

def resolve_k2m_mine_code(mine_code, aff_mines):
    """เหมืองของแถว DO จาก k2m: ใช้ mine_code ถ้ามี ถ้าว่างและสังกัดมีเหมืองเดียวให้ใช้เหมืองนั้น ไม่งั้นคืน None"""
    mine_code = (mine_code or '').strip()
    if mine_code:
        return mine_code
    if len(aff_mines) == 1:
        return aff_mines[0]
    return None
    
'''
# Schedule the tasks
scheduler = BackgroundScheduler()
scheduler.add_job(
    send_1pm_summary,
    trigger=CronTrigger(hour=13, minute=0),
    id="1pm_summary",
    replace_existing=True,
)
scheduler.start()
'''

#generate Code Base
def generateCodeId(model_name, type, wt, middle):
    missing_id = None

    try:
        if wt:
            spc = SetPatternCode.objects.get(m_name = model_name, wt_id = wt)
        else:
            spc = SetPatternCode.objects.get(m_name = model_name)

        if type == 1:
            id_pt = spc.pattern
            start_id = spc.start + id_pt
            end_id = spc.end + id_pt
        elif type == 2:
            id_pt = spc.pattern
            start_id = id_pt + spc.start
            end_id = id_pt + spc.end
        elif type == 3:
            id_pt = middle + spc.pattern
            start_id = id_pt + spc.start
            end_id = id_pt + spc.end

        number_start = int(spc.start)
        number_end = int(spc.end)

        model_class = spc.get_model()
        if model_class:
            pk_field = model_class._meta.pk.name

            ids_in_range = model_class.objects.filter(
                Q(**{f"{pk_field}__gte": start_id}) & Q(**{f"{pk_field}__lte": end_id})
            ).values_list(pk_field, flat=True)

        # Convert to a set for faster lookup
        ids_set = set(ids_in_range)

        # Helper function to generate IDs in the given format
        def generate_id(number):
            tmp_id = None
            if type == 1:
                tmp_id = f"{str(number).zfill(len(spc.start)) + id_pt}"
            elif type == 2:
                tmp_id = f"{id_pt + str(number).zfill(len(spc.start))}"
            elif type == 3:
                tmp_id = f"{id_pt + str(number).zfill(len(spc.start))}"
            return tmp_id

        # Iterate from number_start to number_end to find the missing ID
        for i in range(number_start, number_end + 1):
            candidate_id = generate_id(i)
            if candidate_id not in ids_set:
                missing_id = candidate_id
                break
    except:
        pass

    return missing_id

def generateOilCustomerId():
    prefix = '92-V-'
    existing = BaseCarTeam.objects.filter(oil_customer_id__startswith = prefix).values_list('oil_customer_id', flat = True)

    max_number = 0
    for oil_customer_id in existing:
        try:
            number = int(oil_customer_id[len(prefix):])
        except (TypeError, ValueError):
            continue
        if number > max_number:
            max_number = number

    return f"{prefix}{str(max_number + 1).zfill(3)}"

def findCompanyIn(request):
    code = request.session['company_code']

    #หาหน้าต่างการมองเห็นบริษัททั้งหมดของ user
    user_profile = UserProfile.objects.get(user = request.user.id)
    company_all = BaseCompany.objects.filter(userprofile = user_profile).values('code')

    if code == "ALL":
        company_in = company_all
    else:
        company_in = BaseCompany.objects.filter(code = code).values('code')
    return company_in

def format_duration(duration):
    result = None
    if duration:
        hours = duration // timedelta(hours=1)
        minutes = (duration % timedelta(hours=1)) // timedelta(minutes=1)
        result = f"{hours:02d}:{minutes:02d}"
    return result

def generate_pastel_color():
    # Generate random pastel colors by restricting the RGB channels within a specific range
    red = random.randint(150, 255)
    green = random.randint(150, 255)
    blue = random.randint(150, 255)
    return f"{red:02x}{green:02x}{blue:02x}"
    
def set_border(ws, side=None, blank=True):
    wb = ws._parent
    side = side if side else Side(border_style='thin', color='000000')
    for cell in ws._cells.values():
        cell.border = Border(top=side, bottom=side, left=side, right=side)
    if blank:
        white = Side(border_style='thin', color='FFFFFF')
        wb._borders.append(Border(top=white, bottom=white, left=white, right=white))
        wb._cell_styles[0].borderId = len(wb._borders) - 1

def getSumByStone(request, mode, stoneType, type, company_in):

    ''' เปลี่ยนเป็นเลือกระหว่างวันที่ 2024-04-10
    current_date_time = datetime.today()
    previous_date_time = current_date_time - timedelta(days=1)

    start_date = datetime.strptime(startDateInMonth(str(previous_date_time.strftime('%Y-%m-%d'))), "%Y-%m-%d")
    end_date = datetime.strptime(endDateInMonth(str(previous_date_time.strftime('%Y-%m-%d'))), "%Y-%m-%d")
    '''

    start_date = request.session['db_start_date']
    end_date = request.session['db_end_date']

    start_year = datetime.strptime(start_date, '%Y-%m-%d').year

    #type 1 = sell, 2 = stock, 3 = produce, 4 = purchase 
    if type == 1:#เครื่องขาย ต้นทางจากโรงโม่
        w = Weight.objects.filter(~Q(site = '200PL') & ~Q(site = '300PL'), mill__mill_source = 1, bws__company__code__in = company_in, bws__weight_type = mode, stone_type = stoneType, date__range=(start_date, end_date)).aggregate(s=Sum("weight_total"))["s"] or Decimal('0.0')
    elif type == 2:
        w = StockStone.objects.filter(stk__company__code__in = company_in, stone = stoneType, stk__created__range=(start_date, end_date)).values_list('total', flat=True).order_by('-stk__created').first() or Decimal('0.0') #ดึงข้อมูลสต็อกที่เหลือจากวันที่คีย์ล่าสุด ระหว่าง start_date, end_date
        #อันเก่าดึงข้อมูลจากกองสต็อค 09-09-2024
        #w = Weight.objects.filter(Q(site__base_site_name__contains ='สต็อค') | Q(site__base_site_name__contains ='สต๊อก'), bws__company__code__in = company_in, bws__weight_type = mode, stone_type = stoneType, date__range=(start_date, end_date)).aggregate(s=Sum("weight_total"))["s"] or Decimal('0.0') 
    elif type == 3:
        if start_year > 2024:#แบบใหม่ 19-12-2024
            w = StoneEstimateItem.objects.filter(se__company__code__in = company_in, se__created__range = (start_date, end_date), stone_type = stoneType).aggregate(s=Sum("total"))["s"] or Decimal('0.0')
        else:#แบบเก่าไม่มีข้อมูล total เลยต้องคำนวณ
            w = Decimal('0.0')
            se_item = StoneEstimateItem.objects.filter(se__created__range = (start_date, end_date), stone_type = stoneType).values('se__created','percent','se__site')
            for i in se_item:
                crush = Weight.objects.filter(bws__company__code__in = company_in, site = i['se__site'], bws__weight_type = mode , date = i['se__created']).aggregate(s = Sum("weight_total"))["s"] or Decimal('0.0')
                w += calculateEstimate(i['percent'], crush)
    elif type == 4:#เครื่องขาย ต้นทางจากสต๊อก
        w = Weight.objects.filter(~Q(site = '200PL') & ~Q(site = '300PL'), mill__mill_source = 2, bws__company__code__in = company_in, bws__weight_type = mode, stone_type = stoneType, date__range=(start_date, end_date)).aggregate(s=Sum("weight_total"))["s"] or Decimal('0.0')
    elif type == 5:#เครื่องขาย ต้นทางจากการซื้อจากที่อื่น
        w = Weight.objects.filter(~Q(site = '200PL') & ~Q(site = '300PL'), mill__mill_source = 3, bws__company__code__in = company_in, bws__weight_type = mode, stone_type = stoneType, date__range=(start_date, end_date)).aggregate(s=Sum("weight_total"))["s"] or Decimal('0.0')
    elif type == 6:#รวม เครื่องขาย
        w = Weight.objects.filter(~Q(site = '200PL') & ~Q(site = '300PL'), mill__mill_source__in = [1,2,3], bws__company__code__in = company_in, bws__weight_type = mode, stone_type = stoneType, date__range=(start_date, end_date)).aggregate(s=Sum("weight_total"))["s"] or Decimal('0.0')

    elif type == 10:#port stock
        w = PortStockStone.objects.filter(ps__company__code__in = company_in, stone = stoneType, ps__created__range=(start_date, end_date)).values_list('total', flat=True).order_by('-ps__created').first() or Decimal('0.0') #ดึงข้อมูลสต็อกที่เหลือจากวันที่คีย์ล่าสุด ระหว่าง start_date, end_date
    return  float(w)

def getSumOther(request, mode, list_sum_stone, type, company_in):
    ''' เปลี่ยนเป็นเลือกระหว่างวันที่ 2024-04-10
    current_date_time = datetime.today()
    previous_date_time = current_date_time - timedelta(days=1)

    start_date = datetime.strptime(startDateInMonth(str(previous_date_time.strftime('%Y-%m-%d'))), "%Y-%m-%d")
    end_date = datetime.strptime(endDateInMonth(str(previous_date_time.strftime('%Y-%m-%d'))), "%Y-%m-%d")    
    '''

    start_date = request.session['db_start_date']
    end_date = request.session['db_end_date']

    start_year = datetime.strptime(start_date, '%Y-%m-%d').year

    query_filters = Q()
    ss_query_filters = Q()
    for item_number_prefix in list_sum_stone:
        query_filters |= Q(stone_type = item_number_prefix)
        ss_query_filters |= Q(stone = item_number_prefix)

    #type 1 = sell, 2 = stock, 3 = produce, 4 = purchase 
    if type == 1:#เครื่องขาย ต้นทางจากโรงโม่
        w = Weight.objects.filter(~Q(site = '200PL') & ~Q(site = '300PL'), mill__mill_source = 1, bws__company__code__in = company_in, bws__weight_type = mode, date__range=(start_date, end_date)).exclude(query_filters).aggregate(s=Sum("weight_total"))["s"] or Decimal('0.0')
    elif type == 2:
        #อันเก่าดึงข้อมูลจากกองสต็อค 09-09-2024
        #w = Weight.objects.filter(bws__company__code__in = company_in, site__base_site_name__contains='สต็อค', bws__weight_type = mode, date__range=(start_date, end_date)).exclude(query_filters).aggregate(s=Sum("weight_total"))["s"] or Decimal('0.0')
        w = Decimal('0.0')
        try:
            qr = StockStone.objects.filter(stk__company__code__in = company_in, stk__created__range=(start_date, end_date)).exclude(ss_query_filters).values('stk__created', 'stone', 'total').order_by('-stk__created').distinct() #ดึงข้อมูลสต็อกที่เหลือจากวันที่คีย์ล่าสุด ระหว่าง start_date, end_date และรวมกัน
        except StockStone.DoesNotExist:
            qr = None

        if qr:
            qr_list = list(qr)

            # Group by 'stone', keeping the most recent 'stk__created'
            filtered_results = [
                max(group, key=itemgetter('stk__created'))
                for _, group in groupby(sorted(qr_list, key=itemgetter('stone')), key=itemgetter('stone'))
            ]
            w = sum(item['total'] for item in filtered_results)

    elif type == 3:
        if start_year > 2024:#แบบใหม่ 19-12-2024
            w = StoneEstimateItem.objects.filter(se__company__code__in = company_in, se__created__range = (start_date, end_date)).exclude(query_filters).aggregate(s=Sum("total"))["s"] or Decimal('0.0')
        else:#แบบเก่าไม่มีข้อมูล total เลยต้องคำนวณ
            w = Decimal('0.0')
            se_item = StoneEstimateItem.objects.filter(se__created__range = (start_date, end_date)).exclude(query_filters).values('se__created','percent','se__site')
            for i in se_item:
                crush = Weight.objects.filter(bws__company__code__in = company_in, site = i['se__site'], bws__weight_type = mode , date = i['se__created']).aggregate(s = Sum("weight_total"))["s"] or Decimal('0.0')
                w += calculateEstimate(i['percent'], crush)
    elif type == 4:#เครื่องขาย ต้นทางจากสต๊อก
        w = Weight.objects.filter(~Q(site = '200PL') & ~Q(site = '300PL'), mill__mill_source = 2, bws__company__code__in = company_in, bws__weight_type = mode, date__range=(start_date, end_date)).exclude(query_filters).aggregate(s=Sum("weight_total"))["s"] or Decimal('0.0')
    elif type == 5:#เครื่องขาย ต้นทางจากการซื้อจากที่อื่น
        w = Weight.objects.filter(~Q(site = '200PL') & ~Q(site = '300PL'), mill__mill_source = 3, bws__company__code__in = company_in, bws__weight_type = mode, date__range=(start_date, end_date)).exclude(query_filters).aggregate(s=Sum("weight_total"))["s"] or Decimal('0.0')
    elif type == 6:#รวมเครื่องขาย
        w = Weight.objects.filter(~Q(site = '200PL') & ~Q(site = '300PL'), mill__mill_source__in = [1,2,3], bws__company__code__in = company_in, bws__weight_type = mode, date__range=(start_date, end_date)).exclude(query_filters).aggregate(s=Sum("weight_total"))["s"] or Decimal('0.0')
    
    elif type == 10:#port stock
        w = Decimal('0.0')
        try:
            qr = PortStockStone.objects.filter(ps__company__code__in = company_in, ps__created__range=(start_date, end_date)).exclude(ss_query_filters).values('ps__created', 'stone', 'total').order_by('-ps__created').distinct() #ดึงข้อมูลสต็อกที่เหลือจากวันที่คีย์ล่าสุด ระหว่าง start_date, end_date และรวมกัน
        except PortStockStone.DoesNotExist:
            qr = None

        if qr:
            qr_list = list(qr)

            # Group by 'stone', keeping the most recent 'stk__created'
            filtered_results = [
                max(group, key=itemgetter('ps__created'))
                for _, group in groupby(sorted(qr_list, key=itemgetter('stone')), key=itemgetter('stone'))
            ]
            w = sum(item['total'] for item in filtered_results)

    return  float(w)

def getNumListStoneWeightChart(request, mode, stone_list_id, type, company_in):
    #sell
    list_sum_stone = []
    for stone_id in stone_list_id:
        list_sum_stone.append(getSumByStone(request, mode, stone_id, type, company_in))

    list_sum_stone.append(getSumOther(request, mode, stone_list_id, type, company_in))
    return list_sum_stone

######################################
############## Port ##################
######################################

def getPortSumByStone(request, mode, stoneType, type, company_in):
    start_date = request.session['db_start_date']
    end_date = request.session['db_end_date']

    start_year = datetime.strptime(start_date, '%Y-%m-%d').year

    #type 1 = sell, 2 = stock, 3 = produce, 4 = purchase 
    if type == 1:#เครื่องขาย ปลายทาง รับเข้า
        w = Weight.objects.filter(site__store = 1, bws__company__code__in = company_in, bws__weight_type = mode, stone_type = stoneType, date__range=(start_date, end_date)).aggregate(s=Sum("weight_total"))["s"] or Decimal('0.0')
    elif type == 2:
        w = StockStone.objects.filter(stk__company__code__in = company_in, stone = stoneType, stk__created__range=(start_date, end_date)).values_list('total', flat=True).order_by('-stk__created').first() or Decimal('0.0') #ดึงข้อมูลสต็อกที่เหลือจากวันที่คีย์ล่าสุด ระหว่าง start_date, end_date
    elif type == 4:#เครื่องขาย ปลายทาง จ่ายภายนอก
        w = Weight.objects.filter(site__store = 2, bws__company__code__in = company_in, bws__weight_type = mode, stone_type = stoneType, date__range=(start_date, end_date)).aggregate(s=Sum("weight_total"))["s"] or Decimal('0.0')
    elif type == 5:#เครื่องขาย ปลายทาง จ่ายลงเรือ
        w = Weight.objects.filter(site__store = 3, bws__company__code__in = company_in, bws__weight_type = mode, stone_type = stoneType, date__range=(start_date, end_date)).aggregate(s=Sum("weight_total"))["s"] or Decimal('0.0')
    elif type == 6:#รวม เครื่องขาย ปลายทางจ่ายออก
        w = Weight.objects.filter(site__store__in = [2,3], bws__company__code__in = company_in, bws__weight_type = mode, stone_type = stoneType, date__range=(start_date, end_date)).aggregate(s=Sum("weight_total"))["s"] or Decimal('0.0')    
    return  float(w)

def getNumListStonePortChart(request, mode, stone_list_id, type, company_in):
    #sell
    list_sum_stone = []
    for stone_id in stone_list_id:
        list_sum_stone.append(getPortSumByStone(request, mode, stone_id, type, company_in))

    list_sum_stone.append(getPortSumOther(request, mode, stone_list_id, type, company_in))
    return list_sum_stone

def getPortSumOther(request, mode, list_sum_stone, type, company_in):
    start_date = request.session['db_start_date']
    end_date = request.session['db_end_date']

    start_year = datetime.strptime(start_date, '%Y-%m-%d').year

    query_filters = Q()
    ss_query_filters = Q()
    for item_number_prefix in list_sum_stone:
        query_filters |= Q(stone_type = item_number_prefix)
        ss_query_filters |= Q(stone = item_number_prefix)

    #type 1 = sell, 2 = stock, 3 = produce, 4 = purchase 
    if type == 1:#เครื่องขาย ปลายทาง รับเข้า
        w = Weight.objects.filter(site__store = 1, bws__company__code__in = company_in, bws__weight_type = mode, date__range=(start_date, end_date)).exclude(query_filters).aggregate(s=Sum("weight_total"))["s"] or Decimal('0.0')
    elif type == 2:
        w = Decimal('0.0')
        try:
            qr = StockStone.objects.filter(stk__company__code__in = company_in, stk__created__range=(start_date, end_date)).exclude(ss_query_filters).values('stk__created', 'stone', 'total').order_by('-stk__created').distinct() #ดึงข้อมูลสต็อกที่เหลือจากวันที่คีย์ล่าสุด ระหว่าง start_date, end_date และรวมกัน
        except StockStone.DoesNotExist:
            qr = None

        if qr:
            qr_list = list(qr)

            # Group by 'stone', keeping the most recent 'stk__created'
            filtered_results = [
                max(group, key=itemgetter('stk__created'))
                for _, group in groupby(sorted(qr_list, key=itemgetter('stone')), key=itemgetter('stone'))
            ]
            w = sum(item['total'] for item in filtered_results)

    elif type == 4:#เครื่องขาย ปลายทาง จ่ายภายนอก
        w = Weight.objects.filter(site__store = 2, bws__company__code__in = company_in, bws__weight_type = mode, date__range=(start_date, end_date)).exclude(query_filters).aggregate(s=Sum("weight_total"))["s"] or Decimal('0.0')
    elif type == 5:#เครื่องขาย ปลายทาง จ่ายภายลงเรือ
        w = Weight.objects.filter(site__store = 3, bws__company__code__in = company_in, bws__weight_type = mode, date__range=(start_date, end_date)).exclude(query_filters).aggregate(s=Sum("weight_total"))["s"] or Decimal('0.0')
    elif type == 6:#รวม เครื่องขาย ปลายทางจ่ายออก
        w = Weight.objects.filter(site__store__in = [2,3], bws__company__code__in = company_in, bws__weight_type = mode, date__range=(start_date, end_date)).exclude(query_filters).aggregate(s=Sum("weight_total"))["s"] or Decimal('0.0')
    return  float(w)

# Create your views here.
@login_required(login_url='login')
def index(request):
    #loade_st = time.time()  # Start loade time

    try:
        #active : active คือแท็ปบริษัท active
        active = request.session['company_code']
        company_in = findCompanyIn(request)

        comp = BaseCompany.objects.get(code = active)

        start_date = request.session['db_start_date']
        end_date = request.session['db_end_date']
        now_date = datetime.strptime(start_date, "%Y-%m-%d")

        start_day = datetime.strptime(start_date, "%Y-%m-%d")
        end_day = datetime.strptime(end_date, "%Y-%m-%d")
    except:
        return redirect('logout')

    # today date
    current_date = datetime.now()
    previous_day = current_date - timedelta(days=1)

    s_comp = BaseSite.objects.filter(s_comp__code = active).values('base_site_id', 'base_site_name').order_by('base_site_id')
    s_comp_id = BaseSite.objects.filter(s_comp__code = active).values_list('base_site_id').order_by('base_site_id')
    s_comp_name = BaseSite.objects.filter(s_comp__code = active).values('base_site_name').order_by('base_site_id')

    ####################################
    ########### chart mill #############
    ####################################

    #สร้าง list ระหว่าง start_date และ end_date
    list_date_between = pd.date_range(start_date, end_date).tolist()
    list_date = [date.strftime("%Y-%m-%d") for date in list_date_between]

    # Define lists to store cumulative totals and goal percentages for each mill
    list_goal_mills = [[] for _ in range(len(s_comp_id))]
    cumulative_totals = [0] * len(s_comp_id)

    # Fetch sum goals for each mill
    sum_goals = {}
    for mill_id in s_comp_id:
        sum_goals[mill_id] = ProductionGoal.objects.filter(
            date__year=now_date.year,
            date__month=now_date.month,
            site=mill_id
        ).aggregate(s=Sum('accumulated_goal'))['s']

    # Fetch weights for each mill within the date range
    weights = {}
    for i, mill_id in enumerate(s_comp_id):
        weights[mill_id] = Weight.objects.filter(
            date__range=(start_date, end_date),
            site=mill_id
        ).values('date').annotate(
            cumulative_total=Sum('weight_total')
        ).order_by('date')

    # Iterate through list_date
    for date in list_date:
        for i, mill_id in enumerate(s_comp_id):
            # Iterate through weights for the current mill and update cumulative total
            for w in weights[mill_id]:
                if str(date) == str(w['date']):
                    cumulative_totals[i] += w['cumulative_total']
            # Append goal percentage to the corresponding list
            list_goal_mills[i].append(calculatePersent(cumulative_totals[i], sum_goals[mill_id]))

    list_goal_mill = []
    for i, mill in enumerate(s_comp):
        list_goal_mill.append((mill['base_site_name'], list_goal_mills[i]))

    ####################################
    ##chart loss weight เวลาที่เสีย (ผลิต)##
    ####################################
    actual_working_time = {}
    total_loss_time = {}
    persent_loss_weight = {}
    list_persent_loss_weight = []

    # Iterate over the mill site IDs
    for site_id in s_comp_id:
        # Filter Production objects for the current mill site and calculate actual working time
        actual_working_time[site_id] = Production.objects.filter(
            created__year=f'{now_date.year}',
            created__month=f'{now_date.month}',
            site=site_id
        ).annotate(
            working_time=ExpressionWrapper(F('actual_time') - F('total_loss_time'), output_field=models.DurationField())
        ).aggregate(total_working_time=Sum('working_time'))['total_working_time']

        # Filter Production objects for the current mill site and calculate total loss time
        total_loss_time[site_id] = Production.objects.filter(
            created__range=(start_date, end_date),
            site=site_id
        ).aggregate(s=Sum('total_loss_time'))["s"]

        # Calculate percentage loss weight for the current mill site
        persent_loss_weight[site_id] = calculatePersent(
            total_loss_time[site_id] if total_loss_time[site_id] else None,
            actual_working_time[site_id]
        )
        list_persent_loss_weight.append(persent_loss_weight[site_id])

    actual_working_time_all = Production.objects.filter(company__code = active, created__year = f'{now_date.year}' , created__month = f'{now_date.month}').annotate(working_time = ExpressionWrapper(F('actual_time') - F('total_loss_time'), output_field= models.DurationField())).aggregate(total_working_time=Sum('working_time'))['total_working_time']
    total_loss_time_all = Production.objects.filter(company__code = active, created__range = (start_date, end_date)).aggregate(s=Sum('total_loss_time'))["s"]
    persent_loss_weight_all = calculatePersent(total_loss_time_all if total_loss_time_all else None, actual_working_time_all)

    # Add list
    list_persent_loss_weight.append(persent_loss_weight_all)

    '''
    loade_en = time.time()# End measuring time
    loade_t = int((loade_en - loade_st) * 1000 - 100)
    request.session['loade_page'] = 0 if loade_t < 0 else loade_t# Convert to milliseconds    
    '''
    if not comp.biz or comp.biz.id == 1:#ธุรกิจเหมือง
        ####################################
        ######## data weight stock #########
        ####################################
        # เปลี่ยนเป็นเลือกระหว่างวันที่ 2024-04-10 -> data_sum_produc_all = Weight.objects.filter(bws__company__code__in = company_in, site__in = s_comp_id, date = previous_day, bws__weight_type = 2).aggregate(s=Sum("weight_total"))["s"]
        data_sum_produc_all = Weight.objects.filter(bws__company__code__in = company_in, site__in = s_comp_id, date__range=(start_date, end_date), bws__weight_type = 2).aggregate(s=Sum("weight_total"))["s"]

        data_sum_produc = []
        data_sum_produc.append(('Total', data_sum_produc_all))

        for site in s_comp:
            aggregated_value = Weight.objects.filter(
                bws__company__code__in=company_in,
                site=site['base_site_id'],
                date__range=(start_date, end_date),
                bws__weight_type=2
            ).aggregate(s=Sum("weight_total"))["s"]

            if aggregated_value:
                # Append a tuple (site_id, aggregated_value) to the list
                data_sum_produc.append((site['base_site_name'], aggregated_value))

        ####################################
        ########### chart stone ############
        ####################################
        ''' โค้ดเก่า
        #ดึงชนิดหินตามบริษัท ถ้าไม่มีดึงตามนี้ 'หิน 3/4', 'หิน 40/80', 'หินฝุ่น', 'หินคลุก A', 'หินคลุก B', 'อื่นๆ',
        try:
            set_stone = SetCompStone.objects.filter(comp__code = active)
            result_list = list(set_stone.values_list('stone', flat=True))

            text_value = result_list[0]
            stone_list = text_value.replace("'", "").split(',')
        except:
            stone_list = ['01ST', '07ST', '09ST', '10ST', '16ST']

        #หาชื่อหินจาก stone_list
        stone_name_list = list(BaseStoneType.objects.filter(base_stone_type_id__in = stone_list).values_list('base_stone_type_name', flat=True).order_by('base_stone_type_id'))
        stone_name_list.append('อื่นๆ')
        
        #หาจำนวนตันจาก stone_list
        sell_mill_list = getNumListStoneWeightChart(request, 1, stone_list, 1, company_in)
        sell_stock_list = getNumListStoneWeightChart(request, 1, stone_list, 4, company_in)
        sell_purchase_list = getNumListStoneWeightChart(request, 1, stone_list, 5, company_in)
        total_sell_list = getNumListStoneWeightChart(request, 1, stone_list, 6, company_in)

        stock_list = getNumListStoneWeightChart(request, 2, stone_list, 2, company_in)
        produce_list = getNumListStoneWeightChart(request, 2, stone_list, 3, company_in)

        sell_total = sum(sum(lst) for lst in [sell_mill_list, sell_stock_list, sell_purchase_list]) #รวม group sell
        produce_total = sum(produce_list)#รวม group produce
        '''

        # STEP 1: stone list
        try:
            set_stone = SetCompStone.objects.filter(comp__code=active)
            result_list = list(set_stone.values_list('stone', flat=True))

            text_value = result_list[0]
            stone_list = text_value.replace("'", "").split(',')
        except:
            stone_list = ['01ST', '07ST', '09ST', '10ST', '16ST']

        # STEP 2: stone name
        stone_name_map = dict(
            BaseStoneType.objects.filter(
                base_stone_type_id__in=stone_list
            ).values_list('base_stone_type_id', 'base_stone_type_name')
        )

        stone_name_list = [stone_name_map.get(s, '') for s in stone_list]
        stone_name_list.append('อื่นๆ')

        # date
        start_date = request.session['db_start_date']
        end_date = request.session['db_end_date']

        # WEIGHT (type 1,4,5,6)
        weight_qs = Weight.objects.filter(
            ~Q(site='200PL'),
            ~Q(site='300PL'),
            bws__company__code__in=company_in,
            bws__weight_type=1,
            date__range=(start_date, end_date)
        ).values('stone_type').annotate(
            sell_mill=Sum(Case(When(mill__mill_source=1, then='weight_total'), default=0, output_field=models.FloatField())),
            sell_stock=Sum(Case(When(mill__mill_source=2, then='weight_total'), default=0, output_field=models.FloatField())),
            sell_purchase=Sum(Case(When(mill__mill_source=3, then='weight_total'), default=0, output_field=models.FloatField())),
            total_sell=Sum(Case(When(mill__mill_source__in=[1,2,3], then='weight_total'), default=0, output_field=models.FloatField()))
        )

        weight_map = defaultdict(lambda: {'sell_mill': 0, 'sell_stock': 0, 'sell_purchase': 0, 'total_sell': 0})
        other_weight = {'sell_mill': 0, 'sell_stock': 0, 'sell_purchase': 0, 'total_sell': 0}

        for row in weight_qs:
            stone = row['stone_type']
            target = weight_map[stone] if stone in stone_list else other_weight

            target['sell_mill'] += row['sell_mill'] or 0
            target['sell_stock'] += row['sell_stock'] or 0
            target['sell_purchase'] += row['sell_purchase'] or 0
            target['total_sell'] += row['total_sell'] or 0


        # STOCK (type 2)
        # ใช้ข้อมูลจากการตรวจนับสต็อกครั้งล่าสุด (stk) ภายในช่วงวันที่เท่านั้น
        # ห้ามหา "ล่าสุด" แยกทีละชนิดหิน เพราะจะไปผสมค่าจากคนละรอบตรวจนับ ทำให้ยอดรวมสูงเกินจริง
        latest_stk_id = Stock.objects.filter(
            company__code__in=company_in,
            created__range=(start_date, end_date)
        ).order_by('-created').values_list('id', flat=True).first()

        stock_qs = StockStone.objects.filter(
            stk_id=latest_stk_id
        ).values('stone').annotate(
            total=Sum('total')
        )

        stock_map = defaultdict(float)
        other_stock = 0

        for row in stock_qs:
            stone = row['stone']
            if stone in stone_list:
                stock_map[stone] = float(row['total'] or 0)
            else:
                other_stock += float(row['total'] or 0)

        # PRODUCE (type 3)
        produce_qs = StoneEstimateItem.objects.filter(
            se__company__code__in=company_in,
            se__created__range=(start_date, end_date)
        ).values('stone_type').annotate(
            total=Sum('total')
        )

        produce_map = defaultdict(float)
        other_produce = 0

        for row in produce_qs:
            stone = row['stone_type']
            if stone in stone_list:
                produce_map[stone] += float(row['total'] or 0)
            else:
                other_produce += float(row['total'] or 0)

        # BUILD LIST
        sell_mill_list = [weight_map[s]['sell_mill'] for s in stone_list] + [other_weight['sell_mill']]
        sell_stock_list = [weight_map[s]['sell_stock'] for s in stone_list] + [other_weight['sell_stock']]
        sell_purchase_list = [weight_map[s]['sell_purchase'] for s in stone_list] + [other_weight['sell_purchase']]
        total_sell_list = [weight_map[s]['total_sell'] for s in stone_list] + [other_weight['total_sell']]

        stock_list = [stock_map[s] for s in stone_list] + [other_stock]
        produce_list = [produce_map[s] for s in stone_list] + [other_produce]

        # TOTAL
        sell_total = sum(total_sell_list)
        produce_total = sum(produce_list)

        context = { 
                    'previous_day':previous_day,
                    'start_day':start_day,
                    'end_day':end_day,
                    'actual_working_time_all':actual_working_time_all,
                    'sell_mill_list':sell_mill_list,
                    'sell_stock_list': sell_stock_list,
                    'sell_purchase_list': sell_purchase_list,
                    'total_sell_list': total_sell_list,
                    'stock_list':stock_list,
                    'produce_list':produce_list,
                    'data_sum_produc_all':data_sum_produc_all,
                    'data_sum_produc':data_sum_produc,
                    'sell_total':sell_total,
                    'produce_total':produce_total,
                    'list_date': list_date,
                    'list_goal_mill' : list_goal_mill,
                    'list_persent_loss_weight':list_persent_loss_weight,
                    'stone_name_list':stone_name_list,
                    'dashboard_page':'active',
                    active :"active",
        }
        return render(request, "index.html",context)
    
    elif comp.biz.id == 2:#ธุรกิจท่าเรือ
        store = BaseSiteStore.objects.filter(id__in = [1,2,3]).values('id', 'name').order_by('id')
        store_id = BaseSiteStore.objects.filter(id__in = [1,2,3]).values_list('id').order_by('id')

        ####################################
        ######## data weight stock #########
        ####################################
        # เปลี่ยนเป็นเลือกระหว่างวันที่ 2024-04-10 -> data_sum_produc_all = Weight.objects.filter(bws__company__code__in = company_in, site__in = s_comp_id, date = previous_day, bws__weight_type = 2).aggregate(s=Sum("weight_total"))["s"]
        sum_line_long = Weight.objects.filter(
            bws__company__code__in=company_in,
            date__range=(start_date, end_date),
            bws__weight_type=1
        ).exclude(
            mill_name__contains='สต็อก'
        ).exclude(
            mill_name__contains='สต๊อก'
        ).exclude(
            mill_name__contains='สต็อค'
        ).aggregate(s=Sum("weight_total"))["s"] or Decimal(0) # รับเข้า
        sum_cus_ot = Weight.objects.filter(~Q(site__store = 1) | Q(site__isnull = True), mill__isnull = False, line_type = "สายยาว", bws__company__code__in = company_in, date__range=(start_date, end_date), bws__weight_type = 1).aggregate(s=Sum("weight_total"))["s"] or Decimal(0)#ขายภายนอก
        sum_ship = Weight.objects.filter(bws__company__code__in = company_in, site__store = 3, date__range=(start_date, end_date), bws__weight_type = 1).aggregate(s=Sum("weight_total"))["s"] or Decimal(0) #ขายลงเรือ

        data_sum_produc_all = sum_line_long + sum_cus_ot + sum_ship

        data_sum_produc = []
        data_sum_produc.append(('ยอดสะสมประจำเดือน', data_sum_produc_all))

        for i, st in enumerate(store):
            if i == 0: #16-07-2025 กราฟ รับเข้า เปลี่ยนการดึงข้อมูล
                aggregated_value = Weight.objects.filter(
                    bws__company__code__in=company_in,
                    date__range=(start_date, end_date),
                    bws__weight_type=1
                ).exclude(
                    mill_name__contains='สต็อก'
                ).exclude(
                    mill_name__contains='สต๊อก'
                ).exclude(
                    mill_name__contains='สต็อค'
                ).aggregate(s=Sum("weight_total"))["s"]
            elif i == 1: #31-07-2025 ขายภายนอก
                aggregated_value = Weight.objects.filter(
                    ~Q(site__store = 1) | Q(site__isnull = True),
                    mill__isnull = False,
                    line_type = "สายยาว",
                    bws__company__code__in=company_in,
                    date__range=(start_date, end_date),
                    bws__weight_type=1
                ).aggregate(s=Sum("weight_total"))["s"]
            elif i == 2:# ขายลงเรือ
                aggregated_value = Weight.objects.filter(
                    bws__company__code__in=company_in,
                    site__store = st['id'],
                    date__range=(start_date, end_date),
                    bws__weight_type=1
                ).aggregate(s=Sum("weight_total"))["s"]

            # Append a tuple (site_id, aggregated_value) to the list
            data_sum_produc.append((st['name'], aggregated_value))

        ####################################
        ########### chart stone ############
        ####################################
        #ดึงชนิดหินตามบริษัท ถ้าไม่มีดึงตามนี้ 'หิน 3/4', 'หิน 40/80', 'หินฝุ่น', 'หินคลุก A', 'หินคลุก B', 'อื่นๆ',
        try:
            set_stone = SetCompStone.objects.filter(comp__code = active)
            result_list = list(set_stone.values_list('stone', flat=True))

            text_value = result_list[0]
            stone_list = text_value.replace("'", "").split(',')
        except:
            stone_list = ['01ST', '07ST', '09ST', '10ST', '16ST']
        
        #หาชื่อหินจาก stone_list
        stone_name_list = list(BaseStoneType.objects.filter(base_stone_type_id__in = stone_list).values_list('base_stone_type_name', flat=True).order_by('base_stone_type_id'))
        stone_name_list.append('อื่นๆ')

        list_store_sites = [[] for _ in range(len(store_id))]
        cumulative_totals = [0] * len(store_id)

        # เตรียม ship name ตามวันที่
        ship_name_dict = {}
        ship_name_summary_by_date = {}

        if (3,) in store_id:
            ship_data = Weight.objects.filter(
                bws__company__code__in=company_in,
                bws__weight_type=1,
                date__range=(start_date, end_date),
                site__store=3
            ).values('date', 'site__base_site_name').order_by('date').distinct()

            for item in ship_data:
                date_str = str(item['date'])
                name = item['site__base_site_name']
                ship_name_dict[date_str] = name  # ใช้ชื่อเรือเดียว
                if date_str in ship_name_summary_by_date:
                    if name not in ship_name_summary_by_date[date_str]:
                        ship_name_summary_by_date[date_str].append(name)
                else:
                    ship_name_summary_by_date[date_str] = [name]

        # สร้าง weights ตามแต่ละ store
        weights = {}
        for i, st_id in enumerate(store_id):
            if i == 0:  # สำหรับสายยาว
                weights[st_id] = Weight.objects.filter(
                    bws__company__code__in=company_in,
                    bws__weight_type=1,
                    date__range=(start_date, end_date)
                ).exclude(
                    mill_name__contains='สต็อก'
                ).exclude(
                    mill_name__contains='สต๊อก'
                ).exclude(
                    mill_name__contains='สต็อค'
                ).values('date').annotate(
                    cumulative_total=Sum('weight_total')
                ).order_by('date')
            elif i == 1:  # สำหรับแต่ละ store เช่น ขายภายนอก
                weights[st_id] = Weight.objects.filter(
                    ~Q(site__store = 1) | Q(site__isnull = True),
                    bws__company__code__in=company_in,
                    bws__weight_type=1,
                    mill__isnull = False,
                    date__range=(start_date, end_date),
                    line_type="สายยาว"
                ).values('date').annotate(
                    cumulative_total=Sum('weight_total')
                ).order_by('date')
            elif i == 2:  # สำหรับแต่ละ store เช่น ขายลงเรือ
                weights[st_id] = Weight.objects.filter(
                    bws__company__code__in=company_in,
                    bws__weight_type=1,
                    date__range=(start_date, end_date),
                    site__store=st_id
                ).values('date').annotate(
                    cumulative_total=Sum('weight_total')
                ).order_by('date')

        # เตรียมข้อมูลสำหรับกราฟ
        tooltip_labels = [[] for _ in range(len(store_id))]

        for date in list_date:
            date_str = str(date)
            for i, st_id in enumerate(store_id):
                found = False
                for w in weights[st_id]:
                    if date_str == str(w['date']):
                        weight = float(w['cumulative_total'])
                        list_store_sites[i].append(weight)
                        if st_id == (3,):
                            ship_list = ship_name_summary_by_date.get(date_str, [])
                            label = f" {weight:.2f} ตัน / {', '.join(ship_list)}"
                        else:
                            label = f"{weight:.2f} ตัน"
                        tooltip_labels[i].append(label)
                        found = True
                        break
                if not found:
                    list_store_sites[i].append(0)
                    tooltip_labels[i].append("0 ตัน")

        list_store_site = []
        for i, store in enumerate(store):
            list_store_site.append((store['name'], list_store_sites[i]))

        ################## stock ########################
        stock_list = getNumListStoneWeightChart(request, 1, stone_list, 10, company_in)

        ################## stock port ###################
        ps = PortStock.objects.filter(company__code__in = company_in, created__range=(start_date, end_date)).values_list('id', flat=True).order_by('-created').first()
        qs_port_stock = PortStockStoneItem.objects.filter(pss__ps = ps).values('cus__customer_name', 'pss__stone__base_stone_type_name', 'total').order_by('-pss__ps__created')

        data = defaultdict(lambda: defaultdict(Decimal))

        port_stone_types = set()

        for row in qs_port_stock:
            customer = row['cus__customer_name']
            stone = row['pss__stone__base_stone_type_name']
            total = row['total'] or Decimal('0.00')
            data[customer][stone] += total
            port_stone_types.add(stone)

        port_stone_types = sorted(port_stone_types)  # Sort columns

        # Optionally calculate row totals
        for customer in data:
            for stone in port_stone_types:
                if stone not in data[customer]:
                    data[customer][stone] = Decimal('0.00')
            data[customer]['__total__'] = sum(data[customer][stype] for stype in port_stone_types)

        data = {customer: row for customer, row in data.items() if row['__total__'] != 0}

        port_stock_list = recursive_defaultdict_to_dict(data)

        port_stock_totals = {stone: sum(row[stone] for row in port_stock_list.values()) for stone in port_stone_types}
        port_stock_totals['__total__'] = sum(port_stock_totals.values())

        context = {
                    'previous_day':previous_day,
                    'start_day':start_day,
                    'end_day':end_day,
                    'actual_working_time_all':actual_working_time_all,
                    'stock_list':stock_list,
                    'port_stone_types':port_stone_types,
                    'port_stock_list': port_stock_list,
                    'port_stock_totals': port_stock_totals,
                    'data_sum_produc_all':data_sum_produc_all,
                    'data_sum_produc':data_sum_produc,
                    'list_date': list_date,
                    'list_goal_mill' : list_goal_mill,
                    'list_store_site' : list_store_site,
                    'tooltip_labels': tooltip_labels,
                    'list_persent_loss_weight':list_persent_loss_weight,
                    'stone_name_list':stone_name_list,
                    'dashboard_page':'active',
                    active :"active",
        }
        return render(request, "ndIndex.html",context)
    
    elif comp.biz.id == 3:#ธุรกิจขนส่ง
        chart_data = getChartTransport(start_date, end_date, None)
        slc_chart_data = getChartTransport(start_date, end_date, 'SLC')
        slt_chart_data = getChartTransport(start_date, end_date, 'SLT')
        ctm_chart_data = getChartTransport(start_date, end_date, 'CTM')
        uni_chart_data = getChartTransport(start_date, end_date, 'UNI')
        kt_chart_data = getChartTransport(start_date, end_date, 'KT')
        stps_chart_data = getChartTransport(start_date, end_date, 'STPS')
        stpk_chart_data = getChartTransport(start_date, end_date, 'STPK')
        tym_chart_data = getChartTransport(start_date, end_date, 'TYM')

        comp_list = ['SLC', 'SLT', 'CTM', 'UNI', 'KT', 'STPS', 'STPK', 'TYM']
        ####################################
        ######## data weight stock #########
        ####################################
        # เปลี่ยนเป็นเลือกระหว่างวันที่ 2024-04-10 -> data_sum_produc_all = Weight.objects.filter(bws__company__code__in = company_in, site__in = s_comp_id, date = previous_day, bws__weight_type = 2).aggregate(s=Sum("weight_total"))["s"]
        data_sum_produc_all = Weight.objects.filter(bws__company__code__in = comp_list, date__range=(start_date, end_date), bws__weight_type = 1, carry_type_name = "ส่งให้",).aggregate(sum_weight=Sum("weight_total"), count_num = Count("weight_id"))

        data_sum_produc = []
        data_sum_produc.append(('รวมยอดขนส่ง', data_sum_produc_all['sum_weight'], data_sum_produc_all['count_num']))

        for comp in comp_list:
            aggregated_value = Weight.objects.filter(
                bws__company__code = comp,
                date__range=(start_date, end_date),
                bws__weight_type=1,
                carry_type_name = "ส่งให้",
            ).aggregate(sum_weight=Sum("weight_total"), count_num = Count("weight_id"))

            b_com = BaseCompany.objects.get(code = comp)
            # Append a tuple (site_id, aggregated_value) to the list
            data_sum_produc.append((b_com.name, aggregated_value['sum_weight'], aggregated_value['count_num']))

        context = { 
                    'chart_data': json.dumps(chart_data, ensure_ascii=False),
                    'slc_chart_data': json.dumps(slc_chart_data, ensure_ascii=False),
                    'slt_chart_data': json.dumps(slt_chart_data, ensure_ascii=False),
                    'ctm_chart_data': json.dumps(ctm_chart_data, ensure_ascii=False),
                    'uni_chart_data': json.dumps(uni_chart_data, ensure_ascii=False),
                    'kt_chart_data': json.dumps(kt_chart_data, ensure_ascii=False),
                    'stps_chart_data': json.dumps(stps_chart_data, ensure_ascii=False),
                    'stpk_chart_data': json.dumps(stpk_chart_data, ensure_ascii=False),
                    'tym_chart_data': json.dumps(tym_chart_data, ensure_ascii=False),
                    'previous_day':previous_day,
                    'start_day':start_day,
                    'end_day':end_day,
                    'data_sum_produc_all':data_sum_produc_all,
                    'data_sum_produc':data_sum_produc,
                    'dashboard_page':'active',
                    active :"active",
        }
        return render(request, "thIndex.html",context)

def getChartTransport(start_date, end_date, company):
    # Step 1: Get top 10 car_team names ordered by total_weight
    base_filter = {
        "car_team__isnull": False,
        "date__range": (start_date, end_date),
        "carry_type_name": "ส่งให้"
    }
    if company:
        base_filter["bws__company__code"] = company

    raw_top_teams = Weight.objects.filter(**base_filter) \
        .values("car_team__car_team_name") \
        .annotate(total_weight=Sum("weight_total")) \
        .order_by("-total_weight")[:10]

    top_car_teams = [item["car_team__car_team_name"] for item in raw_top_teams]

    if not top_car_teams:
        return {"categories": [], "series": []}

    # Step 2: Get summarized data for those top 10 teams
    detail_filter = {
        "stone_type__isnull": False,
        "car_team__car_team_name__in": top_car_teams,
        "date__range": (start_date, end_date),
        "carry_type_name": "ส่งให้"
    }
    if company:
        detail_filter["bws__company__code"] = company

    queryset = Weight.objects.filter(**detail_filter) \
        .values("car_team__car_team_name", "stone_type__base_stone_type_name") \
        .annotate(
            sum_weight=Sum("weight_total"),
            num_count=Count("weight_id")
        )

    # Step 3: Prepare chart data
    car_teams = top_car_teams  # already ordered
    car_team_index = {team: idx for idx, team in enumerate(car_teams)}
    stone_types = sorted(set(item["stone_type__base_stone_type_name"] for item in queryset))
    stone_data = {stype: [0] * len(car_teams) for stype in stone_types}

    for item in queryset:
        team = item["car_team__car_team_name"]
        stype = item["stone_type__base_stone_type_name"]
        weight = float(item["sum_weight"])
        idx = car_team_index[team]
        stone_data[stype][idx] = weight

    chart_data = {
        "categories": car_teams,
        "series": [
            {
                "name": stype,
                "data": [
                    {
                        "x": car_teams[idx],
                        "y": stone_data[stype][idx],
                        "num_count": next((
                            item["num_count"]
                            for item in queryset
                            if item["car_team__car_team_name"] == car_teams[idx] and item["stone_type__base_stone_type_name"] == stype
                        ), 0)
                    }
                    for idx in range(len(car_teams))
                ]
            }
            for stype in stone_types
        ]
    }

    return chart_data

# Convert to plain dict
def recursive_defaultdict_to_dict(d):
    if isinstance(d, defaultdict):
        d = {k: recursive_defaultdict_to_dict(v) for k, v in d.items()}
    return d

def calculatePersent(num, num_all):
    persent = 0.0
    if num_all and num:
        persent = (num/num_all)*100
    return round(persent)

def is_scale(user):
    return user.groups.filter(name='scale').exists()

def is_account(user):
    return user.groups.filter(name='account').exists()

def is_edit_weight(user):
    return user.groups.filter(name='edit_weight').exists()

def is_edit_setting(user):
    return user.groups.filter(name='edit_setting').exists()

def is_view_weight(user):
    return user.groups.filter(name='view_weight').exists()

def is_edit_base_id(user):
    return user.groups.filter(name='edit_base_id').exists()

def set_port_stock_cus_choices(formset, cus_objs):
    #ตั้งค่า choices ของ field cus แบบ list คงที่ ครั้งเดียว กัน query ซ้ำต่อฟอร์ม (N+1)
    choices = [('', '---------')] + [(c.customer_id, str(c)) for c in cus_objs]
    for form in formset.forms:
        form.fields['cus'].choices = choices

def is_edit_stock(user):
    return user.groups.filter(name='edit_stock').exists()

def is_approve_weight(user):
    return user.groups.filter(name='approve_weight').exists()

def is_add_stone(user):
    return user.groups.filter(name='add_stone').exists()

def loginPage(request):
    if request.method == 'POST':
        form = AuthenticationForm(data = request.POST)
        if form.is_valid():
            username = request.POST['username']
            password = request.POST['password']
            user = authenticate(username=username,password=password)
            #ถ้าล็อกอินสำเร็จไปหน้า home else ให้ไปสมัครใหม่
            if user is not None:
                login(request, user)
                #CPT*เลือกตามบริษัท 
                try:
                    user_profile = UserProfile.objects.get(user = request.user.id)
                    company = BaseCompany.objects.filter(userprofile = user_profile).first()
                except:
                    company = BaseCompany.objects.get(id = 1)
                request.session['company_code'] = company.code
                request.session['company'] = company.name

                #set session date in dashbord
                current_date_time = datetime.today()
                previous_date_time = current_date_time - timedelta(days=1)

                start_date = datetime.strptime(startDateInMonth(str(previous_date_time.strftime('%Y-%m-%d'))), "%Y-%m-%d")
                end_date = datetime.strptime(endDateInMonth(str(previous_date_time.strftime('%Y-%m-%d'))), "%Y-%m-%d")

                request.session['db_start_date'] = f'{start_date.strftime("%Y-%m-%d")}'
                request.session['db_end_date'] = f'{end_date.strftime("%Y-%m-%d")}'

                return redirect('home')
            else:
                return redirect('signUp')
    else:
        form = AuthenticationForm()
        #CPT*เลือกตามบริษัท 
        company = BaseCompany.objects.first()
        request.session['company_code'] = company.code
        request.session['company'] = company.name

    return render(request, 'account/login.html', {'form':form,})

def logoutUser(request):
    logout(request)
    return redirect('login')

#queryset และตัวกรองของหน้า weight/table ใช้ร่วมกันระหว่างหน้าเว็บกับ export excel
WEIGHT_TABLE_VALUES = ('is_apw', 'doc_id', 'do_doc_no', 'date', 'time_in', 'time_out', 'pay', 'is_s', 'is_cancel',
    'line_type', 'car_registration_name', 'customer__customer_name', 'province', 'driver_name', 'car_team_name',
    'transport', 'carry_type_name', 'stone_type__base_stone_type_name', 'mill__mill_name', 'stone_desc', 'stone_color',
    'clean_type', 'scoop_name', 'site', 'site__base_site_name', 'site_name', 'note', 'weight_in', 'weight_out',
    'weight_total', 'q', 'origin_weight', 'origin_q', 'vat_type', 'oil_content', 'price_per_ton', 'amount', 'vat',
    'amount_vat', 'base_weight_station_name', 'scale_name', 'bws__weight_type__id', 'weight_id')

#คอลัมน์ export = ทุกฟิลด์ที่แสดง/แก้ไขได้ใน editWeightPort + editWeightSell + editWeightStock (รวมฟิลด์ซ้ำแค่ครั้งเดียว)
#และฟิลด์ของหน้า weight/table เดิม (สถานะตรวจสอบ, เวลาเข้า/ออก, lc., ผู้ชั่ง) ที่ไม่มีในฟอร์มแก้ไขทั้งสามหน้า
#format: (key ใน values(), หัวคอลัมน์, excel number_format หรือ None)
WEIGHT_TABLE_EXPORT_COLUMNS = (
    ('is_apw', Weight._meta.get_field('is_apw').verbose_name, None),                 # weight/table เดิม
    ('doc_id', 'เลขที่เอกสาร', None),                                                  # ทั้ง 3 ฟอร์ม
    ('do_doc_no', 'เลขที่ใบส่งของ', None),                                             # editWeightSell
    ('date', 'วันที่', 'DD/MM/YYYY'),                                                  # ทั้ง 3 ฟอร์ม
    ('time_in', 'เวลาเข้า', 'HH:MM:SS'),                                               # weight/table เดิม
    ('time_out', 'เวลาออก', 'HH:MM:SS'),                                               # weight/table เดิม
    ('pay', 'จ่ายเงิน', None),                                                         # editWeightPort, editWeightSell
    ('is_s', 'S.', None),                                                              # editWeightSell
    ('is_cancel', Weight._meta.get_field('is_cancel').verbose_name, None),            # ทั้ง 3 ฟอร์ม
    ('line_type', 'ประเภทสาย', None),                                                  # editWeightPort
    ('customer__customer_name', 'ลูกค้า', None),                                       # ทั้ง 3 ฟอร์ม
    ('car_registration_name', 'ทะเบียนรถ', None),                                      # ทั้ง 3 ฟอร์ม
    ('province', 'จังหวัด', None),                                                     # editWeightPort, editWeightSell
    ('driver_name', 'ผู้ขับ', None),                                                    # ทั้ง 3 ฟอร์ม
    ('car_team_name', 'ทีม', None),                                                     # editWeightPort, editWeightSell
    ('transport', 'รหัสขนส่ง', None),                                                    # editWeightPort, editWeightSell (form.transport)
    ('carry_type_name', 'ขนส่ง', None),                                                 # editWeightPort, editWeightSell
    ('mill__mill_name', 'ต้นทาง', None),                                                # ทั้ง 3 ฟอร์ม
    ('stone_type__base_stone_type_name', 'ชนิดหิน', None),                             # ทั้ง 3 ฟอร์ม
    ('stone_desc', 'รายละเอียดหิน', None),                                              # ทั้ง 3 ฟอร์ม
    ('stone_color', 'ประเภทหิน', None),                                                 # editWeightSell
    ('clean_type', 'การล้าง', None),                                                    # editWeightSell
    ('scoop_name', 'ผู้ตัก', None),                                                      # editWeightSell, editWeightStock
    ('site_display', 'ปลายทาง', None),                                                  # ทั้ง 3 ฟอร์ม
    ('note', 'หมายเหตุ', None),                                                         # ทั้ง 3 ฟอร์ม
    ('weight_in', 'น้ำหนักเข้า', '#,##0.000'),                                          # ทั้ง 3 ฟอร์ม
    ('weight_out', 'น้ำหนักออก', '#,##0.000'),                                          # ทั้ง 3 ฟอร์ม
    ('weight_total', 'น้ำหนักสุทธิ', '#,##0.000'),                                      # ทั้ง 3 ฟอร์ม
    ('q', 'คิว', '#,##0.00'),                                                          # editWeightPort, editWeightSell
    ('origin_weight', 'น้ำหนักสุทธิต้นทาง', '#,##0.000'),                               # editWeightPort
    ('origin_q', 'คิวต้นทาง', '#,##0.00'),                                             # editWeightPort
    ('vat_type', 'ภาษี', None),                                                        # editWeightPort, editWeightSell
    ('oil_content', 'น้ำมัน', '#,##0.00'),                                             # editWeightPort, editWeightSell
    ('price_per_ton', 'ราคา/ตัน', '#,##0.00'),                                         # editWeightPort, editWeightSell
    ('amount', 'จำนวนเงิน', '#,##0.00'),                                               # editWeightPort, editWeightSell
    ('vat', 'vat 7%', '#,##0.00'),                                                     # editWeightPort, editWeightSell
    ('amount_vat', 'จำนวนเงินสุทธิ', '#,##0.00'),                                       # editWeightPort, editWeightSell
    ('base_weight_station_name', 'lc.', None),                                         # weight/table เดิม
    ('scale_name', 'ผู้ชั่ง', None),                                                     # weight/table เดิม
)

#คีย์ที่ต้องแปลงเป็นข้อความ (boolean -> ข้อความ) แทนการใส่ True/False ดิบ
#ค่า false ใช้ None (เซลล์ว่าง) เพราะ openpyxl/Excel ไม่เก็บสตริงว่างแยกจากเซลล์ว่างอยู่แล้ว
WEIGHT_TABLE_EXPORT_BOOL_LABELS = {
    'is_cancel': ('ยกเลิก', None),
    'is_s': ('ใช่', None),
}

#is_apw แสดงเป็นไอคอน (✔ สีเขียว / ✘ สีแดง) แบบเดียวกับ badge บนหน้า weight/table
WEIGHT_TABLE_EXPORT_ICON_TRUE = '✔'   # ✔
WEIGHT_TABLE_EXPORT_ICON_FALSE = '✘'  # ✘
WEIGHT_TABLE_EXPORT_ICON_FONT_TRUE = Font(bold=True, color='1E7E34')   # เขียว
WEIGHT_TABLE_EXPORT_ICON_FONT_FALSE = Font(bold=True, color='C0392B')  # แดง
WEIGHT_TABLE_EXPORT_ICON_ALIGN = Alignment(horizontal='center', vertical='center')

#ฟอนต์สีแดงสำหรับเซลล์ที่ต้องแจ้งเตือน (ทีมว่างเมื่อขนส่งเป็น "ส่งให้", น้ำหนักสุทธิต้นทางน้อยกว่าเกณฑ์)
WEIGHT_TABLE_EXPORT_WARN_FONT = Font(bold=True, color='C0392B')
WEIGHT_TABLE_EXPORT_CARRY_SEND = 'ส่งให้'
WEIGHT_TABLE_EXPORT_NO_TEAM = 'ไม่ระบุทีม'
WEIGHT_TABLE_EXPORT_ORIGIN_WEIGHT_MIN = Decimal('10.000')

def weightTableFilter(request, company_in):
    data = Weight.objects.filter(bws__company__code__in = company_in
                ).values(*WEIGHT_TABLE_VALUES
                ).order_by('-date','weight_id')
    return WeightFilter(request.GET, queryset = data)

@login_required(login_url='login')
def exportExcelWeightTable(request):
    try:
        active = request.session['company_code']
        company_in = findCompanyIn(request)
    except:
        return redirect('logout')

    #ใช้ queryset และตัวกรองชุดเดียวกับหน้า weight/table (ไม่แบ่งหน้า เอาทุกรายการที่ตรงตัวกรอง)
    data = weightTableFilter(request, company_in).qs

    #write_only=True เขียนแบบ stream ทีละแถวโดยไม่เก็บทุกเซลล์ไว้ในหน่วยความจำ/โครงสร้างสไตล์แบบปกติ
    #เร็วกว่า Workbook() ปกติมากสำหรับไฟล์ที่มีหลายพันแถว
    workbook = openpyxl.Workbook(write_only=True)
    worksheet = workbook.create_sheet('Weight Table')

    head_font = Font(bold=True, color='FFFFFF')
    head_fill = PatternFill(start_color='4F4F4F', end_color='4F4F4F', fill_type='solid')
    head_align = Alignment(horizontal='center', vertical='center')

    header_row = []
    widths = []
    for label in (col[1] for col in WEIGHT_TABLE_EXPORT_COLUMNS):
        cell = WriteOnlyCell(worksheet, value=label)
        cell.font = head_font
        cell.fill = head_fill
        cell.alignment = head_align
        header_row.append(cell)
        widths.append(len(str(label)))
    worksheet.append(header_row)

    #ตรึงหัวตาราง
    worksheet.freeze_panes = 'A2'

    for i in data.iterator(chunk_size=2000):
        #ปลายทางใช้กติกาเดียวกับหน้า weight/table : site -> site_name -> '-'
        if i.get('site'):
            site_display = i.get('site__base_site_name')
        elif i.get('site_name'):
            site_display = i.get('site_name')
        else:
            site_display = '-'

        is_apw_val = i.get('is_apw')

        #ขนส่งเป็น "ส่งให้" แต่ไม่ได้ระบุทีม -> ใส่ข้อความ "ไม่ระบุทีม" ฟอนต์สีแดง
        is_no_team = (i.get('carry_type_name') == WEIGHT_TABLE_EXPORT_CARRY_SEND
                      and not (i.get('car_team_name') or '').strip())

        #น้ำหนักสุทธิต้นทางน้อยกว่า 10.000 -> ฟอนต์สีแดง
        origin_weight_val = i.get('origin_weight')
        is_low_origin_weight = (origin_weight_val is not None
                                and origin_weight_val < WEIGHT_TABLE_EXPORT_ORIGIN_WEIGHT_MIN)

        out_row = []
        for col, (key, label, number_format) in enumerate(WEIGHT_TABLE_EXPORT_COLUMNS):
            if key == 'site_display':
                value = site_display
            elif key == 'mill__mill_name':
                value = i.get('mill__mill_name') or '-'
            elif key == 'is_apw':
                value = WEIGHT_TABLE_EXPORT_ICON_TRUE if is_apw_val else WEIGHT_TABLE_EXPORT_ICON_FALSE
            elif key == 'car_team_name' and is_no_team:
                value = WEIGHT_TABLE_EXPORT_NO_TEAM
            elif key in WEIGHT_TABLE_EXPORT_BOOL_LABELS:
                true_label, false_label = WEIGHT_TABLE_EXPORT_BOOL_LABELS[key]
                value = true_label if i.get(key) else false_label
            else:
                value = i.get(key)

            #เซลล์ธรรมดาไม่ต้องมี style จะถูกสร้างเป็นค่าดิบ (เร็วกว่า WriteOnlyCell)
            if key == 'is_apw':
                cell = WriteOnlyCell(worksheet, value=value)
                cell.font = WEIGHT_TABLE_EXPORT_ICON_FONT_TRUE if is_apw_val else WEIGHT_TABLE_EXPORT_ICON_FONT_FALSE
                cell.alignment = WEIGHT_TABLE_EXPORT_ICON_ALIGN
                out_row.append(cell)
            elif (key == 'car_team_name' and is_no_team) or (key == 'origin_weight' and is_low_origin_weight):
                cell = WriteOnlyCell(worksheet, value=value)
                cell.font = WEIGHT_TABLE_EXPORT_WARN_FONT
                if value is not None and number_format:
                    cell.number_format = number_format
                out_row.append(cell)
            elif value is not None and number_format:
                cell = WriteOnlyCell(worksheet, value=value)
                cell.number_format = number_format
                out_row.append(cell)
            else:
                out_row.append(value)

            length = len(str(value)) if value is not None else 0
            if length > widths[col]:
                widths[col] = length

        worksheet.append(out_row)

    for col, width in enumerate(widths, start=1):
        worksheet.column_dimensions[get_column_letter(col)].width = min(max(width + 2, 10), 40)

    file_name = 'weight_table_' + datetime.now().strftime('%Y%m%d_%H%M%S') + '.xlsx'
    response = HttpResponse(content_type='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet')
    response['Content-Disposition'] = 'attachment; filename="' + file_name + '"'
    workbook.save(response)
    return response

def weightTableReturnUrl(request, weight_id):
    '''
    url กลับหน้า weight/table หลังแก้ไขรายการชั่ง
    ใช้ ?next= ที่หน้า weight/table ส่งมากับปุ่มแก้ไข (ตัวกรอง/หน้าเดิม) ถ้าไม่มีหรือไม่ปลอดภัยใช้ weight/table เปล่า
    แล้วเติม edited=<weight_id> ให้หน้า weight/table ไฮไลต์และเลื่อนไปที่รายการนั้น
    '''
    base = reverse('weightTable')
    next_url = request.GET.get('next') or ''
    if not (next_url.startswith(base) and url_has_allowed_host_and_scheme(
            next_url, allowed_hosts={request.get_host()}, require_https=request.is_secure())):
        next_url = base

    parts = urlsplit(next_url)
    query = [(k, v) for k, v in parse_qsl(parts.query, keep_blank_values=True) if k != 'edited']
    query.append(('edited', str(weight_id)))
    return urlunsplit(('', '', parts.path, urlencode(query), ''))

@login_required(login_url='login')
def weightTable(request):
    ''' old บริษัทเดียว
    active = None
    if is_scale(request.user):
        us = UserScale.objects.filter(user = request.user).values_list('scale_id')
        data = Weight.objects.filter(scale_id__in = us).order_by('-date','weight_id')
    elif request.user.is_superuser or is_view_weight(request.user) or is_edit_weight(request.user) or is_account(request.user):
        data = Weight.objects.all().order_by('-date','weight_id')    
    '''

    #active : active คือแท็ปบริษัท active
    try:
        active = request.session['company_code']
        company_in = findCompanyIn(request)
    except:
        return redirect('logout')


    #CPT*เลือกตามบริษัท
    '''
    if is_scale(request.user):
        us = UserScale.objects.filter(user = request.user).values_list('scale_id')
        data = Weight.objects.filter(scale_id__in = us).order_by('-date','weight_id')
    elif request.user.is_superuser or is_view_weight(request.user) or is_edit_weight(request.user) or is_account(request.user):
        data = Weight.objects.filter(bws__company__code__in = company_in).order_by('-date','weight_id')    
    '''
    #ใช้ queryset และตัวกรองชุดเดียวกับ export excel
    myFilter = weightTableFilter(request, company_in)
    data = myFilter.qs

    #สร้าง page
    p = Paginator(data, 10)
    page = request.GET.get('page')

    #กลับมาจากหน้าแก้ไข (?edited=<weight_id>) : ถ้าไม่ได้ระบุหน้า ให้เปิดหน้าที่มีรายการนั้น
    #เรียง -date, weight_id -> รายการที่อยู่ก่อน = วันที่ใหม่กว่า หรือ วันเดียวกันแต่ weight_id น้อยกว่า
    edited_weight = None
    edited_id = request.GET.get('edited')
    if edited_id and edited_id.isdigit():
        edited_weight = data.filter(weight_id=int(edited_id)).first()
        if edited_weight and not page and edited_weight.get('date'):
            before = data.filter(
                Q(date__gt=edited_weight['date']) |
                Q(date=edited_weight['date'], weight_id__lt=edited_weight['weight_id'])
            ).count()
            page = before // p.per_page + 1

    weight = p.get_page(page)

    #ธุรกิจท่าเรือ (biz = 2) แสดงคอลัมน์ทีมและน้ำหนักสุทธิต้นทางเพิ่ม
    is_port_biz = BaseCompany.objects.filter(code = active, biz__id = 2).exists()

    #แผงเที่ยวส่งออกที่กรอกข้อมูลไม่ครบ : โหลดแยกทีหลังผ่าน weightTableIncomplete
    show_incomplete_panel = _weightTableHasExportScope(active)

    context = {'weight':weight,'filter':myFilter, 'weightTable_page':'active', 'is_view_weight' : is_view_weight(request.user), 'is_approve_weight' : is_approve_weight(request.user), 'is_scale' : is_scale(request.user), 'is_account' :is_account(request.user), 'is_port_biz' : is_port_biz, 'show_incomplete_panel' : show_incomplete_panel, 'edited_weight' : edited_weight, active :"active",}
    return render(request, "weight/weightTable.html",context)

@login_required(login_url='login')
def approveWeight(request):
    try:
        active = request.session['company_code']
        company_in = findCompanyIn(request)
    except:
        return redirect('logout')

    # Get distinct weight dates
    data = Weight.objects.filter(
        bws__company__code__in=company_in
    ).values_list('date', flat=True).order_by('-date').distinct()
    
    ap_data = ApproveWeight.objects.filter(company__code = active)

    myFilter = WeightFilter(request.GET, queryset=data)
    data = myFilter.qs

    # Pagination
    p = Paginator(data, 5)
    page = request.GET.get('page')
    weight = p.get_page(page)

    if request.method == 'POST':
        checkbox_data = request.POST.get('checkboxData')
        if checkbox_data:
            checkbox_data = json.loads(checkbox_data)

            # Prepare data
            date_list = [item['date'] for item in checkbox_data]
            approve_map = {item['date']: item['isChecked'] for item in checkbox_data}

            # Fetch existing approvals
            existing_apws = ApproveWeight.objects.filter(
                company__code=active, date__in=date_list
            )
            existing_apws_map = {str(apw.date): apw for apw in existing_apws}

            company = BaseCompany.objects.get(code=active)
            to_create = []
            to_update = []

            for date_str in date_list:
                is_checked = approve_map[date_str]

                if date_str in existing_apws_map:
                    apw = existing_apws_map[date_str]
                    apw.is_approve = is_checked
                    apw.update = datetime.now()
                    to_update.append(apw)
                else:
                    apw = ApproveWeight(
                        company=company,
                        date=date_str,
                        is_approve=is_checked,
                        update=datetime.now()
                    )
                    to_create.append(apw)

            # Create new entries
            if to_create:
                ApproveWeight.objects.bulk_create(to_create)

            # Update existing entries
            if to_update:
                ApproveWeight.objects.bulk_update(to_update, ['is_approve', 'update'])

            # Re-fetch all relevant ApproveWeight entries (now all are saved with pk)
            all_apws = ApproveWeight.objects.filter(
                company__code=active, date__in=date_list
            )
            full_apw_map = {str(apw.date): apw.is_approve for apw in all_apws}

            # Update related Weight.apw foreign keys
            weights = Weight.objects.filter(
                bws__company__code=active, date__in=date_list
            )

            for w in weights:
                is_apw = full_apw_map.get(str(w.date))
                w.is_apw = is_apw

            Weight.objects.bulk_update(weights, ['is_apw'])

        return redirect('weightTable')

    context = {'weight':weight, 'ap_data': ap_data, 'filter':myFilter, 'weightTable_page':'active', active :"active",}
    return render(request, "weight/approveWeight.html",context)

@login_required(login_url='login')
def editWeight(request, mode, weight_id):
    #loade_st = time.time()  # Start loade time

    active = request.session['company_code']
    company = BaseCompany.objects.get(code = active)

    weight_data = get_object_or_404(Weight, pk=weight_id)

    if company.biz.id == 1 and mode == 1: #ธุรกิจเหมือง
        template_name = "weight/editWeightSell.html"
        tmp_form_post = WeightForm(request.POST, request.FILES, instance=weight_data)
        tmp_form = WeightForm(instance=weight_data)
    elif company.biz.id == 1 and mode == 2: #ธุรกิจเหมือง
        template_name = "weight/editWeightStock.html"
        tmp_form_post = WeightStockForm(request.POST, request.FILES, instance=weight_data)
        tmp_form = WeightStockForm(instance=weight_data)
    elif company.biz.id == 2 and (mode == 1 or mode == 4): #ธุรกิจท่าเรือ
        template_name = "weight/editWeightPort.html"
        tmp_form_post = WeightPortForm(request.POST, request.FILES, instance=weight_data)
        tmp_form = WeightPortForm(instance=weight_data)

    #ถ้ารหัสกับชื่อ local และ center ไม่ตรงกันให้เลือกจากชื่อ 03/03/2025
    is_not_match_mill = False
    if weight_data.mill:
        mill = BaseMill.objects.get(mill_id = weight_data.mill.mill_id)
        center_mill = mill.mill_id + mill.mill_name #รหัสและชื่อบนหน้าเว็บ
        local_mill = weight_data.mill.mill_id + weight_data.mill_name #รหัสและชื่อจากตาชั่ง    
        if local_mill != center_mill:
            is_not_match_mill = True

    alert_message = None
    if request.method == 'POST':
        form = tmp_form_post
        if form.is_valid():
            #เก็บน้ำหนักและปลายทางก่อนแก้
            try:
                original_weight = Weight.objects.get(pk=form.instance.pk)
                original_weight_total = original_weight.weight_total
                original_transport = original_weight.transport
                original_weight_site = original_weight.site.base_site_id if original_weight.site else None
                original_weight_cus = original_weight.customer.customer_id if original_weight.customer else None
                original_weight_stone = original_weight.stone_type.base_stone_type_id if original_weight.stone_type else None
                original_do_doc_no = original_weight.do_doc_no
            except Weight.DoesNotExist:
                original_weight_total = None
                original_weight_site = None
                original_weight_cus = None
                original_weight_stone = None
                original_transport = None
                original_do_doc_no = None

            #ยกเลิกการอ้างใบส่งของ (ปุ่ม X หน้า editWeightSell / editWeightPort)
            unlink_do = request.POST.get('unlink_do') == '1' and bool(original_do_doc_no)

            if 'do_doc_no' in form.fields:
                do_doc_no = None if unlink_do else form.cleaned_data.get('do_doc_no')
            else:
                #WeightPortForm ไม่มีช่อง do_doc_no : หน้า editWeightPort ส่งเลขที่ใบส่งของที่เลือกใหม่มาทาง link_do_doc_no
                #ถ้าไม่ได้เลือกใหม่ = None เหมือนเดิม (ไม่ไปยุ่งกับใบส่งของเดิม)
                do_doc_no = None if unlink_do else ((request.POST.get('link_do_doc_no') or '').strip() or None)
            new_transport = form.cleaned_data.get('transport')
            new_transport_name = new_transport.base_transport_name if new_transport else None

            #อ้างอิงใบส่งของใหม่ (ปุ่ม "ดึงใบส่งของ" หน้า editWeightSell) เหมือนเลือก DO ในโปรแกรมตาชั่ง
            link_new_do = bool(do_doc_no) and do_doc_no != original_do_doc_no
            previous_do_key = None
            #ใบส่งของผูกกับเหมืองของรายการชั่ง ไม่ใช่แท็ปบริษัทที่เลือกอยู่
            weight_comp_code = (weight_data.bws.company.code
                                if weight_data.bws and weight_data.bws.company else company.code)
            if link_new_do:
                if not DeliveryOrder.objects.filter(
                    doc_no=do_doc_no,
                    comp_code=weight_comp_code,
                    delivery_date=form.cleaned_data.get('date') or weight_data.date
                ).exists():
                    alert_message = "ไม่พบใบส่งของ " + do_doc_no + " ของวันที่ชั่งนี้"
                else:
                    #จำ DO เดิมไว้ คำนวณยอดใหม่หลังย้ายรายการไป DO ใหม่
                    previous_do_key = WeightDelivery.objects.filter(
                        weight_id=weight_data.weight_id
                    ).values('do_doc_no', 'comp_code', 'delivery_date').first()

            if not alert_message and do_doc_no and (link_new_do or original_transport != new_transport_name or original_weight_total != form.cleaned_data.get('weight_total')):
                weight_id = weight_data.weight_id
                delivery_date = form.cleaned_data.get('date') or weight_data.date
                comp_code = weight_comp_code
                weight_ton = form.cleaned_data.get('weight_total') or weight_data.weight_total
                weight_q = form.cleaned_data.get('q') or weight_data.q
                is_cancel = form.cleaned_data.get('is_cancel') or weight_data.is_cancel
                bws_id = weight_data.bws.id if weight_data.bws else None

                delivery_order = DeliveryOrder.objects.filter(
                    doc_no=do_doc_no,
                    comp_code=comp_code,
                    delivery_date=delivery_date
                ).first()
                unit_name = delivery_order.unit_name if delivery_order else 'ตัน'

                success, error_msg = updateWeightDeliveryAndDeliveryOrder(
                    weight_id=weight_id,
                    new_transport=new_transport,
                    do_doc_no=do_doc_no,
                    delivery_date=delivery_date,
                    comp_code=comp_code,
                    weight_ton=weight_ton,
                    weight_q=weight_q,
                    unit_name=unit_name,
                    bws_id=bws_id,
                    is_cancel=is_cancel
                )

                if not success:
                    alert_message = error_msg
                elif previous_do_key and previous_do_key['do_doc_no'] and (
                    previous_do_key['do_doc_no'] != do_doc_no
                    or str(previous_do_key['delivery_date']) != str(delivery_date)
                    or previous_do_key['comp_code'] != comp_code
                ):
                    #รายการถูกย้ายออกจาก DO เดิม -> คำนวณ DO เดิมใหม่
                    uc_delivery_order({
                        'do_doc_no': previous_do_key['do_doc_no'],
                        'comp_code': previous_do_key['comp_code'],
                        'delivery_date': previous_do_key['delivery_date'],
                    })

            if not alert_message:
                if new_transport and new_transport.base_carry_type:
                    form.instance.carry_type_name = new_transport.base_carry_type.base_carry_type_name

                if unlink_do:
                    form.instance.do_doc_no = None
                elif link_new_do:
                    #หน้า editWeightPort ไม่มีช่อง do_doc_no ในฟอร์ม ต้องตั้งเอง
                    form.instance.do_doc_no = do_doc_no

                # log history เก็บข้อมูลก่อนแก้
                weight_form = form.save()

                weight_history = WeightHistory.objects.filter(weight_id = weight_form.pk).order_by('-update')[0]
                weight_history.user_update = request.user
                weight_history.save()

                #เอารายการนี้ออกจากใบส่งของเดิม: WeightDelivery เป็นยกเลิก แล้วคำนวณยอดคงเหลือของ DO ใหม่
                if unlink_do:
                    updateCancelDeliveryOrder(weight_form.weight_id)

                #เครื่องขาย
                if mode == 1 and company.biz.id == 1:
                    if original_weight_total is not None and original_weight_total != weight_form.weight_total:
                        if weight_form.oil_content:
                            updateGasPrice(weight_form.bws.company.id, weight_form.date)
                            updateOilCostAndSell(weight_form.pk, weight_form.bws.company.id, weight_form.date)

                    if weight_form.customer_id == '09-V-001':
                        updateCancelDeliveryOrder(weight_form.weight_id)

                #เครื่องผลิต
                if mode == 2:#กรณีแก้ไขรายการชั่งผลิต update total StoneEstimateItem ด้วย และ capacity_per_hour
                    if original_weight_total is not None and original_weight_total != weight_form.weight_total or original_weight_site is not None and original_weight_site != weight_form.site.base_site_id:
                        # update new site
                        updatePassScaleEstimate(weight_form.bws.company.id, weight_form.date, weight_form.site.base_site_id)
                        updateProductionCapacity(weight_form.bws.company.id, weight_form.date, weight_form.site.base_site_id)
                        # update old site
                        updatePassScaleEstimate(weight_form.bws.company.id, weight_form.date, original_weight_site)
                        updateProductionCapacity(weight_form.bws.company.id, weight_form.date, original_weight_site)#กรณีแก้ไขรายการชั่งผลิต update total StoneEstimateItem ด้วย และ capacity_per_hour
                        if  weight_form.stone_type:
                            updateProdStockStoneItem(weight_form.bws.company.id, weight_form.date)
                #ธุรกิจเหมือง
                if mode == 1  and company.biz.id == 1:#กรณีแก้ไขรายการชั่งขาย คำนวนราคาใหม่ด้วย
                    if weight_form.stone_type:
                        updateSellStockStoneItem(weight_form.pk)
                #ธุรกิจท่าเรือ
                if (mode == 1 or mode == 4) and company.biz.id == 2:
                    if original_weight_total is not None and original_weight_total != weight_form.weight_total or original_weight_cus is not None and original_weight_cus != weight_form.customer.customer_id or original_weight_stone is not None and original_weight_stone != weight_form.stone_type.base_stone_type_id:
                        updatePortStockStoneItem(weight_form.bws.company.id, weight_form.date, original_weight_cus, original_weight_stone)
                        updatePortStockStoneItem(weight_form.bws.company.id, weight_form.date, weight_form.customer.customer_id, weight_form.stone_type.base_stone_type_id)

                #กลับไปหน้า weight/table (ตัวกรอง/หน้าเดิม) แล้ว focus รายการที่เพิ่งแก้ไข
                return redirect(weightTableReturnUrl(request, weight_form.weight_id))
    else:
        form = tmp_form

    '''
    loade_en = time.time()# End measuring time
    loade_t = int((loade_en - loade_st) * 1000 - 100)
    request.session['loade_page'] = 0 if loade_t < 0 else loade_t# Convert to milliseconds
    '''

    context = {'weightTable_page': 'active', 'form': form, 'weight': weight_data, 'is_edit_weight': is_edit_weight(request.user) , 'is_not_match_mill': is_not_match_mill, active :"active", 'disabledTab' : 'disabled', 'alert_message': alert_message}
    return render(request, template_name, context)


def updateWeightDeliveryAndDeliveryOrder(weight_id, new_transport, do_doc_no, delivery_date, comp_code, weight_ton, weight_q, unit_name, bws_id, is_cancel):
    new_carry_type_name = None
    if new_transport and new_transport.base_carry_type:
        new_carry_type_name = new_transport.base_carry_type.base_carry_type_name

    # Get the DeliveryOrder plan
    delivery_order = DeliveryOrder.objects.filter(
        doc_no=do_doc_no,
        comp_code=comp_code,
        delivery_date=delivery_date
    ).first()

    if delivery_order:
        car_customer = delivery_order.car_customer or 0
        car_company = delivery_order.car_company or 0

        # Calculate counts of OTHER weights
        other_weights = WeightDelivery.objects.filter(
            do_doc_no=do_doc_no,
            comp_code=comp_code,
            delivery_date=delivery_date,
            is_cancel=False
        ).exclude(weight_id=weight_id)

        other_car_customer = other_weights.filter(carry_type_name='รับเอง').count()
        other_car_company = other_weights.filter(carry_type_name='ส่งให้').count()

        if new_carry_type_name == 'รับเอง':
            target_car_customer_rem = car_customer - (other_car_customer + 1)
            if target_car_customer_rem < 0:
                return False, "รถลูกค้ามากกว่าที่ plan ไว้ไม่สามารถแก้ไขข้อมูลได้"
        elif new_carry_type_name == 'ส่งให้':
            target_car_company_rem = car_company - (other_car_company + 1)
            if target_car_company_rem < 0:
                return False, "รถบริษัทมากกว่าที่ plan ไว้ไม่สามารถแก้ไขข้อมูลได้"

        # Update or create WeightDelivery record
        WeightDelivery.objects.update_or_create(
            weight_id=weight_id,
            defaults={
                'delivery_date': delivery_date,
                'comp_code': comp_code,
                'bws': bws_id,
                'do_id': delivery_order.id,
                'do_doc_no': do_doc_no,
                'carry_type_name': new_carry_type_name,
                'weight_ton': weight_ton,
                'weight_q': weight_q,
                'unit_name': unit_name,
                'is_cancel': is_cancel
            }
        )

        # Recalculate DeliveryOrder
        data = {
            'delivery_date': delivery_date,
            'comp_code': comp_code,
            'do_doc_no': do_doc_no,
            'unit_name': unit_name,
            'car_company': delivery_order.car_company,
            'car_customer': delivery_order.car_customer,
            'qty': delivery_order.qty,
            'status': delivery_order.status
        }
        uc_delivery_order(data)

    return True, None


def updateCancelDeliveryOrder(weight_id):
    try:
        w_do = WeightDelivery.objects.get(
            weight_id=weight_id
        )

        # update cancel
        w_do.is_cancel = True
        w_do.save()

        sum_do = WeightDelivery.objects.filter(
            do_doc_no=w_do.do_doc_no,
            comp_code=w_do.comp_code,
            delivery_date=w_do.delivery_date,
            is_cancel=False,
        ).aggregate(
            sum_weight_ton=Sum("weight_ton"),
            sum_weight_q=Sum("weight_q"),

            car_customer=Count(
                'id',
                filter=Q(carry_type_name='รับเอง')
            ),

            car_company=Count(
                'id',
                filter=Q(carry_type_name='ส่งให้')
            )
        )

        qty_tot = 0

        if w_do.unit_name == 'ตัน':
            qty_tot = sum_do['sum_weight_ton'] or 0

        elif w_do.unit_name == 'คิว':
            qty_tot = sum_do['sum_weight_q'] or 0

        do = DeliveryOrder.objects.get(
            doc_no=w_do.do_doc_no,
            comp_code=w_do.comp_code,
            delivery_date=w_do.delivery_date
        )

        do.car_company_rem = do.car_company - (sum_do['car_company'] or 0)
        do.car_customer_rem = do.car_customer - (sum_do['car_customer'] or 0)
        do.qty_tot = qty_tot
        do.car_company_tot = sum_do['car_company'] or 0
        do.car_customer_tot = sum_do['car_customer'] or 0
        do.save()

    except (WeightDelivery.DoesNotExist, DeliveryOrder.DoesNotExist):
        pass

def updateSellStockStoneItem(weight_id):
    tmp_ssn_id = None
    tmp_ss_item_id = None
    weight = Weight.objects.get(weight_id = weight_id)
    company = weight.bws.company
    date = weight.date
    stone = weight.stone_type.base_stone_type_id

    #รวมจำนวนขายทั้งหมด ไม่รวมใช้ภายในและอนุเคาราะห์
    try:
        ss_sell = StockStoneItem.objects.filter(source__id = 3, ssn__stk__company = company, ssn__stk__created = date, ssn__stone = stone).last()
        if ss_sell:
            #ขาย
            sell = Weight.objects.filter(~Q(site = '200PL') & ~Q(site = '300PL'), bws__company = company, bws__weight_type = 1, stone_type = stone, date = date).aggregate(s=Sum("weight_total"))["s"] or Decimal('0.0')
            tmp_ssn_id = ss_sell.ssn.id
            tmp_ss_item_id = ss_sell.id
            ss_sell.quantity = sell #ดึงจำนวนรวมขายมา
            ss_sell.save()
    except StockStoneItem.DoesNotExist:
        pass

    #อนุเคราะห์ (ปลายทาง 300PL)
    if weight.site and weight.site.base_site_id == '300PL':
        try:
            ss_aid = StockStoneItem.objects.filter(source__id = 10, ssn__stk__company = company, ssn__stk__created = date, ssn__stone = stone).last()
            if ss_aid:
                #อนุเคราะห์ (ปลายทาง 300PL)
                aid = Weight.objects.filter(bws__company = company, bws__weight_type = 1, stone_type = stone, date = date, site = '300PL').aggregate(s=Sum("weight_total"))["s"] or Decimal('0.0')
                tmp_ssn_id = ss_aid.ssn.id
                tmp_ss_item_id = ss_aid.id
                ss_aid.quantity = aid #ดึงจำนวนรวมอนุเคราะห์
                ss_aid.save()
        except StockStoneItem.DoesNotExist:
            pass
    
    if tmp_ssn_id:
        #update total stock ของชนิดหินนี้
        ssn = StockStone.objects.get(id = tmp_ssn_id)
        ssn.total = calculateTotalStock(tmp_ssn_id)
        ssn.save()

    if tmp_ss_item_id:
        updateTotalStockInMonth(tmp_ss_item_id)#คำนวนยอดยกมา จากวันก่อนและคำนวน total stock ใหม่

def updatePortStockStoneItem(company, date, cus, stone):
    tmp_pss_id = None
    try:
        psi = PortStockStoneItem.objects.filter(pss__ps__company = company, pss__ps__created = date, cus = cus, pss__stone = stone).last()
        if psi:
            receive = Weight.objects.filter(bws__company = company, bws__weight_type = 1, stone_type = stone, date = date, customer = cus).aggregate(s=Sum("weight_total"))["s"] or Decimal('0.0')
            psi.receive = receive
            psi.total = psi.quoted + receive - (psi.pay + psi.loss + psi.sell_cus + psi.other)
            tmp_pss_id = psi.pss.id
            psi.save()
    except PortStockStoneItem.DoesNotExist:
        pass

    if tmp_pss_id:
        #update total stock ของชนิดหินนี้
        pss = PortStockStone.objects.get(id = tmp_pss_id)
        pss.total = PortStockStoneItem.objects.filter(pss = tmp_pss_id).aggregate(s=Sum("total"))["s"] or Decimal('0.0')
        pss.save()

    if psi:
        updateTotalPortStockInMonth(psi.id)#คำนวนยอดยกมา จากวันก่อนและคำนวน total stock ใหม่

def updateTotalPortStockInMonth(ps_id):
    psi = PortStockStoneItem.objects.select_related('pss__ps__company', 'pss__stone', 'cus').get(id = ps_id)

    if psi.cus_id is None: #ไม่มีลูกค้า ไม่ต้องคำนวนยอดยกมา
        return

    created = psi.pss.ps.created
    last_date = created.replace(day=1) + relativedelta(months=1, days=-1)
    stone = psi.pss.stone.base_stone_type_id
    company = psi.pss.ps.company.id
    cus = psi.cus.customer_id

    all_stone = list(PortStockStoneItem.objects.select_related('pss').filter(pss__ps__created__range=(created, last_date), pss__stone = stone, pss__ps__company = company, cus = cus).order_by('pss__ps__created'))
    old_quot = None
    items_to_update = []
    touched_pss = {} #pss ที่ต้องคำนวน total ใหม่ เก็บไว้ทำทีเดียวตอนจบ กัน query ซ้ำต่อแถว

    for i in all_stone:
        if old_quot is not None:#2
            i.quoted = old_quot
            i.total = old_quot + i.receive - (i.pay + i.loss + i.sell_cus + i.other)
            old_total = i.total
            items_to_update.append(i)
            touched_pss[i.pss_id] = i.pss

        if old_quot is not None:#3
            old_quot = old_total #ดึงรายการ total ของวันหน้ามาเป็นยกมาของอีกวันนึง
        elif i.total is not None:#1
            old_quot = i.total

    if items_to_update:
        PortStockStoneItem.objects.bulk_update(items_to_update, ['quoted', 'total'])

    if touched_pss:
        #update total stock ของชนิดหินนี้ คำนวนรวมทีเดียวแทนการ query ทีละ pss
        totals = PortStockStoneItem.objects.filter(pss_id__in = touched_pss.keys()).values('pss_id').annotate(s = Sum('total'))
        totals_map = {t['pss_id']: t['s'] or Decimal('0.0') for t in totals}
        for pss_id, pss in touched_pss.items():
            pss.total = totals_map.get(pss_id, Decimal('0.0'))
        PortStockStone.objects.bulk_update(touched_pss.values(), ['total'])

#คำนวนยอดยกมา จากวันก่อนและคำนวน total stock ใหม่
def updateTotalPortStockInMonthByDate(previous_day, company):

    stock = PortStock.objects.filter(created = previous_day, company = company).values_list('id', flat=True).first()
    ss_items = PortStockStoneItem.objects.filter(pss__ps = stock)

    for ss in ss_items:
        if ss.cus_id is None: #ไม่มีลูกค้า ไม่ต้องคำนวนยอดยกมา
            continue

        created = ss.pss.ps.created
        last_date = created.replace(day=1) + relativedelta(months=1, days=-1)
        stone = ss.pss.stone.base_stone_type_id
        company = ss.pss.ps.company.id
        cus = ss.cus.customer_id

        all_stone = PortStockStoneItem.objects.filter(pss__ps__created__range=(created, last_date), pss__stone = stone, pss__ps__company = company, cus = cus).order_by('pss__ps__created')
        old_quot = None

        for i in all_stone:
            if old_quot is not None:#2
                i.quoted = old_quot
                i.total = old_quot + i.receive - (i.pay + i.loss + i.sell_cus + i.other)
                old_total = i.total
                i.save()

                #update total stock ของชนิดหินนี้
                pss = PortStockStone.objects.get(id = i.pss.id)
                pss.total = PortStockStoneItem.objects.filter(pss = i.pss.id).aggregate(s=Sum("total"))["s"] or Decimal('0.0')
                pss.save()

            if old_quot is not None:#3
                old_quot = old_total #ดึงรายการ total ของวันหน้ามาเป็นยกมาของอีกวันนึง
            elif i.total is not None:#1
                old_quot = i.total


def updateProdStockStoneItem(company, date):
    #ดึงชนิดหินทั้งหมดใน stock ของวันนั้นที่เป็น source ผลิต
    try:
        ss_prod = StockStoneItem.objects.filter(source__id = 2, ssn__stk__company = company, ssn__stk__created = date)
        if ss_prod:
            for i in ss_prod:
                prod = StoneEstimateItem.objects.filter(se__created = date, stone_type = i.ssn.stone, se__company = company).aggregate(s=Sum("total"))["s"] or Decimal('0.0')
                i.quantity = prod #ดึงจำนวนรวมผลิตมา (estimate)
                i.save()

                if i.ssn.id:
                    #update total stock ของชนิดหินนี้
                    ssn = StockStone.objects.get(id = i.ssn.id)
                    ssn.total = calculateTotalStock(i.ssn.id)
                    ssn.save()
                    
                    updateTotalStockInMonth(i.id)#คำนวนยอดยกมา จากวันก่อนและคำนวน total stock ใหม่
    except StockStoneItem.DoesNotExist:
        pass

#คำนวนยอดยกมา จากวันก่อนและคำนวน total stock ใหม่
def updateTotalStockInMonth(ss_id):
    ss = StockStoneItem.objects.get(id = ss_id)

    created = ss.ssn.stk.created
    last_date = created.replace(day=1) + relativedelta(months=1, days=-1)

    all_stone = StockStoneItem.objects.filter(source__id = 1, ssn__stk__created__range=(created, last_date), ssn__stone = ss.ssn.stone, ssn__stk__company = ss.ssn.stk.company).order_by('ssn__stk__created')
    old_quot = None

    for i in all_stone:
        if old_quot is not None:
            i.quantity = old_quot
            i.save()
            #update total stock ของชนิดหินนี้
            ssn = StockStone.objects.get(id = i.ssn.id)
            ssn.total = calculateTotalStock(i.ssn.id)
            old_total = ssn.total
            ssn.save()

        if old_quot is not None:
            old_quot = old_total #ดึงรายการ total ของวันหน้ามาเป็นยกมาของอีกวันนึง
        elif i.ssn.total is not None:
            old_quot = i.ssn.total

#คำนวนยอดยกมา จากวันก่อนและคำนวน total stock ใหม่
def updateTotalStockInMonthByDate(previous_day, company):

    stock = Stock.objects.filter(created = previous_day, company = company).values_list('id', flat=True).first()
    ss_items = StockStoneItem.objects.filter(ssn__stk = stock)

    for ss in ss_items:
        created = ss.ssn.stk.created
        last_date = created.replace(day=1) + relativedelta(months=1, days=-1)

        all_stone = StockStoneItem.objects.filter(source__id = 1, ssn__stk__created__range=(created, last_date), ssn__stone = ss.ssn.stone, ssn__stk__company = ss.ssn.stk.company).order_by('ssn__stk__created')
        old_quot = None

        for i in all_stone:
            if old_quot is not None:
                i.quantity = old_quot
                i.save()
                #update total stock ของชนิดหินนี้
                ssn = StockStone.objects.get(id = i.ssn.id)
                ssn.total = calculateTotalStock(i.ssn.id)
                old_total = ssn.total
                ssn.save()

            if old_quot is not None:
                old_quot = old_total #ดึงรายการ total ของวันหน้ามาเป็นยกมาของอีกวันนึง
            elif i.ssn.total is not None:
                old_quot = i.ssn.total

def updateGasPrice(company_id, created):
    try:
        gp = GasPrice.objects.filter(created = created, company = company_id)
        sum_oil = Weight.objects.filter(date = created, bws__weight_type = 1, bws__company = company_id, oil_content__gt = 0,).aggregate(s=Sum("oil_content"))["s"] or Decimal('0.0')
        for i in gp:
            #i.total_cost = i.cost * sum_oil เอาราคาทุนน้ำมัน ออกก่อน 13/02/2025
            i.total_sell = i.sell * sum_oil
            i.save()
    except GasPrice.DoesNotExist or Weight.DoesNotExist:
        pass

def updateOilCostAndSell(weight_id, company_id, created):
    try:
        weight = Weight.objects.get(weight_id = weight_id)
        gp = GasPrice.objects.filter(created = created, company = company_id).first()
        if gp:
            #weight.oil_cost = gp.cost * weight.oil_content เอาราคาทุนน้ำมัน ออกก่อน 13/02/2025
            weight.oil_sell = gp.sell * weight.oil_content
            weight.save()
    except GasPrice.DoesNotExist or Weight.DoesNotExist:
        pass

def updateSumEstimateItem(company_id, created, site_id):
    se_item = StoneEstimateItem.objects.filter(se__company = company_id, se__created = created, se__site__base_site_id = site_id)
    for i in se_item:
        i.total = calculateSumEstimateByCompany(created, company_id, site_id, i.stone_type.base_stone_type_id)
        i.save()

def updateProductionCapacity(company_id, date, site_id):
    pd_item = Production.objects.filter(company = company_id, created = date, site = site_id)
    for i in pd_item:
        i.capacity_per_hour = calculatProductionCapacity(company_id, date, i.site, i.line_type)
        i.save()

def searchDataCustomer(request):
    if 'customer_id' in request.GET and 'weight_id' in request.GET:
        customer_id = request.GET.get('customer_id')

        site = BaseCustomerSite.objects.filter(customer = customer_id).values('site__base_site_id','site__base_site_name')
    data = {
        'site_list': list(site),
    }
    return JsonResponse(data)

def searchDataBaesCustomer(request):
    if 'customer_id' in request.GET :
        customer_id = request.GET.get('customer_id')
        try:
            customer = BaseCustomer.objects.get(customer_id = customer_id)
            val = customer.customer_id
        except BaseCustomer.DoesNotExist:
            val = None
    data = {
        'val': val,
    }
    return JsonResponse(data)

def setDataCustomer(request):
    if 'customer_id' in request.GET:
        customer_id = request.GET.get('customer_id')
        qs = BaseCustomer.objects.get(customer_id = customer_id)
        val = qs.customer_id + ":" + qs.customer_name
    data = {
        'val': val,
    }
    return JsonResponse(data)

@login_required(login_url='login')
def searchDeliveryOrderForWeight(request):
    '''
    รายการใบส่งของ (delivery_order) สำหรับปุ่ม "ดึงใบส่งของ" หน้า editWeightSell
    เงื่อนไขเหมือนหน้า TableDeliveryOrder ในโปรแกรมตาชั่ง: เหมืองตัวเอง (comp_code) + วันที่ชั่ง
    status: 0 = ทั้งหมด, 1 = ยังไม่สำเร็จ, 2 = สำเร็จแล้ว, 3 = ยกเลิก
    ชื่อลูกค้า / ชื่อหิน / ชื่อปลายทาง get จาก base table ในระบบ (อ้างอิงด้วยรหัสจากใบส่งของ)
    '''
    status = request.GET.get('status', '1')

    #ใช้เหมืองและวันที่ของรายการชั่งเอง ไม่ใช้แท็ปบริษัทที่เลือกอยู่ (เปิดหน้าแก้ไขจากแท็ปอื่นได้)
    weight_id = request.GET.get('weight_id')
    if weight_id and weight_id.isdigit():
        w = Weight.objects.filter(weight_id=int(weight_id)).values('date', 'bws__company__code').first()
        if not w:
            return JsonResponse({'do_list': []})
        comp_code = w['bws__company__code']
        date = w['date']
    else:
        comp_code = request.session.get('company_code')
        date = request.GET.get('date')

    if not comp_code or not date:
        return JsonResponse({'do_list': [], 'comp_code': comp_code})

    qs = DeliveryOrder.objects.filter(delivery_date=date, comp_code=comp_code)
    if status == '1':
        qs = qs.filter(Q(car_company_rem__gt=0) | Q(car_customer_rem__gt=0), status='open')
    elif status == '2':
        qs = qs.filter(car_company_rem__lte=0, car_customer_rem__lte=0, status='open')
    elif status == '3':
        qs = qs.filter(status='cancel')
    qs = qs.order_by('doc_no')

    do_list = list(qs.values(
        'id', 'doc_no', 'delivery_date', 'car_company', 'car_customer',
        'car_company_tot', 'car_customer_tot', 'car_company_rem', 'car_customer_rem',
        'customer_code', 'customer_name', 'site_id', 'site_name', 'product_code', 'product_name',
        'qty', 'qty_tot', 'unit_name', 'sale_name', 'status', 'note', 'credit_type',
    ))

    # DO ของวันนี้ใน Django ยังไม่มี ลูกค้า/สินค้า/หน้างาน จนกว่า job k2m ตี 3:30 ของวันถัดไปจะเติมให้
    # (ระหว่างวันแถว DO ถูกสร้างจากตาชั่งส่ง WeightDelivery มา มีแค่จำนวนรถ/ยอด)
    # -> เติมจากรายการชั่งที่อ้างใบส่งของนั้นแล้วแทน
    missing_docs = [d['doc_no'] for d in do_list if not d['customer_code'] or not d['product_code']]
    if missing_docs:
        from_weight = {}
        for w in Weight.objects.filter(
            date=date, do_doc_no__in=missing_docs, bws__company__code=comp_code, is_cancel=False
        ).exclude(customer_id='09-V-001').order_by('-weight_id').values(
            'do_doc_no', 'customer_id', 'customer_name', 'stone_type_id', 'stone_type_name', 'site_id', 'site_name'
        ):
            from_weight.setdefault(w['do_doc_no'], w)
        for d in do_list:
            w = from_weight.get(d['doc_no'])
            if not w:
                continue
            if not d['customer_code']:
                d['customer_code'], d['customer_name'] = w['customer_id'], w['customer_name']
            if not d['product_code']:
                d['product_code'], d['product_name'] = w['stone_type_id'], w['stone_type_name']
            if not d['site_id'] and not d['site_name']:
                d['site_id'], d['site_name'] = w['site_id'], w['site_name']

    customer_codes = {(d['customer_code'] or '').strip() for d in do_list}
    stone_codes = {(d['product_code'] or '').strip() for d in do_list}
    site_ids = {(d['site_id'] or '').strip() for d in do_list}
    customer_map = dict(BaseCustomer.objects.filter(customer_id__in=customer_codes).values_list('customer_id', 'customer_name'))
    stone_map = dict(BaseStoneType.objects.filter(base_stone_type_id__in=stone_codes).values_list('base_stone_type_id', 'base_stone_type_name'))
    site_map = dict(BaseSite.objects.filter(base_site_id__in=site_ids).values_list('base_site_id', 'base_site_name'))

    for d in do_list:
        d['customer_code'] = (d['customer_code'] or '').strip()
        d['product_code'] = (d['product_code'] or '').strip()
        d['site_id'] = (d['site_id'] or '').strip()
        d['base_customer_name'] = customer_map.get(d['customer_code'])
        d['base_stone_type_name'] = stone_map.get(d['product_code'])
        d['base_site_name'] = site_map.get(d['site_id'])
        d['qty_rem'] = (d['qty'] or 0) - (d['qty_tot'] or 0)

    return JsonResponse({'do_list': do_list, 'comp_code': comp_code})

def setDataSite(request):
    if 'site_id' in request.GET:
        site_id = request.GET.get('site_id')
        qs = BaseSite.objects.get(base_site_id = site_id)
        val = qs.base_site_id + ":" + qs.base_site_name
    data = {
        'val': val,
    }
    return JsonResponse(data)

def setDataCarryType(request):
    if 'transport_id' in request.GET:
        transport_id = request.GET.get('transport_id')
        qs = BaseTransport.objects.get(base_transport_id = transport_id)
        val = qs.base_carry_type.base_carry_type_name  
    data = {
        'val': val,
    }
    return JsonResponse(data)

def createCustomerId(request):
    if 'job_type_id' in request.GET:
        job_type_id = request.GET.get('job_type_id')
        weight_type_id = request.GET.get('weight_type_id')

        if weight_type_id == '1' and job_type_id:
            missing_customer_id  = generateCodeId('BaseCustomer', 3, 1, job_type_id)
        elif weight_type_id == '2':
            missing_customer_id  = generateCodeId('BaseCustomer', 1, 2, None)
        else:
            missing_customer_id  = None

        val = missing_customer_id
    data = {
        'val': val,
    }
    return JsonResponse(data)

def createCarId(request):
    if 'car_team_id' in request.GET:
        car_team_id = request.GET.get('car_team_id')
        missing_customer_id  = generateCodeId('BaseCar', 3, None, car_team_id)
        val = missing_customer_id
    data = {
        'val': val,
    }
    return JsonResponse(data)

def searchNumCalQ(request):
    if 'stone_type_id' in request.GET:
        stone_type_id = request.GET.get('stone_type_id')
        qs = BaseStoneType.objects.get(base_stone_type_id = stone_type_id)
        val = qs.cal_q
    data = {
        'val': val,
    }
    return JsonResponse(data)

def searchTeamFromCar(request):
    if 'car_registration_name' in request.GET :
        car_registration_name = request.GET.get('car_registration_name')

        team = BaseCar.objects.filter(car_name = car_registration_name).values('base_car_team__car_team_id','base_car_team__car_team_name')
    data = {
        'team_list': list(team),
    }
    return JsonResponse(data)

''' ก่อนมี delivery_order
def autocompalteCustomer(request):
    if 'term' in request.GET:
        term = request.GET.get('term')
        qs = BaseCustomer.objects.filter(Q(customer_id__icontains = term) | Q(customer_name__icontains = term))[:15]
        titles = list()
        for obj in qs:
            titles.append(obj.customer_id +":"+ obj.customer_name)
    return JsonResponse(titles, safe=False)
'''

def autocompalteCustomer(request):
    titles = []

    if 'term' in request.GET:
        term = request.GET.get('term')
        do_doc_no = request.GET.get('do_doc_no')
        old_customer = request.GET.get('old_customer')

        qs = BaseCustomer.objects.all()

        # ถ้ามี do_doc_no
        if do_doc_no:
            qs = qs.filter(
                Q(customer_id='09-V-001') |
                Q(customer_id=old_customer)
            )

        # search term
        qs = qs.filter(
            Q(customer_id__icontains=term) |
            Q(customer_name__icontains=term)
        )[:15]

        for obj in qs:
            titles.append(f"{obj.customer_id}:{obj.customer_name}")

    return JsonResponse(titles, safe=False)


def autocompalteSite(request):
    if 'term' in request.GET:
        term = request.GET.get('term')
        qs = BaseSite.objects.filter(Q(base_site_id__icontains = term) | Q(base_site_name__icontains = term))[:15]
        titles = list()
        for obj in qs:
            titles.append(obj.base_site_id +":"+ obj.base_site_name)
    return JsonResponse(titles, safe=False)

def excelProductionByStone(request, my_q, list_date):
    active = request.session['company_code']
    company_in = findCompanyIn(request)

    comp = BaseCompany.objects.get(code = active)

    if comp.biz.id == 1:
        # Query ข้อมูลขาย
        #ดึงข้อมูลต้นทางกองสต็อค ที่มีในรายการชั่งของบริษัทนี้
        stock_name = Weight.objects.filter(my_q, Q(mill_name__contains='สต็อค') | Q(mill_name__contains='สต๊อก'), ~Q(site = '200PL') & ~Q(site = '300PL'), bws__weight_type = 1, bws__company__code = active).values_list('mill_id').order_by('mill_id').distinct()

        #ดึงข้อมูลต้นทางกองสต็อคและโรงโม่ของบริษัท
        m_comp_id = BaseMill.objects.filter(Q(m_comp__code = active) | Q(mill_id__in = stock_name)).values_list('mill_id').order_by('mill_id')
        data = Weight.objects.filter(my_q, ~Q(site = '200PL') & ~Q(site = '300PL'), mill__in = m_comp_id, bws__weight_type = 1).order_by('date','mill','stone_type').values_list('date','mill_name', 'stone_type_name').annotate(sum_weight_total = Sum('weight_total'))

        # Query ข้อมูลผลิตรวม
        s_comp_id = BaseSite.objects.filter(s_comp__code = active).values_list('base_site_id').order_by('base_site_id')
        data_sum_produc = Weight.objects.filter(my_q, site__in = s_comp_id, bws__weight_type = 2).order_by('date','site').values_list('date','site_name').annotate(sum_weight_total = Sum('weight_total'))
    
    elif comp.biz.id == 2:
        #ดึงข้อมูลต้นทางกองสต็อคและโรงโม่ของบริษัท
        data = Weight.objects.filter(my_q, site__store__in = [2,3], bws__weight_type = 1).order_by('date','site','stone_type').values_list('date','site_name', 'stone_type_name').annotate(sum_weight_total = Sum('weight_total'))

        # Query ข้อมูลรับเข้า
        s_comp_id = Weight.objects.filter(my_q, line_type = "สายยาว").values_list('customer__customer_id').order_by('customer__customer_id').distinct()
        data_sum_produc = Weight.objects.filter(my_q, customer__in = s_comp_id, line_type = "สายยาว", bws__weight_type = 1).order_by('date','customer').values_list('date', 'customer__customer_name').annotate(sum_weight_total=Sum("weight_total"))

    # Create a new workbook and get the active worksheet
    workbook = openpyxl.Workbook()
    worksheet = workbook.active

    if data or data_sum_produc:
        date_style = NamedStyle(name='custom_datetime', number_format='DD/MM/YYYY')
        
        # Create a set of all unique mill and stone values
        mills = set()
        stones = set()
        for item in data:
            mills.add(item[1])
            stones.add(item[2]) 

        mill_col_list = []

        
        # Create a list of colors for each line_type
        mill_colors = [generate_pastel_color() for i  in range(len(mills) + 1)]

        column_index = 2 + len(s_comp_id)
        for mill in mills:
            worksheet.cell(row=1, column=column_index, value=f'ยอดขาย{mill}')
            worksheet.merge_cells(start_row=1, start_column = column_index, end_row=1, end_column=(column_index + len(stones)) -1 )
            
            cell = worksheet.cell(row=1, column=column_index)
            cell.alignment = Alignment(horizontal='center')

            info = {}
            info['mill'] = mill
            info['strat_col'] = column_index
            info['end_col'] = column_index + len(stones)
            mill_col_list.append(info)

            #อัพเดทจำนวน col ตามชนิดหิน
            column_index += len(stones)

        #set color in header in row 1-2
        for row in worksheet.iter_rows(min_row=1, max_row=2):
            # Set the background color for each cell in the column
            for cell in row:
                #cell.border = Border(top=side, bottom=side, left=side, right=side)
                cell.alignment = Alignment(horizontal='center')
                line_index = (cell.column - ( len(s_comp_id) + 2 )) // (len(stones))
                fill_color = mill_colors[line_index % len(mill_colors)]
                fill = PatternFill(start_color=fill_color, fill_type="solid")
                cell.fill = fill

        # Write headers row 2 to the worksheet
        column_index = 2 + len(s_comp_id)
        for mill in mills:
            for stone in stones:
                worksheet.cell(row=2, column=column_index, value=stone).alignment = Alignment(horizontal='center')
                column_index += 1

        # Create a dictionary to store data by date, mill, and stone
        date_data = {}

        # Loop through the data and populate the dictionary  
        for item in data:
            date = item[0]
            mill = item[1]
            stone = item[2]
            value = item[3]

            if date not in date_data:
                date_data[date] = {}

            if mill not in date_data[date]:
                date_data[date][mill] = {}

            date_data[date][mill][stone] = value

        row_index = 3
        for idl, ldate in enumerate(list_date):
            #เขียนวันที่ใน worksheet column 1
            worksheet.cell(row=idl+3, column=1, value=ldate).style = date_style
            worksheet.cell(row=idl+3, column=1).alignment = Alignment(horizontal='center')

            for date, mill_data in date_data.items():
                #เขียน weight total ของแต่ละหินใน worksheet
                if worksheet.cell(row=idl+3, column = 1).value == date:
                    column_index = 2 + len(s_comp_id)
                    for mill in mills:
                        stone_data = mill_data.get(mill, {})
                        for stone in stones:
                            value = stone_data.get(stone, '')
                            worksheet.cell(row=idl+3, column=column_index, value=value).number_format = '#,##0.00'
                            column_index += 1
                    #row_index += 1
            row_index += 1    

        #นำข้อมูลการผลิตมาเรียง
        sorted_queryset = sorted(data_sum_produc, key=lambda x: x[0])

        # Create a dictionary to store the summed values by date and mill_name
        summed_values = {}
        for date, mill_name, value in sorted_queryset:
            key = (date, mill_name)
            summed_values[key] = summed_values.get(key, 0) + float(value)

        mill_produc_list = []

        # Create headers
        headers = ['Date'] + list(set(row[1] for row in sorted_queryset))
        for col_num, header in enumerate(headers, 1):
            cell = worksheet.cell(row=1, column=col_num)
            cell.value =  f'ยอดผลิต{header}' if comp.biz.id == 1 else f'ยอดรับเข้า{header}'
            cell.alignment = Alignment(horizontal='center')
            worksheet.merge_cells(start_row=1, start_column = col_num, end_row=2, end_column=col_num)

            info = {}
            if header != 'Date':
                info['mill'] = header
                info['col'] = col_num
                mill_produc_list.append(info)

        # Fill in the data ยืด วันที่ จาก วันที่ขายทั้งหมด set(row[0] for row in data หากยึด วันที่ตามวันที่ผลิต set(row[0] for row in sorted_queryset
        for row_num, date in enumerate(sorted(set(row for row in list_date)), 2):
            #worksheet.cell(row=row_num, column=4, value=date)
            row_num += 1 
            for col_num, mill_name in enumerate(headers[1:], 2):
                key = (date, mill_name)
                value = summed_values.get(key, '')
                worksheet.cell(row=row_num, column=col_num, value=value).number_format = '#,##0.00'
        

        # Write headers row 1 to the worksheet
        worksheet.cell(row=1, column=1, value='Date')

        worksheet.cell(row=row_index, column=1, value='รวมทั้งสิ้น')
        sum_by_col = Decimal('0.00')
        for col in range(2, column_index):
            for row in range(3, row_index):
                sum_by_col = sum_by_col + Decimal( worksheet.cell(row=row, column=col).value or '0.00' )
            worksheet.cell(row=row_index, column=col, value=sum_by_col).number_format = '#,##0.00'
            worksheet.cell(row=row_index, column=col).font = Font(bold=True)
            sum_by_col = Decimal('0.00')

        '''
        #คิดเป็นเปอร์เซ็น
        worksheet.cell(row=row_index+1, column=1, value="เปอร์เซ็นต์เฉลี่ย")
        for col, produc in zip(mill_col_list, mill_produc_list):
            if col['mill'] == produc['mill']:
                for i in range(col['strat_col'], col['end_col']):
                    sum_produc_val = Decimal(worksheet.cell(row=row_index, column = produc['col']).value or '1.00' )
                    val = Decimal(worksheet.cell(row=row_index, column = i).value or '1.00' )
                    percent = int(val/sum_produc_val * 100)

                    worksheet.cell(row=row_index+1, column=i, value = " " if val == Decimal('1.00') else f'{percent}%').alignment = Alignment(horizontal='right')
                    worksheet.cell(row=row_index+1, column=i).font = Font(color="FF0000")        
        '''

        # Set the column widths
        for column_cells in worksheet.columns:
            max_length = 0
            column = column_cells[2].column_letter
            for cell in column_cells:
                try:
                    if len(str(cell.value)) > max_length:
                        max_length = len(cell.value)
                except:
                    pass
            adjusted_width = (max_length + 2) * 1.2
            worksheet.column_dimensions[column].width = adjusted_width
            worksheet.column_dimensions[column].height = 20

        side = Side(border_style='thin', color='000000')
        set_border(worksheet, side)
        worksheet.freeze_panes = "B3" #freeze
    else:
        worksheet.cell(row = 1, column = 1, value = f'ไม่มีข้อมูลยอดขายตามประเภทหินของเดือนนี้')

    # Save workbook into memory
    output = BytesIO()
    workbook.save(output)
    output.seek(0)

    size = output.getbuffer().nbytes

    # Generator to stream file in chunks
    def file_iterator(buffer, chunk_size=8192):
        while True:
            data = buffer.read(chunk_size)
            if not data:
                break
            yield data

    response = StreamingHttpResponse(
        file_iterator(output),
        content_type="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
    )
    response["Content-Disposition"] = f'attachment; filename="sales_daily_({active}).xlsx"'
    response["Content-Length"] = str(size)
    return response

def exportExcelProductionByStone(request):
    active = request.session['company_code']
    company_in = findCompanyIn(request)

    doc_id = request.GET.get('doc_id') or None
    start_created = request.GET.get('start_created') or None
    end_created = request.GET.get('end_created') or None
    customer_name = request.GET.get('customer_name') or None
    stone_type = request.GET.get('stone_type') or None

    my_q = Q()
    if doc_id is not None:
        my_q &= Q(doc_id__icontains = doc_id)
    if start_created is not None:
        my_q &= Q(date__gte = start_created)
    if end_created is not None:
        my_q &=Q(date__lte = end_created)
    if customer_name is not None :
        my_q &=Q(customer_name__icontains = customer_name)
    if stone_type is not None :
        my_q &=Q(stone_type_name__icontains = stone_type)

    my_q &= Q(bws__company__code__in = company_in)
    my_q &= ~Q(customer_name ='ยกเลิก')
   
    current_date_time = datetime.today()
    previous_date_time = current_date_time - timedelta(days=1)

    startDate = datetime.strptime(start_created or startDateInMonth(previous_date_time.strftime('%Y-%m-%d')), "%Y-%m-%d").date()
    endDate = datetime.strptime(end_created or previous_date_time.strftime('%Y-%m-%d'), "%Y-%m-%d").date()

    #สร้าง list ระหว่าง start_date และ end_date
    list_date = [startDate+timedelta(days=x) for x in range((endDate-startDate).days + 1)]

    response = excelProductionByStone(request, my_q, list_date)
    return response

def exportExcelProductionByStoneInDashboard(request):
    active = request.session['company_code']
    company_in = findCompanyIn(request)

    ''' แบบเก่าดึง รายงานผลิตหิน ตามเดือนนั้นๆ 09/05/2024
    #ดึงรายงานของเดือนนั้นๆ
    current_date_time = datetime.today()
    previous_date_time = current_date_time - timedelta(days=1)

    end_created = previous_date_time.strftime('%Y-%m-%d')
    start_created = startDateInMonth(end_created)
    '''
    end_created = request.session['db_end_date']
    start_created = request.session['db_start_date']

    my_q = Q()
    if start_created is not None:
        my_q &= Q(date__gte = start_created)
    if end_created is not None:
        my_q &=Q(date__lte = end_created)

    my_q &= Q(bws__company__code__in = company_in)
    my_q &= ~Q(customer_name ='ยกเลิก')

    #เปลี่ยนออกเป็น ดึงรายงานของเดือนนั้นๆเท่านั้น
    startDate = datetime.strptime(start_created, "%Y-%m-%d").date()
    endDate = datetime.strptime(end_created, "%Y-%m-%d").date()

    #สร้าง list ระหว่าง start_date และ end_date
    list_date = [startDate+timedelta(days=x) for x in range((endDate-startDate).days + 1)]

    response = excelProductionByStone(request, my_q, list_date)
    return response

def excelProductionByStoneAndMonth(request, my_q, list_date):
    active = request.session['company_code']
    company_in = findCompanyIn(request)

    comp = BaseCompany.objects.get(code = active)

    if comp.biz.id == 1:
        # Query ข้อมูลขาย
        #ดึงข้อมูลต้นทางกองสต็อค ที่มีในรายการชั่งของบริษัทนี้
        stock_name = Weight.objects.filter(my_q, Q(mill_name__contains='สต็อค') | Q(mill_name__contains='สต๊อก'), ~Q(site = '200PL') & ~Q(site = '300PL'), bws__weight_type = 1, bws__company__code = active).values_list('mill_id').order_by('mill_id').distinct()
        
        #ดึงข้อมูลต้นทางกองสต็อคและโรงโม่ของบริษัท
        m_comp_id = BaseMill.objects.filter(Q(m_comp__code = active) | Q(mill_id__in = stock_name)).values_list('mill_id').order_by('mill_id')
        data = Weight.objects.filter(my_q, ~Q(site = '200PL') & ~Q(site = '300PL'), mill__in = m_comp_id, bws__weight_type = 1).annotate(
            month=ExtractMonth('date'),
            year=ExtractYear('date')
        ).values_list('year', 'month', 'mill_name', 'stone_type_name').annotate(
            sum_weight_total=Sum('weight_total')
        ).order_by('year', 'month', 'mill_name', 'stone_type_name')

        # Query ข้อมูลผลิตรวม
        s_comp_id = BaseSite.objects.filter(s_comp__code = active).values_list('base_site_id').order_by('base_site_id')
        data_sum_produc = Weight.objects.filter(my_q, site__in = s_comp_id, bws__weight_type = 2).annotate(
            month=ExtractMonth('date'),
            year=ExtractYear('date')
        ).values_list('year', 'month', 'site_name').annotate(
            sum_weight_total=Sum('weight_total')
        ).order_by('year', 'month', 'site_name')

    elif comp.biz.id == 2:
        # Query ข้อมูลขาย
        #ดึงข้อมูลต้นทางกองสต็อค ที่มีในรายการชั่งของบริษัทนี้
        data = Weight.objects.filter(my_q, site__store__in = [2,3], bws__weight_type = 1).annotate(
            month=ExtractMonth('date'),
            year=ExtractYear('date')
        ).values_list('year', 'month', 'site_name', 'stone_type_name').annotate(
            sum_weight_total=Sum('weight_total')
        ).order_by('year', 'month', 'site_name', 'stone_type_name')

        s_comp_id = Weight.objects.filter(my_q, line_type = "สายยาว").values_list('customer__customer_id').order_by('customer__customer_id').distinct()
        data_sum_produc = Weight.objects.filter(my_q, customer__in = s_comp_id, line_type = "สายยาว", bws__weight_type = 1).annotate(
            month=ExtractMonth('date'),
            year=ExtractYear('date')
        ).values_list('year', 'month', 'customer__customer_name').annotate(
            sum_weight_total=Sum('weight_total')
        ).order_by('year', 'month', 'customer__customer_name')

    # Create a new workbook and get the active worksheet
    workbook = openpyxl.Workbook()
    worksheet = workbook.active

    thai_months = ['', 'ม.ค.', 'ก.พ.', 'มี.ค.', 'เม.ย.', 'พ.ค.', 'มิ.ย.','ก.ค.', 'ส.ค.', 'ก.ย.', 'ต.ค.', 'พ.ย.', 'ธ.ค.']

    if data or data_sum_produc:
        date_style = NamedStyle(name='custom_datetime', number_format='DD/MM/YYYY')
        
        # Create a set of all unique mill and stone values
        mills = set()
        stones = set()
        for item in data:
            mills.add(item[2])
            stones.add(item[3]) 

        mill_col_list = []

        # Create a list of colors for each line_type
        mill_colors = [generate_pastel_color() for i  in range(len(mills) + 1)]

        column_index = 2 + len(s_comp_id)
        for mill in mills:
            worksheet.cell(row=1, column=column_index, value=f'ยอดขาย{mill}')
            worksheet.merge_cells(start_row=1, start_column = column_index, end_row=1, end_column=(column_index + len(stones)) -1 )
            
            cell = worksheet.cell(row=1, column=column_index)
            cell.alignment = Alignment(horizontal='center')

            info = {}
            info['mill'] = mill
            info['strat_col'] = column_index
            info['end_col'] = column_index + len(stones)
            mill_col_list.append(info)

            #อัพเดทจำนวน col ตามชนิดหิน
            column_index += len(stones)

        #set color in header in row 1-2
        for row in worksheet.iter_rows(min_row=1, max_row=2):
            # Set the background color for each cell in the column
            for cell in row:
                #cell.border = Border(top=side, bottom=side, left=side, right=side)
                cell.alignment = Alignment(horizontal='center')
                line_index = (cell.column - (len(s_comp_id) + 2)) // (len(stones))
                fill_color = mill_colors[line_index % len(mill_colors)]
                fill = PatternFill(start_color=fill_color, fill_type="solid")
                cell.fill = fill

        # Write headers row 2 to the worksheet
        column_index = 2 + len(s_comp_id)
        for mill in mills:
            for stone in stones:
                worksheet.cell(row=2, column=column_index, value=stone).alignment = Alignment(horizontal='center')
                column_index += 1

        # Create a dictionary to store data by date, mill, and stone
        date_data = {}

        # Loop through the data and populate the dictionary  
        for item in data:
            date = (item[0], item[1])
            mill = item[2]
            stone = item[3]
            value = item[4]

            if date not in date_data:
                date_data[date] = {}

            if mill not in date_data[date]:
                date_data[date][mill] = {}

            date_data[date][mill][stone] = value

        row_index = 3
        for idl, ldate in enumerate(list_date):
                #เขียนวันที่ใน worksheet column 1
                formatted_date = f"{thai_months[ldate[1]]} {ldate[0]}"
                worksheet.cell(row=idl+3, column=1, value = str(ldate))
                worksheet.cell(row=idl+3, column=1).alignment = Alignment(horizontal='center')

                for date, mill_data in date_data.items():
                    #เขียน weight total ของแต่ละหินใน worksheet
                    if str(worksheet.cell(row=idl+3, column = 1).value) == str(date):
                        column_index = 2 + len(s_comp_id)
                        for mill in mills:
                            stone_data = mill_data.get(mill, {})
                            for stone in stones:
                                value = stone_data.get(stone, '')
                                worksheet.cell(row=idl+3, column=column_index, value=value).number_format = '#,##0.00'
                                column_index += 1
                        #row_index += 1
                worksheet.cell(row=idl+3, column=1, value = formatted_date) #เปลี่ยน วันที่เป็นเดือนไทย
                row_index += 1
 
        #นำข้อมูลการผลิตมาเรียง
        sorted_queryset = sorted(data_sum_produc, key=lambda x: (x[0], x[1]))

        # Create a dictionary to store the summed values by date and mill_name
        summed_values = {}
        for year, month, mill_name, value in sorted_queryset:
            key = ((year, month), mill_name)
            summed_values[key] = summed_values.get(key, 0) + float(value)

        mill_produc_list = []

        # Create headers
        headers = ['Date'] + list(set(row[2] for row in sorted_queryset))
        for col_num, header in enumerate(headers, 1):
            cell = worksheet.cell(row=1, column=col_num)
            cell.value = f'ยอดผลิต{header}'
            cell.alignment = Alignment(horizontal='center')
            worksheet.merge_cells(start_row=1, start_column = col_num, end_row=2, end_column=col_num)

            info = {}
            if header != 'Date':
                info['mill'] = header
                info['col'] = col_num
                mill_produc_list.append(info)


        # Fill in the data ยืด วันที่ จาก วันที่ขายทั้งหมด set(row[0] for row in data หากยึด วันที่ตามวันที่ผลิต set(row[0] for row in sorted_queryset
        for row_num, date in enumerate(sorted(set(row for row in list_date)), 2):
            #worksheet.cell(row=row_num, column=4, value=date)
            row_num += 1 
            for col_num, mill_name in enumerate(headers[1:], 2):
                key = (date, mill_name)
                value = summed_values.get(key, '')
                worksheet.cell(row=row_num, column=col_num, value=value).number_format = '#,##0.00'
        

        # Write headers row 1 to the worksheet
        worksheet.cell(row=1, column=1, value='Date')

        worksheet.cell(row=row_index, column=1, value='รวมทั้งสิ้น')
        sum_by_col = Decimal('0.00')
        for col in range(2, column_index):
            for row in range(3, row_index):
                sum_by_col = sum_by_col + Decimal( worksheet.cell(row=row, column=col).value or '0.00' )
            worksheet.cell(row=row_index, column=col, value=sum_by_col).number_format = '#,##0.00'
            worksheet.cell(row=row_index, column=col).font = Font(bold=True)
            sum_by_col = Decimal('0.00')

        '''
        #คิดเป็นเปอร์เซ็น
        worksheet.cell(row=row_index+1, column=1, value="เปอร์เซ็นต์เฉลี่ย")
        for col, produc in zip(mill_col_list, mill_produc_list):
            if col['mill'] == produc['mill']:
                for i in range(col['strat_col'], col['end_col']):
                    sum_produc_val = Decimal(worksheet.cell(row=row_index, column = produc['col']).value or '1.00' )
                    val = Decimal(worksheet.cell(row=row_index, column = i).value or '1.00' )
                    percent = int(val/sum_produc_val * 100)

                    worksheet.cell(row=row_index+1, column=i, value = " " if val == Decimal('1.00') else f'{percent}%').alignment = Alignment(horizontal='right')
                    worksheet.cell(row=row_index+1, column=i).font = Font(color="FF0000")       
        '''


        # Set the column widths
        for column_cells in worksheet.columns:
            max_length = 0
            column = column_cells[2].column_letter
            for cell in column_cells:
                try:
                    if len(str(cell.value)) > max_length:
                        max_length = len(cell.value)
                except:
                    pass
            adjusted_width = (max_length + 2) * 1.2
            worksheet.column_dimensions[column].width = adjusted_width
            worksheet.column_dimensions[column].height = 20

        side = Side(border_style='thin', color='000000')
        set_border(worksheet, side)
        worksheet.freeze_panes = "B3" #freeze
    else:
        worksheet.cell(row = 1, column = 1, value = f'ไม่มีข้อมูลยอดขายตามประเภทหินของเดือนนี้')

    # Save workbook into memory
    output = BytesIO()
    workbook.save(output)
    output.seek(0)

    size = output.getbuffer().nbytes

    # Generator to stream file in chunks
    def file_iterator(buffer, chunk_size=8192):
        while True:
            data = buffer.read(chunk_size)
            if not data:
                break
            yield data

    response = StreamingHttpResponse(
        file_iterator(output),
        content_type="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
    )
    response["Content-Disposition"] = f'attachment; filename="sales_monthly_({active}).xlsx"'
    response["Content-Length"] = str(size)
    return response

def exportExcelProductionByStoneAndMonthInDashboard(request):
    active = request.session['company_code']
    company_in = findCompanyIn(request)

    #ดึงรายงานของเดือนนั้นๆ
    current_date_time = datetime.today()
    previous_date_time = current_date_time - timedelta(days=1)

    end_created = previous_date_time.strftime('%Y-%m-%d')
    start_created = startDateInMonth(end_created)

    my_q = Q()
    my_q &= Q(bws__company__code__in = company_in)
    my_q &= ~Q(customer_name ='ยกเลิก')

    #ดึงรายงานของปีนั้นๆทั้งหมด
    startDate = datetime.strptime(start_created, "%Y-%m-%d").date()
    endDate = datetime.strptime(end_created, "%Y-%m-%d").date()

    # สร้าง list ระหว่าง start_date และ end_date ในรูปแบบ (year, month)
    list_year_month = [(year, month) for year in range(startDate.year, endDate.year+1) for month in range(1, 13)]

    response = excelProductionByStoneAndMonth(request, my_q, list_year_month)
    return response

def exportExcelProductionByStoneAndMonth(request):
    active = request.session['company_code']
    company_in = findCompanyIn(request)

    doc_id = request.GET.get('doc_id') or None
    start_created = request.GET.get('start_created') or None
    end_created = request.GET.get('end_created') or None
    customer_name = request.GET.get('customer_name') or None
    stone_type = request.GET.get('stone_type') or None

    my_q = Q()
    if doc_id is not None:
        my_q &= Q(doc_id__icontains = doc_id)
    if start_created is not None:
        my_q &= Q(date__gte = start_created)
    if end_created is not None:
        my_q &=Q(date__lte = end_created)
    if customer_name is not None :
        my_q &=Q(customer_name__icontains = customer_name)
    if stone_type is not None :
        my_q &=Q(stone_type_name__icontains = stone_type)

    my_q &= Q(bws__company__code__in = company_in)
    my_q &= ~Q(customer_name ='ยกเลิก')
   
    current_date_time = datetime.today()
    previous_date_time = current_date_time - timedelta(days=1)

    startDate = datetime.strptime(start_created or startDateInMonth(previous_date_time.strftime('%Y-%m-%d')), "%Y-%m-%d").date()
    endDate = datetime.strptime(end_created or previous_date_time.strftime('%Y-%m-%d'), "%Y-%m-%d").date()

    # สร้าง list ระหว่าง start_date และ end_date ในรูปแบบ (year, month)
    list_year_month = [(year, month) for year in range(startDate.year, endDate.year+1) for month in range(1, 13)]

    response = excelProductionByStoneAndMonth(request, my_q, list_year_month)
    return response

@login_required(login_url='login')
def viewProduction(request):
    #active : active คือแท็ปบริษัท active
    try:
        active = request.session['company_code']
        company_in = findCompanyIn(request)
    except:
        return redirect('logout')

    data = Production.objects.filter(company__code__in = company_in).order_by('-created', 'site')

    #กรองข้อมูล
    myFilter = ProductionFilter(request.GET, queryset = data)
    data = myFilter.qs

    #สร้าง page
    p = Paginator(data, 10)
    page = request.GET.get('page')
    product = p.get_page(page)

    context = {'production_page':'active', 'product': product,'filter':myFilter, active :"active",}
    return render(request, "production/viewProduction.html",context)

@login_required(login_url='login')
def summaryProduction(request):
    #active : active คือแท็ปบริษัท active
    active = request.session['company_code']
    company_in = findCompanyIn(request)
    
    ''' แบบเก่าดึง Performance การผลิต ตามเดือนนั้นๆ 09/05/2024
    #ดึงข้อมูลย้อนหลัง 1 วัน
    previous_date_time = date_object - timedelta(days=1)

    end_created = previous_date_time.strftime('%Y-%m-%d')
    start_created = startDateInMonth(end_created)
    '''
    #ดึงข้อมูลวันนี้
    date_object = datetime.today()

    end_created = request.session['db_end_date']
    start_created = request.session['db_start_date']

    start_day = datetime.strptime(start_created, "%Y-%m-%d")
    end_day = datetime.strptime(end_created, "%Y-%m-%d")

    #หาวันสุดท้ายที่คีย์ข้อมูลผลิต
    date_last_pd = Production.objects.filter(company__code__in = company_in, created__range=(start_created, end_created)).values_list('created', flat=True).order_by('-created').first()

    b_site = Production.objects.filter(company__code__in = company_in).values('site').distinct()

    real_pd = Weight.objects.filter(bws__company__code__in = company_in, site__in = b_site, date__range=(start_created, date_last_pd), bws__weight_type = 2).values('site__base_site_id', 'site__base_site_name').order_by('site__base_site_id').annotate(sum_weight = Sum("weight_total"))

    #ดึงเวลาจาก line 1 อย่างเดียว กรณีโรงโม่ 3 มี 2 line จะทำให้เวลา *2
    pd = Production.objects.filter(company__code__in = company_in, created__range=(start_created, date_last_pd), line_type__id = 1).values('site__base_site_id', 'site__base_site_name', 'pd_goal__accumulated_goal').order_by('site__base_site_id').annotate(
        count = Count('site__base_site_id'), count_run = Count('run_time')
        , sum_goal = Sum('goal'), sum_loss = Sum('total_loss_time'), sum_actual = Sum('actual_time'), sum_run = Sum('run_time'), percent_p = ExpressionWrapper(F('sum_run') / F('sum_actual'), output_field= models.DecimalField())
        , sum_uncontrol=Sum(Case(When(uncontrol_time__isnull=True, then=Value(timedelta(0))), default='uncontrol_time', output_field = models.DurationField()))
        , sum_loss_n_un = ExpressionWrapper(F('sum_loss') - F('sum_uncontrol'), output_field= models.DurationField())
        , working_time = ExpressionWrapper(F('sum_actual') - F('sum_uncontrol') , output_field= models.DurationField()), working_time_de = ExpressionWrapper(F('sum_actual') - F('sum_uncontrol') , output_field= models.IntegerField())
        , stone_time = ExpressionWrapper(F('working_time') - F('sum_loss_n_un') , output_field= models.DurationField()), stone_time_de = ExpressionWrapper(F('working_time') - F('sum_loss_n_un') , output_field= models.IntegerField())
        , percent_a = ExpressionWrapper(F('stone_time') / F('working_time') * 100, output_field= models.DecimalField())
        , percent_goal = ExpressionWrapper(F('sum_goal') / F('pd_goal__accumulated_goal') * 100, output_field= models.IntegerField()), loss_weight = ExpressionWrapper(F('pd_goal__accumulated_goal') - F('sum_goal'), output_field= models.FloatField())
        , capacity = ExpressionWrapper(F('sum_goal') / (F('working_time_de')/1000000/3600), output_field= models.DecimalField())
        , percent_loss = ExpressionWrapper(F('sum_loss_n_un') / F('working_time') * 100, output_field= models.DecimalField()))

    # M = เครื่องจักรหลัก, S = เครื่องจักรรอง ไว้แสดงข้อมูลเท่านั้น
    pd_loss_mc = ProductionLossItem.objects.filter(production__company__code__in = company_in, production__created__range=(start_created, date_last_pd), mc_type__kind = 'M').order_by('production__site__base_site_id').values('production__site__base_site_id', 'mc_type').annotate(sum_time = Sum('loss_time'))

    mc_type_time  = ProductionMachineItem.objects.filter(production__company__code__in = company_in, production__created__range=(start_created, date_last_pd)).values('mc_type__id','mc_type__name').distinct()
    pd_mc_time = ProductionMachineItem.objects.filter(production__company__code__in = company_in, production__created__range=(start_created, date_last_pd)).order_by('production__site__base_site_id').values('production__site__base_site_id', 'mc_type__name', 'mc_type').annotate(sum_diff_time = Sum('diff_time'))
    
    mc_loos_type = ProductionLossItem.objects.filter(production__company__code__in = company_in, production__created__range=(start_created, date_last_pd), mc_type__kind = 'S').order_by('mc_type__id').values('mc_type__name', 'loss_type__name').distinct()
    pd_loss_pro = ProductionLossItem.objects.filter(production__company__code__in = company_in, production__created__range=(start_created, date_last_pd), mc_type__kind = 'S').order_by('production__site__base_site_id', 'mc_type__id').values('production__site__base_site_id', 'mc_type__id', 'mc_type__name', 'loss_type__name').annotate(sum_time = Sum('loss_time'))
    mc_type  = BaseMachineType.objects.filter(kind = 'M')

    s_comp_id = BaseSite.objects.filter(s_comp__code = active).values_list('base_site_id').order_by('base_site_id')

    s_target = BaseSite.objects.filter(s_comp__code = active).values('base_site_id', 'target').order_by('base_site_id')
    
    list_ls_name = [[] for _ in range(len(s_comp_id))]
    list_ls_val = [[] for _ in range(len(s_comp_id))]
    list_ls = []

    for i, mill_id in enumerate(s_comp_id):
        list_ls_name[i] = getLossNameByMill(company_in, mill_id, start_created, date_last_pd, 1)
        list_ls_val[i] = getLossNameByMill(company_in, mill_id, start_created, date_last_pd, 2)
        list_ls.append((list_ls_name[i], list_ls_val[i]))

    pd_loss_all = ProductionLossItem.objects.filter(production__company__code__in = company_in, production__created__range=(start_created, date_last_pd)).order_by('production__site__base_site_id').values('production__site__base_site_id', 'mc_type__name').annotate(sum_time = Sum('loss_time'))

    context = {'dashboard_page':'active','pd':pd,
               'pd_loss_mc':pd_loss_mc,
               'mc_type_time': mc_type_time,
               'pd_mc_time': pd_mc_time,
               'pd_loss_pro':pd_loss_pro,
               'date_object':date_object, 'mc_type':mc_type,
               'list_ls': list_ls,
               'pd_loss_all':pd_loss_all,
               'mc_loos_type':mc_loos_type,
               'real_pd':real_pd,
               's_target':s_target,
               'start_day':start_day,
               'end_day': end_day,
               'last_day': date_last_pd,
               active :"active",
    }
    return render(request, "production/summaryProduction.html",context)

def extract_month_year(date):
    return date.strftime("%Y-%m")

@login_required(login_url='login')
def monthlyProduction(request):
    #active : active คือแท็ปบริษัท active
    active = request.session['company_code']
    company_in = findCompanyIn(request)

    end_created = request.session['db_end_date']
    start_created = request.session['db_start_date']

    current_date_time = datetime.strptime(end_created, "%Y-%m-%d")
    last_day = calendar.monthrange(current_date_time.year, current_date_time.month)[1]

    first_day_in_year = f"{current_date_time.year}-01-01"
    last_day_in_month = f"{current_date_time.year}-{current_date_time.month:02d}-{last_day:02d}"

    this_year = current_date_time.year
    current_year = current_date_time.year - 1
    numeric_month = current_date_time.month

    s_comp = BaseSite.objects.filter(s_comp__code = active).values_list('base_site_id', flat=True).order_by('base_site_id')
    s_comp_name = BaseSite.objects.filter(s_comp__code = active).values_list('base_site_name', flat=True).order_by('base_site_name')
    #ดึงข้อมูล 2025 ขึ้นไป
    stone_id = StoneEstimateItem.objects.filter(se__site__in = s_comp, se__created__range=(first_day_in_year, last_day_in_month), percent__gt = 0).values_list('stone_type__base_stone_type_id', flat=True).order_by('stone_type__base_stone_type_id').distinct() #ดึงเฉพาะ stone_id ที่มีการคีย์ percent > 0

    date_data = StoneEstimateItem.objects.filter(se__site__in = s_comp, se__created__range=(first_day_in_year, last_day_in_month), stone_type__in = stone_id
    ).annotate(
        year=ExtractYear('se__created'),
        month=ExtractMonth('se__created'),
    ).values_list('year', 'month', 'se__site__base_site_name', 'stone_type__base_stone_type_name'
    ).annotate(
        sum=Coalesce(Sum('total'), Value(0), output_field=models.DecimalField()),
    ).order_by('se__site', 'se__created', 'stone_type')
    
    aggregated_results = {}
    produc_run_results = {}
    produc_work_results = {}
    produc_capacity_results = {}
    produc_hour_per_day_results = {}

    
    all_month_years = [f"{current_date_time.year}-{str(month).zfill(2)}" for month in range(1, numeric_month + 1)]
    default_month_years = [
        (int(my.split('-')[0]), int(my.split('-')[1])) for my in all_month_years
    ]
    
    all_thai_months = ['ม.ค.', 'ก.พ.', 'มี.ค.', 'เม.ย.', 'พ.ค.', 'มิ.ย.','ก.ค.', 'ส.ค.', 'ก.ย.', 'ต.ค.', 'พ.ย.', 'ธ.ค.']
    thai_months = all_thai_months[:numeric_month]

    for dt in date_data:
        year, month, site_name, stone_type_name, sum_total = dt

        month_year = f"{year}-{str(month).zfill(2)}"

        if site_name not in aggregated_results:
            aggregated_results[site_name] = {}
        if stone_type_name not in aggregated_results[site_name]:
            aggregated_results[site_name][stone_type_name] = {}

        for my in all_month_years:
            if my not in aggregated_results[site_name][stone_type_name]:
                aggregated_results[site_name][stone_type_name][my] = Decimal(0)

        aggregated_results[site_name][stone_type_name][month_year] += sum_total

    ###################### start สรุปข้อมูลผลิต #####################
    product_data = list(
        Production.objects.filter(
            site__in=s_comp,
            created__range=(first_day_in_year, last_day_in_month)
        ).annotate(
            year=ExtractYear('created'),
            month=ExtractMonth('created'),
            working_time=ExpressionWrapper(F('actual_time') - F('total_loss_time'), output_field=models.DurationField()),
            hour_per_day=ExpressionWrapper(F('actual_time') / (F('actual_time') - F('total_loss_time')), output_field=models.DecimalField()),
        ).values_list(
            'year', 'month', 'site__base_site_name'
        ).annotate(
            sum_run=Sum('run_time'),
            sum_total_working_time=Sum('working_time'),
            sum_hour_per_day=Sum('hour_per_day'),
            sum_capacity_per_hour=Sum('capacity_per_hour'),
        )
    )

    #เพิ่ม ข้อมูล default product_data หากไม่มีข้อมูลผลิตของ โรงโม่ ในบริษัทนั้นๆ
    existing_sites = {pd[2] for pd in product_data}
    missing_sites = set(s_comp_name) - existing_sites

    for site in missing_sites:
        for year, month in default_month_years:
            product_data.append((
                year, month, site,
                Decimal(0),      # sum_run
                timedelta(0),    # sum_total_working_time
                Decimal(0),      # sum_hour_per_day
                Decimal(0),      # sum_capacity_per_hour
            ))

    for pd in product_data:
        year, month, site_name, sum_run, sum_total_working_time, sum_hour_per_day, sum_capacity_per_hour  = pd
        month_year = f"{year}-{str(month).zfill(2)}"
        
        update_results(all_month_years, 1, produc_run_results, site_name, month_year, sum_run)
        update_results(all_month_years, 1, produc_work_results, site_name, month_year, sum_total_working_time)
        update_results(all_month_years, 2, produc_capacity_results, site_name, month_year, sum_capacity_per_hour)
        update_results(all_month_years, 2, produc_hour_per_day_results, site_name, month_year, sum_hour_per_day)
        ###################### end สรุปข้อมูลผลิต ####################

    #ดึงข้อมูลปีเก่าก่อนคำนวณ Total เพื่อใช้เติมแถวหิน/โรงโม่ที่มีแต่ปีเก่า
    data_stone_old_year = None
    data_run_old_year = None
    data_work_old_year = None
    data_cap_old_year = None
    data_hpd_old_year = None

    if this_year == 2025:
        data_stone_old_year = strToArrList(active, 'weight')
        data_run_old_year = strToArrList(active, 'prod_run')
        data_work_old_year = strToArrList(active, 'prod_work')
        data_cap_old_year = strToArrList(active, 'prod_cap')
        data_hpd_old_year = strToArrList(active, 'prod_hpd')
    elif this_year > 2025:
        data_stone_old_year = strToArrListOldYear(active, 'weight', s_comp, current_year)
        data_run_old_year = strToArrListOldYear(active, 'prod_run', s_comp, current_year)
        data_work_old_year = strToArrListOldYear(active, 'prod_work', s_comp, current_year)
        data_cap_old_year = strToArrListOldYear(active, 'prod_cap', s_comp, current_year)
        data_hpd_old_year = strToArrListOldYear(active, 'prod_hpd', s_comp, current_year)

    #เติมแถวหิน/โรงโม่ที่มีข้อมูลปีเก่าแต่ปีนี้ยังไม่มี (เดือนเป็น 0 ทั้งหมด)
    #ไม่งั้นค่าปีเก่าถูกซ่อนจากหน้าจอแต่ยังถูกนับรวมใน Total ทำให้บวกมือไม่ลงตัว
    if data_stone_old_year:
        site_name_by_clean = {clean_text(n): n for n in s_comp_name}
        for old_site, old_stones in data_stone_old_year.items():
            if old_site == 'Total':
                continue
            site_name = site_name_by_clean.get(old_site, old_site)
            for stone_name, old_values in old_stones.items():
                if not isinstance(old_values, dict) or old_values.get('A') in (None, '', '-', '0'):
                    continue
                site_data = aggregated_results.setdefault(site_name, {})
                if stone_name not in site_data:
                    site_data[stone_name] = {my: Decimal(0) for my in all_month_years}

    ################ start รวมทุกๆโรงโม่ ############################
    totals = {}  # Initialize a dictionary to hold totals for each stone type
    for site_name, stone_data in aggregated_results.items():
        for stone_type_name, date_data in stone_data.items():
            for created_date, value in date_data.items():
                if stone_type_name not in totals:
                    totals[stone_type_name] = {}
                if created_date not in totals[stone_type_name]:
                    totals[stone_type_name][created_date] = Decimal(0)
                totals[stone_type_name][created_date] += value

    # Add totals to results under a special key like "Total"
    total_values = {}
    for stone_type_name, date_data in totals.items():
        total_values[stone_type_name] = {}
        for created_date, total_value in date_data.items():
            total_values[stone_type_name][created_date] = total_value

    aggregated_results["Total"] = total_values
    ################ end รวมทุกๆโรงโม่ ###############################

    ################ start รวมทุกชนิดหินในเดือนนั้นๆ ####################
    sum_aggregated = {}
    for site_name, site_data in aggregated_results.items():
        for stone_type, stone_type_data in site_data.items():
            for month_year, result in stone_type_data.items():
                if site_name not in sum_aggregated:
                    sum_aggregated[site_name] = {}
                if month_year not in sum_aggregated[site_name]:
                    sum_aggregated[site_name][month_year] = 0
                    
                sum_aggregated[site_name][month_year] += result
    ################ end รวมทุกชนิดหินในเดือนนั้นๆ ######################

    #เติม placeholder ให้ (โรงโม่, ชนิดหิน) ที่มีข้อมูลปีนี้แต่ไม่มีข้อมูลปีเก่า
    #ไม่งั้น template จะไม่สร้าง td ของคอลัมน์ปีเก่า ทำให้ทั้งแถวเลื่อนซ้าย
    if data_stone_old_year:
        for site_name, stone_data in aggregated_results.items():
            old_stone_data = data_stone_old_year.setdefault(site_name, {})
            for stone_type_name in stone_data:
                old_stone_data.setdefault(stone_type_name, {'A': '-', 'B': '-'})

    for old_data in (data_run_old_year, data_work_old_year, data_cap_old_year, data_hpd_old_year):
        if old_data:
            for site_name in aggregated_results:
                if site_name != 'Total':
                    old_data.setdefault(site_name, {'A': '-'})

    context = {
               'aggregated_results':aggregated_results,
               'produc_run_results': produc_run_results,
               'produc_work_results': produc_work_results,
               'produc_capacity_results': produc_capacity_results,
               'produc_hour_per_day_results': produc_hour_per_day_results,
               'sum_aggregated': sum_aggregated,
               'data_stone_old_year': data_stone_old_year,
               'data_run_old_year': data_run_old_year,
               'data_work_old_year': data_work_old_year,
               'data_cap_old_year': data_cap_old_year,
               'data_hpd_old_year': data_hpd_old_year,
               'now_year': current_date_time.year,
               'current_year': current_year,
               'thai_months': thai_months,
                active :"active",
              }
    return render(request, "production/monthlyProduction.html",context)

def strToArrList(active, field):
    try:
        queryset_string = SetWeightOY.objects.filter(comp__code = active).values_list(field)
        data = list(queryset_string[0])
        data_old_year = ast.literal_eval(data[0])
    except IndexError:
        data_old_year = None

    return data_old_year

def strToArrListOldYear(active, field, s_comp, current_year):
    try:
        queryset_string = None
        if field == "weight":
            queryset = StoneEstimateItem.objects.filter(se__company__code = active, se__created__year = current_year
                ).values_list('se__site__base_site_name', 'stone_type__base_stone_type_name'
                ).annotate(
                    A = Coalesce(Sum('total'), Value(0), output_field=models.DecimalField()),
                    B = Coalesce(Sum('id'), Value(0), output_field=models.DecimalField()),
                ).order_by('se__site', 'stone_type')
            queryset_string = transform_queryset(queryset, active)

        else:
            pd_data = Production.objects.filter(company__code=active, site__in=s_comp, created__year = current_year
            ).annotate(
                working_time=ExpressionWrapper(F('actual_time') - F('total_loss_time'), output_field=models.DurationField()),
                hour_per_day=ExpressionWrapper(F('actual_time') / (F('actual_time') - F('total_loss_time')), output_field=models.DecimalField()),
            ).values_list(
                'site__base_site_name'
            ).annotate(
                sum_run=Sum('run_time'),
                sum_total_working_time=Sum('working_time'),
                sum_hour_per_day=Sum('hour_per_day'),
                sum_capacity_per_hour=Sum('capacity_per_hour'),
            )
            if field == "prod_run":
                queryset_string = {
                    name: {
                        'A': f"{td_to_hours(td):,.2f}".replace('.', ':')
                    }
                    for name, td, _, _, _ in pd_data
                }
            elif field == "prod_work":
                queryset_string = {
                    name: {
                        'A': f"{td_to_hours(td):,.2f}".replace('.', ':')
                    }
                    for name, _, td, _, _ in pd_data
                }
            elif field == "prod_cap":
                queryset_string = {
                    name: {
                        'A': f"{td:,.2f}"
                    }
                    for name, _, _, td, _ in pd_data
                }
            elif field == "prod_hpd":
                queryset_string = {
                    name: {
                        'A': f"{td:,.2f}"
                    }
                    for name, _, _, td, _ in pd_data
                }
        data_old_year = queryset_string
    except IndexError:
        data_old_year = None

    return data_old_year

def clean_text(text):
    """ลบช่องว่างซ้อน"""
    return re.sub(r'\s+', ' ', text).strip()

def fmt(n):
    """format ตัวเลขเป็น 1,234"""
    return f"{int(n):,}" if n else '0'

def td_to_hours(td):
    return td.total_seconds() / 3600

def transform_queryset(queryset, active):
    result = defaultdict(dict)
    plant_order = {}# เก็บ id โรงโม่
    total_A = defaultdict(Decimal)
    total_B = defaultdict(Decimal)

    for plant, stone, a, plant_id in queryset:
        num_mount = StoneEstimateItem.objects.filter(
                se__company__code = active, se__created__year = '2025', se__site__base_site_name = plant, stone_type__base_stone_type_name = stone
                ).annotate(month=ExtractMonth('se__created')
                ).values('month'
                ).annotate(total=Count('id')
                ).order_by('month')
        
        plant = clean_text(plant)
        stone = clean_text(stone)

        a = a or Decimal('0')
        plant_id = int(plant_id)

        # เก็บ id โรงโม่ (ใช้เรียง)
        plant_order.setdefault(plant, plant_id)
        # ===== คำนวณค่า B (ปรับสูตรได้) =====
        b = a / Decimal(len(num_mount))

        result[plant][stone] = {
            'A': fmt(a),
            'B': fmt(b),
        }
        #สะสมจากค่าที่ตัดเศษแบบเดียวกับที่แสดง เพื่อให้ Total = ผลบวกของตัวเลขบนหน้าจอ
        total_A[stone] += int(a)
        total_B[stone] += int(b)

    # ===== เรียงโรงโม่ตาม id =====
    sorted_result = OrderedDict(
        sorted(result.items(), key=lambda x: plant_order[x[0]])
    )
    # ===== เพิ่ม Total (อยู่ล่างสุด) =====
    sorted_result['Total'] = {}
    for stone in total_A:
        sorted_result['Total'][stone] = {
            'A': fmt(total_A[stone]),
            'B': fmt(total_B[stone]),
        }
    return sorted_result

def update_results(all_month_years, format,  dictionary, key1, key2, value):
    if value is None:
        value = Decimal(0)

    if key1 not in dictionary:
        dictionary[key1] = {}
    for my in all_month_years:
        if my not in dictionary[key1]:
            if format == 1:
                dictionary[key1][my] = timedelta(hours=0, minutes=0)
            elif format == 2:
                dictionary[key1][my] = Decimal(0)
    dictionary[key1][key2] = value

def getLossNameByMill(company_in, site, start_created, end_created, mode):
    list_loss = []
    pd_loss = ProductionLossItem.objects.filter(production__company__code__in = company_in, production__site = site, production__created__range=(start_created, end_created)).order_by('mc_type').values('production__site__base_site_id', 'mc_type__name').annotate(sum_time = Sum('loss_time'))
    pd_loss_all = ProductionLossItem.objects.filter(production__company__code__in = company_in, production__site = site, production__created__range=(start_created, end_created)).aggregate(s=Sum('loss_time'))["s"]
    for i in pd_loss:
        if mode == 1:
            list_loss.append(i['mc_type__name'])
        elif mode == 2:
            list_loss.append(calculatePersent(i['sum_time'], pd_loss_all))
    return list_loss

def calculatorDiffTime(request, start_time, end_time):
    difference = None
    if start_time is None:
        start_time = timedelta(hours=0, minutes=0) 
    if end_time is None:
        end_time = timedelta(hours=0, minutes=0)
    difference = end_time - start_time
    return difference

def calculatorDiffWorkRealTime(plan, uncontrol, loss):
    difference = None
    if plan is None:
        plan = timedelta(hours=0, minutes=0) 
    if uncontrol is None:
        uncontrol = timedelta(hours=0, minutes=0)
    if loss is None:
        loss = timedelta(hours=0, minutes=0)
    difference = plan - uncontrol - loss
    return difference

def calculatorDiff(request, val1, val2):
    difference = None
    if val1 is None:
        val1 = Decimal('0.0')
    if val2 is None:
        val2 = Decimal('0.0')
    difference = val2 - val1
    return difference

def setDurationTime(request, duration):
    result = None
    if duration is not None:
        if str(duration).startswith('0:'):
            _ , hours, minutes  = map(int, str(duration).split(':'))
        else:
            hours, minutes, _  = map(int, str(duration).split(':'))
        result = timedelta(hours=hours, minutes=minutes)

    return result

def searchProductionGoal(request):
    if 'site_id' in request.GET and 'line_type_id' in request.GET and 'created' in request.GET and 'pd_id' in request.GET and 'company' in request.GET:
        site_id = request.GET.get('site_id')
        line_type_id = request.GET.get('line_type_id')
        created =  request.GET.get('created')
        pd_id =  request.GET.get('pd_id')
        company =  request.GET.get('company')


        date_object = datetime.strptime(created, "%Y-%m-%d")

        #เอาออก line_type__id = line_type_id เพราะโรงโม่เดียวกันใช้เป้าผลิตเท่ากัน
        pd_goal = ProductionGoal.objects.filter(company__code = company, date__year = f'{date_object.year}' , date__month = f'{date_object.month}' , site = site_id).order_by('-id')[:1].values('site', 'line_type', 'date' , 'accumulated_goal', 'id')
        #if pd_id == '' create mode , else edit mode
        if pd_id == '':
            have_production = Production.objects.filter(company__code = company, created = created, site = site_id, line_type__id = line_type_id ).exists()
        else:
            have_production = Production.objects.filter(~Q(id = pd_id), company__code = company, created = created, site = site_id, line_type__id = line_type_id ).exists()
        #ดึงข้อมูล line 1 มาเพื่อไป set default ใน line อื่นๆ
        pd_line1 = Production.objects.filter(company__code = company, created = created, site = site_id, line_type__id = 1).values('plan_start_time', 'plan_end_time')
        
        
    data = {
        'pd_goal_list': list(pd_goal),
        'have_production' :have_production,
        'pd_line1': list(pd_line1),
    }
    
    return JsonResponse(data)

def createProduction(request):
    active = request.session['company_code']
    company = BaseCompany.objects.get(code = active)

    base_loss_type = BaseLossType.objects.all()

    ProductionLossItemFormSet = modelformset_factory(ProductionLossItem, fields=('mc_type', 'loss_type', 'loss_time'), extra=20, widgets={'loss_time': forms.TimeInput(format='%H:%M', attrs={'class':'form-control', 'type': 'time'}),})
    ProductionMachineItemFormSet = modelformset_factory(ProductionMachineItem, fields=('mc_type', 'mile_start', 'mile_end'), extra=10, widgets={})
    if request.method == 'POST':
        pd_goal_form = ProductionGoalForm(request.POST)
        production_form = ProductionForm(request, request.POST or None, initial={'company': company})
        formset = ProductionLossItemFormSet(request.POST, prefix='loss')
        mc_formset = ProductionMachineItemFormSet(request.POST, prefix='machine')
        if production_form.is_valid() and formset.is_valid() and pd_goal_form.is_valid() and mc_formset.is_valid():
            production = production_form.save()

            if pd_goal_form.cleaned_data['pk_goal']:
                pd_goal = ProductionGoal.objects.get(id = pd_goal_form.cleaned_data['pk_goal'])
                pd_goal.accumulated_goal = pd_goal_form.cleaned_data['accumulated_goal']
                pd_goal.company = production.company
                pd_goal.save()
            else:
                pd_goal = ProductionGoal.objects.create(accumulated_goal = pd_goal_form.cleaned_data['accumulated_goal'])
                pd_goal.site = production.site
                pd_goal.line_type = production.line_type
                pd_goal.date = production.created
                pd_goal.company = production.company
                pd_goal.save()

            production.pd_goal = pd_goal

            formset_instances = formset.save(commit=False)
            for form, instance in zip(formset.forms, formset_instances):
                mc_type = form.cleaned_data.get('mc_type')
                loss_type = form.cleaned_data.get('loss_type')
                loss_time = form.cleaned_data.get('loss_time')
                if mc_type and loss_type and loss_time:  # only save if mc_type is filled
                    instance.production = production
                    instance.save()

            mc_formset_instances = mc_formset.save(commit=False)
            for mc_form, mc_instance in zip(mc_formset.forms, mc_formset_instances):
                mc_type = mc_form.cleaned_data.get('mc_type')
                mile_start = mc_form.cleaned_data.get('mile_start')
                mile_end = mc_form.cleaned_data.get('mile_end')
                if mc_type and mile_start and mile_end:  # only save if mc_type is filled
                    mc_instance.production = production
                    mc_instance.save()

            #คำนวนเวลารวมในการสูญเสีย
            total_loss_time = ProductionLossItem.objects.filter(production = production).aggregate(s=Sum("loss_time"))["s"]
            production.total_loss_time = total_loss_time if total_loss_time else timedelta(hours=0, minutes=0)
            #คำนวนเวลารวมในการสูญเสีย uncontrol
            total_uncontrol_time = ProductionLossItem.objects.filter(production = production, mc_type = 7).aggregate(s=Sum("loss_time"))["s"]
            production.uncontrol_time = total_uncontrol_time if total_uncontrol_time else timedelta(hours=0, minutes=0)
            production.save()

            #คำนวน capacity per hour
            production.capacity_per_hour = calculatProductionCapacity(production.company, production.created, production.site, production.line_type)
            production.save()

            return redirect('viewProduction')
    else:
        production_form = ProductionForm(request, initial={'company': company})
        pd_goal_form = ProductionGoalForm(initial={'company': company})
        formset = ProductionLossItemFormSet(queryset=ProductionLossItem.objects.none(), prefix='loss')
        mc_formset = ProductionMachineItemFormSet(queryset=ProductionMachineItem.objects.none() , prefix='machine')

    context = {'production_page':'active', 'pd_goal_form': pd_goal_form, 'form': production_form, 'formset': formset, 'mc_formset': mc_formset, active :"active", 'disabledTab' : 'disabled'}
    return render(request, "production/createProduction.html",context)

def editProduction(request, pd_id):
    active = request.session['company_code']
    company = BaseCompany.objects.get(code = active)

    pd_data = Production.objects.get(id = pd_id)

    #หาบันทึกปฎิบัติการของวันนี้ เพื่อเช็คไม่ให้ save mill และ line ซ้ำกัน
    production_on_day = Production.objects.filter(~Q(id = pd_data.id), created = datetime.today()).values('site', 'line_type', 'created')

    if request.method == "POST":
        formset = ProductionLossItemInlineFormset(request.POST, request.FILES, instance=pd_data)
        mc_formset = ProductionMachineItemInlineFormset(request.POST, request.FILES, instance=pd_data)
        form = ProductionForm(request, request.POST, request.FILES, instance=pd_data)
        pd_goal_form = ProductionGoalForm(request.POST, request.FILES, instance=pd_data.pd_goal)

        if form.is_valid() and formset.is_valid() and pd_goal_form.is_valid() and mc_formset.is_valid():
            # save production
            production = form.save()

            #หา id production Goal ใหม่
            find_pd_goal = ProductionGoal.objects.filter(company__code = company, date__year = f'{production.created.year}', date__month = f'{production.created.month}', site = production.site).last()
            production.pd_goal = find_pd_goal

            # save ProductionLossItem
            instances = formset.save(commit=False)
            for instance in instances:
                instance.save()
            for obj in formset.deleted_objects:
                obj.delete()
            formset.save_m2m()

            # save ProductionMachineItem
            mc_instances = mc_formset.save(commit=False)
            for mc_instance in mc_instances:
                mc_instance.save()
            for mc_obj in mc_formset.deleted_objects:
                mc_obj.delete()
            mc_formset.save_m2m()

            #คำนวนเวลารวมในการสูญเสีย
            total_loss_time = ProductionLossItem.objects.filter(production = production).aggregate(s=Sum("loss_time"))["s"]
            production.total_loss_time = total_loss_time if total_loss_time else timedelta(hours=0, minutes=0)
            #คำนวนเวลารวมในการสูญเสีย uncontrol
            total_uncontrol_time = ProductionLossItem.objects.filter(production = production, mc_type = 7).aggregate(s=Sum("loss_time"))["s"]
            production.uncontrol_time = total_uncontrol_time if total_uncontrol_time else timedelta(hours=0, minutes=0)
            production.save()

            #update เป้าผลิตสะสม production Goal ใหม่
            pd_goal = ProductionGoal.objects.get(id = find_pd_goal.id)
            pd_goal.accumulated_goal = pd_goal_form.cleaned_data['accumulated_goal']
            pd_goal.save()

            updateProductionCapacity(production.company, production.created, production.site)#คำนวน capacity per hour

            return redirect('viewProduction')
    else:
        formset = ProductionLossItemInlineFormset(instance=pd_data)
        mc_formset = ProductionMachineItemInlineFormset(instance=pd_data)
        form = ProductionForm(request, instance=pd_data)
        pd_goal_form = ProductionGoalForm(instance=pd_data.pd_goal)

    context = {'production_page':'active', 'pd_goal_form': pd_goal_form, 'form': form, 'formset': formset, 'mc_formset': mc_formset, 'pd': pd_data, 'production_on_day': production_on_day, active :"active", 'disabledTab' : 'disabled'}
    return render(request, "production/editProduction.html",context)

def calculatProductionCapacity(company_id, date, site_id, line_type_id):
    result = Decimal('0.0')
    data_sum_produc = Weight.objects.filter(bws__company = company_id, site=site_id, date = date, bws__weight_type = 2).aggregate(s=Sum("weight_total"))["s"]
    wk_time = Production.objects.filter(company = company_id, site=site_id, line_type = line_type_id, created = date).annotate(working_time_de = ExpressionWrapper(F('actual_time') - F('total_loss_time') , output_field= models.DecimalField())).aggregate(total_working_time=Sum('working_time_de'))['total_working_time']
    
    if data_sum_produc and wk_time:
        result = data_sum_produc/(wk_time/1000000/3600)
    return result

def removeProduction(request, pd_id):
    pd = Production.objects.get(id = pd_id)

    #ลบ ProductionLossItem ใน Production ด้วย
    items = ProductionLossItem.objects.filter(production = pd)
    items.delete()

    #ลบ ProductionMachineItem ใน Production ด้วย
    mc_items = ProductionMachineItem.objects.filter(production = pd)
    mc_items.delete()
    
    #ลบ Production ทีหลัง
    pd.delete()
    return redirect('viewProduction')

#หาวันแรกของเดือนนี้
def startDateInMonth(day):
    dt = datetime.strptime(f"{day}", '%Y-%m-%d')
    result = dt.replace(day=1).date()
    return f"{result}"

#หาวันสุดท้ายของเดือนนี้
def endDateInMonth(day):
    dt = datetime.strptime(f"{day}", '%Y-%m-%d')
    day = calendar.monthrange(dt.year, dt.month)[1]
    result = dt.replace(day=day).date()
    return f"{result}"

def calculatCapacityPerHour(request, data_sum_produc, wk_time):
    result = Decimal('0.0')
    if data_sum_produc and wk_time:
        result = data_sum_produc/(wk_time/1000000/3600)
    return result

def formatHourMinute(time):
    result = None
    if time:
       #result = (datetime.min + time).strftime("%H:%M") or None
       result = f'{time}'[:-3]
    return result

def _prefetch_site_production_excel_data(site, line_type_ids, created_dates_list, company_in):
    """Bulk-load production, loss, machine, and weight data for one site sheet."""
    zero_td = timedelta(0)
    cache = {
        'production_by_key': {},
        'aggregates_by_key': {},
        'accumulated_goals': {},
        'wk_times': {},
        'loss_by_production': defaultdict(dict),
        'mc_by_production': defaultdict(dict),
        'weight_by_date': {},
        'accumulated_weight': {},
    }
    if not line_type_ids or not created_dates_list:
        return cache

    prods = list(
        Production.objects.filter(
            site=site,
            line_type_id__in=line_type_ids,
            created__in=created_dates_list,
        ).order_by('id')
    )
    groups = defaultdict(list)
    for p in prods:
        groups[(p.created, p.line_type_id)].append(p)

    goals_daily = defaultdict(lambda: defaultdict(lambda: Decimal('0')))
    for key, group in groups.items():
        cache['production_by_key'][key] = group[0]
        sum_loss = sum((p.total_loss_time or zero_td for p in group), zero_td)
        sum_actual = sum((p.actual_time or zero_td for p in group), zero_td)
        sum_uncontrol = sum((p.uncontrol_time or zero_td for p in group), zero_td)
        cache['aggregates_by_key'][key] = {
            'sum_loss_n_un': sum_loss - sum_uncontrol,
            'sum_work_real': sum_actual - sum_loss,
        }
        wk_total = 0
        for p in group:
            if p.actual_time is not None and p.total_loss_time is not None:
                wk_total += int((p.actual_time - p.total_loss_time).total_seconds() * 1000000)
            elif p.actual_time is not None:
                wk_total += int(p.actual_time.total_seconds() * 1000000)
        cache['wk_times'][key] = wk_total or None
        for p in group:
            if p.goal is not None:
                goals_daily[p.line_type_id][p.created] += p.goal

    for lt_id in line_type_ids:
        for cd in created_dates_list:
            month_start = datetime.strptime(startDateInMonth(cd), '%Y-%m-%d').date()
            total = sum(
                g for d, g in goals_daily[lt_id].items()
                if month_start <= d <= cd
            )
            cache['accumulated_goals'][(lt_id, cd)] = total if total else None

    min_date = min(created_dates_list)
    max_date = max(created_dates_list)
    earliest_month = datetime.strptime(startDateInMonth(min_date), '%Y-%m-%d').date()
    # ยอดผลิต (ตัน) sum จากตาชั่งตรง ๆ ไม่ผูกกับ StoneEstimate
    # ถ้าอ่านจาก StoneEstimate.scale วันไหนยังไม่ได้ลงประมาณการหิน ช่องจะว่าง
    # ทั้งที่มีน้ำหนักชั่งจริงอยู่แล้ว (เช่น CTM 15-19/09/2026)
    cache['weight_by_date'] = {
        row['date']: row['s']
        for row in Weight.objects.filter(
            site=site,
            bws__weight_type=2,
            bws__company__code__in=company_in,
            date__gte=earliest_month,
            date__lte=max_date,
        ).values('date').annotate(s=Sum('weight_total'))
    }
    # แต่ถ้าวันไหนยอดรวมใน StoneEstimate (total = topup + other + scale) มากกว่า
    # ยอดจากตาชั่ง ให้ยึดตาม StoneEstimate เพราะมียอดที่ไม่ผ่านตาชั่ง/มาจากโรงโม่อื่นรวมอยู่
    for row in StoneEstimate.objects.filter(
        site=site,
        company__code__in=company_in,
        created__gte=earliest_month,
        created__lte=max_date,
    ).values('created').annotate(s=Sum('total')):
        se_total = row['s']
        if se_total is None:
            continue
        current = cache['weight_by_date'].get(row['created'])
        if current is None or se_total > current:
            cache['weight_by_date'][row['created']] = se_total
    for cd in created_dates_list:
        month_start = datetime.strptime(startDateInMonth(cd), '%Y-%m-%d').date()
        total = sum(
            v for d, v in cache['weight_by_date'].items()
            if month_start <= d <= cd and v is not None
        )
        cache['accumulated_weight'][cd] = total if total else None

    production_ids = [p.id for p in prods]
    if production_ids:
        for row in ProductionLossItem.objects.filter(
            production_id__in=production_ids,
        ).values('production_id', 'mc_type__name', 'loss_type__name').annotate(s=Sum('loss_time')):
            cache['loss_by_production'][row['production_id']][
                (row['mc_type__name'], row['loss_type__name'])
            ] = row['s']
        for m in ProductionMachineItem.objects.filter(
            production_id__in=production_ids,
        ).select_related('mc_type'):
            mc_name = m.mc_type.name if m.mc_type else None
            cache['mc_by_production'][m.production_id][mc_name] = {
                'mile_start': m.mile_start,
                'mile_end': m.mile_end,
                'diff_time': m.diff_time,
            }

    return cache

def excelProductionAndLoss(request, my_q, sc_q):
    active = request.session['company_code']
    company = BaseCompany.objects.get(code = active)
    company_in = findCompanyIn(request)

    pd_sites = Production.objects.filter(my_q).values_list('site', flat=True).distinct()
    sites = BaseSite.objects.filter(base_site_id__in = pd_sites)

    sunday_fill = PatternFill(start_color="f59393", fill_type="solid") #ถ้าเป็นวันอาทิตย์ แถวเป็นสีแดง

    workbook = openpyxl.Workbook()
    if sites:
        for site in sites:
            #ดึงเวลาสูญเสีย
            count_loss_list = list(ProductionLossItem.objects.filter(sc_q, production__site=site).order_by('mc_type__id', 'loss_type__id').values('production__site__base_site_id', 'mc_type__name', 'loss_type__name').annotate(sum_time=Sum('loss_time')))
            #ดึงเวลาเครื่องจักร
            count_mc_list = list(ProductionMachineItem.objects.filter(sc_q, production__site=site).order_by('mc_type__id').values('mc_type__name').distinct())
            count_loss_len = len(count_loss_list)
            count_mc_len = len(count_mc_list)
            block_width = count_loss_len + (count_mc_len * 3) + 17

            sheet = workbook.create_sheet(title=site.base_site_name)

            # Fetch distinct line types for the current mill
            line_type_ids = list(Production.objects.filter(my_q, site=site).values_list('line_type', flat=True).distinct())
            line_type_list = list(BaseLineType.objects.filter(id__in=line_type_ids))

            # Create a list of colors for each line_type
            line_type_colors = [generate_pastel_color() for _ in range(len(line_type_list) + 1)]

            column_index = 2
            for line in line_type_list:
                sheet.cell(row=1, column = column_index, value = line.name)
                sheet.merge_cells(start_row=1, start_column=column_index, end_row=1, end_column=(column_index + block_width) - 1)
                sheet.cell(row=1, column=column_index).alignment = Alignment(horizontal='center')
                column_index += block_width

            headers2 = ['Date']
            for _ in range(len(line_type_list)):
                headers2.extend(['เป้าต่อวัน','เป้าสะสม(ตัน)', 'ชั่วโมงตามแผน', 'ชั่วโมงตามแผน', 'ชั่วโมงทำงาน','ชั่วโมงกำหนดจริง', 'ชั่วโมงกำหนดจริง', 'ชั่วโมงกำหนดจริง', 'ชั่วโมงเดินเครื่อง', 'ชั่วโมงเดินเครื่อง', 'ชั่วโมงเดินเครื่อง'])
                headers2.extend([cl['mc_type__name'] for cl in count_loss_list])
                headers2.extend(['รวมเวลาสูญเสีย','ชั่วโมงการทำงานจริง'])
                headers2.extend([
                    item
                    for cl in count_mc_list
                    for item in [
                        cl['mc_type__name'],
                        cl['mc_type__name'],
                        cl['mc_type__name']
                    ]
                ])
                headers2.extend(['ยอดผลิต (ตัน)','ยอดผลิตสะสม','กำลังการผลิต (ตัน/ชั่วโมง)','หมายเหตุ',])

            sheet.append(headers2)

            merge_cells_num = 0
            headers3 = ['Date']
            for _ in range(len(line_type_list)):
                headers3.extend(['เป้าต่อวัน','เป้าสะสม(ตัน)', '(เริ่ม)', '(สิ้นสุด)', 'ชั่วโมงทำงาน', '(เริ่ม)', '(สิ้นสุด)', 'ชั่วโมงกำหนดจริง', '(เริ่ม)', '(สิ้นสุด)', 'ชั่วโมงเดินเครื่อง'])
                headers3.extend([cl['loss_type__name'] for cl in count_loss_list])
                headers3.extend(['รวมเวลาสูญเสีย','ชั่วโมงการทำงานจริง'])
                headers3.extend([
                    item
                    for cl in count_mc_list
                    for item in [
                        'เลขไมล์เริ่มต้น ' + cl['mc_type__name'],
                        'เลขไมล์สิ้นสุด ' + cl['mc_type__name'],
                        'เวลาเดินเครื่อง ' + cl['mc_type__name']
                    ]
                ])
                headers3.extend(['ยอดผลิต (ตัน)','ยอดผลิตสะสม','กำลังการผลิต (ตัน/ชั่วโมง)','หมายเหตุ',])

                # merge_cells headers เป้าต่อวัน, เป้าสะสม(ตัน),ชั่วโมงทำงาน,ชั่วโมงเดินเครื่อง
                sheet.merge_cells(start_row=2, start_column=2 + merge_cells_num, end_row=3, end_column=2 + merge_cells_num)
                sheet.merge_cells(start_row=2, start_column=3 + merge_cells_num, end_row=3, end_column=3 + merge_cells_num)
                sheet.merge_cells(start_row=2, start_column=6 + merge_cells_num, end_row=3, end_column=6 + merge_cells_num)
                sheet.merge_cells(start_row=2, start_column=9 + merge_cells_num, end_row=3, end_column=9 + merge_cells_num)
                sheet.merge_cells(start_row=2, start_column=12 + merge_cells_num, end_row=3, end_column=12 + merge_cells_num)
                sheet.merge_cells(start_row=2, start_column=4 + merge_cells_num, end_row=2, end_column=5 + merge_cells_num)
                sheet.merge_cells(start_row=2, start_column=7 + merge_cells_num, end_row=2, end_column=8 + merge_cells_num)
                sheet.merge_cells(start_row=2, start_column=10 + merge_cells_num, end_row=2, end_column=11 + merge_cells_num)

                #ช่องหลังจาก loos_item
                sheet.merge_cells(start_row=2, start_column=13 + merge_cells_num + count_loss_len, end_row=3, end_column=13 + merge_cells_num + count_loss_len)
                sheet.merge_cells(start_row=2, start_column=14 + merge_cells_num + count_loss_len, end_row=3, end_column=14 + merge_cells_num + count_loss_len)

                #ช่องหลังจาก loos_item และ mc_item
                sheet.merge_cells(start_row=2, start_column=15 + merge_cells_num + count_loss_len + (count_mc_len * 3), end_row=3, end_column=15 + merge_cells_num + count_loss_len + (count_mc_len * 3))
                sheet.merge_cells(start_row=2, start_column=16 + merge_cells_num + count_loss_len + (count_mc_len * 3), end_row=3, end_column=16 + merge_cells_num + count_loss_len + (count_mc_len * 3))
                sheet.merge_cells(start_row=2, start_column=17 + merge_cells_num + count_loss_len + (count_mc_len * 3), end_row=3, end_column=17 + merge_cells_num + count_loss_len + (count_mc_len * 3))
                sheet.merge_cells(start_row=2, start_column=18 + merge_cells_num + count_loss_len + (count_mc_len * 3), end_row=3, end_column=18 + merge_cells_num + count_loss_len + (count_mc_len * 3))

                merge_cells_num += block_width

            sheet.cell(row=1, column = 1, value = 'วัน/เดือน/ปี')
            sheet.merge_cells(start_row=1, start_column = 1, end_row=3, end_column=1)
            sheet.append(headers3)

            # Fetch distinct 'created' dates for the current mill
            created_dates_list = list(
                Production.objects.filter(my_q, site=site)
                .values_list('created', flat=True)
                .order_by('created')
                .distinct()
            )
            pd_year = (
                datetime.strptime(str(created_dates_list[0]), '%Y-%m-%d').year
                if created_dates_list else datetime.today().year
            )
            site_cache = _prefetch_site_production_excel_data(site, line_type_ids, created_dates_list, company_in)

            for created_date in created_dates_list:
                row = [created_date]
                row_sum = ['']
                row_persent_loss = ['']
                row_persent_accumulated_produc = ['']
                sum_capacity_per_hour = Decimal('0.0')

                data_sum_produc = site_cache['weight_by_date'].get(created_date)
                accumulated_produc = site_cache['accumulated_weight'].get(created_date)

                for line in line_type_list:
                    prod_key = (created_date, line.id)
                    production = site_cache['production_by_key'].get(prod_key)
                    aggregates = site_cache['aggregates_by_key'].get(prod_key, {})
                    accumulated_goal = site_cache['accumulated_goals'].get((line.id, created_date))
                    wk_time = site_cache['wk_times'].get(prod_key)

                    capacity_per_hour = (
                        production.capacity_per_hour
                        if pd_year > 2024 and production is not None
                        else calculatCapacityPerHour(request, data_sum_produc, wk_time)
                    )

                    if production:
                        row.extend([
                            production.goal,
                            accumulated_goal,
                            formatHourMinute(production.plan_start_time),
                            formatHourMinute(production.plan_end_time),
                            formatHourMinute(production.plan_time),
                            formatHourMinute(production.actual_start_time),
                            formatHourMinute(production.actual_end_time),
                            formatHourMinute(production.actual_time),
                            formatHourMinute(production.run_start_time) if production.run_start_time else production.mile_run_start_time,
                            formatHourMinute(production.run_end_time) if production.run_end_time else production.mile_run_end_time,
                            formatHourMinute(production.run_time),
                        ])
                    else:
                        row.extend(['' for _ in range(17)])

                    if count_loss_list:
                        loss_map = site_cache['loss_by_production'].get(production.id, {}) if production else {}
                        for cl in count_loss_list:
                            lss = loss_map.get((cl['mc_type__name'], cl['loss_type__name']))
                            row.extend([formatHourMinute(lss) if lss else '-'])
                    else:
                        row.extend(['-'] * count_loss_len)

                    if production:
                        row.extend([
                            formatHourMinute(aggregates.get('sum_loss_n_un')),
                            formatHourMinute(aggregates.get('sum_work_real')),
                        ])

                    if count_mc_list:
                        mc_map = site_cache['mc_by_production'].get(production.id, {}) if production else {}
                        for cl in count_mc_list:
                            mcc = mc_map.get(cl['mc_type__name'])
                            if mcc:
                                row.extend([mcc['mile_start'], mcc['mile_end'], formatHourMinute(mcc['diff_time'])])
                            else:
                                row.extend(['-', '-', '-'])
                    else:
                        row.extend(['-'] * (count_mc_len * 3))

                    if production:
                        row.extend([data_sum_produc, accumulated_produc, capacity_per_hour, production.note])
                        sum_capacity_per_hour += capacity_per_hour or Decimal('0.0')

                sheet.append(row)

                #ถ้าเป็นวันอาทิตย์ แถวเป็นสีแดง
                if created_date.weekday() == 6:  #วันอาทิตย์
                    for cell in sheet[sheet.max_row]:
                        cell.fill = sunday_fill

            if created_dates_list:
                sheet.append(row_sum)
                sheet.append(row_persent_accumulated_produc)
                sheet.append(row_persent_loss)
                # 2) ล่างสุดตัวหนังสือสีแดง sum ทั้งหมด sheet.cell(row = len(created_dates) + 4, column = 1, value = f'จำนวนวันทำงาน' )        

            # Set column width and border for all columns
            thin_border = Border(
                left=Side(style='thin'), right=Side(style='thin'),
                top=Side(style='thin'), bottom=Side(style='thin'),
            )
            center_align = Alignment(horizontal='center')
            blue_font = Font(color="0000FF")
            red_font = Font(color="FF0000")
            max_row = sheet.max_row
            max_col = sheet.max_column
            red_row_threshold = max_row - 3
            blue_columns = set()
            if line_type_ids:
                blue_columns.add(count_loss_len + 14)
            if len(line_type_ids) > 1:
                blue_columns.add((count_loss_len * 2) + (count_mc_len * 3) + 31)
            if len(line_type_ids) > 2:
                blue_columns.add((count_loss_len * 3) + ((count_mc_len * 3) * 2) + 48)

            col_max_lengths = [0] * max_col
            width_sample_end = min(max_row, 50)
            for data_row in sheet.iter_rows(min_row=1, max_row=width_sample_end, min_col=1, max_col=max_col):
                for cell in data_row:
                    if cell.value is not None:
                        col_max_lengths[cell.column - 1] = max(
                            col_max_lengths[cell.column - 1],
                            len(str(cell.value)),
                        )
            for col_idx, max_length in enumerate(col_max_lengths, start=1):
                sheet.column_dimensions[get_column_letter(col_idx)].width = (max_length + 2) * 1.2

            for data_row in sheet.iter_rows(min_row=1, max_row=max_row, min_col=1, max_col=max_col):
                for cell in data_row:
                    cell.alignment = center_align
                    if cell.column in blue_columns:
                        cell.font = blue_font
                    if cell.row > red_row_threshold:
                        cell.font = red_font
                    else:
                        cell.border = thin_border

            column_index = 2
            for line_index, _line in enumerate(line_type_ids):
                fill = PatternFill(
                    start_color=line_type_colors[line_index % len(line_type_colors)],
                    fill_type="solid",
                )
                sheet.cell(row=1, column=column_index).fill = fill
                column_index += block_width

            for header_row in sheet.iter_rows(min_row=1, max_row=3, min_col=1, max_col=max_col):
                for cell in header_row:
                    cell.border = thin_border
                    cell.alignment = center_align
                    line_index = (cell.column - 2) // block_width
                    fill_color = line_type_colors[line_index % len(line_type_colors)]
                    cell.fill = PatternFill(start_color=fill_color, fill_type="solid")

            #1) merge_cells loos header mc_type
            num_loss = 0
            for col_index in range(12, sheet.max_column):
                if sheet.cell(row=2, column=col_index).value == sheet.cell(row=2, column=col_index + 1).value:
                    num_loss += 1
                else:
                    sheet.merge_cells(start_row=2, start_column=col_index - num_loss, end_row=2, end_column=col_index)
                    num_loss = 0
            
            sheet.freeze_panes = "B4" #freeze

        workbook.remove(workbook['Sheet'])
    else:
        worksheet = workbook.active
        worksheet.cell(row = 1, column = 1, value = f'ไม่มีข้อมูลบันทึกปฎิบัติการโรงโม่ดือนนี้')

    # Save workbook into memory
    output = BytesIO()
    workbook.save(output)
    output.seek(0)

    size = output.getbuffer().nbytes

    # Generator to stream file in chunks
    def file_iterator(buffer, chunk_size=8192):
        while True:
            data = buffer.read(chunk_size)
            if not data:
                break
            yield data

    response = StreamingHttpResponse(
        file_iterator(output),
        content_type="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
    )
    response["Content-Disposition"] = f'attachment; filename="production_record_({active}).xlsx"'
    response["Content-Length"] = str(size)
    return response

def exportExcelProductionAndLoss(request):
    active = request.session['company_code']
    company_in = findCompanyIn(request)

    start_created = request.GET.get('start_created') or None
    end_created = request.GET.get('end_created') or None
    site = request.GET.get('site') or None

    date_object = datetime.today()
    previous_date_time = date_object - timedelta(days=1)

    if end_created is None:
        end_created = previous_date_time.strftime('%Y-%m-%d')
    if start_created is None:
        start_created = startDateInMonth(end_created)

    my_q = Q()
    if start_created is not None:
        my_q &= Q(created__gte = start_created)
    if end_created is not None:
        my_q &=Q(created__lte = end_created)
    if site is not None:
        my_q &=Q(site = site)
    my_q &=Q(company__code__in = company_in)

    sc_q = Q()
    if start_created is not None:
        sc_q &= Q(production__created__gte = start_created)
    if end_created is not None:
        sc_q &=Q(production__created__lte = end_created)
    sc_q &=Q(production__company__code__in = company_in)
    
    response = excelProductionAndLoss(request, my_q, sc_q)
    return response

def exportExcelProductionAndLossDashboard(request):
    active = request.session['company_code']
    company_in = findCompanyIn(request)

    '''แบบเก่าดึง บันทึกปฏิบัติการงานโรงโม่ ตามเดือนนั้นๆ 09/05/2024
    #ดึงรายงานของเดือนนั้นๆ
    current_date_time = datetime.today()
    previous_date_time = current_date_time - timedelta(days=1)


    end_created = previous_date_time.strftime('%Y-%m-%d')
    start_created = startDateInMonth(end_created)
    '''
    end_created = request.session['db_end_date']
    start_created = request.session['db_start_date']

    my_q = Q()
    if start_created is not None:
        my_q &= Q(created__gte = start_created)
    if end_created is not None:
        my_q &=Q(created__lte = end_created)
    my_q &=Q(company__code__in = company_in)

    sc_q = Q()
    if start_created is not None:
        sc_q &= Q(production__created__gte = start_created)
    if end_created is not None:
        sc_q &=Q(production__created__lte = end_created)
    sc_q &=Q(production__company__code__in = company_in)
    
    response = excelProductionAndLoss(request, my_q, sc_q)
    return response

@login_required(login_url='login')
def viewStoneEstimate(request):
    try:
        active = request.session['company_code']
        company_in = findCompanyIn(request)
    except:
        return redirect('logout')

    data = StoneEstimate.objects.filter(company__code__in = company_in).order_by('-created', 'site')

    #กรองข้อมูล
    myFilter = StoneEstimateFilter(request.GET, queryset = data)
    data = myFilter.qs

    #สร้าง page
    p = Paginator(data, 10)
    page = request.GET.get('page')
    stone_estimate = p.get_page(page)

    context = {'stone_estimate_page':'active', 'stone_estimate': stone_estimate,'filter':myFilter, active :"active",}
    return render(request, "stoneEstimate/viewStoneEstimate.html",context)

def calculateSumEstimateByCompany(created, company, site_id, stone_type_id):
    w = Decimal('0.0')
    se_item = StoneEstimateItem.objects.filter(se__company = company, se__created = created, se__site__base_site_id = site_id, stone_type = stone_type_id).values('se__created','percent')
    for i in se_item:
        crush = Weight.objects.filter(bws__company = company, site = site_id, bws__weight_type = 2 , date = i['se__created']).aggregate(s = Sum("weight_total"))["s"] or Decimal('0.0')
        w += calculateEstimate(i['percent'], crush)
    return w

def createStoneEstimate(request):
    active = request.session['company_code']
    company = BaseCompany.objects.get(code = active)

    site_qs = BaseSite.objects.filter(weight_type = 2, s_comp__code = active)
    SITE_CHOICES = [('', '---------')] + [(str(site.base_site_id), site.base_site_name) for site in site_qs]
    ND_SITE_CHOICES = [('', '---------')] + [(str(site.base_site_id), site.base_site_name) for site in site_qs]

    #โชว์เฉพาะชนิดหินที่เคยคีย์ percent > 0 ของบริษัทนี้ ถ้ายังไม่เคยคีย์เลย ให้ show ชนิดหินที่ is_stone_estimate ทั้งหมดแทน
    keyed_stone_type_ids = StoneEstimateItem.objects.filter(
        se__company__code = active, percent__isnull = False, percent__gt = 0
    ).values_list('stone_type_id', flat=True).distinct()
    if keyed_stone_type_ids:
        base_stone_type = BaseStoneType.objects.filter(is_stone_estimate = True, base_stone_type_id__in = keyed_stone_type_ids)
    else:
        base_stone_type = BaseStoneType.objects.filter(is_stone_estimate = True)
    num_rows = len(base_stone_type) or 1
    StoneEstimateItemFormSet = modelformset_factory(StoneEstimateItem, form=StoneEstimateItemForm, fields=('stone_type', 'percent', 'qty', 'site_id', 'qty_site', 'nd_site_id', 'nd_qty_site', 'total'), extra=num_rows,
        widgets={
        'site_id': Select(choices=SITE_CHOICES),
        'nd_site_id': Select(choices=ND_SITE_CHOICES)
    })

    if request.method == 'POST':
        se_form = StoneEstimateForm(request, request.POST)
        formset = StoneEstimateItemFormSet(request.POST, form_kwargs={'company_code': active})
        if se_form.is_valid() and formset.is_valid():
            se = se_form.save()

            formset_instances = formset.save(commit=False)
            for instance in formset_instances:
                instance.se = se
                instance.save()

            updatePassOtherEstimate(se.company.id, se.created)
            updateProdStockStoneItem(se.company.id, se.created)#คำนวณ stock
            return redirect('viewStoneEstimate')
    else:
        initial_data = [{'qty_site': 0.0, 'nd_qty_site': 0.0} for _ in range(num_rows)]

        se_form = StoneEstimateForm(request, initial={'company': company})
        formset = StoneEstimateItemFormSet(queryset=StoneEstimateItem.objects.none(), initial=initial_data, form_kwargs={'company_code': active})

    context = {'stone_estimate_page':'active', 'se_form': se_form, 'formset' : formset, 'base_stone_type': base_stone_type, active :"active", 'disabledTab' : 'disabled'}
    return render(request, "stoneEstimate/createStoneEstimate.html",context)

def editStoneEstimate(request, se_id):
    active = request.session['company_code']
    company = BaseCompany.objects.get(code = active)

    se_data = StoneEstimate.objects.get(id = se_id)
    original_site = se_data.site.base_site_id

    estimate = get_object_or_404(StoneEstimate, pk=se_id)
    FormsetClass = StoneEstimateItemInlineFormset

    #โชว์เฉพาะรายการชนิดหินที่เคยคีย์ percent > 0 ของบริษัทนี้ ถ้ายังไม่เคยคีย์เลย ให้ show ทุกรายการของ estimate นี้แทน
    keyed_stone_type_ids = list(StoneEstimateItem.objects.filter(
        se__company__code = active, percent__isnull = False, percent__gt = 0
    ).values_list('stone_type_id', flat=True).distinct())
    if keyed_stone_type_ids:
        item_qs = StoneEstimateItem.objects.filter(se=estimate, stone_type_id__in=keyed_stone_type_ids)
    else:
        item_qs = StoneEstimateItem.objects.filter(se=estimate)

    #กันกรณีมีรายการชนิดหินซ้ำกันในรายการเดียวกัน (ข้อมูลเก่า) ให้เหลือแค่แถวเดียวต่อชนิดหิน (เลือกแถวที่ percent มากที่สุด)
    best_item_by_type = {}
    for item in item_qs.order_by('id'):
        current_best = best_item_by_type.get(item.stone_type_id)
        if current_best is None or (item.percent or 0) > (current_best.percent or 0):
            best_item_by_type[item.stone_type_id] = item
    item_qs = StoneEstimateItem.objects.filter(pk__in=[i.pk for i in best_item_by_type.values()])

    if request.method == "POST":
        formset = FormsetClass(request.POST, instance=estimate, queryset=item_qs, form_kwargs={'company_code': request.session['company_code']})
        se_form = StoneEstimateForm(request, request.POST, request.FILES, instance=estimate)

        if se_form.is_valid() and formset.is_valid():
            se = se_form.save(commit=False)
            se.save()

            # Save related items
            instances = formset.save(commit=False)
            for instance in instances:
                if instance.stone_type:
                    instance.save()

            for obj in formset.deleted_objects:
                obj.delete()
            formset.save_m2m()

            updatePassOtherEstimate(se.company.id, se.created)
            updateProdStockStoneItem(se.company.id, se.created)

            return redirect('viewStoneEstimate')
    else:
        formset = FormsetClass(instance=estimate, queryset=item_qs, form_kwargs={'company_code': request.session['company_code']})
        se_form = StoneEstimateForm(request, instance=se_data)

    context = {'stone_estimate_page':'active', 'se_form': se_form, 'formset' : formset,'se': se_data, active :"active", 'disabledTab' : 'disabled'}
    return render(request, "stoneEstimate/editStoneEstimate.html",context)

def removeStoneEstimate(request, se_id):
    se = StoneEstimate.objects.get(id = se_id)
    tmp_company = se.company.id
    tmp_created = se.created
    tmp_site = se.site.base_site_id
    #ลบ StoneEstimateItem ใน StoneEstimate ด้วย
    items = StoneEstimateItem.objects.filter(se = se)
    items.delete()
    #ลบ StoneEstimate ทีหลัง
    se.delete()

    updateSumEstimateItem(tmp_company, tmp_created, tmp_site)#กรณีแก้ไข update total StoneEstimateItem
    updateProdStockStoneItem(tmp_company, tmp_created)#คำนวณ stock
    
    return redirect('viewStoneEstimate')

#update Estimate จากตาชั่ง
def updatePassScaleEstimate(company, created, site):
    try:
        sum_weight = Weight.objects.filter(date = created, bws__weight_type = 2, bws__company = company, site__base_site_id = site).aggregate(s=Sum("weight_total"))["s"] or Decimal('0.0')
        es = StoneEstimate.objects.filter(site = site, created = created, company = company).first()
        if es:
            es.scale = sum_weight
            es.total = es.topup + es.other + es.scale
            es.save()
            updateEstimate(company, site, created)
    except StoneEstimate.DoesNotExist:
        pass

#update Estimate จากโรงโม่อื่น
def updatePassOtherEstimate(company, created):
    all_site =  StoneEstimateItem.objects.filter(se__company = company, se__created = created, site_id__isnull = False).values('site_id').distinct()
    for i in all_site:
        try:
            #ดึงข้อมูล qty ทั้งหมด
            sum_qty_site = StoneEstimateItem.objects.filter(site_id = i['site_id'], se__created = created, se__company = company).aggregate(s=Sum("qty_site"))["s"] or Decimal('0.0')
            sum_nd_qty_site = StoneEstimateItem.objects.filter(nd_site_id = i['site_id'], se__created = created, se__company = company).aggregate(s=Sum("nd_qty_site"))["s"] or Decimal('0.0')
            sum_all = sum_qty_site + sum_nd_qty_site

            #ดึงน้ำหนักจากตาชั่งผลิตทั้งหมด
            sum_weight = Weight.objects.filter(date = created, bws__weight_type = 2, bws__company = company, site__base_site_id = i['site_id']).aggregate(s=Sum("weight_total"))["s"] or Decimal('0.0')
            
            es = StoneEstimate.objects.filter(site = i['site_id'], created = created, company = company).first()
            if es:
                es.other = sum_all
                es.scale = sum_weight
                es.total = es.topup + es.other + es.scale
                es.save()
                updateEstimate(company, i['site_id'], created)
        except StoneEstimate.DoesNotExist:
            pass

    nd_all_site =  StoneEstimateItem.objects.filter(se__company = company, se__created = created, nd_site_id__isnull = False).values('nd_site_id').distinct()
    for i in nd_all_site:
        try:
            #ดึงข้อมูล qty ทั้งหมด
            sum_qty_site = StoneEstimateItem.objects.filter(site_id = i['nd_site_id'], se__created = created, se__company = company).aggregate(s=Sum("qty_site"))["s"] or Decimal('0.0')
            sum_nd_qty_site = StoneEstimateItem.objects.filter(nd_site_id = i['nd_site_id'], se__created = created, se__company = company).aggregate(s=Sum("nd_qty_site"))["s"] or Decimal('0.0')
            sum_all = sum_qty_site + sum_nd_qty_site

            #ดึงน้ำหนักจากตาชั่งผลิตทั้งหมด
            sum_weight = Weight.objects.filter(date = created, bws__weight_type = 2, bws__company = company, site__base_site_id = i['nd_site_id']).aggregate(s=Sum("weight_total"))["s"] or Decimal('0.0')

            es = StoneEstimate.objects.filter(site = i['nd_site_id'], created = created, company = company).first()
            if es:
                es.other = sum_all
                es.scale = sum_weight
                es.total = es.topup + es.other + es.scale
                es.save()
                updateEstimate(company, i['nd_site_id'], created)
        except StoneEstimate.DoesNotExist:
            pass

#คำนวน total จาก percent -> qty , qty_site
def updateEstimate(company, site, created):
    all_total = StoneEstimate.objects.filter(
        company=company, created=created, site=site
    ).values_list('total', flat=True).first()
        
    se_item = StoneEstimateItem.objects.filter(
        se__company=company,
        se__created=created,
        se__site__base_site_id=site
    ).values('id', 'percent', 'qty_site')

    for i in se_item:
        qty = calculateEstimate(i['percent'], Decimal(all_total))
        if i['qty_site']:
            total = qty - i['qty_site']
        else:
            total = qty
        StoneEstimateItem.objects.filter(id=i['id']).update(qty=qty, total=total)

def searchStoneEstimate(request):
    if 'site_id' in request.GET and 'created' in request.GET and 'se_id' in request.GET and 'company' in request.GET:
        site_id = request.GET.get('site_id')
        created =  request.GET.get('created')
        se_id =  request.GET.get('se_id')
        company =  request.GET.get('company')

        #if se_id == '' create mode , else edit mode
        if se_id == '':
            have_estimate = StoneEstimate.objects.filter(company__code = company, created = created, site = site_id).exists()
        else:
            have_estimate = StoneEstimate.objects.filter(~Q(id = se_id),company__code = company, created = created, site = site_id).exists()
        #ดึงเปอร์เซ็นคำนวนหินเปอร์ที่คีย์ไปล่าสุด
        last_se = StoneEstimate.objects.filter(company__code = company, site = site_id).order_by('-created').first()
        last_se_item = StoneEstimateItem.objects.filter(se = last_se).values('stone_type', 'percent')
        
    data = {
        'have_estimate' :have_estimate,
        'last_se_item': list(last_se_item),
    }
    
    return JsonResponse(data)

def calculateEstimate(percent, sum_all):
    result = Decimal(0.0)
    if percent and sum_all:
        result = Decimal(sum_all) * Decimal(percent)/100
    return result

def calculateEstimateToString(percent, sum_all):
    #result = Decimal(0.0) ลดการปริ้น 0
    result = None
    if percent and sum_all:
        result = Decimal(sum_all) * Decimal(percent)/100
        result = f"{result:.2f}"
    return result

def calculateSumEstimateToString(stone_type, site, customer_name, list_date, time_in, time_out):
    result = Decimal(0)
    tmp = Decimal(0)

    for ld in list_date:
        try:
            percent = StoneEstimateItem.objects.get(se__created = ld, se__site = site, stone_type = stone_type).percent
        except:
            percent = None
        sum_all = Weight.objects.filter( Q(time_out__gte=time_in) & Q(time_out__lte=time_out) , bws__weight_type = 2 , date = ld, customer_name = customer_name, site = site).aggregate(s_weight = Sum("weight_total"))['s_weight']
        
        if percent and sum_all:
            tmp = Decimal(sum_all) * Decimal(percent)/100
            result = result + tmp
    return f"{result:.2f}" if result != 0.00 else None

def exportExcelStoneEstimateAndProduction(request):
    active = request.session['company_code']
    company_in = findCompanyIn(request)

    start_created = request.GET.get('start_created') or None
    end_created = request.GET.get('end_created') or None

    current_date_time = datetime.today()
    previous_date_time = current_date_time - timedelta(days=1)

    tmp_end_created = previous_date_time.strftime('%Y-%m-%d')
    tmp_start_created = startDateInMonth(tmp_end_created)

    if start_created is None:
        start_created = tmp_start_created
    if end_created is None:
        end_created = tmp_end_created

    my_q = Q()
    if start_created is not None:
        my_q &= Q(created__gte = start_created)
    if end_created is not None:
        my_q &=Q(created__lte = end_created)
    my_q &=Q(company__code__in = company_in)

    sc_q = Q()
    if start_created is not None:
        sc_q &= Q(date__gte = start_created)
    if end_created is not None:
        sc_q &=Q(date__lte = end_created)
    sc_q &=Q(bws__company__code__in = company_in)
    
    response = excelStoneEstimateAndProduction(request, my_q, sc_q)
    return response

def exportExcelStoneEstimateAndProductionDashboard(request):
    active = request.session['company_code']
    company_in = findCompanyIn(request)

    ''' แบบเก่าดึง รายงานผลิตแยกผู้รับเหมาและชนิดหิน ตามเดือนนั้นๆ 09/05/2024
    #ดึงรายงานของเดือนนั้นๆ
    current_date_time = datetime.today()
    previous_date_time = current_date_time - timedelta(days=1)

    end_created = previous_date_time.strftime('%Y-%m-%d')
    start_created = startDateInMonth(end_created)
    '''
    
    end_created = request.session['db_end_date']
    start_created = request.session['db_start_date']

    my_q = Q()
    if start_created is not None:
        my_q &= Q(created__gte = start_created)
    if end_created is not None:
        my_q &=Q(created__lte = end_created)
    my_q &=Q(company__code__in = company_in)

    sc_q = Q()
    if start_created is not None:
        sc_q &= Q(date__gte = start_created)
    if end_created is not None:
        sc_q &=Q(date__lte = end_created)
    sc_q &=Q(bws__company__code__in = company_in)
    
    response = excelStoneEstimateAndProduction(request, my_q, sc_q)
    return response


def excelStoneEstimateAndProduction(request, my_q, sc_q):
    active = request.session['company_code']
    company_in = findCompanyIn(request)

    date_style = NamedStyle(name='custom_datetime', number_format='DD/MM/YYYY')

    se_site = StoneEstimate.objects.filter(my_q).values_list('site',flat=True).distinct()
    sites = BaseSite.objects.filter(base_site_id__in = se_site)

    se_id = StoneEstimate.objects.filter(my_q).values_list('id',flat=True).distinct()
    #ดึงเฉพาะชนิดหิน estimate
    base_stone_type = StoneEstimateItem.objects.select_related('stone_type').filter(se__in = se_id).order_by('stone_type').values_list('stone_type__base_stone_type_name', flat=True).distinct()

    #list_customer_name = ['สมัย','วีระวุฒิ','NCK']
    #เปลี่ยนการตั้งค่า 13-02-2024 list_customer_name = BaseCustomer.objects.filter(is_stone_estimate = True).values_list('customer_name', flat=True)
    list_customer_name = BaseSEC.objects.filter(company__code__in = company_in).values_list('customer__customer_name', flat=True)

    workbook = openpyxl.Workbook()
    if sites:
        for site in sites:
            sheet = workbook.create_sheet(title=site.base_site_name)

            list_time = BaseTimeEstimate.objects.filter(site = site).values('time_from', 'time_to', 'time_name')
            #ดึงชนิดหินที่มีคำว่าเข้าโม่
            mill_type = Weight.objects.filter(sc_q, bws__weight_type = 2, site = site).order_by('mill_name').values_list('mill_name', flat=True).distinct()

            tmp_stock_name = "กองสต็อค" + site.base_site_name
            try:
                stock_type = BaseSite.objects.get(base_site_name = tmp_stock_name)
                stock_type_name = stock_type.base_site_name
            except:
                stock_type_name = "ไม่มีกองสต็อค"

            #weight_stone_type = BaseStoneType.objects.filter(base_stone_type_name__in=weight_stone_types)

            column_index = 2
            sheet.cell(row=1, column = column_index, value = "พนักงาน")
            sheet.merge_cells(start_row=1, start_column = column_index, end_row=2, end_column= (column_index + 2) -1 )
            sheet.cell(row=1, column=column_index).alignment = Alignment(horizontal='center')

            column_index += 2
            sheet.cell(row=1, column = column_index, value = "ชม.ทำงาน")
            sheet.merge_cells(start_row=1, start_column = column_index, end_row=2, end_column= column_index)
            sheet.cell(row=1, column=column_index).alignment = Alignment(horizontal='center')

            column_index += 1
            sheet.cell(row=1, column = column_index, value = "หินเขา")
            sheet.cell(row=1, column=column_index).alignment = Alignment(horizontal='center')

            column_index += 1
            for mt in mill_type:
                sheet.cell(row=1, column = column_index, value = mt)
                sheet.merge_cells(start_row=1, start_column = column_index, end_row=1, end_column= (column_index + 2) -1 )
                sheet.cell(row=1, column=column_index).alignment = Alignment(horizontal='center')
                column_index += 2

            sheet.cell(row=1, column = column_index, value = stock_type_name)
            sheet.merge_cells(start_row=1, start_column = column_index, end_row=1, end_column= (column_index + 2) -1 )
            sheet.cell(row=1, column=column_index).alignment = Alignment(horizontal='center')
            column_index += 2

            sheet.cell(row=1, column = column_index, value = "หินเข้าโม่ทั้งหมด")
            sheet.merge_cells(start_row=1, start_column = column_index, end_row=1, end_column= (column_index + 2) -1 )
            sheet.cell(row=1, column=column_index).alignment = Alignment(horizontal='center')

            column_index += 2
            sheet.cell(row=1, column = column_index, value = "สต็อกคงเหลือ")

            column_index += 1
            sheet.cell(row=1, column = column_index, value = 'ประเภทหินตัน')
            sheet.merge_cells(start_row=1, start_column = column_index, end_row=1, end_column= (column_index + len(base_stone_type)) -1 )
            sheet.cell(row=1, column=column_index).alignment = Alignment(horizontal='center')
            column_index += len(base_stone_type)

            sheet.cell(row=1, column = column_index, value = 'หินเข้าโม่รวม(ตัน)')
            sheet.merge_cells(start_row=1, start_column = column_index, end_row=2, end_column= column_index)
            sheet.cell(row=1, column=column_index).alignment = Alignment(horizontal='center')


            headers2 = ['Date','พนักงาน', 'กะ', 'ชม.ทำงาน', 'ที่ผลิตได้',]
            for i in range(len(mill_type) + 1):
                headers2.extend(['เที่ยว','ตัน',])

            headers2.extend(['เที่ยว','ตัน',])

            headers2.extend(['AAA'])
            headers2.extend([i for i in base_stone_type])
            headers2.extend(['หินเข้าโม่รวม(ตัน)', 'ผลิตตัน/ชม.', 'หมายเหตุ'])

            sheet.cell(row=1, column = 1, value = 'วัน/เดือน/ปี')
            #merge_cells วัน/เดือน/ปี
            sheet.merge_cells(start_row=1, start_column = 1, end_row=2, end_column=1)
            sheet.append(headers2)

            # Fetch distinct 'created' dates for the current site
            created_dates = StoneEstimate.objects.filter(my_q, site = site).values_list('created', flat=True).order_by('created').distinct()
            
            first_date = created_dates.first()
            es_year = datetime.strptime(str(first_date), '%Y-%m-%d').year

            row_index = 3
            for created_date in created_dates:
                len_row_index = 0
                total_working_time = None
                production_note = None
                production_cph = None
                for i in range(len(list_customer_name)):
                    for j, time in enumerate(list_time):
                        len_row_index +=1

                        #ชั่วโมงทำงาน
                        total_working_time = Production.objects.filter(created = created_date, site = site).distinct().annotate(working_time = ExpressionWrapper(F('run_time') - F('total_loss_time'), output_field= models.DurationField())).aggregate(total_working_time=Sum('working_time'))['total_working_time']
                        #หมายเหตุ
                        production_note = Production.objects.filter(site = site, created = created_date).values_list('note', flat=True).first()
                        #capacity_per_hour
                        production_cph = Production.objects.filter(site = site, created = created_date).values_list('capacity_per_hour', flat=True).first()
                        #หินเขา
                        mountain1  = Weight.objects.filter(Q(time_out__gte=time['time_from']) & Q(time_out__lte=time['time_to']), Q(mill = '001MA') | Q(mill = '002MA'), Q(site = site) | Q(site__base_site_name = stock_type_name), bws__weight_type = 2, date = created_date, customer_name = list_customer_name[i]).aggregate(s_weight = Sum("weight_total"))

                        #หินเข้าโม่ทั้งหมด
                        crush1 = Weight.objects.filter(Q(time_out__gte=time['time_from']) & Q(time_out__lte=time['time_to']), bws__weight_type = 2 , date = created_date, customer_name = list_customer_name[i], site = site).aggregate(s_weight = Sum("weight_total"), c_weight=Count('weight_total'))

                        #กองสต็อกตามโรงโม่
                        stock1 = Weight.objects.filter(Q(time_out__gte=time['time_from']) & Q(time_out__lte=time['time_to']), bws__weight_type = 2 , date = created_date, customer_name = list_customer_name[i], site__base_site_name = stock_type_name).aggregate(s_weight = Sum("weight_total"), c_weight=Count('weight_total'))

                        #สร้างแถว 1
                        row1 = [created_date, list_customer_name[i], str(time['time_name']), formatHourMinute(total_working_time), mountain1['s_weight']]

                        for mill in mill_type:

                            weight_time1 = Weight.objects.filter(Q(time_out__gte=time['time_from']) & Q(time_out__lte=time['time_to']), bws__weight_type = 2, mill_name = mill, site = site, date = created_date, customer_name = list_customer_name[i]).aggregate(s_weight = Sum("weight_total"), c_weight=Count('weight_total'))
                            if weight_time1:
                                row1.extend([weight_time1['c_weight'], weight_time1['s_weight']])
                            else:
                                row1.extend(['' for i in range(3)])

                        row1.extend([stock1['c_weight'], stock1['s_weight']])
                        row1.extend([crush1['c_weight'], crush1['s_weight']])
                        row1.extend(['1'])
                        row1.extend([calculateEstimateToString(se_item, crush1['s_weight']) for se_item in StoneEstimateItem.objects.filter(se__created = created_date, se__site = site).order_by('stone_type').values_list('percent', flat=True)])
                        sheet.append(row1)

                    #merge_cells พนักงาน
                    sheet.merge_cells(start_row = row_index + len_row_index -2 , start_column = 2, end_row = row_index + len_row_index -1, end_column=2)

                sheet.cell(row = row_index + len_row_index, column=1, value='รวมทั้งหมด')
                sum_by_col = Decimal('0.00')
                for col in range(5, column_index):
                    for row in range(row_index, len_row_index + row_index):
                        sum_by_col = sum_by_col + Decimal( sheet.cell(row=row, column=col).value or '0.00' )
                    sheet.cell(row=row_index + len_row_index, column=col, value=sum_by_col).number_format = '#,##0.00'
                    sheet.cell(row=row_index + len_row_index, column=col).font = Font(bold=True)
                    sum_by_col = Decimal('0.00')
                row_index +=  len_row_index + 1

                sum_in_row = Decimal('0.00')
                for row in range(3, row_index):
                    for col in range(column_index - len(base_stone_type), column_index):
                        sum_in_row = sum_in_row + Decimal( sheet.cell(row=row, column=col).value or '0.00' )
                    sheet.cell(row=row, column=column_index, value=sum_in_row).number_format = '#,##0.00'
                    sheet.cell(row=row, column=column_index).font = Font(color="FF0000", bold=True)
                    sum_in_row = Decimal('0.00')

                #หินเข้าโม่รวม(ตัน) ของวันนั้นๆ
                sum_crush = sheet.cell(row=row_index-1, column=column_index).value
                capacity_per_hour = 0
                if es_year > 2024 and production_cph:#if ปี capacity_per_hour > 2024 ดึงแบบใหม่
                    capacity_per_hour = production_cph
                elif es_year <= 2024 and total_working_time:
                    (h, m) = str(format_duration(total_working_time)).split(':')
                    decimal_time = int(h) + (int(m) / 100)
                    decimal_time = Decimal(decimal_time)
                    #ผลิตตัน/ชม
                    capacity_per_hour = sum_crush/decimal_time

                sheet.cell(row = (row_index - 1 ) - len_row_index, column=column_index+1, value = f"{capacity_per_hour:.2f}")
                sheet.merge_cells(start_row = (row_index - 1 ) - len_row_index, start_column = column_index+1, end_row = (row_index - 1 ), end_column=column_index+1)

                #หมายเหตุ
                sheet.cell(row = (row_index - 1 ) - len_row_index, column=column_index+2, value = production_note)
                sheet.merge_cells(start_row = (row_index - 1 ) - len_row_index, start_column = column_index+2, end_row = (row_index - 1 ), end_column=column_index+2)

                #merge_cells วันที่, ชม.ทำงาน
                sheet.merge_cells(start_row = (row_index - 1 ) - len_row_index, start_column = 1, end_row = (row_index - 1 ), end_column=1)
                sheet.merge_cells(start_row = (row_index - 1 ) - len_row_index, start_column = 4, end_row = (row_index - 1 ), end_column=4)  

            # Total last
            len_row_index_total = 0
            for i in range(len(list_customer_name)):

                for j, time in enumerate(list_time):
                    len_row_index_total += 1

                    #ชั่วโมงทำงาน
                    total_working_time_tt = Production.objects.filter(my_q, site = site).distinct().annotate(working_time = ExpressionWrapper(F('run_time') - F('total_loss_time'), output_field= models.DurationField())).aggregate(total_working_time=Sum('working_time'))['total_working_time']

                    #หินเขา
                    mountain_tt  = Weight.objects.filter(sc_q, Q(time_out__gte=time['time_from']) & Q(time_out__lte=time['time_to']), Q(mill = '001MA') | Q(mill = '002MA'), Q(site = site) | Q(site__base_site_name = stock_type_name), bws__weight_type = 2, customer_name = list_customer_name[i]).aggregate(s_weight = Sum("weight_total"))

                    #หินเข้าโม่ทั้งหมด
                    crush_tt = Weight.objects.filter(sc_q, Q(time_out__gte=time['time_from']) & Q(time_out__lte=time['time_to']), bws__weight_type = 2, customer_name = list_customer_name[i], site = site).aggregate(s_weight = Sum("weight_total"), c_weight=Count('weight_total'))

                    #กองสต็อกตามโรงโม่
                    stock_tt = Weight.objects.filter(sc_q, Q(time_out__gte=time['time_from']) & Q(time_out__lte=time['time_to']), bws__weight_type = 2, customer_name = list_customer_name[i], site__base_site_name = stock_type_name).aggregate(s_weight = Sum("weight_total"), c_weight=Count('weight_total'))
                    
                    #สร้างแถว
                    row_tt = ["รวม", list_customer_name[i], str(time['time_name']), formatHourMinute(total_working_time_tt), mountain_tt['s_weight']]

                    for mill in mill_type:

                        weight_time_tt = Weight.objects.filter(sc_q, Q(time_out__gte=time['time_from']) & Q(time_out__lte=time['time_to']), bws__weight_type = 2, mill_name = mill, site = site, customer_name = list_customer_name[i]).aggregate(s_weight = Sum("weight_total"), c_weight=Count('weight_total'))
                        if weight_time_tt:
                            row_tt.extend([weight_time_tt['c_weight'], weight_time_tt['s_weight']])
                        else:
                            row_tt.extend(['' for i in range(3)])

                    row_tt.extend([stock_tt['c_weight'], stock_tt['s_weight']])
                    row_tt.extend([crush_tt['c_weight'], crush_tt['s_weight']])
                    row_tt.extend(['1'])
                    row_tt.extend([calculateSumEstimateToString(stone_type , site, list_customer_name[i], created_dates, time['time_from'], time['time_to']) for stone_type in StoneEstimateItem.objects.filter(se__created = created_date, se__site = site).order_by('stone_type').values_list('stone_type', flat=True)])
                    row_tt.extend([crush_tt['s_weight']])
                    sheet.append(row_tt)

                #merge_cells พนักงาน
                sheet.merge_cells(start_row = row_index + len_row_index_total -2 , start_column = 2, end_row = row_index + len_row_index_total -1, end_column=2)

            #merge_cells วันที่, ชม.ทำงาน
            sheet.merge_cells(start_row = row_index, start_column = 1, end_row = (row_index + len_row_index_total -1), end_column=1)
            sheet.merge_cells(start_row = row_index, start_column = 4, end_row = (row_index + len_row_index_total -1), end_column=4)
            sheet.merge_cells(start_row = row_index, start_column = column_index+1, end_row = (row_index + len_row_index_total -1), end_column=column_index+1)
            sheet.merge_cells(start_row = row_index, start_column = column_index+2, end_row = (row_index + len_row_index_total -1), end_column=column_index+2)


            # Set background color for the merged cells
            fill = PatternFill(start_color='F5CBA7', end_color='F5CBA7', fill_type='solid')  # Replace 'FF0000' with your desired color code
            sheet.cell(row = row_index + len_row_index_total, column=1, value='รวมทั้งหมด').fill = fill
            sheet.merge_cells(start_row = row_index + len_row_index_total, start_column = 1, end_row = row_index + len_row_index_total, end_column=4)

            sum_by_col_tt = Decimal('0.00')
            for col in range(5, column_index):
                for row in range(row_index, len_row_index_total + row_index):
                    sum_by_col_tt = sum_by_col_tt + Decimal( sheet.cell(row=row, column=col).value or '0.00' )
                sheet.cell(row=row_index + len_row_index_total, column=col, value=sum_by_col_tt).number_format = '#,##0.00'
                sheet.cell(row=row_index + len_row_index_total, column=col).font = Font(bold=True)
                sum_by_col_tt = Decimal('0.00')
            row_index +=  len_row_index_total + 1

            # Set column width and border for all columns
            for column in sheet.columns:
                max_length = 0
                column_letter = get_column_letter(column[0].column)  # Get the letter of the current column

                for cell in column:
                    try:
                        if len(str(cell.value)) > max_length:
                            max_length = len(cell.value) + 2
                    except:
                        pass

                    if cell.column == 5:
                        cell.fill = PatternFill(start_color='93eef5', end_color='93eef5', fill_type='solid')

                    column_crush = len(mill_type) * 2 + 8
                    if cell.column == column_crush or cell.column == column_crush + 1:
                        cell.fill = PatternFill(start_color='FFD548', end_color='FFD548', fill_type='solid')

                    if cell.column == column_crush + 2:
                        cell.fill = PatternFill(start_color='F7BF94', end_color='F7BF94', fill_type='solid')

                adjusted_width = (max_length + 2) * 1.2  # Adjust the width based on content length
                sheet.column_dimensions[column_letter].width = adjusted_width

                # Set border for each cell in the column
                border = Border(left=Side(style='thin'), right=Side(style='thin'), top=Side(style='thin'), bottom=Side(style='thin'))
                for cell in column:
                    if cell.row < 3:
                        cell.alignment = Alignment(horizontal='center', vertical='center')
                    else:
                        cell.alignment = Alignment(horizontal='right', vertical='center')
                    cell.border = border
            
        workbook.remove(workbook['Sheet'])
    else:
        worksheet = workbook.active
        worksheet.cell(row = 1, column = 1, value = f'ไม่มีข้อมูลรายงานผลิตแยกผู้รับเหมาและชนิดหินดือนนี้')

    # Save workbook into memory
    output = BytesIO()
    workbook.save(output)
    output.seek(0)

    size = output.getbuffer().nbytes

    # Generator to stream file in chunks
    def file_iterator(buffer, chunk_size=8192):
        while True:
            data = buffer.read(chunk_size)
            if not data:
                break
            yield data

    response = StreamingHttpResponse(
        file_iterator(output),
        content_type="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
    )
    response["Content-Disposition"] = f'attachment; filename="Prod_daily_({active}).xlsx"'
    response["Content-Length"] = str(size)

    #workbook.save(response)
    return response

def exportExcelEstimate(request):
    active = request.session['company_code']
    company_in = findCompanyIn(request)

    start_created = request.GET.get('start_created') or None
    end_created = request.GET.get('end_created') or None
    site = request.GET.get('site') or None

    my_q = Q()
    if start_created is not None:
        my_q &= Q(se__created__gte = start_created)
    if end_created is not None:
        my_q &=Q(se__created__lte = end_created)
    if site is not None:
        my_q &=Q(se__site = site)

    my_q &= Q(se__company__code__in = company_in)
   
    current_date_time = datetime.today()
    previous_date_time = current_date_time - timedelta(days=1)

    startDate = datetime.strptime(start_created or startDateInMonth(previous_date_time.strftime('%Y-%m-%d')), "%Y-%m-%d").date()
    endDate = datetime.strptime(end_created or previous_date_time.strftime('%Y-%m-%d'), "%Y-%m-%d").date()

    #สร้าง list ระหว่าง start_date และ end_date
    list_date = [startDate+timedelta(days=x) for x in range((endDate-startDate).days + 1)]

    response = excelEstimate(request, my_q, list_date)
    return response

def exportExcelEstimateDashboard(request):
    active = request.session['company_code']
    company_in = findCompanyIn(request)
    
    end_created = request.session['db_end_date']
    start_created = request.session['db_start_date']

    my_q = Q()
    if start_created is not None:
        my_q &= Q(se__created__gte = start_created)
    if end_created is not None:
        my_q &=Q(se__created__lte = end_created)

    my_q &= Q(se__company__code__in = company_in)
    
    #เปลี่ยนออกเป็น ดึงรายงานของเดือนนั้นๆเท่านั้น
    startDate = datetime.strptime(start_created, "%Y-%m-%d").date()
    endDate = datetime.strptime(end_created, "%Y-%m-%d").date()

    #สร้าง list ระหว่าง start_date และ end_date
    list_date = [startDate+timedelta(days=x) for x in range((endDate-startDate).days + 1)]

    response = excelEstimate(request, my_q, list_date)
    return response

def excelEstimate(request, my_q, list_date):
    active = request.session['company_code']
    company_in = findCompanyIn(request)

    stone_id = StoneEstimateItem.objects.filter(Q(percent__gt = 0) & my_q).values_list('stone_type__base_stone_type_id', flat=True).order_by('stone_type__base_stone_type_id').distinct() #ดึงเฉพาะ stone_id ที่มีการคีย์ percent > 0
    data = StoneEstimateItem.objects.filter(Q(stone_type__in = stone_id) & my_q).order_by('se__created', 'se__site', 'stone_type').values_list('se__created', 'se__site__base_site_name', 'stone_type__base_stone_type_name', 'total')

    # Create a new workbook and get the active worksheet
    workbook = openpyxl.Workbook()
    worksheet = workbook.active

    if data:
        worksheet.cell(row=1, column=1, value='Date')
        worksheet.merge_cells(start_row=1, start_column = 1, end_row=2, end_column=1)

        date_style = NamedStyle(name='custom_datetime', number_format='DD/MM/YYYY')
        
        # Create a set of all unique mill and stone values
        sites = set()
        stones = set()
        for item in data:
            sites.add(item[1])
            stones.add(item[2]) 

        site_col_list = []
        
        # Create a list of colors for each line_type
        site_colors = [generate_pastel_color() for i  in range(len(sites) + 1)]

        column_index = 2
        for st in sites:
            worksheet.cell(row=1, column=column_index, value=f'การผลิตหิน {st}')
            worksheet.merge_cells(start_row=1, start_column = column_index, end_row=1, end_column=(column_index + len(stones) + 4) -1 )
            
            cell = worksheet.cell(row=1, column=column_index)
            cell.alignment = Alignment(horizontal='center')

            info = {}
            info['st'] = st
            info['strat_col'] = column_index
            info['end_col'] = column_index + len(stones) + 4
            site_col_list.append(info)

            #อัพเดทจำนวน col ตามที่มา
            column_index += len(stones) + 4

        #set color in header in row 1-2
        for row in worksheet.iter_rows(min_row=1, max_row=2):
            # Set the background color for each cell in the column
            for cell in row:
                #cell.border = Border(top=side, bottom=side, left=side, right=side)
                cell.alignment = Alignment(horizontal='center')
                line_index = (cell.column - 2) // (len(stones) + 4)
                fill_color = site_colors[line_index % len(site_colors)]
                fill = PatternFill(start_color=fill_color, fill_type="solid")
                cell.fill = fill

        # Write headers row 2 to the worksheet
        column_index = 2
        for st in sites:
            # top up ไม่ผ่านตาชั่ง, จากโรงโม่อื่น, จากตาชั่ง, รวมเข้าโม่
            worksheet.cell(row=2, column=column_index, value="Top up ไม่ผ่านตาชั่ง").alignment = Alignment(horizontal='center')
            worksheet.cell(row=2, column=column_index).font = Font(bold=True, color="0000FF")
            column_index += 1
            worksheet.cell(row=2, column=column_index, value="จากโรงโม่อื่น").alignment = Alignment(horizontal='center')
            worksheet.cell(row=2, column=column_index).font = Font(bold=True, color="0000FF")
            column_index += 1
            worksheet.cell(row=2, column=column_index, value="จากตาชั่ง").alignment = Alignment(horizontal='center')
            worksheet.cell(row=2, column=column_index).font = Font(bold=True, color="0000FF")
            column_index += 1
            worksheet.cell(row=2, column=column_index, value=f'รวมเข้า{st}').alignment = Alignment(horizontal='center')
            worksheet.cell(row=2, column=column_index).font = Font(bold=True, color="0000FF")
            column_index += 1
            for sou in stones:
                worksheet.cell(row=2, column=column_index, value=sou).alignment = Alignment(horizontal='center')
                column_index += 1
                
        # Create a dictionary to store data by date, mill, and stone
        date_data = {}

        # Loop through the data and populate the dictionary  
        for item in data:
            date = item[0]
            site = item[1]
            stone = item[2]
            value = item[3]

            if date not in date_data:
                date_data[date] = {}

            if site not in date_data[date]:
                date_data[date][site] = {}

            date_data[date][site][stone] = value

        row_index = 3
        for idl, ldate in enumerate(list_date):
            #เขียนวันที่ใน worksheet column 1
            worksheet.cell(row=idl+3, column=1, value=ldate).style = date_style
            worksheet.cell(row=idl+3, column=1).alignment = Alignment(horizontal='center')

            for date, site_data in date_data.items():
                #เขียน weight total ของแต่ละหินใน worksheet
                if worksheet.cell(row=idl+3, column = 1).value == date:
                    column_index = 2
                    for site in sites:
                        # top up ไม่ผ่านตาชั่ง, จากโรงโม่อื่น, จากตาชั่ง, รวมเข้าโม่
                        et = StoneEstimate.objects.filter(created = date, site__base_site_name = site, company__code__in = company_in).values_list('topup', 'other', 'scale', 'total').first() or (0, 0, 0, 0)
                        worksheet.cell(row=idl+3, column=column_index, value=et[0]).number_format = '#,##0.00'
                        column_index += 1
                        worksheet.cell(row=idl+3, column=column_index, value=et[1]).number_format = '#,##0.00'
                        column_index += 1
                        worksheet.cell(row=idl+3, column=column_index, value=et[2]).number_format = '#,##0.00'
                        column_index += 1
                        worksheet.cell(row=idl+3, column=column_index, value=et[3]).number_format = '#,##0.00'
                        column_index += 1
                        stone_data = site_data.get(site, {})
                        for stone in stones:
                            value = stone_data.get(stone, '')
                            worksheet.cell(row=idl+3, column=column_index, value=value).number_format = '#,##0.00'
                            column_index += 1
                    #row_index += 1
            row_index += 1

        worksheet.cell(row=row_index, column=1, value='รวมทั้งสิ้น')
        sum_by_col = Decimal('0.00')
        for col in range(2, column_index):
            for row in range(3, row_index):
                sum_by_col = sum_by_col + Decimal( worksheet.cell(row=row, column=col).value or '0.00' )
            worksheet.cell(row=row_index, column=col, value=sum_by_col).number_format = '#,##0.00'
            worksheet.cell(row=row_index, column=col).font = Font(bold=True, color="FF0000")
            sum_by_col = Decimal('0.00')

        # Set the column widths
        for column_cells in worksheet.columns:
            max_length = 0
            column = column_cells[2].column_letter
            for cell in column_cells:
                try:
                    if len(str(cell.value)) > max_length:
                        max_length = len(cell.value)
                except:
                    pass
            adjusted_width = (max_length + 2) * 1.2
            worksheet.column_dimensions[column].width = adjusted_width
            worksheet.column_dimensions[column].height = 20

        side = Side(border_style='thin', color='000000')
        set_border(worksheet, side)
        worksheet.freeze_panes = "B3" #freeze
    else:
        worksheet.cell(row = 1, column = 1, value = f'ไม่มีข้อมูลผลิตหินประจำวันของเดือนนี้')

    # Save workbook into memory
    output = BytesIO()
    workbook.save(output)
    output.seek(0)

    size = output.getbuffer().nbytes

    # Generator to stream file in chunks
    def file_iterator(buffer, chunk_size=8192):
        while True:
            data = buffer.read(chunk_size)
            if not data:
                break
            yield data

    response = StreamingHttpResponse(
        file_iterator(output),
        content_type="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
    )
    response["Content-Disposition"] = f'attachment; filename="estimate_stone_({active}).xlsx"'
    response["Content-Length"] = str(size)
    return response

################### BaesMill ####################
@login_required(login_url='login')
def settingBaseMill(request):
    #active : active คือแท็ปบริษัท active
    try:
        active = request.session['company_code']
        company_in = findCompanyIn(request)
    except:
        return redirect('logout')

    data = BaseMill.objects.all().order_by('-mill_id')

    #กรองข้อมูล
    myFilter = BaseMillFilter(request.GET, queryset = data)
    data = myFilter.qs

    #สร้าง page
    p = Paginator(data, 15)
    page = request.GET.get('page')
    base_mill = p.get_page(page)

    context = {'setting_page':'active', 'setting_base_mill_page': 'active', 'base_mill': base_mill, 'page_obj': base_mill, 'table_name': 'ต้นทาง','filter':myFilter, 'is_edit_setting': is_edit_setting(request.user), active :"active",}
    return render(request, "manage/BaseMill/baseMill.html",context)


def createBaseMill(request):
    active = request.session['company_code']
    company_in = findCompanyIn(request)

    form = BaseMillForm(request.POST or None, initial={'mill_id': generateCodeId('BaseMill', 1, None, None), 'user_created': request.user}) 
    if form.is_valid(): 
        new_contact = form.save(commit = False)
        duplicate = BaseMill.objects.filter(mill_id = new_contact.pk).exists()
        if duplicate:
            form.add_error(None, 'มีรหัสนี้อยู่แล้ว กรุณาเปลี่ยนรหัสใหม่.')
        else:
            try:
                new_contact.save()
            except IntegrityError:
                form.add_error(None, 'มีชื่อนี้อยู่แล้ว กรุณาตั้งชื่อใหม่.')
            else:
                return redirect('settingBaseMill')

    context = {
        'form':form,
        'setting_page':'active',
        'setting_base_mill_page': 'active',
        'table_name' : 'ต้นทาง',
        'text_mode' : 'เพิ่ม',
        'list_url' : 'settingBaseMill',
        'id_name' : '#id_mill_id',
        **similarBaseContext('BaseMill'),
        'mode' : 0,
        active :"active",
    }

    return render(request, "manage/BaseMill/formBaseMill.html", context)

@blockSaveInViewMode  # ?view=1 = ดูข้อมูลอย่างเดียว ห้ามบันทึก
def editBaseMill(request, id):
    active = request.session['company_code']
    company = BaseCompany.objects.get(code = active)

    obj = get_object_or_404(BaseMill, mill_id = id)
 
    form = BaseMillForm(request.POST or None, instance = obj)
    if form.is_valid():
        try:
            mill_form = form.save()

            # update weight ด้วย
            weights = Weight.objects.filter(mill_id = mill_form.pk)
            weights.update(mill_name = mill_form.mill_name)#iiiiiiiiii
        except IntegrityError:
            form.add_error(None, 'มีชื่อนี้อยู่แล้ว กรุณาตั้งชื่อใหม่.')
        else:
            return redirect('settingBaseMill')

    context = {
        'form':form,
        'setting_page':'active',
        'setting_base_mill_page': 'active',
        'table_name' : 'ต้นทาง',
        'text_mode' : 'เปลี่ยน',
        'list_url' : 'settingBaseMill',
        **similarBaseContext('BaseMill', id),
        'id_name' : '#id_mill_id',
        'mode' : 1,
        **weightUsageContext('BaseMill', id),
        active :"active",
    }

    return render(request, "manage/BaseMill/formBaseMill.html", context)

################### BaseJobType ####################
@login_required(login_url='login')
def settingBaseJobType(request):
    #active : active คือแท็ปบริษัท active
    try:
        active = request.session['company_code']
        company_in = findCompanyIn(request)
    except:
        return redirect('logout')

    data = BaseJobType.objects.all().order_by('-created')

    #กรองข้อมูล
    myFilter = BaseJobTypeFilter(request.GET, queryset = data)
    data = myFilter.qs

    #สร้าง page
    p = Paginator(data, 15)
    page = request.GET.get('page')
    base_job_type = p.get_page(page)

    context = {'setting_page':'active', 'setting_base_job_type_page': 'active', 'base_job_type': base_job_type, 'page_obj': base_job_type, 'table_name': 'ประเภทงานของลูกค้า','filter':myFilter, 'is_edit_setting': is_edit_setting(request.user), active :"active",}
    return render(request, "manage/baseJobType.html",context)

def createBaseJobType(request):
    active = request.session['company_code']
    company_in = findCompanyIn(request)

    form = BaseJobTypeForm(request.POST or None, initial={'user_created': request.user}) 
    if form.is_valid(): 
        new_contact = form.save(commit = False)
        duplicate = BaseJobType.objects.filter(base_job_type_id = new_contact.pk).exists()
        if duplicate:
            form.add_error(None, 'มีรหัสนี้อยู่แล้ว กรุณาเปลี่ยนรหัสใหม่.')
        else:
            try:
                new_contact.save()
            except IntegrityError:
                form.add_error(None, 'มีชื่อนี้อยู่แล้ว กรุณาตั้งชื่อใหม่.')
            else:
                return redirect('settingBaseJobType')

    context = {
        'form':form,
        'setting_page':'active',
        'setting_base_job_type_page': 'active',
        'table_name' : 'ประเภทงานของลูกค้า',
        'text_mode' : 'เพิ่ม',
        'list_url' : 'settingBaseJobType',
        'id_name' : '#id_base_job_type_id',
        **similarBaseContext('BaseJobType'),
        'mode' : 0,
        active :"active",
    }
    return render(request, "manage/formBase.html", context)

@blockSaveInViewMode  # ?view=1 = ดูข้อมูลอย่างเดียว ห้ามบันทึก
def editBaseJobType(request, id):
    active = request.session['company_code']
    company_in = findCompanyIn(request)

    obj = get_object_or_404(BaseJobType, base_job_type_id = id)
 
    form = BaseJobTypeForm(request.POST or None, instance = obj)
    if form.is_valid():
        try:
            form.save()
        except IntegrityError:
            form.add_error(None, 'มีชื่อนี้อยู่แล้ว กรุณาตั้งชื่อใหม่.')
        else:
            return redirect('settingBaseJobType')
 
    context = {
        'form':form,
        'setting_page':'active',
        'setting_base_job_type_page': 'active',
        'table_name' : 'ประเภทงานของลูกค้า',
        'text_mode' : 'เปลี่ยน',
        'list_url' : 'settingBaseJobType',
        **similarBaseContext('BaseJobType', id),
        'id_name' : '#id_base_job_type_id',
        'mode' : 1,
        **weightUsageContext('BaseJobType', id),
        active :"active",
    }
 
    return render(request, "manage/formBase.html", context)

################### BaesStoneType ####################
@login_required(login_url='login')
def settingBaseStoneType(request):
    #active : active คือแท็ปบริษัท active
    try:
        active = request.session['company_code']
        company_in = findCompanyIn(request)
    except:
        return redirect('logout')

    data = BaseStoneType.objects.all().order_by('-created')

    #กรองข้อมูล
    myFilter = BaseStoneTypeFilter(request.GET, queryset = data)
    data = myFilter.qs

    #สร้าง page
    p = Paginator(data, 15)
    page = request.GET.get('page')
    base_stone_type = p.get_page(page)

    context = {'setting_page':'active', 'setting_base_stone_type_page': 'active', 'base_stone_type': base_stone_type, 'page_obj': base_stone_type, 'table_name': 'ชนิดหิน','filter':myFilter, 'is_edit_setting': is_edit_setting(request.user), 'is_add_stone' : is_add_stone(request.user), active :"active",}
    return render(request, "manage/baseStoneType.html",context)

def createBaseStoneType(request):
    active = request.session['company_code']
    company = BaseCompany.objects.get(code = active)

    form = BaseStoneTypeForm(request.POST or None, initial={'base_stone_type_id': generateCodeId('BaseStoneType', 1, None, None), 'user_created': request.user}) 
    if form.is_valid(): 
        new_contact = form.save(commit = False)
        duplicate = BaseStoneType.objects.filter(base_stone_type_id = new_contact.pk).exists()
        if duplicate:
            form.add_error(None, 'มีรหัสนี้อยู่แล้ว กรุณาเปลี่ยนรหัสใหม่.')
        else:
            try:
                new_contact.save()
            except IntegrityError:
                form.add_error(None, 'มีชื่อนี้อยู่แล้ว กรุณาตั้งชื่อใหม่.')
            else:
                return redirect('settingBaseStoneType')
            
    context = {
        'form':form,
        'setting_page':'active',
        'setting_base_stone_type_page': 'active',
        'table_name' : 'ชนิดหิน',
        'text_mode' : 'เพิ่ม',
        'list_url' : 'settingBaseStoneType',
        'id_name' : '#id_base_stone_type_id',
        **similarBaseContext('BaseStoneType'),
        'mode' : 0,
        active :"active",
    }

    return render(request, "manage/formBase.html", context)

@blockSaveInViewMode  # ?view=1 = ดูข้อมูลอย่างเดียว ห้ามบันทึก
def editBaseStoneType(request, id):
    active = request.session['company_code']
    company_in = findCompanyIn(request)            

    obj = get_object_or_404(BaseStoneType, base_stone_type_id = id)
 
    form = BaseStoneTypeForm(request.POST or None, instance = obj)
    if form.is_valid():
        new_id = form.cleaned_data.get('base_stone_type_id').upper().replace(" ", "")
        duplicate = new_id != id and BaseStoneType.objects.filter(base_stone_type_id = new_id).exclude(pk = id).exists()
        if duplicate:
            form.add_error(None, 'มีรหัสนี้อยู่แล้ว กรุณาเปลี่ยนรหัสใหม่.')
        else:
            try:
                stone_type_form = form.save()

                # update weight ด้วย
                weights = Weight.objects.filter(stone_type_id = stone_type_form.pk)
                weights.update(stone_type_name = stone_type_form.base_stone_type_name)#iiiiiiiiii
            except IntegrityError:
                form.add_error(None, 'มีชื่อนี้อยู่แล้ว กรุณาตั้งชื่อใหม่.')
            else:
                return redirect('settingBaseStoneType')

    context = {
        'form':form,
        'setting_page':'active',
        'setting_base_stone_type_page': 'active',
        'table_name' : 'ชนิดหิน',
        'text_mode' : 'เปลี่ยน',
        'list_url' : 'settingBaseStoneType',
        **similarBaseContext('BaseStoneType', id),
        'id_name' : '#id_base_stone_type_id',
        'mode' : 1,
        **weightUsageContext('BaseStoneType', id),
        active :"active",
    }

    return render(request, "manage/formBase.html", context)

################### BaesScoop ####################
@login_required(login_url='login')
def settingBaseScoop(request):
    #active : active คือแท็ปบริษัท active
    try:
        active = request.session['company_code']
        company_in = findCompanyIn(request)
    except:
        return redirect('logout')

    data = BaseScoop.objects.all().order_by('-created')

    #กรองข้อมูล
    myFilter = BaseScoopFilter(request.GET, queryset = data)
    data = myFilter.qs

    #สร้าง page
    p = Paginator(data, 15)
    page = request.GET.get('page')
    base_scoop = p.get_page(page)

    context = {'setting_page':'active', 'setting_base_scoop_page': 'active', 'base_scoop': base_scoop, 'page_obj': base_scoop, 'table_name': 'ผู้ตัก','filter':myFilter, 'is_edit_setting': is_edit_setting(request.user), active :"active",}
    return render(request, "manage/baseScoop.html",context)

def createBaseScoop(request):
    active = request.session['company_code']
    company = BaseCompany.objects.get(code = active)
        
    form = BaseScoopForm(request.POST or None, initial={'scoop_id': generateCodeId('BaseScoop', 1, None, None), 'user_created': request.user}) 
    if form.is_valid(): 
        new_contact = form.save(commit = False)
        duplicate = BaseScoop.objects.filter(scoop_id = new_contact.pk).exists()
        if duplicate:
            form.add_error(None, 'มีรหัสนี้อยู่แล้ว กรุณาเปลี่ยนรหัสใหม่.')
        else:
            try:
                new_contact.save()
            except IntegrityError:
                form.add_error(None, 'มีชื่อนี้อยู่แล้ว กรุณาตั้งชื่อใหม่.')
            else:
                return redirect('settingBaseScoop')

    context = {
        'form':form,
        'setting_page':'active',
        'setting_base_scoop_page': 'active',
        'table_name' : 'ผู้ตัก',
        'text_mode' : 'เพิ่ม',
        'list_url' : 'settingBaseScoop',
        'id_name' : '#id_scoop_id',
        **similarBaseContext('BaseScoop'),
        'mode' : 0,
        active :"active",
    }

    return render(request, "manage/formBase.html", context)

@blockSaveInViewMode  # ?view=1 = ดูข้อมูลอย่างเดียว ห้ามบันทึก
def editBaseScoop(request, id):
    active = request.session['company_code']
    company_in = findCompanyIn(request) 
            
    obj = get_object_or_404(BaseScoop, scoop_id = id)
 
    form = BaseScoopForm(request.POST or None, instance = obj)
    if form.is_valid():
        new_id = form.cleaned_data.get('scoop_id').upper().replace(" ", "")
        duplicate = new_id != id and BaseScoop.objects.filter(scoop_id = new_id).exclude(pk = id).exists()
        if duplicate:
            form.add_error(None, 'มีรหัสนี้อยู่แล้ว กรุณาเปลี่ยนรหัสใหม่.')
        else:
            try:
                scoop_form = form.save()

                # update weight ด้วย
                weights = Weight.objects.filter(scoop_id = scoop_form.pk)
                weights.update(scoop_name = scoop_form.scoop_name)#iiiiiiiiii
            except IntegrityError:
                form.add_error(None, 'มีชื่อนี้อยู่แล้ว กรุณาตั้งชื่อใหม่.')
            else:
                return redirect('settingBaseScoop')

    context = {
        'form':form,
        'setting_page':'active',
        'setting_base_scoop_page': 'active',
        'table_name' : 'ผู้ตัก',
        'text_mode' : 'เปลี่ยน',
        'list_url' : 'settingBaseScoop',
        **similarBaseContext('BaseScoop', id),
        'id_name' : '#id_scoop_id',
        'mode' : 1,
        **weightUsageContext('BaseScoop', id),
        active :"active",
    }

    return render(request, "manage/formBase.html", context)

################### BaseCarTeam ####################
@login_required(login_url='login')
def settingBaseCarTeam(request):
    #active : active คือแท็ปบริษัท active
    try:
        active = request.session['company_code']
        company_in = findCompanyIn(request)
    except:
        return redirect('logout')

    data = BaseCarTeam.objects.all().order_by('-created')

    #กรองข้อมูล
    myFilter = BaseCarTeamFilter(request.GET, queryset = data)
    data = myFilter.qs

    #สร้าง page
    p = Paginator(data, 15)
    page = request.GET.get('page')
    base_car_team = p.get_page(page)

    context = {'setting_page':'active', 'setting_base_car_team_page': 'active', 'base_car_team': base_car_team, 'page_obj': base_car_team, 'table_name': 'ทีม','filter':myFilter, 'is_edit_setting': is_edit_setting(request.user), active :"active",}
    return render(request, "manage/baseCarTeam.html",context)

def createBaseCarTeam(request):
    active = request.session['company_code']
    company = BaseCompany.objects.get(code = active)

    form = BaseCarTeamForm(request.POST or None, initial={'car_team_id': generateCodeId('BaseCarTeam', 2, None, None), 'user_created': request.user}) 
    if form.is_valid(): 
        new_contact = form.save(commit = False)
        new_contact.oil_customer_id = generateOilCustomerId() #สร้างรหัสลูกค้าน้ำมัน auto
        duplicate = BaseCarTeam.objects.filter(car_team_id = new_contact.pk).exists()
        if duplicate:
            form.add_error(None, 'มีรหัสนี้อยู่แล้ว กรุณาเปลี่ยนรหัสใหม่.')
        else:
            try:
                new_contact.save()
            except IntegrityError:
                form.add_error(None, 'มีรหัสลูกค้าน้ำมัน หรือมีชื่อทีมนี้อยู่แล้ว กรุณาเปลี่ยนรหัสลูกค้าน้ำมันหรือชื่อทีมใหม่.')
            else:
                return redirect('settingBaseCarTeam')

    context = {
        'form':form,
        'setting_page':'active',
        'setting_base_car_team_page': 'active',
        'table_name' : 'ทีม',
        'text_mode' : 'เพิ่ม',
        'list_url' : 'settingBaseCarTeam',
        'id_name' : '#id_car_team_id',
        **similarBaseContext('BaseCarTeam'),
        'mode' : 0,
        active :"active",
    }

    return render(request, "manage/formBase.html", context)

@blockSaveInViewMode  # ?view=1 = ดูข้อมูลอย่างเดียว ห้ามบันทึก
def editBaseCarTeam(request, id):
    active = request.session['company_code']
    company_in = findCompanyIn(request) 

    obj = get_object_or_404(BaseCarTeam, car_team_id = id)
 
    form = BaseCarTeamForm(request.POST or None, instance = obj)
    if form.is_valid():
        new_id = form.cleaned_data.get('car_team_id').replace(" ", "")
        duplicate = new_id != id and BaseCarTeam.objects.filter(car_team_id = new_id).exclude(pk = id).exists()
        if duplicate:
            form.add_error(None, 'มีรหัสนี้อยู่แล้ว กรุณาเปลี่ยนรหัสใหม่.')
        else:
            try:
                car_team_form = form.save()

                # update weight ด้วย
                weights = Weight.objects.filter(car_team_id = car_team_form.pk)
                weights.update(car_team_name = car_team_form.car_team_name)#iiiiiiiiii
            except IntegrityError:
                form.add_error(None, 'มีรหัสลูกค้าน้ำมัน หรือมีชื่อทีมนี้อยู่แล้ว กรุณาเปลี่ยนรหัสลูกค้าน้ำมันหรือชื่อทีมใหม่.')
            else:
                return redirect('settingBaseCarTeam')

    context = {
        'form':form,
        'setting_page':'active',
        'setting_base_car_team_page': 'active',
        'table_name' : 'ทีม',
        'text_mode' : 'เปลี่ยน',
        'list_url' : 'settingBaseCarTeam',
        **similarBaseContext('BaseCarTeam', id),
        'id_name' : '#id_car_team_id',
        'mode' : 1,
        **weightUsageContext('BaseCarTeam', id),
        active :"active",
    }

    return render(request, "manage/formBase.html", context)

################### BaseCar ####################
@login_required(login_url='login')
def settingBaseCar(request):
    #active : active คือแท็ปบริษัท active
    try:
        active = request.session['company_code']
        company_in = findCompanyIn(request)
    except:
        return redirect('logout')

    data = BaseCar.objects.all().order_by('-created')

    #กรองข้อมูล
    myFilter = BaseCarFilter(request.GET, queryset = data)
    data = myFilter.qs

    #สร้าง page
    p = Paginator(data, 15)
    page = request.GET.get('page')
    base_car = p.get_page(page)

    context = {'setting_page':'active', 'setting_base_car_page': 'active', 'base_car': base_car, 'page_obj': base_car, 'table_name': 'รถร่วม','filter':myFilter, 'is_edit_setting': is_edit_setting(request.user), active :"active",}
    return render(request, "manage/BaseCar/baseCar.html",context)

def createBaseCar(request):
    active = request.session['company_code']
    company = BaseCompany.objects.get(code = active)

    form = BaseCarForm(request.POST or None, initial={'user_created': request.user}) 
    if form.is_valid(): 
        new_contact = form.save(commit = False)
        duplicate = BaseCar.objects.filter(car_id = new_contact.pk).exists()
        if duplicate:
            form.add_error(None, 'มีรหัสนี้อยู่แล้ว กรุณาเปลี่ยนรหัสใหม่.')
        else:
            try:
                new_contact.save()
            except IntegrityError:
                form.add_error(None, 'มีชื่อนี้อยู่แล้ว กรุณาตั้งชื่อใหม่.')
            else:
                return redirect('settingBaseCar')

    context = {
        'form':form,
        'setting_page':'active',
        'setting_base_car_page': 'active',
        'table_name' : 'รถร่วม',
        'text_mode' : 'เพิ่ม',
        'list_url' : 'settingBaseCar',
        'id_name' : '#id_car_id',
        **similarBaseContext('BaseCar'),
        'mode' : 0,
        active :"active",
    }

    return render(request, "manage/BaseCar/formBaseCar.html", context)

@blockSaveInViewMode  # ?view=1 = ดูข้อมูลอย่างเดียว ห้ามบันทึก
def editBaseCar(request, id):
    active = request.session['company_code']
    company_in = findCompanyIn(request)         

    obj = get_object_or_404(BaseCar, car_id = id)
 
    form = BaseCarForm(request.POST or None, instance = obj)
    if form.is_valid():
        new_id = form.cleaned_data.get('car_id').upper().replace(" ", "")
        duplicate = new_id != id and BaseCar.objects.filter(car_id = new_id).exclude(pk = id).exists()
        if duplicate:
            form.add_error(None, 'มีรหัสนี้อยู่แล้ว กรุณาเปลี่ยนรหัสใหม่.')
        else:
            try:
                car_form = form.save()

                '''
                # update weight ด้วย
                weights = Weight.objects.filter(scoop_id = scoop_form.pk)
                weights.update(scoop_name = scoop_form.scoop_name)
                '''
            except IntegrityError:
                form.add_error(None, 'มีชื่อนี้อยู่แล้ว กรุณาตั้งชื่อใหม่.')
            else:
                return redirect('settingBaseCar')

    context = {
        'form':form,
        'setting_page':'active',
        'setting_base_car_page': 'active',
        'table_name' : 'รถร่วม',
        'text_mode' : 'เปลี่ยน',
        'list_url' : 'settingBaseCar',
        **similarBaseContext('BaseCar', id),
        'id_name' : '#id_car_id',
        'mode' : 1,
        active :"active",
    }

    return render(request, "manage/BaseCar/formBaseCar.html", context)

################### BaesSite ####################
@login_required(login_url='login')
def settingBaseSite(request):
    #active : active คือแท็ปบริษัท active
    try:
        active = request.session['company_code']
        company_in = findCompanyIn(request)
    except:
        return redirect('logout')

    data = BaseSite.objects.all().order_by('-base_site_id')

    #กรองข้อมูล
    myFilter = BaseSiteFilter(request.GET, queryset = data)
    data = myFilter.qs

    #สร้าง page
    p = Paginator(data, 15)
    page = request.GET.get('page')
    base_site = p.get_page(page)

    context = {'setting_page':'active', 'setting_base_site_page': 'active', 'base_site': base_site, 'page_obj': base_site, 'table_name': 'ปลายทาง','filter':myFilter, 'is_edit_setting': is_edit_setting(request.user), active :"active",}
    return render(request, "manage/BaseSite/baseSite.html",context)

def createBaseSite(request):
    active = request.session['company_code']
    company = BaseCompany.objects.get(code = active)

    form = BaseSiteForm(request.POST or None, initial={'base_site_id': generateCodeId('BaseSite', 1, None, None), 'user_created': request.user})
    if form.is_valid(): 
        new_contact = form.save(commit = False)
        duplicate = BaseSite.objects.filter(base_site_id = new_contact.pk).exists()
        if duplicate:
            form.add_error(None, 'มีรหัสนี้อยู่แล้ว กรุณาเปลี่ยนรหัสใหม่.')
        else:
            try:
                new_contact.save()
            except IntegrityError:
                form.add_error(None, 'มีชื่อนี้อยู่แล้ว กรุณาตั้งชื่อใหม่.')
            else:
                return redirect('settingBaseSite')

    context = {
        'form':form,
        'setting_page':'active',
        'setting_base_site_page': 'active',
        'table_name' : 'ปลายทาง',
        'text_mode' : 'เพิ่ม',
        'list_url' : 'settingBaseSite',
        'id_name' : '#id_base_site_id',
        **similarBaseContext('BaseSite'),
        'mode' : 0,
        active :"active",
    }

    return render(request, "manage/BaseSite/formBaseSite.html", context)

@blockSaveInViewMode  # ?view=1 = ดูข้อมูลอย่างเดียว ห้ามบันทึก
def editBaseSite(request, id):
    active = request.session['company_code']
    company = BaseCompany.objects.get(code = active)

    obj = get_object_or_404(BaseSite, base_site_id = id)
 
    form = BaseSiteForm(request.POST or None, instance = obj)
    if form.is_valid():
        try:
            site_form = form.save()

            # update weight ด้วย
            weights = Weight.objects.filter(site_id = site_form.pk)
            weights.update(site_name = site_form.base_site_name)#iiiiiiiiii
        except IntegrityError:
            form.add_error(None, 'มีชื่อนี้อยู่แล้ว กรุณาตั้งชื่อใหม่.')
        else:
            return redirect('settingBaseSite')

    context = {
        'form':form,
        'setting_page':'active',
        'setting_base_site_page': 'active',
        'table_name' : 'ปลายทาง',
        'text_mode' : 'เปลี่ยน',
        'list_url' : 'settingBaseSite',
        **similarBaseContext('BaseSite', id),
        'id_name' : '#id_base_site_id',
        'mode' : 1,
        **weightUsageContext('BaseSite', id),
        active :"active",
    }

    return render(request, "manage/BaseSite/formBaseSite.html", context)

################### BaesCustomer ####################
@login_required(login_url='login')
def settingBaseCustomer(request):
    #active : active คือแท็ปบริษัท active
    try:
        active = request.session['company_code']
        company_in = findCompanyIn(request)
    except:
        return redirect('logout')

    data = BaseCustomer.objects.filter(is_disable = False).order_by('-weight_type_id','-customer_id')

    #กรองข้อมูล
    myFilter = BaseCustomerFilter(request.GET, queryset = data)
    data = myFilter.qs

    #สร้าง page
    p = Paginator(data, 15)
    page = request.GET.get('page')
    base_customer = p.get_page(page)

    context = {'setting_page':'active', 'setting_base_customer_page': 'active', 'base_customer': base_customer, 'page_obj': base_customer, 'table_name': 'ลูกค้า','filter':myFilter, 'is_edit_setting': is_edit_setting(request.user), active :"active",}
    return render(request, "manage/BaseCustomer/baseCustomer.html",context)

def createBaseCustomer(request):
    active = request.session['company_code']
    company = BaseCompany.objects.get(code = active)

    form = BaseCustomerForm(request.POST or None, initial={'user_created': request.user}) 
    if form.is_valid(): 
        new_contact = form.save(commit = False)
        duplicate = BaseCustomer.objects.filter(customer_id = new_contact.pk).exists()
        if duplicate:
            form.add_error(None, 'มีรหัสนี้อยู่แล้ว กรุณาเปลี่ยนรหัสใหม่.')
        else:
            try:
                new_contact.save()
            except IntegrityError:
                form.add_error(None, 'มีชื่อนี้อยู่แล้ว กรุณาตั้งชื่อใหม่.')
            else:
                return redirect('settingBaseCustomer')

    context = {
        'form':form,
        'setting_page':'active',
        'setting_base_customer_page': 'active',
        'table_name' : 'ลูกค้า',
        'text_mode' : 'เพิ่ม',
        'list_url' : 'settingBaseCustomer',
        'id_name' : '#id_customer_id',
        'is_edit_base_id': is_edit_base_id(request.user),
        **similarBaseContext('BaseCustomer'),
        'mode' : 0,
        active :"active",
    }

    return render(request, "manage/BaseCustomer/formBaseCustomer.html", context)

@blockSaveInViewMode  # ?view=1 = ดูข้อมูลอย่างเดียว ห้ามบันทึก
def editBaseCustomer(request, id):
    active = request.session['company_code']
    company = BaseCompany.objects.get(code = active)

    obj = get_object_or_404(BaseCustomer, customer_id = id)
 
    form = BaseCustomerForm(request.POST or None, instance = obj)
    if form.is_valid():
        try:
            customer_form = form.save()

            # update weight ด้วย
            weights = Weight.objects.filter(customer_id = customer_form.pk)
            weights.update(customer_name = customer_form.customer_name)#iiiiiiiiii
        except IntegrityError:
            form.add_error(None, 'มีชื่อนี้อยู่แล้ว กรุณาตั้งชื่อใหม่.')
        else:
            return redirect('settingBaseCustomer')

    context = {
        'form':form,
        'setting_page':'active',
        'setting_base_customer_page': 'active',
        'table_name' : 'ลูกค้า',
        'text_mode' : 'เปลี่ยน',
        'list_url' : 'settingBaseCustomer',
        **similarBaseContext('BaseCustomer', id),
        'id_name' : '#id_customer_id',
        'is_edit_base_id': is_edit_base_id(request.user),
        'mode' : 1,
        **weightUsageContext('BaseCustomer', id),
        active :"active",
    }

    return render(request, "manage/BaseCustomer/formBaseCustomer.html", context)

################### BaseDriver ####################
@login_required(login_url='login')
def settingBaseDriver(request):
    #active : active คือแท็ปบริษัท active
    try:
        active = request.session['company_code']
        company_in = findCompanyIn(request)
    except:
        return redirect('logout')

    data = BaseDriver.objects.all().order_by('-created')

    #กรองข้อมูล
    myFilter = BaseDriverFilter(request.GET, queryset = data)
    data = myFilter.qs

    #สร้าง page
    p = Paginator(data, 15)
    page = request.GET.get('page')
    base_driver = p.get_page(page)

    context = {'setting_page':'active', 'setting_base_driver_page': 'active', 'base_driver': base_driver, 'page_obj': base_driver, 'table_name': 'ผู้ขับ','filter':myFilter, 'is_edit_setting': is_edit_setting(request.user), active :"active",}
    return render(request, "manage/baseDriver.html",context)

def createBaseDriver(request):
    active = request.session['company_code']
    company = BaseCompany.objects.get(code = active)

    form = BaseDriverForm(request.POST or None, initial={'driver_id': generateCodeId('BaseDriver', 1, None, None), 'user_created': request.user}) 
    if form.is_valid(): 
        new_contact = form.save(commit = False)
        duplicate = BaseDriver.objects.filter(driver_id = new_contact.pk).exists()
        if duplicate:
            form.add_error(None, 'มีรหัสนี้อยู่แล้ว กรุณาเปลี่ยนรหัสใหม่.')
        else:
            try:
                new_contact.save()
            except IntegrityError:
                form.add_error(None, 'มีชื่อนี้อยู่แล้ว กรุณาตั้งชื่อใหม่.')
            else:
                return redirect('settingBaseDriver')

    context = {
        'form':form,
        'setting_page':'active',
        'setting_base_driver_page': 'active',
        'table_name' : 'ผู้ขับ',
        'text_mode' : 'เพิ่ม',
        'list_url' : 'settingBaseDriver',
        'id_name' : '#id_driver_id',
        **similarBaseContext('BaseDriver'),
        'mode' : 0,
        active :"active",
    }

    return render(request, "manage/formBase.html", context)

@blockSaveInViewMode  # ?view=1 = ดูข้อมูลอย่างเดียว ห้ามบันทึก
def editBaseDriver(request, id):
    active = request.session['company_code']
    company = BaseCompany.objects.get(code = active)
            
    obj = get_object_or_404(BaseDriver, driver_id = id)
 
    form = BaseDriverForm(request.POST or None, instance = obj)
    if form.is_valid():
        new_id = form.cleaned_data.get('driver_id').upper().replace(" ", "")
        duplicate = new_id != id and BaseDriver.objects.filter(driver_id = new_id).exclude(pk = id).exists()
        if duplicate:
            form.add_error(None, 'มีรหัสนี้อยู่แล้ว กรุณาเปลี่ยนรหัสใหม่.')
        else:
            try:
                driver_form = form.save()

                # update weight ด้วย
                weights = Weight.objects.filter(driver_id = driver_form.pk)
                weights.update(driver_name = driver_form.driver_name)#iiiiiiiiii
            except IntegrityError:
                form.add_error(None, 'มีชื่อนี้อยู่แล้ว กรุณาตั้งชื่อใหม่.')
            else:
                return redirect('settingBaseDriver')
        
    context = {
        'form':form,
        'setting_page':'active',
        'setting_base_driver_page': 'active',
        'table_name' : 'ผู้ขับ',
        'text_mode' : 'เปลี่ยน',
        'list_url' : 'settingBaseDriver',
        **similarBaseContext('BaseDriver', id),
        'id_name' : '#id_driver_id',
        'mode' : 1,
        **weightUsageContext('BaseDriver', id),
        active :"active",
    }

    return render(request, "manage/formBase.html", context)

################### BaseCarRegistration ####################
@login_required(login_url='login')
def settingBaseCarRegistration(request):
    #active : active คือแท็ปบริษัท active
    try:
        active = request.session['company_code']
        company_in = findCompanyIn(request)
    except:
        return redirect('logout')

    data = BaseCarRegistration.objects.all().order_by('-car_registration_id')

    #กรองข้อมูล
    myFilter = BaseCarRegistrationFilter(request.GET, queryset = data)
    data = myFilter.qs

    #สร้าง page
    p = Paginator(data, 15)
    page = request.GET.get('page')
    base_car_registration = p.get_page(page)

    context = {'setting_page':'active', 'setting_base_car_registration_page': 'active', 'base_car_registration': base_car_registration, 'page_obj': base_car_registration, 'table_name': 'ทะเบียนรถ','filter':myFilter, 'is_edit_setting': is_edit_setting(request.user), active :"active",}
    return render(request, "manage/baseCarRegistration.html",context)

def createBaseCarRegistration(request):
    active = request.session['company_code']
    company = BaseCompany.objects.get(code = active)

    form = BaseCarRegistrationForm(request.POST or None, initial={'car_registration_id': generateCodeId('BaseCarRegistration', 1, None, None), 'user_created': request.user}) 
    if form.is_valid(): 
        new_contact = form.save(commit = False)
        duplicate = BaseCarRegistration.objects.filter(car_registration_id = new_contact.pk).exists()
        if duplicate:
            form.add_error(None, 'มีรหัสนี้อยู่แล้ว กรุณาเปลี่ยนรหัสใหม่.')
        else:
            try:
                new_contact.save()
            except IntegrityError:
                form.add_error(None, 'มีชื่อนี้อยู่แล้ว กรุณาตั้งชื่อใหม่.')
            else:
                return redirect('settingBaseCarRegistration')

    context = {
        'form':form,
        'setting_page':'active',
        'setting_base_car_registration_page': 'active',
        'table_name' : 'ทะเบียนรถ',
        'text_mode' : 'เพิ่ม',
        'list_url' : 'settingBaseCarRegistration',
        'id_name' : '#id_car_registration_id',
        **similarBaseContext('BaseCarRegistration'),
        'mode' : 0,
        active :"active",
    }

    return render(request, "manage/formBase.html", context)

@blockSaveInViewMode  # ?view=1 = ดูข้อมูลอย่างเดียว ห้ามบันทึก
def editBaseCarRegistration(request, id):
    active = request.session['company_code']
    company = BaseCompany.objects.get(code = active)

    obj = get_object_or_404(BaseCarRegistration, car_registration_id = id)
 
    form = BaseCarRegistrationForm(request.POST or None, instance = obj)
    if form.is_valid():
        try:
            car_registration_form = form.save()

            # update weight ด้วย
            weights = Weight.objects.filter(car_registration_id = car_registration_form.pk)
            weights.update(car_registration_name = car_registration_form.car_registration_name)#iiiiiiiiii
        except IntegrityError:
            form.add_error(None, 'มีชื่อนี้อยู่แล้ว กรุณาตั้งชื่อใหม่.')
        else:
            return redirect('settingBaseCarRegistration')

    context = {
        'form':form,
        'setting_page':'active',
        'setting_base_car_registration_page': 'active',
        'table_name' : 'ทะเบียนรถ',
        'text_mode' : 'เปลี่ยน',
        'list_url' : 'settingBaseCarRegistration',
        **similarBaseContext('BaseCarRegistration', id),
        'id_name' : '#id_car_registration_id',
        'mode' : 1,
        **weightUsageContext('BaseCarRegistration', id),
        active :"active",
    }

    return render(request, "manage/formBase.html", context)

################### BaseCustomerSite ####################
@login_required(login_url='login')
def settingBaseCustomerSite(request):
    #active : active คือแท็ปบริษัท active
    try:
        active = request.session['company_code']
        company_in = findCompanyIn(request)
    except:
        return redirect('logout')

    data = BaseCustomerSite.objects.all().order_by('id')

    #กรองข้อมูล
    myFilter = BaseCustomerSiteFilter(request.GET, queryset = data)
    data = myFilter.qs

    #สร้าง page
    p = Paginator(data, 15)
    page = request.GET.get('page')
    base_customer_site = p.get_page(page)

    context = {'setting_page':'active', 'setting_base_customer_site_page': 'active', 'base_customer_site': base_customer_site, 'page_obj': base_customer_site, 'table_name': 'ลูกค้าและปลายทาง','filter':myFilter, 'is_edit_setting': is_edit_setting(request.user), active :"active",}
    return render(request, "manage/BaseCustomerSite/baseCustomerSite.html",context)

def createBaseCustomerSite(request):
    active = request.session['company_code']
    company = BaseCompany.objects.get(code = active)

    if request.method == 'POST':
        form = BaseCustomerSiteForm(request.POST or None, request.FILES)
        if form.is_valid():
            try:
                form.save()
            except IntegrityError:
                form.add_error(None, 'This combination of field1 and field2 is not unique.')
            else:
                return redirect('settingBaseCustomerSite')
    else:
        form = BaseCustomerSiteForm(initial={'user_created': request.user})

    context = {
        'form':form,
        'setting_page':'active',
        'setting_base_customer_site_page': 'active',
        'table_name' : 'ลูกค้าและหน้างาน',
        'text_mode' : 'เพิ่ม',
        'list_url' : 'settingBaseCustomerSite',
        active :"active",
    }

    return render(request, "manage/BaseCustomerSite/formBaseCustomerSite.html", context)

@blockSaveInViewMode  # ?view=1 = ดูข้อมูลอย่างเดียว ห้ามบันทึก
def editBaseCustomerSite(request, id):
    active = request.session['company_code']
    company = BaseCompany.objects.get(code = active)

    data = BaseCustomerSite.objects.get(id = id)
    
    form = BaseCustomerSiteForm(instance=data)
    if request.method == 'POST':
        form = BaseCustomerSiteForm(request.POST, instance=data)
        if form.is_valid():
            try:
                customer_site_form = form.save()
            except IntegrityError:
                form.add_error(None, 'This combination of field1 and field2 is not unique.')
            else:
                return redirect('settingBaseCustomerSite')

    context = {
        'form':form,
        'setting_page':'active',
        'setting_base_customer_site_page': 'active',
        'table_name' : 'ลูกค้าและหน้างาน',
        'text_mode' : 'เปลี่ยน',
        'list_url' : 'settingBaseCustomerSite',
        **weightUsageContext('BaseCustomerSite', id),
        active :"active",
    }

    return render(request, "manage/BaseCustomerSite/formBaseCustomerSite.html", context)

#################################
############# API ###############
#################################

############# Login API ###############
class LoginApiView(APIView):
    permission_classes = []

    def post(self, request: Request):
        username = request.data.get("username")
        password = request.data.get("password")

        user = authenticate(username=username, password=password)
        if user is not None:
            tokens = create_jwt_pair_for_user(user)

            response = {"message": "Login Successfull", "tokens": tokens}
            return Response(data=response, status=status.HTTP_200_OK)

        else:
            return Response(data={"message": "Invalid email or password"})

    def get(self, request: Request):
        content = {"user": str(request.user), "auth": str(request.auth)}

        return Response(data=content, status=status.HTTP_200_OK)

############# SignUp API ###############   
class SignUpApiView(generics.GenericAPIView):
    serializer_class = SignUpSerializer
    permission_classes = []

    def post(self, request: Request):
        data = request.data

        serializer = self.serializer_class(data=data)

        if serializer.is_valid():
            serializer.save()

            response = {"message": "User Created Successfully", "data": serializer.data}

            return Response(data=response, status=status.HTTP_201_CREATED)

        return Response(data=serializer.errors, status=status.HTTP_400_BAD_REQUEST)

############# Weight API ###############
@api_view(['GET'])
@permission_classes([IsAuthenticated])
def apiWeightOverview(request):
    api_urls = {
        'List':'/weight/api/list/',
        'Detail View':'/weight/api/detail/<str:pk>/',
        'Detail By Date':'/weight/api/detail/date/<str:str_date>/',
        'Create':'/weight/api/create/',
        'Update':'/weight/api/update/<str:pk>/',
        'VStamp':'/weight/api/vStamp/<str:dt>/<str:str_lc>/',
        'Detail By Date Between and Weight Type':'/weight/api/between/<str:start_date>/<str:end_date>/<str:weight_type>/',
        'Detail By BWS':'/weight/api/between/<str:start_date>/<str:end_date>/<str:bws>/',
    }
    return Response(api_urls)

@api_view(['GET'])
@permission_classes([IsAuthenticated])
def weightList(request):
    queryset = Weight.objects.all()
    serializer = WeightSerializer(queryset, many = True)
    return Response(serializer.data)

@api_view(['GET'])
@permission_classes([IsAuthenticated])
def weightDetail(request, pk):
    queryset = Weight.objects.get(weight_id = pk)
    serializer = WeightSerializer(queryset, many = False)
    return Response(serializer.data)


@api_view(['GET'])
@permission_classes([IsAuthenticated])
def weightDetailByDate(request, str_date , str_lc):
    latest_weights = WeightHistory.objects.filter(date = str_date, bws__id = str_lc).values('weight_id').distinct()
    queryset = Weight.objects.filter(weight_id__in = latest_weights)

    serializer = WeightSerializer(queryset, many = True)
    return Response(serializer.data)

@api_view(['GET'])
@permission_classes([IsAuthenticated])
def weightVStamp(request, dt, str_lc):
    latest_weights = WeightHistory.objects.filter(user_update__isnull = False, v_stamp__gte = dt, bws__id = str_lc).order_by('v_stamp').values('weight_id').distinct()
    queryset = Weight.objects.filter(weight_id__in = latest_weights)
    
    serializer = WeightSerializer(queryset, many = True)
    return Response(serializer.data)

@api_view(['GET'])
@permission_classes([IsAuthenticated])
def weightVStampAll(request, dt):
    latest_weights = WeightHistory.objects.filter(v_stamp__gte = dt).order_by('v_stamp').values('weight_id').distinct()
    queryset = Weight.objects.filter(weight_id__in = latest_weights)
    
    serializer = WeightSerializer(queryset, many = True)
    return Response(serializer.data)

# For Insert Report weight for SLC
@api_view(['GET'])
@permission_classes([IsAuthenticated])
def weightDetailBetween(request, start_date, end_date , weight_type):
    #อันนี้ถ้าเป็นเครื่องขายให้รวมข้อมูลของ uni ด้วย ในโปรแกรมตาชั่งรวม (Report Center) เฉพาะเครื่องขาย
    if weight_type == 1:
        queryset = Weight.objects.filter(date__range=[start_date, end_date], bws__weight_type__id = weight_type, bws__company__code__in = ['SLC', 'UNI'])
    elif weight_type == 2:
       queryset = Weight.objects.filter(date__range=[start_date, end_date], bws__weight_type__id = weight_type, bws__company__code = 'SLC')
    
    #09-09-2024 อันเก่าไม่ครอบคลุมเคส
    #queryset = Weight.objects.filter(date__range=[start_date, end_date], bws__weight_type__id = weight_type, bws__company__code = 'SLC')

    serializer = WeightSerializer(queryset, many = True)
    return Response(serializer.data)

# For get between date by bws
@api_view(['GET'])
@permission_classes([IsAuthenticated])
def weightDetailBetweenByBWS(request, start_date, end_date , bws):
    queryset = Weight.objects.filter(date__range=[start_date, end_date], bws = bws)

    serializer = WeightSerializer(queryset, many = True)
    return Response(serializer.data)

@api_view(['POST'])
@permission_classes([IsAuthenticated])
def weightCreate(request):
    serializer = WeightSerializer(data = request.data)
    
    if serializer.is_valid():
        try:
            serializer.save()
            return Response(serializer.data, status=status.HTTP_201_CREATED)
        except IntegrityError as e:
            logger.error("weightCreate IntegrityError: %s | data=%s", e, request.data)
            # ไม่ส่งข้อความจากฐานข้อมูลกลับไปตรง ๆ (เผยโครงสร้างตาราง) บอกแค่ชนิดของปัญหา
            # คง "Duplicate entry" ไว้ เผื่อโปรแกรมตาชั่งดูคำนี้เพื่อรู้ว่าเป็นใบซ้ำ
            error = 'Duplicate entry' if 'Duplicate entry' in str(e) else 'IntegrityError'
            return Response({**serializer.data, 'error': error}, status=status.HTTP_409_CONFLICT)
    else:
        logger.error("weightCreate validation errors: %s | data=%s", serializer.errors, request.data)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

@api_view(['PUT'])
@permission_classes([IsAuthenticated])
def weightUpdate(request, pk):
    queryset = Weight.objects.get(weight_id = pk)
    serializer = WeightSerializer(instance=queryset, data = request.data)
    
    if serializer.is_valid():
        serializer.save()
        return Response(serializer.data, status=status.HTTP_201_CREATED)
    else:
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

############# BaseScoop API ###############
class BaseScoopView(generics.ListCreateAPIView):
    permission_classes = [IsAuthenticated]

    queryset = BaseScoop.objects.all()
    serializer_class = BaseScoopSerializer

class BaseScoopViewById(generics.ListCreateAPIView):
    permission_classes = [IsAuthenticated]

    queryset = BaseScoop.objects.all()
    def get_queryset(self):
        queryset = BaseScoop.objects.filter(scoop_id=self.kwargs["pk"])
        return queryset
    serializer_class = BaseScoopSerializer

class CreateBaseScoop(APIView):
    permission_classes = [IsAuthenticated]

    renderer_classes = [TemplateHTMLRenderer]
    template_name = 'manage/formBase.html'

    serializer_class = BaseScoopSerializer

    def post(self, request):
        scoop_id = request.data.get("scoop_id")
        scoop_name = request.data.get("scoop_name")

        data = {'scoop_id': scoop_id, 'scoop_name': scoop_name}

        serializer = BaseScoopSerializer(data=data)
        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data, status=status.HTTP_201_CREATED)
        else:
            return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
        
@api_view(['GET'])
@permission_classes([IsAuthenticated])
def baseScoopDetail(request, pk):
    queryset = BaseScoop.objects.get(scoop_id=pk)
    serializer = BaseScoopSerializer(queryset, many = False)
    return Response(serializer.data)

@api_view(['GET'])
@permission_classes([IsAuthenticated])
def baseScoopVStamp(request, dt):
    queryset = BaseScoop.objects.filter(v_stamp__gte = dt).order_by('v_stamp')
    serializer = BaseScoopSerializer(queryset, many = True)
    return Response(serializer.data)

@api_view(['GET'])
@permission_classes([IsAuthenticated])
def userScaleVStamp(request, dt):
    queryset = UserScale.objects.filter(v_stamp__gte = dt).order_by('v_stamp')
    serializer = UserScaleSerializer(queryset, many = True)
    return Response(serializer.data)

############# BaseMill API ###############
@api_view(['GET'])
@permission_classes([IsAuthenticated])
def apiBaseMillOverview(request):
    api_urls = {
        'List':'/baseMill/api/list/',
        'Detail View':'/baseMill/api/detail/<str:pk>/',
        'Create':'/baseMill/api/create/',
        'Update':'/baseMill/api/update/<str:pk>/',
        'Delete':'/baseMill/api/delete/<str:pk>/',
        'VStamp':'/baseMill/api/vStamp/<str:dt>/',
    }
    return Response(api_urls)

@api_view(['GET'])
@permission_classes([IsAuthenticated])
def baseMillList(request):
    queryset = BaseMill.objects.all()
    serializer = BaseMillSerializer(queryset, many = True)
    return Response(serializer.data)

@api_view(['GET'])
@permission_classes([IsAuthenticated])
def baseMillDetail(request, pk):
    queryset = BaseMill.objects.get(mill_id=pk)
    serializer = BaseMillSerializer(queryset, many = False)
    return Response(serializer.data)

@api_view(['POST'])
@permission_classes([IsAuthenticated])
def baseMillCreate(request):
    serializer = BaseMillSerializer(data = request.data)
    
    if serializer.is_valid():
        serializer.save()

    return Response(serializer.data)

@api_view(['PUT'])
@permission_classes([IsAuthenticated])
def baseMillUpdate(request, pk):
    queryset = BaseMill.objects.get(mill_id=pk)
    serializer = BaseMillSerializer(instance=queryset, data = request.data)
    
    if serializer.is_valid():
        serializer.save()

    return Response(serializer.data)

@api_view(['POST'])
@permission_classes([IsAuthenticated])
def baseMillDelete(request, pk):
    queryset = BaseMill.objects.get(mill_id=pk)
    queryset.delete()

    return Response("Item successfully delete!")

@api_view(['GET'])
@permission_classes([IsAuthenticated])
def baseMillVStamp(request, dt):
    queryset = BaseMill.objects.filter(v_stamp__gte = dt).order_by('v_stamp')
    serializer = BaseMillSerializer(queryset, many = True)
    return Response(serializer.data)

############# base customer API ###############
@api_view(['GET'])
@permission_classes([IsAuthenticated])
def apiBaseCustomerOverview(request):
    api_urls = {
        'List':'/baseCustomer/api/list/',
        'Detail View':'/baseCustomer/api/detail/<str:pk>/',
        'Create':'/baseCustomer/api/create/',
        'Update':'/baseCustomer/api/update/<str:pk>/',
        'VStamp':'/baseCustomer/api/vStamp/<str:dt>/',
    }
    return Response(api_urls)

@api_view(['GET'])
@permission_classes([IsAuthenticated])
def baseCustomerList(request):
    queryset = BaseCustomer.objects.all()
    serializer = BaseCustomerSerializer(queryset, many = True)
    return Response(serializer.data)

@api_view(['GET'])
@permission_classes([IsAuthenticated])
def baseCustomerDetail(request, pk):
    queryset = BaseCustomer.objects.get(customer_id = pk)
    serializer = BaseCustomerSerializer(queryset, many = False)
    return Response(serializer.data)

@api_view(['POST'])
@permission_classes([IsAuthenticated])
def baseCustomerCreate(request):
    serializer = BaseCustomerSerializer(data = request.data)
    
    if serializer.is_valid():
        serializer.save()

    return Response(serializer.data)

@api_view(['PUT'])
@permission_classes([IsAuthenticated])
def baseCustomerUpdate(request, pk):
    try:
        base_customer = BaseCustomer.objects.get(customer_id=pk)
        weights = Weight.objects.filter(customer_id = pk)

        # Update BaseCustomer
        base_customer_serializer = BaseCustomerSerializer(instance=base_customer, data=request.data)
        if base_customer_serializer.is_valid():
            base_customer_serializer.save()

            customer_name = request.data.get("customer_name")
            # 1 Update Weight
            weights.update(customer_name = customer_name)#iiiiiiiiii
            
            # 2 Update Weight ไม่ต้องแล้ว
            '''
            data_weight = {'customer_id': pk, 'customer_name': customer_name}
            for weight in weights:
                weight_serializer = WeightSerializer(instance=weight, data=data_weight)
                if weight_serializer.is_valid():
                    weight_serializer.save()         
            '''
        return Response({'message': 'Data updated successfully'})
    except BaseCustomer.DoesNotExist or Weight.DoesNotExist:
        return Response({'error': 'Record not found'}, status=404)

@api_view(['GET'])
@permission_classes([IsAuthenticated])
def baseCustomerVStamp(request, dt):
    # รายการ disable ไม่ให้อัพเดท (เนื่องจากไม่ได้ใช้งานแล้ว แต่ต้องเก็บข้อมูลไว้)
    queryset = BaseCustomer.objects.filter(v_stamp__gte = dt, is_disable = False).order_by('v_stamp')
    serializer = BaseCustomerSerializer(queryset, many = True)
    return Response(serializer.data)

############# BaseStoneType API ###############
@api_view(['GET'])
@permission_classes([IsAuthenticated])
def apiBaseStoneTypeOverview(request):
    api_urls = {
        'List':'/baseStoneType/api/list/',
        'Detail View':'/baseStoneType/api/detail/<str:pk>/',
        'Create':'/baseStoneType/api/create/',
        'Update':'/baseStoneType/api/update/<str:pk>/',
        'Delete':'/baseStoneType/api/delete/<str:pk>/',
        'VStamp':'/baseStoneType/api/vStamp/<str:dt>/',
    }
    return Response(api_urls)

@api_view(['GET'])
@permission_classes([IsAuthenticated])
def baseStoneTypeList(request):
    queryset = BaseStoneType.objects.all()
    serializer = BaseStoneTypeSerializer(queryset, many = True)
    return Response(serializer.data)

@api_view(['GET'])
@permission_classes([IsAuthenticated])
def baseStoneTypeDetail(request, pk):
    queryset = BaseStoneType.objects.get(base_stone_type_id=pk)
    serializer = BaseStoneTypeSerializer(queryset, many = False)
    return Response(serializer.data)

@api_view(['POST'])
@permission_classes([IsAuthenticated])
def baseStoneTypeCreate(request):
    serializer = BaseStoneTypeSerializer(data = request.data)
    
    if serializer.is_valid():
        serializer.save()

    return Response(serializer.data)

@api_view(['PUT'])
@permission_classes([IsAuthenticated])
def baseStoneTypeUpdate(request, pk):
    queryset = BaseStoneType.objects.get(base_stone_type_id=pk)
    serializer = BaseStoneTypeSerializer(instance=queryset, data = request.data)
    
    if serializer.is_valid():
        serializer.save()

    return Response(serializer.data)

@api_view(['GET'])
@permission_classes([IsAuthenticated])
def baseStoneTypeVStamp(request, dt):
    queryset = BaseStoneType.objects.filter(v_stamp__gte = dt).order_by('v_stamp')
    serializer = BaseStoneTypeSerializer(queryset, many = True)
    return Response(serializer.data)

class BaseStoneTypeList(generics.ListCreateAPIView):
    queryset = BaseStoneType.objects.all()
    serializer_class = BaseStoneTypeTestSerializer
    

############# BaseCarTeam API ###############
@api_view(['GET'])
@permission_classes([IsAuthenticated])
def apiBaseCarTeamOverview(request):
    api_urls = {
        'List':'/baseCarTeam/api/list/',
        'Detail View':'/baseCarTeam/api/detail/<str:pk>/',
        'Create':'/baseCarTeam/api/create/',
        'Update':'/baseCarTeam/api/update/<str:pk>/',
        'Delete':'/baseCarTeam/api/delete/<str:pk>/',
        'VStamp':'/baseCarTeam/api/vStamp/<str:dt>/',
    }
    return Response(api_urls)

@api_view(['GET'])
@permission_classes([IsAuthenticated])
def baseCarTeamList(request):
    queryset = BaseCarTeam.objects.all()
    serializer = BaseCarTeamSerializer(queryset, many = True)
    return Response(serializer.data)

@api_view(['GET'])
@permission_classes([IsAuthenticated])
def baseCarTeamDetail(request, pk):
    queryset = BaseCarTeam.objects.get(car_team_id=pk)
    serializer = BaseCarTeamSerializer(queryset, many = False)
    return Response(serializer.data)

@api_view(['POST'])
@permission_classes([IsAuthenticated])
def baseCarTeamCreate(request):
    serializer = BaseCarTeamSerializer(data = request.data)
    
    if serializer.is_valid():
        serializer.save()

    return Response(serializer.data)

@api_view(['PUT'])
@permission_classes([IsAuthenticated])
def baseCarTeamUpdate(request, pk):
    queryset = BaseCarTeam.objects.get(car_team_id=pk)
    serializer = BaseCarTeamSerializer(instance=queryset, data = request.data)
    
    if serializer.is_valid():
        serializer.save()

    return Response(serializer.data)

@api_view(['GET'])
@permission_classes([IsAuthenticated])
def baseCarTeamVStamp(request, dt):
    queryset = BaseCarTeam.objects.filter(v_stamp__gte = dt).order_by('v_stamp')
    serializer = BaseCarTeamSerializer(queryset, many = True)
    return Response(serializer.data)

############# BaseDriver API ###############
@api_view(['GET'])
@permission_classes([IsAuthenticated])
def apiBaseDriverOverview(request):
    api_urls = {
        'List':'/baseDriver/api/list/',
        'Detail View':'/baseDriver/api/detail/<str:pk>/',
        'Create':'/baseDriver/api/create/',
        'Update':'/baseDriver/api/update/<str:pk>/',
        'Delete':'/baseDriver/api/delete/<str:pk>/',
        'VStamp':'/baseDriver/api/vStamp/<str:dt>/',
    }
    return Response(api_urls)

@api_view(['GET'])
@permission_classes([IsAuthenticated])
def baseDriverList(request):
    queryset = BaseDriver.objects.all()
    serializer = BaseDriverSerializer(queryset, many = True)
    return Response(serializer.data)

@api_view(['GET'])
@permission_classes([IsAuthenticated])
def baseDriverDetail(request, pk):
    queryset = BaseDriver.objects.get(driver_id=pk)
    serializer = BaseDriverSerializer(queryset, many = False)
    return Response(serializer.data)

@api_view(['POST'])
@permission_classes([IsAuthenticated])
def baseDriverCreate(request):
    serializer = BaseDriverSerializer(data = request.data)
    
    if serializer.is_valid():
        serializer.save()

    return Response(serializer.data)

@api_view(['PUT'])
@permission_classes([IsAuthenticated])
def baseDriverUpdate(request, pk):
    queryset = BaseDriver.objects.get(driver_id=pk)
    serializer = BaseDriverSerializer(instance=queryset, data = request.data)
    
    if serializer.is_valid():
        serializer.save()

    return Response(serializer.data)

@api_view(['GET'])
@permission_classes([IsAuthenticated])
def baseDriverVStamp(request, dt):
    queryset = BaseDriver.objects.filter(v_stamp__gte = dt).order_by('v_stamp')
    serializer = BaseDriverSerializer(queryset, many = True)
    return Response(serializer.data)

############# BaseCarRegistration API ###############
@api_view(['GET'])
@permission_classes([IsAuthenticated])
def apiBaseCarRegistrationOverview(request):
    api_urls = {
        'List':'/baseCarRegistration/api/list/',
        'Detail View':'/baseCarRegistration/api/detail/<str:pk>/',
        'Create':'/baseCarRegistration/api/create/',
        'Update':'/baseCarRegistration/api/update/<str:pk>/',
        'Delete':'/baseCarRegistration/api/delete/<str:pk>/',
        'VStamp':'/baseCarRegistration/api/vStamp/<str:dt>/',
    }
    return Response(api_urls)

@api_view(['GET'])
@permission_classes([IsAuthenticated])
def baseCarRegistrationList(request):
    queryset = BaseCarRegistration.objects.all()
    serializer = BaseCarRegistrationSerializer(queryset, many = True)
    return Response(serializer.data)

@api_view(['GET'])
@permission_classes([IsAuthenticated])
def baseCarRegistrationDetail(request, pk):
    queryset = BaseCarRegistration.objects.get(car_registration_id=pk)
    serializer = BaseCarRegistrationSerializer(queryset, many = False)
    return Response(serializer.data)

@api_view(['POST'])
@permission_classes([IsAuthenticated])
def baseCarRegistrationCreate(request):
    serializer = BaseCarRegistrationSerializer(data = request.data)
    
    if serializer.is_valid():
        serializer.save()

    return Response(serializer.data)

@api_view(['PUT'])
@permission_classes([IsAuthenticated])
def baseCarRegistrationUpdate(request, pk):
    queryset = BaseCarRegistration.objects.get(car_registration_id=pk)
    serializer = BaseCarRegistrationSerializer(instance=queryset, data = request.data)
    
    if serializer.is_valid():
        serializer.save()

    return Response(serializer.data)

@api_view(['GET'])
@permission_classes([IsAuthenticated])
def baseCarRegistrationVStamp(request, dt):
    queryset = BaseCarRegistration.objects.filter(v_stamp__gte = dt).order_by('v_stamp')
    serializer = BaseCarRegistrationSerializer(queryset, many = True)
    return Response(serializer.data)

############# BaseSite API ###############
@api_view(['GET'])
@permission_classes([IsAuthenticated])
def apiBaseSiteOverview(request):
    api_urls = {
        'List':'/baseSite/api/list/',
        'Detail View':'/baseSite/api/detail/<str:pk>/',
        'Create':'/baseSite/api/create/',
        'Update':'/baseSite/api/update/<str:pk>/',
        'Delete':'/baseSite/api/delete/<str:pk>/',
        'VStamp':'/baseSite/api/vStamp/<str:dt>/',
    }
    return Response(api_urls)

@api_view(['GET'])
@permission_classes([IsAuthenticated])
def baseSiteList(request):
    queryset = BaseSite.objects.all()
    serializer = BaseSiteSerializer(queryset, many = True)
    return Response(serializer.data)

@api_view(['GET'])
@permission_classes([IsAuthenticated])
def baseSiteDetail(request, pk):
    queryset = BaseSite.objects.get(base_site_id=pk)
    serializer = BaseSiteSerializer(queryset, many = False)
    return Response(serializer.data)

@api_view(['POST'])
@permission_classes([IsAuthenticated])
def baseSiteCreate(request):
    serializer = BaseSiteSerializer(data = request.data)
    
    if serializer.is_valid():
        serializer.save()

    return Response(serializer.data)

@api_view(['PUT'])
@permission_classes([IsAuthenticated])
def baseSiteUpdate(request, pk):
    queryset = BaseSite.objects.get(base_site_id=pk)
    serializer = BaseSiteSerializer(instance=queryset, data = request.data)
    
    if serializer.is_valid():
        serializer.save()

    return Response(serializer.data)

@api_view(['GET'])
@permission_classes([IsAuthenticated])
def baseSiteVStamp(request, dt):
    queryset = BaseSite.objects.filter(v_stamp__gte = dt).order_by('v_stamp')
    serializer = BaseSiteSerializer(queryset, many = True)
    return Response(serializer.data)


############# Page API ###############
class SmallResultsSetPagination(PageNumberPagination):
    page_size = 100  # or any number suitable for your fro

############# BaseCar API ###############
@api_view(['GET'])
@permission_classes([IsAuthenticated])
def apiBaseCarOverview(request):
    api_urls = {
        'List':'/baseCar/api/list/',
        'Detail View':'/baseCar/api/detail/<str:pk>/',
        'Create':'/baseCar/api/create/',
        'Update':'/baseCar/api/update/<str:pk>/',
        'Delete':'/baseCar/api/delete/<str:pk>/',
        'VStamp':'/baseCar/api/vStamp/<str:dt>/',
        'All Base Car View':'/car/partner/api/all/',
    }
    return Response(api_urls)

@api_view(['GET'])
@permission_classes([IsAuthenticated])
def baseCarList(request):
    queryset = BaseCar.objects.all()
    serializer = BaseCarSerializer(queryset, many = True)
    return Response(serializer.data)

@api_view(['GET'])
@permission_classes([IsAuthenticated])
def baseCarDetail(request, pk):
    queryset = BaseCar.objects.get(car_id=pk)
    serializer = BaseCarSerializer(queryset, many = False)
    return Response(serializer.data)

@api_view(['POST'])
@permission_classes([IsAuthenticated])
def baseCarCreate(request):
    serializer = BaseCarSerializer(data = request.data)
    
    if serializer.is_valid():
        serializer.save()

    return Response(serializer.data)

@api_view(['PUT'])
@permission_classes([IsAuthenticated])
def baseCarUpdate(request, pk):
    queryset = BaseCar.objects.get(car_id=pk)
    serializer = BaseCarSerializer(instance=queryset, data = request.data)
    
    if serializer.is_valid():
        serializer.save()

    return Response(serializer.data)

@api_view(['GET'])
@permission_classes([IsAuthenticated])
def baseCarVStamp(request, dt):
    queryset = BaseCar.objects.filter(v_stamp__gte = dt).order_by('v_stamp')
    serializer = BaseCarSerializer(queryset, many = True)
    return Response(serializer.data)

@api_view(['GET'])
@permission_classes([IsAuthenticated])
def allCarPartner(request):
    queryset = BaseCar.objects.all().order_by('car_id')
    paginator = SmallResultsSetPagination()
    result_page = paginator.paginate_queryset(queryset, request)
    serializer = CarPartnerSerializer(result_page, many=True)
    return paginator.get_paginated_response(serializer.data)

############# BaseJobType API ###############
@api_view(['GET'])
@permission_classes([IsAuthenticated])
def apiBaseJobTypeOverview(request):
    api_urls = {
        'List':'/baseJobType/api/list/',
        'Detail View':'/baseJobType/api/detail/<str:pk>/',
        'Create':'/baseJobType/api/create/',
        'Update':'/baseJobType/api/update/<str:pk>/',
        'Delete':'/baseJobType/api/delete/<str:pk>/',
        'VStamp':'/baseJobType/api/vStamp/<str:dt>/',
    }
    return Response(api_urls)

@api_view(['GET'])
@permission_classes([IsAuthenticated])
def baseJobTypeList(request):
    queryset = BaseJobType.objects.all()
    serializer = BaseJobTypeSerializer(queryset, many = True)
    return Response(serializer.data)

@api_view(['GET'])
@permission_classes([IsAuthenticated])
def baseJobTypeDetail(request, pk):
    queryset = BaseJobType.objects.get(base_job_type_id =pk)
    serializer = BaseJobTypeSerializer(queryset, many = False)
    return Response(serializer.data)

@api_view(['POST'])
@permission_classes([IsAuthenticated])
def baseJobTypeCreate(request):
    serializer = BaseJobTypeSerializer(data = request.data)
    
    if serializer.is_valid():
        serializer.save()

    return Response(serializer.data)

@api_view(['PUT'])
@permission_classes([IsAuthenticated])
def baseJobTypeUpdate(request, pk):
    queryset = BaseJobType.objects.get(base_job_type_id=pk)
    serializer = BaseJobTypeSerializer(instance=queryset, data = request.data)
    
    if serializer.is_valid():
        serializer.save()

    return Response(serializer.data)

@api_view(['GET'])
@permission_classes([IsAuthenticated])
def baseJobTypeVStamp(request, dt):
    queryset = BaseJobType.objects.filter(v_stamp__gte = dt).order_by('v_stamp')
    serializer = BaseJobTypeSerializer(queryset, many = True)
    return Response(serializer.data)


############# BaseCustomerSite API ###############
@api_view(['GET'])
@permission_classes([IsAuthenticated])
def apiBaseCustomerSiteOverview(request):
    api_urls = {
        'List':'/baseCustomerSite/api/list/',
        'Detail View':'/baseCustomerSite/api/detail/<str:pk>/',
        'Create':'/baseCustomerSite/api/create/',
        'Update':'/baseCustomerSite/api/update/<str:pk>/',
        'Delete':'/baseCustomerSite/api/delete/<str:pk>/',
        'VStamp':'/baseCustomerSite/api/vStamp/<str:dt>/',
    }
    return Response(api_urls)

@api_view(['GET'])
@permission_classes([IsAuthenticated])
def baseCustomerSiteList(request):
    queryset = BaseCustomerSite.objects.all()
    serializer = BaseCustomerSiteSerializer(queryset, many = True)
    return Response(serializer.data)

@api_view(['GET'])
@permission_classes([IsAuthenticated])
def baseCustomerSiteDetail(request, pk):
    queryset = BaseCustomerSite.objects.get(id = pk)
    serializer = BaseCustomerSiteSerializer(queryset, many = False)
    return Response(serializer.data)

@api_view(['POST'])
@permission_classes([IsAuthenticated])
def baseCustomerSiteCreate(request):
    serializer = BaseCustomerSiteSerializer(data = request.data)
    
    if serializer.is_valid():
        serializer.save()

    return Response(serializer.data)

@api_view(['PUT'])
@permission_classes([IsAuthenticated])
def baseCustomerSiteUpdate(request, pk):
    queryset = BaseCustomerSite.objects.get(id=pk)
    serializer = BaseCustomerSiteSerializer(instance=queryset, data = request.data)
    
    if serializer.is_valid():
        serializer.save()

    return Response(serializer.data)

@api_view(['GET'])
@permission_classes([IsAuthenticated])
def baseCustomerSiteVStamp(request, dt):
    queryset = BaseCustomerSite.objects.filter(v_stamp__gte = dt).order_by('v_stamp')
    serializer = BaseCustomerSiteSerializer(queryset, many = True)
    return Response(serializer.data)

def searchDetailMcType(request):
    #ดึงรายงานของเดือนนั้นๆ
    '''ดึงวันที่ตามหน้า dashbord
    current_date_time = datetime.today()
    previous_date_time = current_date_time - timedelta(days=1)

    end_created = previous_date_time.strftime('%Y-%m-%d')
    start_created = startDateInMonth(end_created)    
    '''

    start_created = request.session['db_start_date']
    end_created = request.session['db_end_date']

    site_id = request.GET.get('site_id', None)
    mc_id = request.GET.get('mc_id', None)
    loss = ProductionLossItem.objects.filter(production__site = site_id, mc_type = mc_id, production__created__range=[start_created, end_created]).values('loss_type__name', 'production__site__base_site_name', 'mc_type__name').annotate(sum_time = Sum('loss_time'))

    index = 1
    try:
        strName = "<table class='table'><thead class='table-info'><tr><th colspan='4'>"+ loss[0]['mc_type__name'] +"</th></thead></tr>"
        for i in loss:
            strName = ''.join([strName, "<tr>"])
            strName = ''.join([strName, "<td>" + str(index) + ")</td><td><b>"+ i['loss_type__name'] + "</td><td>"+ str(i['sum_time'])  + "</td><td> ชม./เดือน </td>"])
            strName = ''.join([strName, "</tr>"])
            index += 1
        strName = ''.join([strName, "</table>"])
    except:
        strName = ''

    data = {
        'instance': strName,
    }
    return JsonResponse(data)

def exportWeightToExpress(request):
    active = request.session['company_code']
    company_in = findCompanyIn(request)

    start_created = request.GET.get('start_created') or None
    end_created = request.GET.get('end_created') or None
    weight_type = request.GET.get('weight_type') or None

    current_date_time = datetime.today()
    previous_date_time = current_date_time - timedelta(days=1)

    if start_created is None and end_created is None:
        start_created = previous_date_time.strftime("%Y-%m-%d")
        end_created = previous_date_time.strftime("%Y-%m-%d")

    my_q = Q()
    if start_created is not None:
        my_q &= Q(date__gte = start_created)
    if end_created is not None:
        my_q &=Q(date__lte = end_created)
    if weight_type is not None:
        my_q &=Q(bws__weight_type = weight_type)

    my_q &=Q(bws__company__code__in = company_in)

    queryset = Weight.objects.filter(my_q)

    #เลขที่เอกสารเป็น yy + doc_id
    queryset = queryset.annotate(
        thai_year=ExtractYear('date') + Value(543),
        yy=Right(Cast('thai_year', output_field=models.CharField()), 2),
        cut_docid=Right(Cast('doc_id', output_field=models.CharField()), 6),
        new_docid=Cast(
            Concat(
                F('yy'),
                F('cut_docid'),
            ),
            output_field=models.CharField()
        )
    ).annotate(
        docid=F('new_docid'),
        docdat=F('date'),
        datin=F('date_in'),
        datout=F('date_out'),
        tmin=F('time_in'),
        tmout=F('time_out'),
        truck=F('car_registration_name'),
        cuscod=F('customer_id'),
        cusname=F('customer_name'),
        # ใช้รหัสจากตาราง base_weight_station ก่อน ถ้ายังไม่ได้กรอก (NULL/ว่าง) ใช้ชื่อตาชั่งแบบเดิม
        depcod=Coalesce(NullIf('bws__depcod', Value('')), F('base_weight_station_name'), output_field=models.CharField()),
        stkcod=F('stone_type_id'),
        stkdes=F('stone_type_name'),
        trnqty=F('weight_total'),
        unitpr=F('price_per_ton'),
        stonenam=F('stone_color'),
        oilcuscod=F('car_team__oil_customer_id'),
        oilcusnam=F('car_team__car_team_name'),
        oillt=F('oil_content'),
        nillnam=F('mill_name'),
        iscancle=F('is_cancel'),
        sttcod=Coalesce(NullIf('bws__sttcod', Value('')), F('base_weight_station_name'), output_field=models.CharField()),
        scaleid=F('scale_id'),
        scalenam=F('scale_name'),
        scoopnam=F('scoop_name'),
        siteid=F('site_id'),
        sitenam=F('site_name'),
        isvat=F('is_s'),
        vattyp=F('vat_type'),
        company=F('bws__company__code'),
    )

    fields = [
        'docid', 'docdat', 'datin', 'datout', 'tmin', 'tmout', 'truck', 'cuscod',
        'cusname', 'depcod', 'stkcod', 'stkdes', 'trnqty', 'unitpr', 'amount', 'vat',
        'stonenam', 'transport', 'oilcuscod', 'oilcusnam', 'oillt', 'nillnam',
        'iscancle', 'sttcod', 'scaleid', 'scalenam', 'scoopnam', 'siteid', 'sitenam',
        'isvat', 'vattyp', 'pay', 'company', 'bws', 'note'
    ]

    data_list = list(queryset.values(*fields))
    if data_list:
        df = pd.DataFrame(data_list, columns=fields)
    else:
        df = pd.DataFrame([["ไม่มีข้อมูลรายการชั่งจาก วันที่เลือก"]], columns=["Message"])

    output = BytesIO()
    with pd.ExcelWriter(output, engine='openpyxl') as writer:
        df.to_excel(writer, index=False, sheet_name='Sheet1')
    output.seek(0)

    response = HttpResponse(
        output.getvalue(),
        content_type='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet'
    )
    response['Content-Disposition'] = f'attachment; filename=weight_express({active}) '+ start_created + " to "+ end_created +'.xlsx'
    return response

def setSessionCompany(request):
    name = request.GET.get('title', None)
    request.session['company_code'] = name
    try:
        company = BaseCompany.objects.get(code=request.session['company_code'])
        request.session['company'] = company.name
    except BaseCompany.DoesNotExist:
        print(f"Company with code {request.session['company_code']} not found.")

    data = {
        'instance': request.session['company_code'],
    }

    return JsonResponse(data)

def setDateInDashbord(request):
    db_start_date = request.GET.get('db_start_date', None)
    db_end_date = request.GET.get('db_end_date', None)

    request.session['db_start_date'] = db_start_date
    request.session['db_end_date'] = db_end_date

    data = {
        'db_start_date' : db_start_date,
        'db_end_date' : db_end_date,
    }
    return JsonResponse(data)

@login_required(login_url='login')
def viewStock(request):
    #active : active คือแท็ปบริษัท active
    try:
        active = request.session['company_code']
        company_in = findCompanyIn(request)
    except:
        return redirect('logout')

    data = Stock.objects.filter(company__code__in = company_in).order_by('-created')

    #กรองข้อมูล
    myFilter = StockFilter(request.GET, queryset = data)
    data = myFilter.qs

    #สร้าง page
    p = Paginator(data, 10)
    page = request.GET.get('page')
    stock = p.get_page(page)

    context = {'stock_page':'active', 'stock': stock,'filter':myFilter, active :"active",}
    return render(request, "stock/viewStock.html",context)

@login_required(login_url='login')
def removeStock(request, stock_id):
    stk = Stock.objects.get(id = stock_id)

    #ดึงข้อมูล stock ก่อนหน้ามาเพื่อ update วันถัดไป
    previous_day = Stock.objects.filter(
        created__lt = stk.created, company = stk.company
    ).aggregate(max_date=Max('created'))['max_date']
    tmp_company = stk.company

    #ลบ StockStone ใน Stock ด้วย
    ssn = StockStone.objects.filter(stk = stk)
    for sn in ssn:
        items = StockStoneItem.objects.filter(ssn = sn)
        items.delete()

    ssn.delete()
    stk.delete()

    updateTotalStockInMonthByDate(previous_day, tmp_company)#ดึงข้อมูล stock ก่อนหน้ามาเพื่อ update วันถัดไป

    return redirect('viewStock')

@login_required(login_url='login')
def removeStockStone(request, ssn_id):

    #ลบ ProductionLossItem ใน Production ด้วย
    ssn = StockStone.objects.get(id = ssn_id)
    stock_id = ssn.stk

    #ดึงข้อมูล stock ก่อนหน้ามาเพื่อ update วันถัดไป
    previous_day = Stock.objects.filter(
        created__lt = ssn.stk.created, company = ssn.stk.company
    ).aggregate(max_date=Max('created'))['max_date']
    tmp_company = ssn.stk.company

    items = StockStoneItem.objects.filter(ssn = ssn)
    items.delete()

    ssn.delete()

    updateTotalStockInMonthByDate(previous_day, tmp_company)#ดึงข้อมูล stock ก่อนหน้ามาเพื่อ update วันถัดไป
    return HttpResponseRedirect(reverse('editStep2Stock', args=(stock_id,)))

@login_required(login_url='login')
def createStock(request):
    active = request.session['company_code']
    company = BaseCompany.objects.get(code = active)

    base_stock_source = BaseStockSource.objects.all().order_by('step')
    StockStoneItemFormSet = modelformset_factory(StockStoneItem, fields=('source', 'quantity'), extra=len(base_stock_source), widgets={})
    
    if request.method == 'POST':
        form = StockForm(request.POST)
        ss_form = StockStoneForm(request.POST)
        formset = StockStoneItemFormSet(request.POST)
        if form.is_valid() and ss_form.is_valid() and formset.is_valid():
            form = form.save()

            ssn = ss_form.save()
            ssn.stk = form
            ssn.save()

            total = 0
            formset_instances = formset.save(commit=False)
            for instance in formset_instances:
                instance.ssn = ssn

                if instance.quantity:
                    if instance.source.symbol == "+":
                        total += instance.quantity
                    elif instance.source.symbol == "-":
                        total -= instance.quantity
                else:
                    instance.quantity = 0
                instance.save()

            ssn.total = total
            ssn.save()

            ss_item = StockStoneItem.objects.filter(ssn = ssn.pk)
            for i in ss_item:
                updateTotalStockInMonth(i.id)#คำนวนยอดยกมา จากวันก่อนและคำนวน total stock ใหม่

            return HttpResponseRedirect(reverse('editStep2Stock', args=(ssn.stk,)))
    else:
        form = StockForm(initial={'company': company})
        ss_form = StockStoneForm()
        formset = StockStoneItemFormSet(queryset=StockStoneItem.objects.none())

    context = {'stock_page':'active', 'form': form, 'ss_form': ss_form, 'formset' : formset, 'base_stock_source': base_stock_source, active :"active", 'disabledTab' : 'disabled', 'is_edit_stock': is_edit_stock(request.user)}
    return render(request, "stock/createStock.html",context)

@login_required(login_url='login')
def editStep2Stock(request, stock_id):
    active = request.session['company_code']
    company = BaseCompany.objects.get(code = active)

    base_stock_source = BaseStockSource.objects.all().order_by('step')
    StockStoneItemFormSet = modelformset_factory(StockStoneItem, fields=('source', 'quantity'), extra=len(base_stock_source), widgets={})
    
    try:
        stock_data = Stock.objects.get(id=stock_id)
    except Stock.DoesNotExist:
        return redirect('viewProduction')

    ssn_data = StockStone.objects.filter(stk=stock_data)

    if request.method == 'POST':
        form = StockForm(request.POST, instance=stock_data)
        ss_form = StockStoneForm(request.POST)
        formset = StockStoneItemFormSet(request.POST)
        
        if form.is_valid() and ss_form.is_valid() and formset.is_valid():
            form = form.save()

            ssn = ss_form.save(commit=False)
            if  ss_form.cleaned_data.get('stone'):
                ssn.stk = form
                ssn.save()

                total = 0
                formset_instances = formset.save(commit=False)
                for instance in formset_instances:
                    instance.ssn = ssn

                    if instance.quantity:
                        if instance.source.symbol == "+":
                            total += instance.quantity
                        elif instance.source.symbol == "-":
                            total -= instance.quantity
                    else:
                        instance.quantity = 0
                    instance.save()

                ssn.total = total
                ssn.save()

            ss_item = StockStoneItem.objects.filter(ssn__stk = stock_id)
            for i in ss_item:
                updateTotalStockInMonth(i.id)#คำนวนยอดยกมา จากวันก่อนและคำนวน total stock ใหม่

            return HttpResponseRedirect(reverse('editStep2Stock', args=(stock_id,)))
    else:
        form = StockForm(instance=stock_data)
        ss_form = StockStoneForm()
        formset = StockStoneItemFormSet(queryset=StockStoneItem.objects.none())

    context = {'stock_page':'active', 'form': form, 'ss_form': ss_form, 'formset' : formset, 'base_stock_source': base_stock_source, 'ssn_data': ssn_data,'stock_data':stock_data, active :"active", 'disabledTab' : 'disabled', 'is_edit_stock': is_edit_stock(request.user)}
    return render(request, "stock/editStep2Stock.html",context)

@login_required(login_url='login')
def editStockStoneItem(request, stock_id, ssn_id):
    active = request.session['company_code']
    company = BaseCompany.objects.get(code = active)

    base_stock_source = BaseStockSource.objects.all().order_by('step')
    
    try:
        stock_data = Stock.objects.get(id=stock_id)
    except Stock.DoesNotExist:
        return redirect('viewProduction')

    ssn_data = StockStone.objects.filter(stk = stock_id)#ssn all in stock id
    data = StockStone.objects.get(id = ssn_id)#id edit

    if request.method == 'POST':
        form = StockForm(request.POST, instance=stock_data)
        ss_form = StockStoneForm(request.POST, instance=data)
        formset = StockStoneItemInlineFormset(request.POST, instance=data)
        
        if form.is_valid() and ss_form.is_valid() and formset.is_valid():
            form = form.save()

            ssn = ss_form.save(commit=False)
            if  ss_form.cleaned_data.get('stone'):
                ssn.stk = form
                ssn.save()

                formset_instances = formset.save(commit=False)
                for instance in formset_instances: #อันนี้ไม่มี deleted_objects นะ
                    if instance.quantity is None:
                        instance.quantity = 0
                    instance.save()

                # add function calculate total stock
                ssn.total = calculateTotalStock(ssn_id)
                ssn.save()

            
            ss_item = StockStoneItem.objects.filter(ssn__stk = stock_id)
            for i in ss_item:
                updateTotalStockInMonth(i.id)#คำนวนยอดยกมา จากวันก่อนและคำนวน total stock ใหม่

            return HttpResponseRedirect(reverse('editStep2Stock', args=(stock_id,)))
    else:
        form = StockForm(instance=stock_data)
        ss_form = StockStoneForm(instance=data)
        formset = StockStoneItemInlineFormset(instance=data)

    context = {'stock_page':'active', 'form': form, 'ss_form': ss_form, 'formset' : formset, 'base_stock_source': base_stock_source, 'ssn_data': ssn_data, 'ss_id': data.id, 'ss_stone_id': data.stone.base_stone_type_id, 'stock_data':stock_data, active :"active", 'disabledTab' : 'disabled', 'is_edit_stock': is_edit_stock(request.user)}
    return render(request, "stock/editStockStoneItem.html",context)

def calculateTotalStock(ssn_id):
    total = 0
    items = StockStoneItem.objects.filter(ssn = ssn_id)
    for i in items:
        if i.quantity:
            if i.source.symbol == "+":
                total += i.quantity
            elif i.source.symbol == "-":
                total -= i.quantity
    return total

#จำลองยอด stock รายวันของชนิดหินหนึ่งๆ ในเดือนของ created โดยแทนที่ค่าของวันที่กำลังแก้ไข/เพิ่มด้วย submitted_items
#แล้วไล่คำนวณยอดยกมาต่อไปยังวันถัดไปในเดือนแบบเดียวกับ updateTotalStockInMonth แต่ไม่บันทึกลงฐานข้อมูล
def calcPreviewStockInMonth(company_id, created, stone_id, submitted_items):
    if isinstance(created, str):
        created = datetime.strptime(created, "%Y-%m-%d").date()
    first_date = created.replace(day=1)
    last_date = first_date + relativedelta(months=1, days=-1)

    source_symbol = {s.id: s.symbol for s in BaseStockSource.objects.all()}

    ssn_qs = StockStone.objects.filter(
        stone_id = stone_id, stk__company_id = company_id, stk__created__range = (first_date, last_date)
    ).exclude(stk__created = created).select_related('stk').prefetch_related('stockstoneitem_set').order_by('stk__created')

    days = {}
    for ssn in ssn_qs:
        items = {}
        for it in ssn.stockstoneitem_set.all():
            items[it.source_id] = it.quantity or Decimal('0')
        days[ssn.stk.created] = items

    #แทนที่วันที่กำลังแก้ไข/เพิ่มด้วยค่าที่กรอกในฟอร์ม (ยังไม่บันทึก)
    target_items = {}
    for it in submitted_items:
        try:
            sid = int(it.get('source'))
            qty = Decimal(str(it.get('quantity') or 0))
        except (TypeError, ValueError, InvalidOperation):
            continue
        target_items[sid] = qty
    days[created] = target_items

    result = []
    old_total = None
    for day in sorted(days.keys()):
        items = dict(days[day])
        if old_total is not None:
            items[1] = old_total #ยกมาจากยอดของวันก่อนหน้า (แทนที่ค่าที่กรอกไว้ เหมือนกับตอนบันทึกจริง)

        day_total = Decimal('0')
        for sid, qty in items.items():
            symbol = source_symbol.get(sid)
            if symbol == "+":
                day_total += qty
            elif symbol == "-":
                day_total -= qty

        result.append({
            'date': day.strftime('%Y-%m-%d'),
            'total': float(day_total),
            'is_target': day == created,
            'warning': day_total < 0,
        })
        old_total = day_total

    return result

@login_required(login_url='login')
def previewStockInMonth(request):
    company = request.GET.get('company')
    created = request.GET.get('created')
    stone = request.GET.get('stone')
    sources = request.GET.getlist('source[]')
    quantities = request.GET.getlist('quantity[]')

    if not (company and created and stone):
        return JsonResponse({'days': [], 'stone_name': '', 'has_warning': False})

    #จำกัดให้ดู preview ได้เฉพาะบริษัทที่ user คนนี้มีสิทธิเห็นเท่านั้น (กัน IDOR)
    user_profile = UserProfile.objects.get(user = request.user.id)
    allowed_company_ids = BaseCompany.objects.filter(userprofile = user_profile).values_list('id', flat=True)
    try:
        company_id = int(company)
    except (TypeError, ValueError):
        return JsonResponse({'days': [], 'stone_name': '', 'has_warning': False})
    if company_id not in allowed_company_ids:
        return JsonResponse({'days': [], 'stone_name': '', 'has_warning': False}, status=403)

    submitted_items = [{'source': s, 'quantity': q} for s, q in zip(sources, quantities)]

    try:
        days = calcPreviewStockInMonth(company_id, created, stone, submitted_items)
    except ValueError:
        return JsonResponse({'days': [], 'stone_name': '', 'has_warning': False})

    stone_obj = BaseStoneType.objects.filter(base_stone_type_id = stone).first()
    stone_name = str(stone_obj) if stone_obj else ''

    data = {
        'days': days,
        'stone_name': stone_name,
        'has_warning': any(d['warning'] for d in days),
    }
    return JsonResponse(data)

def searchStockInDay(request):
    if 'created' in request.GET and 'company' in request.GET and 'stock_id' in request.GET:
        created =  request.GET.get('created')
        company =  request.GET.get('company')
        stock_id =  request.GET.get('stock_id')

        if stock_id == '':
            have_stock = Stock.objects.filter(company = company, created = created).exists()
        else:
            have_stock = Stock.objects.filter(~Q(id = stock_id), company = company, created = created).exists()
    data = {
        'have_stock' :have_stock,
    }
    return JsonResponse(data)

def searchPortStockInDay(request):
    if 'created' in request.GET and 'company' in request.GET and 'stock_id' in request.GET:
        created =  request.GET.get('created')
        company =  request.GET.get('company')
        stock_id =  request.GET.get('stock_id')

        if stock_id == '':
            have_stock = PortStock.objects.filter(company = company, created = created).exists()
        else:
            have_stock = PortStock.objects.filter(~Q(id = stock_id), company = company, created = created).exists()
    data = {
        'have_stock' :have_stock,
    }
    return JsonResponse(data)

def searchDataWeightToStock(request):
    if 'created' in request.GET and 'company' in request.GET and 'stone' in request.GET:
        created =  request.GET.get('created')
        company =  request.GET.get('company')
        stone =  request.GET.get('stone')

        if stone:
            stone_name = BaseStoneType.objects.get(base_stone_type_id = stone).base_stone_type_name

        sell = 0
        prod = 0
        alert = ""
        #ยกมา
        try:
            latest_date = StockStone.objects.filter(
                stk__created__lt=created, stk__company=company, stone=stone
            ).aggregate(max_date=Max('stk__created'))['max_date']

            # Get the records with that latest date
            quot = StockStone.objects.filter(
                stk__created=latest_date, stk__company=company, stone=stone
            ).values('total').first()['total'] or Decimal('0.0')

        except TypeError or StockStone.DoesNotExist:
            quot = Decimal('0.0')

        #ผลิต
        prod = StoneEstimateItem.objects.filter(se__created = created, stone_type = stone, se__company = company).aggregate(s=Sum("total"))["s"] or Decimal('0.0')

        #ขาย
        sell = Weight.objects.filter(~Q(site = '200PL') & ~Q(site = '300PL'), bws__company = company, bws__weight_type = 1, stone_type = stone, date = created).aggregate(s=Sum("weight_total"))["s"] or Decimal('0.0')

        #อนุเคราะห์ (ปลายทาง 300PL)
        aid = Weight.objects.filter(bws__company = company, bws__weight_type = 1, stone_type = stone, date = created, site = '300PL').aggregate(s=Sum("weight_total"))["s"] or Decimal('0.0')

        if stone:
            if quot == 0:
                alert += "ยกมา : ไม่มียอดยกมาของ "+ str(stone_name) +" วันก่อนหน้านี้<br>"
            if prod == 0:
                alert += "ผลิต : ไม่มีการคีย์ประมาณการณ์หิน หรือไม่มีรายการชั่งผลิตของ "+ str(stone_name) +" ในวันนี้<br>"
            if sell == 0:
                alert += "ขาย : ไม่มีรายการชั่งขายของ "+ str(stone_name) +" ในวันนี้<br>"

    data = {'sell' : sell, 'prod' : prod, 'aid' : aid, 'quot': quot, 'alert' : alert}
    return JsonResponse(data)

def exportExcelStockStoneInDashboard(request):
    active = request.session['company_code']
    company_in = findCompanyIn(request)
    company = BaseCompany.objects.get(code = active)

    end_created = request.session['db_end_date']
    start_created = request.session['db_start_date']

    my_q = Q()
    if company.biz.id == 1: #ธุรกิจเหมือง
        if start_created is not None:
            my_q &= Q(ssn__stk__created__gte = start_created)
        if end_created is not None:
            my_q &=Q(ssn__stk__created__lte = end_created)
        my_q &= Q(ssn__stk__company__code__in = company_in)
    elif company.biz.id == 2: #ธุรกิจท่าเรือ
        if start_created is not None:
            my_q &= Q(pss__ps__created__gte = start_created)
        if end_created is not None:
            my_q &=Q(pss__ps__created__lte = end_created)
        my_q &= Q(pss__ps__company__code__in = company_in)

    #เปลี่ยนออกเป็น ดึงรายงานของเดือนนั้นๆเท่านั้น
    startDate = datetime.strptime(start_created, "%Y-%m-%d").date()
    endDate = datetime.strptime(end_created, "%Y-%m-%d").date()

    #สร้าง list ระหว่าง start_date และ end_date
    list_date = [startDate+timedelta(days=x) for x in range((endDate-startDate).days + 1)]

    response = excelStockStone(request, my_q, list_date)
    return response

def exportExcelStockStone(request):
    active = request.session['company_code']
    company_in = findCompanyIn(request)
    company = BaseCompany.objects.get(code = active)

    start_created = request.GET.get('start_created') or None
    end_created = request.GET.get('end_created') or None

    my_q = Q()
    if company.biz.id == 1: #ธุรกิจเหมือง
        if start_created is not None:
            my_q &= Q(ssn__stk__created__gte = start_created)
        if end_created is not None:
            my_q &=Q(ssn__stk__created__lte = end_created)
        my_q &= Q(ssn__stk__company__code__in = company_in)
    elif company.biz.id == 2: #ธุรกิจท่าเรือ
        if start_created is not None:
            my_q &= Q(pss__ps__created__gte = start_created)
        if end_created is not None:
            my_q &=Q(pss__ps__created__lte = end_created)
        my_q &= Q(pss__ps__company__code__in = company_in)
        my_q &= ~Q(total = 0) & ~Q(total__isnull = True) #แสดงเฉพาะลูกค้าที่มี stock คงเหลือ (total != 0)

    current_date_time = datetime.today()
    previous_date_time = current_date_time - timedelta(days=1)

    startDate = datetime.strptime(start_created or startDateInMonth(previous_date_time.strftime('%Y-%m-%d')), "%Y-%m-%d").date()
    endDate = datetime.strptime(end_created or previous_date_time.strftime('%Y-%m-%d'), "%Y-%m-%d").date()

    #สร้าง list ระหว่าง start_date และ end_date
    list_date = [startDate+timedelta(days=x) for x in range((endDate-startDate).days + 1)]

    response = excelStockStone(request, my_q, list_date)
    return response


def excelStockStone(request, my_q, list_date):
    active = request.session['company_code']
    company_in = findCompanyIn(request)
    company = BaseCompany.objects.get(code = active)

    if company.biz.id == 1: #ธุรกิจเหมือง
        data = StockStoneItem.objects.filter(my_q).order_by('ssn__stk__created', 'source__id', 'ssn__stone__base_stone_type_id').values_list('ssn__stk__created', 'ssn__stone__base_stone_type_name', 'source__name', 'quantity', 'ssn__total', 'ssn__note')
    elif company.biz.id == 2: #ธุรกิจท่าเรือ
        data = PortStockStoneItem.objects.filter(my_q).order_by('pss__ps__created', 'cus__customer_id', 'pss__stone__base_stone_type_id').values_list('pss__ps__created', 'pss__stone__base_stone_type_name', 'cus__customer_name', 'total', 'pss__total', 'pss__note')

    # Create a new workbook and get the active worksheet
    workbook = openpyxl.Workbook()
    worksheet = workbook.active

    if data:
        worksheet.cell(row=1, column=1, value='Date')
        worksheet.merge_cells(start_row=1, start_column = 1, end_row=2, end_column=1)

        date_style = NamedStyle(name='custom_datetime', number_format='DD/MM/YYYY')
        
        # Create a set of all unique mill and stone values
        # สร้าง source (ลูกค้า/ที่มา) แยกตามชนิดหิน เพื่อไม่ให้ขึ้นคอลัมน์ลูกค้าที่ไม่มีข้อมูลของหินชนิดนั้น
        stones = set()
        stone_sources = {}
        for item in data:
            stones.add(item[1])
            stone_sources.setdefault(item[1], set()).add(item[2])

        stone_col_list = []

        # Create a list of colors for each line_type
        stone_colors = [generate_pastel_color() for i  in range(len(stones) + 1)]

        column_index = 2
        for st in stones:
            sources_for_st = stone_sources.get(st, set())
            worksheet.cell(row=1, column=column_index, value=f'Stock {st}')
            worksheet.merge_cells(start_row=1, start_column = column_index, end_row=1, end_column=(column_index + len(sources_for_st) + 2) - 1 )

            cell = worksheet.cell(row=1, column=column_index)
            cell.alignment = Alignment(horizontal='center')

            info = {}
            info['st'] = st
            info['strat_col'] = column_index
            info['end_col'] = column_index + len(sources_for_st) + 2
            stone_col_list.append(info)

            #อัพเดทจำนวน col ตามที่มา
            column_index += len(sources_for_st) + 2

        #set color in header in row 1-2
        for row in worksheet.iter_rows(min_row=1, max_row=2):
            # Set the background color for each cell in the column
            for cell in row:
                #cell.border = Border(top=side, bottom=side, left=side, right=side)
                cell.alignment = Alignment(horizontal='center')
                line_index = next((i for i, info in enumerate(stone_col_list) if info['strat_col'] <= cell.column < info['end_col']), 0)
                fill_color = stone_colors[line_index % len(stone_colors)]
                fill = PatternFill(start_color=fill_color, fill_type="solid")
                cell.fill = fill

        # Write headers row 2 to the worksheet
        column_index = 2
        for st in stones:
            for sou in stone_sources.get(st, set()):
                worksheet.cell(row=2, column=column_index, value=sou).alignment = Alignment(horizontal='center')
                column_index += 1

            worksheet.cell(row=2, column=column_index, value= 'Total').alignment = Alignment(horizontal='center')
            worksheet.cell(row=2, column=column_index).font = Font(bold=True, color="FF0000")
            column_index += 1

            worksheet.cell(row=2, column=column_index, value= 'หมายเหตุ').alignment = Alignment(horizontal='center')
            column_index += 1


        # Create a dictionary to store data by date, mill, and stone
        date_data = {}

        # Loop through the data and populate the dictionary  
        for item in data:
            date = item[0]
            stone = item[1]
            source = item[2]
            quantity = item[3]
            total = item[4]  # Assuming the 5th column is ssn__total
            note = item[5] if len(item) > 5 and item[5] else ''

            if date not in date_data:
                date_data[date] = {}

            if stone not in date_data[date]:
                date_data[date][stone] = {'sources': {}, 'total': 0, 'note': ''}

            date_data[date][stone]['sources'][source] = quantity
            date_data[date][stone]['total'] = total  # Store the total for this stone
            if note:
                date_data[date][stone]['note'] = note

        row_index = 3
        for idl, ldate in enumerate(list_date):
            #เขียนวันที่ใน worksheet column 1
            worksheet.cell(row=idl+3, column=1, value=ldate).style = date_style
            worksheet.cell(row=idl+3, column=1).alignment = Alignment(horizontal='center')

            for date, stone_data in date_data.items():
                #เขียน weight total ของแต่ละหินใน worksheet
                if worksheet.cell(row=idl+3, column = 1).value == date:
                    column_index = 2
                    for st in stones:
                        source_data = stone_data.get(st, {}).get('sources', {})
                        total_value = stone_data.get(st, {}).get('total', '')
                        note_value = stone_data.get(st, {}).get('note', '')

                        # Write quantities by source
                        for sou in stone_sources.get(st, set()):
                            value = source_data.get(sou, '')
                            worksheet.cell(row=idl + 3, column=column_index, value=value).number_format = '#,##0.00'
                            column_index += 1

                        # Write the ssn__total value for the stone
                        worksheet.cell(row=idl + 3, column=column_index, value=total_value).number_format = '#,##0.00'
                        worksheet.cell(row=idl + 3, column=column_index).font = Font(bold=True, color="FF0000")
                        column_index += 1

                        # Write the note value for the stone
                        worksheet.cell(row=idl + 3, column=column_index, value=note_value).alignment = Alignment(horizontal='left')
                        column_index += 1
            row_index += 1

        worksheet.cell(row=row_index, column=1, value='รวมทั้งสิ้น')
        sum_by_col = Decimal('0.00')
        for col in range(2, column_index):
            col_header = worksheet.cell(row=2, column=col).value
            if col_header == 'ยกมา' or col_header == 'Total' or col_header == 'หมายเหตุ':#ยกมา, Total, และ หมายเหตุ ไม่ต้อง show ใน รวมทั้งสิ้น
                worksheet.cell(row=row_index, column=col, value="")
            else:
                for row in range(3, row_index):
                    val = worksheet.cell(row=row, column=col).value
                    if val is not None and val != '':
                        try:
                            sum_by_col = sum_by_col + Decimal(str(val))
                        except Exception:
                            pass
                worksheet.cell(row=row_index, column=col, value=sum_by_col).number_format = '#,##0.00'
                worksheet.cell(row=row_index, column=col).font = Font(bold=True, color="FF0000")
            sum_by_col = Decimal('0.00')

        # Set the column widths
        for column_cells in worksheet.columns:
            max_length = 0
            column = column_cells[2].column_letter
            for cell in column_cells:
                try:
                    if len(str(cell.value)) > max_length:
                        max_length = len(cell.value)
                except:
                    pass
            adjusted_width = (max_length + 2) * 1.2
            worksheet.column_dimensions[column].width = adjusted_width
            worksheet.column_dimensions[column].height = 20

        side = Side(border_style='thin', color='000000')
        set_border(worksheet, side)
        worksheet.freeze_panes = "B3" #freeze
    else:
        worksheet.cell(row = 1, column = 1, value = f'ไม่มีข้อมูล Stock หินของเดือนนี้')

    # Save workbook into memory
    output = BytesIO()
    workbook.save(output)
    output.seek(0)

    size = output.getbuffer().nbytes

    # Generator to stream file in chunks
    def file_iterator(buffer, chunk_size=8192):
        while True:
            data = buffer.read(chunk_size)
            if not data:
                break
            yield data

    response = StreamingHttpResponse(
        file_iterator(output),
        content_type="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
    )
    response["Content-Disposition"] = f'attachment; filename="stock_stone_({active}).xlsx"'
    response["Content-Length"] = str(size)
    return response

@login_required(login_url='login')
def viewGasPrice(request):
    #active : active คือแท็ปบริษัท active
    try:
        active = request.session['company_code']
        company_in = findCompanyIn(request)
    except:
        return redirect('logout')
    
    data = GasPrice.objects.filter(company__code__in = company_in).order_by('-created')

    #กรองข้อมูล
    myFilter = GasPriceFilter(request.GET, queryset = data)
    data = myFilter.qs

    #สร้าง page
    p = Paginator(data, 10)
    page = request.GET.get('page')
    gas_price = p.get_page(page)

    context = {'ts_page':'active', 'gas_price': gas_price,'filter':myFilter, active :"active",}
    return render(request, "transport/viewGasPrice.html", context)

def createGasPrice(request):
    active = request.session['company_code']
    company = BaseCompany.objects.get(code = active)

    if request.method == 'POST':
        form = GasPriceForm(request.POST)
        if form.is_valid():
            gp = form.save()

            calculateTotalGasPriceById(gp.pk) #คำนวณราคาต้นทุน และราคาขายรวมของวันนั้นๆ
            calculateGasPriceInWeight(gp.pk) #คำนวณราคาต้นทุน และราคาขายรวมของแต่ละ weight id
            return redirect('viewGasPrice')
    else:
        form = GasPriceForm(initial={'company': company})

    context = {'ts_page':'active', 'form': form, active :"active", 'disabledTab' : 'disabled'}
    return render(request, "transport/createGasPrice.html",context)

def editGasPrice(request, gp_id):
    active = request.session['company_code']
    company = BaseCompany.objects.get(code = active)

    data = GasPrice.objects.get(id = gp_id)#id edit
    #เช็คข้อมูล หากเปลี่ยนวันที่
    created_old = data.created
    if request.method == 'POST':
        form = GasPriceForm(request.POST, instance=data)
        if form.is_valid():
            gp = form.save()

            calculateTotalGasPriceById(gp.pk) #คำนวณราคาต้นทุน และราคาขายรวมของวันนั้นๆ
            calculateGasPriceInWeight(gp.pk) #คำนวณราคาต้นทุน และราคาขายรวมของแต่ละ weight id

            checkDateChangeGasPrice(created_old, gp.pk)#ถ้าเปลี่ยนวันที่ oil_cost, oil_sell ของวันก่อนต้องเป็น 0
            return redirect('viewGasPrice')
    else:
        form = GasPriceForm(instance=data)

    context = {'ts_page':'active', 'form': form, 'gp': data , active :"active", 'disabledTab' : 'disabled'}
    return render(request, "transport/editGasPrice.html",context)

def checkDateChangeGasPrice(created_old, gp_id):
    gp = GasPrice.objects.get(id = gp_id)
    if created_old != gp.created:
        try:
            weight = Weight.objects.filter(date = created_old, bws__weight_type = 1, bws__company = gp.company, oil_content__gt = 0)
            #weight.update(oil_cost = 0, oil_sell = 0) เอาราคาทุนน้ำมัน ออกก่อน 13/02/2025
            weight.update(oil_sell = 0)
        except Weight.DoesNotExist:
            pass

def calculateTotalGasPriceById(gp_id):
    try:
        gp = GasPrice.objects.get(id = gp_id)
        sum_oil = Weight.objects.filter(date = gp.created, bws__weight_type = 1, bws__company = gp.company).aggregate(s=Sum("oil_content"))["s"] or Decimal('0.0')
        #gp.total_cost = gp.cost * sum_oil เอาราคาทุนน้ำมัน ออกก่อน 13/02/2025
        gp.total_sell = gp.sell * sum_oil
        gp.save()
    except GasPrice.DoesNotExist or Weight.DoesNotExist:
        pass

def calculateGasPriceInWeight(gp_id):
    try:
        gp = GasPrice.objects.get(id = gp_id)
        oil = Weight.objects.filter(date = gp.created, bws__weight_type = 1, bws__company = gp.company, oil_content__gt = 0)
        for ol in oil:
            #ol.oil_cost = ol.oil_content * gp.cost เอาราคาทุนน้ำมัน ออกก่อน 13/02/2025
            ol.oil_sell = ol.oil_content * gp.sell
            ol.save()
    except GasPrice.DoesNotExist or Weight.DoesNotExist:
        pass

def removeGasPrice(request, gp_id):
    gp = GasPrice.objects.get(id = gp_id)

    #set oil_cost และ oil_sell = 0 กรณีลบ GasPrice
    try:
        weight = Weight.objects.filter(date = gp.created, bws__weight_type = 1, bws__company = gp.company, oil_content__gt = 0)
        #weight.update(oil_cost = 0, oil_sell = 0) เอาราคาทุนน้ำมัน ออกก่อน 13/02/2025
        weight.update(oil_sell = 0)
    except Weight.DoesNotExist:
        pass

    gp.delete()
    return redirect('viewGasPrice')

def searchGasPrice(request):
    if 'created' in request.GET and 'gp_id' in request.GET and 'company' in request.GET:
        created =  request.GET.get('created')
        gp_id =  request.GET.get('gp_id')
        company =  request.GET.get('company')

        #if gp_id == '' create mode , else edit mode
        if gp_id == '':
            have_gas_price = GasPrice.objects.filter(company__code = company, created = created).exists()
        else:
            have_gas_price = GasPrice.objects.filter(~Q(id = gp_id),company__code = company, created = created).exists()
        #ดึง cost และ sell
        gp = GasPrice.objects.filter(company__code = company).order_by('-created').values('cost', 'sell').first()
        
    data = {
        'have_gas_price' :have_gas_price,
        'cost': gp['cost'],
        'sell': gp['sell'],
    }
    
    return JsonResponse(data)

def exportExcelGasPriceTransport(request):
    active = request.session['company_code']
    company_in = findCompanyIn(request)

    start_created = request.GET.get('start_created') or None
    end_created = request.GET.get('end_created') or None

    date_object = datetime.today()
    previous_date_time = date_object - timedelta(days=1)

    if end_created is None:
        end_created = previous_date_time.strftime('%Y-%m-%d')
    if start_created is None:
        start_created = startDateInMonth(end_created)

    my_q = Q()
    if start_created is not None:
        my_q &= Q(date__gte=start_created)
    if end_created is not None:
        my_q &= Q(date__lte=end_created)

    my_q &= Q(oil_content__gt=0, bws__weight_type=1, bws__company__code__in=company_in)

    queryset = Weight.objects.filter(my_q).values(
        'car_team__car_team_name', 'customer__customer_name', 'car_registration_name',
        'mill__mill_name', 'site__base_site_name', 'stone_type__base_stone_type_name'
    ).annotate(
        num_rows=Count('weight_id'), 
        sum_weight=Sum('weight_total'),
        sum_oil=Sum('oil_content'),
        price_per_unit=ExpressionWrapper(
            Sum('oil_sell') / Sum('oil_content'),
            output_field = models.DecimalField()
        ), sum_oil_sell=Sum('oil_sell')
    ).order_by('car_team__car_team_name')
    
    df = pd.DataFrame(list(queryset))

    df.columns = [
        'ทีม', 'ลูกค้า', 'ทะเบียน', 'ต้นทาง', 'ปลายทาง', 'ชนิดหิน', 
        'จำนวนเที่ยว', 'น้ำหนักรวม (ตัน)', 'น้ำมันรวม (ลิตร)',
        'ราคาขายต่อหน่วย', 'ยอดขาย'
    ]
    
    df.fillna({'ทีม': '(ไม่มีทีม)'}, inplace=True)

    grouped = df.groupby('ทีม', dropna=False)
    result = []

    for name, group in grouped:
        result.append(group)
        subtotal = pd.DataFrame({
            'ทีม': [f'รวมทีม {name}'],
            'ลูกค้า': [''], 'ทะเบียน': [''], 'ต้นทาง': [''], 'ปลายทาง': [''], 'ชนิดหิน': [''],
            'จำนวนเที่ยว': [group['จำนวนเที่ยว'].sum()],
            'น้ำหนักรวม (ตัน)': [group['น้ำหนักรวม (ตัน)'].sum()],
            'น้ำมันรวม (ลิตร)': [group['น้ำมันรวม (ลิตร)'].sum()],
            'ราคาขายต่อหน่วย': [group['ราคาขายต่อหน่วย'].sum()],
            'ยอดขาย': [group['ยอดขาย'].sum()],
        })
        result.append(subtotal)

    df = pd.concat(result, ignore_index=True)

    total_row = pd.DataFrame({
        'ทีม': ['รวมทั้งหมด'], 'ลูกค้า': [''], 'ทะเบียน': [''], 'ต้นทาง': [''], 'ปลายทาง': [''], 'ชนิดหิน': [''],
        'จำนวนเที่ยว': [df.loc[df['ทีม'].str.contains('รวมทีม', na=False) == False, 'จำนวนเที่ยว'].sum()],
        'น้ำหนักรวม (ตัน)': [df.loc[df['ทีม'].str.contains('รวมทีม', na=False) == False, 'น้ำหนักรวม (ตัน)'].sum()],
        'น้ำมันรวม (ลิตร)': [df.loc[df['ทีม'].str.contains('รวมทีม', na=False) == False, 'น้ำมันรวม (ลิตร)'].sum()],
        'ราคาขายต่อหน่วย': [df.loc[df['ทีม'].str.contains('รวมทีม', na=False) == False, 'ราคาขายต่อหน่วย'].sum()],
        'ยอดขาย': [df.loc[df['ทีม'].str.contains('รวมทีม', na=False) == False, 'ยอดขาย'].sum()],
    })

    df = pd.concat([df, total_row], ignore_index=True)

    df[['น้ำหนักรวม (ตัน)']] = df[[
        'น้ำหนักรวม (ตัน)'
    ]].applymap(lambda x: f"{x:,.3f}" if pd.notna(x) else "")

    df[['น้ำมันรวม (ลิตร)', 'ยอดขาย']] = df[[
        'น้ำมันรวม (ลิตร)', 'ยอดขาย'
    ]].applymap(lambda x: f"{x:,.2f}" if pd.notna(x) else "")

    df[['ราคาขายต่อหน่วย']] = df[[
        'ราคาขายต่อหน่วย'
    ]].applymap(lambda x: f"{x:,.4f}" if pd.notna(x) else "")

    # Create an Excel response with openpyxl
    output = BytesIO()
    output.seek(0)
	
    response = HttpResponse(
        output.getvalue(),
        content_type='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet'
    )
    response['Content-Disposition'] = f'attachment; filename=GasPriceTransport({active}) {start_created} to {end_created}.xlsx'

    # Write to Excel with openpyxl engine
    with pd.ExcelWriter(response, engine='openpyxl') as writer:
        df.to_excel(writer, index=False)

        # Get the workbook and sheet
        workbook = writer.book
        sheet = workbook.active

        # Bold subtotal and total row
        for row in sheet.iter_rows(min_row=2, max_row=sheet.max_row):
            for cell in row:
                if 'รวมทีม' in str(cell.value) or 'รวมทั้งหมด' in str(cell.value):
                    row_number = cell.row  # Get the row number
                    # Bold and red font
                    bold_red_font = Font(bold=True, color="FF0000")

                    # Apply to columns A, G, H, I, J, K in the same row
                    for col in ['A', 'G', 'H', 'I', 'J', 'K']:
                        sheet[f"{col}{row_number}"].font = bold_red_font


        right_align = Alignment(horizontal="right")
        for col in ['H', 'I', 'J', 'K']:  # Columns for numbers
            for cell in sheet[col]:  # Iterate through all cells in that column
                cell.alignment = right_align

    return response


def exportWeightFixBug(request):
    active = request.session['company_code']
    company_in = findCompanyIn(request)

    start_created = request.GET.get('start_created') or None
    end_created = request.GET.get('end_created') or None
    weight_type = request.GET.get('weight_type') or None

    current_date_time = datetime.today()
    previous_date_time = current_date_time - timedelta(days=1)

    if start_created is None and end_created is None:
        start_created = previous_date_time.strftime("%Y-%m-%d")
        end_created = previous_date_time.strftime("%Y-%m-%d")

    my_q = Q()
    if start_created is not None:
        my_q &= Q(date__gte = start_created)
    if end_created is not None:
        my_q &=Q(date__lte = end_created)
    if weight_type is not None:
        my_q &=Q(bws__weight_type = weight_type)

    my_q &=Q(bws__company__code__in = company_in)

    queryset = Weight.objects.filter(Q(mill_id__isnull = False) & my_q).exclude(mill_name=F('mill__mill_name'))
    if not queryset.exists():
        return HttpResponse("No data to export.")

    data = {'weight_id': queryset.values_list('weight_id', flat=True),
            'docid': queryset.values_list('doc_id', flat=True),
            'docdat': queryset.values_list('date', flat=True),
            'local_mill_name': queryset.values_list('mill_name', flat=True),
            'wrong_mill_id': queryset.values_list('mill_id', flat=True),
            'center_mill_name': queryset.values_list('mill__mill_name', flat=True),
            'bws': queryset.values_list('bws', flat=True),
            }

    df = pd.DataFrame(data)

    response = HttpResponse(content_type='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet')
    response['Content-Disposition'] = f'attachment; filename=weight_fix_bug({active}) '+ start_created + " to "+ end_created +'.xlsx'

    df.to_excel(response, index=False, engine='openpyxl')

    return response


def exportWeightHistoryFixBug(request):
    active = request.session['company_code']
    company_in = findCompanyIn(request)

    start_created = request.GET.get('start_created') or None
    end_created = request.GET.get('end_created') or None
    weight_type = request.GET.get('weight_type') or None

    current_date_time = datetime.today()
    previous_date_time = current_date_time - timedelta(days=1)

    if start_created is None and end_created is None:
        start_created = previous_date_time.strftime("%Y-%m-%d")
        end_created = previous_date_time.strftime("%Y-%m-%d")

    my_q = Q()
    if start_created is not None:
        my_q &= Q(date__gte = start_created)
    if end_created is not None:
        my_q &=Q(date__lte = end_created)
    if weight_type is not None:
        my_q &=Q(bws__weight_type = weight_type)

    my_q &=Q(bws__company__code__in = company_in)

    queryset = WeightHistory.objects.filter(Q(mill_id__isnull = False) & my_q).exclude(mill_name=F('mill__mill_name'))
    if not queryset.exists():
        return HttpResponse("No data to export.")

    data = {'weight_id': queryset.values_list('weight_id', flat=True),
            'docid': queryset.values_list('doc_id', flat=True),
            'docdat': queryset.values_list('date', flat=True),
            'local_mill_name': queryset.values_list('mill_name', flat=True),
            'wrong_mill_id': queryset.values_list('mill_id', flat=True),
            'center_mill_name': queryset.values_list('mill__mill_name', flat=True),
            'bws': queryset.values_list('bws', flat=True),
            }

    df = pd.DataFrame(data)

    response = HttpResponse(content_type='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet')
    response['Content-Disposition'] = f'attachment; filename=weight_history_fix_bug({active}) '+ start_created + " to "+ end_created +'.xlsx'

    df.to_excel(response, index=False, engine='openpyxl')

    return response

def searchDataWeightInDay(request):
    alert = ""
    if 'created' in request.GET and 'company' in request.GET:
        created = request.GET.get('created')
        company = request.GET.get('company')
        mode = request.GET.get('mode')

        if mode == '1':
            have_weight = Weight.objects.filter(date = created, bws__weight_type = 1, bws__company__code = company).exists()
            if not have_weight:
                alert = "ไม่มีรายการชั่งขายของวันนี้ กรุณา uploade รายการชั่งของวันที่ "+ str(created) + " มาก่อน"
        if mode == '2':
            have_weight = Weight.objects.filter(date = created, bws__weight_type = 2, bws__company__code = company).exists()
            if not have_weight:
                alert = "ไม่มีรายการชั่งผลิตวันนี้ กรุณา uploade รายการชั่งของวันที่ "+ str(created) + " มาก่อน"

    data = {'alert' : alert, 'have_weight': have_weight,}
    return JsonResponse(data)

#ค้นหา น้ำหนักจากตาชั่งเข้าโรงโม่ และ จากโรงโม่อืน เพื่อ Estimate
def searchWeightBySite(request):
    scale = Decimal('0.0')
    other = Decimal('0.0')

    if 'created' in request.GET and 'company' in request.GET and 'site' in request.GET:
        created = request.GET.get('created')
        company = request.GET.get('company')
        site = request.GET.get('site')

        #จากตาชั่งเข้าโรงโม่
        scale = Weight.objects.filter(date = created, bws__weight_type = 2, bws__company__code = company, site = site).aggregate(s=Sum("weight_total"))["s"] or Decimal('0.0')
        #จากโรงโม่อืน
        other =  StoneEstimateItem.objects.filter(se__created = created, se__company__code = company, site_id = site).aggregate(s=Sum("qty_site"))["s"] or Decimal('0.0')
        if other == 0.0:
            other =  StoneEstimateItem.objects.filter(se__created = created, se__company__code = company, nd_site_id = site).aggregate(s=Sum("nd_qty_site"))["s"] or Decimal('0.0')

    data = {'scale': scale, 'other': other}
    return JsonResponse(data)

def exportExcelPercentEstimate(request):
    active = request.session['company_code']
    company_in = findCompanyIn(request)

    start_created = request.GET.get('start_created') or None
    end_created = request.GET.get('end_created') or None
    site = request.GET.get('site') or None

    my_q = Q()
    if start_created is not None:
        my_q &= Q(se__created__gte = start_created)
    if end_created is not None:
        my_q &=Q(se__created__lte = end_created)
    if site is not None:
        my_q &=Q(se__site = site)

    my_q &= Q(se__company__code__in = company_in)
   
    current_date_time = datetime.today()
    previous_date_time = current_date_time - timedelta(days=1)

    startDate = datetime.strptime(start_created or startDateInMonth(previous_date_time.strftime('%Y-%m-%d')), "%Y-%m-%d").date()
    endDate = datetime.strptime(end_created or previous_date_time.strftime('%Y-%m-%d'), "%Y-%m-%d").date()

    #สร้าง list ระหว่าง start_date และ end_date
    list_date = [startDate+timedelta(days=x) for x in range((endDate-startDate).days + 1)]

    response = excelPercentEstimate(request, my_q, list_date)
    return response

def excelPercentEstimate(request, my_q, list_date):
    active = request.session['company_code']
    company_in = findCompanyIn(request)

    stone_id = StoneEstimateItem.objects.filter(Q(percent__gt = 0) & my_q).values_list('stone_type__base_stone_type_id', flat=True).order_by('stone_type__base_stone_type_id').distinct() #ดึงเฉพาะ stone_id ที่มีการคีย์ percent > 0
    data = StoneEstimateItem.objects.filter(Q(stone_type__in = stone_id) & my_q).order_by('se__created', 'se__site', 'stone_type').values_list('se__created', 'se__site__base_site_name', 'stone_type__base_stone_type_name', 'percent')

    # Create a new workbook and get the active worksheet
    workbook = openpyxl.Workbook()
    worksheet = workbook.active

    if data:
        worksheet.cell(row=1, column=1, value='Date')
        worksheet.merge_cells(start_row=1, start_column = 1, end_row=2, end_column=1)

        date_style = NamedStyle(name='custom_datetime', number_format='DD/MM/YYYY')
        
        # Create a set of all unique mill and stone values
        sites = set()
        stones = set()
        for item in data:
            sites.add(item[1])
            stones.add(item[2]) 

        site_col_list = []
        
        # Create a list of colors for each line_type
        site_colors = [generate_pastel_color() for i  in range(len(sites) + 1)]

        column_index = 2
        for st in sites:
            worksheet.cell(row=1, column=column_index, value=f'เปอร์เซ็นต์การผลิตหิน {st}')
            worksheet.merge_cells(start_row=1, start_column = column_index, end_row=1, end_column=(column_index + len(stones) + 1) -1 )
            
            cell = worksheet.cell(row=1, column=column_index)
            cell.alignment = Alignment(horizontal='center')

            info = {}
            info['st'] = st
            info['strat_col'] = column_index
            info['end_col'] = column_index + len(stones) + 1 
            site_col_list.append(info)

            #อัพเดทจำนวน col ตามที่มา
            column_index += len(stones) + 1

        #set color in header in row 1-2
        for row in worksheet.iter_rows(min_row=1, max_row=2):
            # Set the background color for each cell in the column
            for cell in row:
                #cell.border = Border(top=side, bottom=side, left=side, right=side)
                cell.alignment = Alignment(horizontal='center')
                line_index = (cell.column - 2) // (len(stones) + 1)
                fill_color = site_colors[line_index % len(site_colors)]
                fill = PatternFill(start_color=fill_color, fill_type="solid")
                cell.fill = fill

        # Write headers row 2 to the worksheet
        column_index = 2
        for st in sites:
            for sou in stones:
                worksheet.cell(row=2, column=column_index, value=sou).alignment = Alignment(horizontal='center')
                column_index += 1
            
            worksheet.cell(row=2, column=column_index, value= 'Total').alignment = Alignment(horizontal='center')
            worksheet.cell(row=2, column=column_index).font = Font(bold=True, color="FF0000")
            column_index += 1
                
        # Create a dictionary to store data by date, mill, and stone
        date_data = {}

        # Loop through the data and populate the dictionary  
        for item in data:
            date = item[0]
            site = item[1]
            stone = item[2]
            value = item[3]

            if date not in date_data:
                date_data[date] = {}

            if site not in date_data[date]:
                date_data[date][site] = {}

            date_data[date][site][stone] = value

        row_index = 3
        for idl, ldate in enumerate(list_date):
            #เขียนวันที่ใน worksheet column 1
            worksheet.cell(row=idl+3, column=1, value=ldate).style = date_style
            worksheet.cell(row=idl+3, column=1).alignment = Alignment(horizontal='center')

            for date, site_data in date_data.items():
                #เขียน weight total ของแต่ละหินใน worksheet
                if worksheet.cell(row=idl+3, column = 1).value == date:
                    column_index = 2
                    for site in sites:
                        sum_value = 0
                        stone_data = site_data.get(site, {})
                        for stone in stones:
                            value = stone_data.get(stone, '')
                            try:
                                value = Decimal(value) / 100
                                sum_value += value
                                cell = worksheet.cell(row=idl+3, column=column_index, value=value)
                                cell.number_format = '0%'
                            except (InvalidOperation, TypeError):
                                worksheet.cell(row=idl+3, column=column_index, value='')
                            column_index += 1
                        
                        worksheet.cell(row=idl + 3, column=column_index, value = sum_value).number_format = '0%'
                        worksheet.cell(row=idl + 3, column=column_index).font = Font(bold=True, color="FF0000")
                        column_index += 1
                    #row_index += 1
            row_index += 1

        # Set the column widths
        for column_cells in worksheet.columns:
            max_length = 0
            column = column_cells[2].column_letter
            for cell in column_cells:
                try:
                    if len(str(cell.value)) > max_length:
                        max_length = len(cell.value)
                except:
                    pass
            adjusted_width = (max_length + 2) * 1.2
            if column == 'A':
                worksheet.column_dimensions[column].width = 15
            else:
                worksheet.column_dimensions[column].width = adjusted_width
            worksheet.column_dimensions[column].height = 20

        side = Side(border_style='thin', color='000000')
        set_border(worksheet, side)
        worksheet.freeze_panes = "B3" #freeze
    else:
        worksheet.cell(row = 1, column = 1, value = f'ไม่มีข้อมูลผลิตหินประจำวันของเดือนนี้')

    # Save workbook into memory
    output = BytesIO()
    workbook.save(output)
    output.seek(0)

    size = output.getbuffer().nbytes

    # Generator to stream file in chunks
    def file_iterator(buffer, chunk_size=8192):
        while True:
            data = buffer.read(chunk_size)
            if not data:
                break
            yield data

    response = StreamingHttpResponse(
        file_iterator(output),
        content_type="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
    )
    response["Content-Disposition"] = f'attachment; filename="percent_estimate({active}).xlsx"'
    response["Content-Length"] = str(size)

    # Save the workbook to the response
    #workbook.save(response)
    return response

@login_required(login_url='login')
def viewPortStock(request):
    #active : active คือแท็ปบริษัท active
    try:
        active = request.session['company_code']
        company_in = findCompanyIn(request)
    except:
        return redirect('logout')

    data = PortStock.objects.filter(company__code__in = company_in).order_by('-created')

    #กรองข้อมูล
    myFilter = PortStockFilter(request.GET, queryset = data)
    data = myFilter.qs

    #สร้าง page
    p = Paginator(data, 10)
    page = request.GET.get('page')
    stock = p.get_page(page)

    context = {'port_stock_page':'active', 'stock': stock,'filter':myFilter, active :"active",}
    return render(request, "portStock/viewPortStock.html",context)

@login_required(login_url='login')
def createPortStock(request):
    active = request.session['company_code']
    company = BaseCompany.objects.get(code = active)

    #ลูกค้าทั้งหมดที่เปิดใช้ port stock ใช้เป็น choices ของ select (รวมลูกค้าที่ยังไม่เคยมี stock ด้วย เผื่อกดเพิ่มแถวใหม่)
    all_cus_objs = list(BaseCustomer.objects.filter(is_port_stock = True))

    #แสดงเฉพาะลูกค้าที่เคยมี stock คงเหลือ (total != 0) ใน PortStockStone เก่าของบริษัทนี้ เป็นแถวเริ่มต้น
    cus_ids_with_stock = PortStockStoneItem.objects.filter(
        pss__ps__company = company, cus__is_port_stock = True
    ).exclude(total = 0).exclude(total__isnull = True).values_list('cus_id', flat = True).distinct()
    cus_objs = list(BaseCustomer.objects.filter(customer_id__in = cus_ids_with_stock))
    cus_qs = cus_objs

    PortStockStoneItemFormSet = modelformset_factory(PortStockStoneItem, fields=('cus', 'quoted', 'receive', 'pay', 'loss', 'other', 'sell_cus', 'total'), extra=len(cus_qs) + 1, can_delete=True,)

    if request.method == 'POST':
        form = PortStockForm(request.POST)
        ss_form = PortStockStoneForm(request.POST)
        formset = PortStockStoneItemFormSet(request.POST)
        set_port_stock_cus_choices(formset, all_cus_objs)
        if form.is_valid() and ss_form.is_valid() and formset.is_valid():
            form = form.save()

            pss = ss_form.save()
            pss.ps = form
            pss.save()

            formset_instances = formset.save(commit=False)
            for obj in formset.deleted_objects:
                obj.delete()

            seen_cus_ids = set()
            for instance in formset_instances:
                if instance.cus_id:
                    if instance.cus_id in seen_cus_ids:
                        continue #กันบันทึกลูกค้าซ้ำในการ submit เดียวกัน
                    seen_cus_ids.add(instance.cus_id)
                instance.pss = pss
                instance.save()

            psi = PortStockStoneItem.objects.filter(pss = pss.pk)
            for i in psi:
                updateTotalPortStockInMonth(i.id)#คำนวนยอดยกมา จากวันก่อนและคำนวน total stock ใหม่

            return HttpResponseRedirect(reverse('editStep2PortStock', args=(pss.ps,)))
    else:
        form = PortStockForm(initial={'company': company})
        ss_form = PortStockStoneForm()
        formset = PortStockStoneItemFormSet(queryset=PortStockStoneItem.objects.none())
        set_port_stock_cus_choices(formset, all_cus_objs)

    context = {'port_stock_page':'active', 'form': form, 'ss_form': ss_form, 'formset' : formset, 'cus_qs': cus_qs, active :"active", 'disabledTab' : 'disabled', 'is_edit_stock': is_edit_stock(request.user)}
    return render(request, "portStock/createPortStock.html", context)

@login_required(login_url='login')
def editStep2PortStock(request, stock_id):
    active = request.session['company_code']

    try:
        stock_data = PortStock.objects.get(id=stock_id)
    except PortStock.DoesNotExist:
        return redirect('viewPortStock')

    #ลูกค้าทั้งหมดที่เปิดใช้ port stock ใช้เป็น choices ของ select (รวมลูกค้าที่ยังไม่เคยมี stock ด้วย เผื่อกดเพิ่มแถวใหม่)
    all_cus_objs = list(BaseCustomer.objects.filter(is_port_stock = True))

    #แสดงเฉพาะลูกค้าที่เคยมี stock คงเหลือ (total != 0) ใน PortStockStone เก่าของบริษัทนี้ เป็นแถวเริ่มต้น
    cus_ids_with_stock = PortStockStoneItem.objects.filter(
        pss__ps__company = stock_data.company, cus__is_port_stock = True
    ).exclude(total = 0).exclude(total__isnull = True).values_list('cus_id', flat = True).distinct()
    cus_objs = list(BaseCustomer.objects.filter(customer_id__in = cus_ids_with_stock))
    cus_qs = cus_objs

    PortStockStoneItemFormSet = modelformset_factory(PortStockStoneItem, fields=('cus', 'quoted', 'receive', 'pay', 'loss', 'other', 'sell_cus', 'total'), extra=len(cus_qs) + 1, can_delete=True,)

    ssn_data = PortStockStone.objects.filter(ps=stock_data).select_related('stone').prefetch_related(
        Prefetch('portstockstoneitem_set', queryset=PortStockStoneItem.objects.select_related('cus'))
    )

    if request.method == 'POST':
        form = PortStockForm(request.POST, instance=stock_data)
        ss_form = PortStockStoneForm(request.POST)
        formset = PortStockStoneItemFormSet(request.POST)
        set_port_stock_cus_choices(formset, all_cus_objs)

        if form.is_valid() and ss_form.is_valid() and formset.is_valid():
            form = form.save()

            pss = ss_form.save(commit=False)
            if  ss_form.cleaned_data.get('stone'):
                pss.ps = form
                pss.save()

                formset_instances = formset.save(commit=False)
                for obj in formset.deleted_objects:
                    obj.delete()

                seen_cus_ids = set()
                for instance in formset_instances:
                    if instance.cus_id:
                        if instance.cus_id in seen_cus_ids:
                            continue #กันบันทึกลูกค้าซ้ำในการ submit เดียวกัน
                        seen_cus_ids.add(instance.cus_id)
                    instance.pss = pss
                    instance.save()

            psi = PortStockStoneItem.objects.filter(pss__ps = stock_id)
            for i in psi:
                updateTotalPortStockInMonth(i.id)#คำนวนยอดยกมา จากวันก่อนและคำนวน total stock ใหม่

            return HttpResponseRedirect(reverse('editStep2PortStock', args=(stock_id,)))
    else:
        form = PortStockForm(instance=stock_data)
        ss_form = PortStockStoneForm()
        formset = PortStockStoneItemFormSet(queryset=PortStockStoneItem.objects.none())
        set_port_stock_cus_choices(formset, all_cus_objs)

    context = {'port_stock_page':'active', 'form': form, 'ss_form': ss_form, 'formset' : formset, 'cus_qs': cus_qs, 'ssn_data': ssn_data,'stock_data':stock_data, active :"active", 'disabledTab' : 'disabled', 'is_edit_stock': is_edit_stock(request.user)}
    return render(request, "portStock/editStep2PortStock.html",context)

@login_required(login_url='login')
def editPortStockStoneItem(request, stock_id, pss_id):
    active = request.session['company_code']
    company = BaseCompany.objects.get(code = active)

    cus_objs = list(BaseCustomer.objects.filter(is_port_stock = True))
    cus_qs = cus_objs

    try:
        stock_data = PortStock.objects.get(id=stock_id)
    except PortStock.DoesNotExist:
        return redirect('viewPortStock')

    ssn_data = PortStockStone.objects.filter(ps = stock_id).select_related('stone').prefetch_related(
        Prefetch('portstockstoneitem_set', queryset=PortStockStoneItem.objects.select_related('cus'))
    )#ssn all in stock id
    data = PortStockStone.objects.select_related('stone', 'ps').get(id = pss_id)#id edit

    old_pay = Weight.objects.filter(stone_type = data.stone, site__store = 3, bws__company = company, bws__weight_type = 1, date = data.ps.created).aggregate(total=Sum("weight_total"))['total'] or Decimal('0.00')

    if request.method == 'POST':
        form = PortStockForm(request.POST, instance=stock_data)
        ss_form = PortStockStoneForm(request.POST, instance=data)
        formset = PortStockStoneItemInlineFormset(request.POST, instance=data)
        set_port_stock_cus_choices(formset, cus_objs)

        if form.is_valid() and ss_form.is_valid() and formset.is_valid():
            form = form.save()

            ssn = ss_form.save(commit=False)
            if  ss_form.cleaned_data.get('stone'):
                ssn.ps = form
                ssn.save()

                formset_instances = formset.save(commit=False)
                for obj in formset.deleted_objects:
                    obj.delete()

                #กันบันทึกลูกค้าซ้ำใน pss เดียวกัน (ลูกค้าที่มี stock item อยู่แล้ว ห้ามสร้างซ้ำ)
                #หากมีอยู่แล้ว ให้เอาค่าที่กรอกในแถวใหม่ไปอัพเดตรายการเดิมแทนการสร้างซ้ำ (กันข้อมูลหาย)
                existing_items_by_cus = {
                    item.cus_id: item for item in PortStockStoneItem.objects.filter(pss = ssn).exclude(
                        id__in = [instance.pk for instance in formset_instances if instance.pk]
                    )
                }

                merge_fields = ['quoted', 'receive', 'pay', 'loss', 'other', 'sell_cus', 'total']
                seen_cus_ids = set()
                for instance in formset_instances:
                    if instance.quoted is None:
                        instance.quoted = 0

                    if not instance.pk and instance.cus_id and instance.cus_id in existing_items_by_cus:
                        existing_item = existing_items_by_cus[instance.cus_id]
                        for field_name in merge_fields:
                            setattr(existing_item, field_name, getattr(instance, field_name))
                        existing_item.save()
                        continue

                    if not instance.pk and instance.cus_id and instance.cus_id in seen_cus_ids:
                        continue #ลูกค้านี้ถูกบันทึกไปแล้วในแถวอื่นของการ submit นี้ กันสร้างซ้ำ

                    if instance.cus_id:
                        seen_cus_ids.add(instance.cus_id)
                    instance.save()

            psi = PortStockStoneItem.objects.filter(pss__ps = stock_id)
            for i in psi:
                updateTotalPortStockInMonth(i.id)#คำนวนยอดยกมา จากวันก่อนและคำนวน total stock ใหม่

            return HttpResponseRedirect(reverse('editStep2PortStock', args=(stock_id,)))
    else:
        form = PortStockForm(instance=stock_data)
        ss_form = PortStockStoneForm(instance=data)
        formset = PortStockStoneItemInlineFormset(instance=data)
        set_port_stock_cus_choices(formset, cus_objs)

    context = {'stock_page':'active', 'form': form, 'ss_form': ss_form, 'formset' : formset, 'base_stock_source': cus_qs, 'ssn_data': ssn_data, 'ss_id': data.id, 'ss_stone_id': data.stone.base_stone_type_id, 'stock_data':stock_data, active :"active", 'disabledTab' : 'disabled', 'is_edit_stock': is_edit_stock(request.user), 'old_pay': old_pay}
    return render(request, "portStock/editPortStockStoneItem.html",context)

@login_required(login_url='login')
def removePortStock(request, stock_id):
    ps = PortStock.objects.get(id = stock_id)

    #ดึงข้อมูล stock ก่อนหน้ามาเพื่อ update วันถัดไป
    previous_day = PortStock.objects.filter(
        created__lt = ps.created, company = ps.company
    ).aggregate(max_date=Max('created'))['max_date']
    tmp_company = ps.company

    #ลบ StockStone ใน Stock ด้วย
    pss = PortStockStone.objects.filter(ps = ps)
    for i in pss:
        items = PortStockStoneItem.objects.filter(pss = i)
        items.delete()

    pss.delete()
    ps.delete()

    updateTotalPortStockInMonthByDate(previous_day, tmp_company)#ดึงข้อมูล stock ก่อนหน้ามาเพื่อ update วันถัดไป

    return redirect('viewPortStock')

@login_required(login_url='login')
def removePortStockStone(request, pss_id):

    #ลบ ProductionLossItem ใน Production ด้วย
    pss = PortStockStone.objects.get(id = pss_id)
    stock_id = pss.ps

    #ดึงข้อมูล stock ก่อนหน้ามาเพื่อ update วันถัดไป
    previous_day = PortStock.objects.filter(
        created__lt = pss.ps.created, company = pss.ps.company
    ).aggregate(max_date=Max('created'))['max_date']
    tmp_company = pss.ps.company

    items = PortStockStoneItem.objects.filter(pss = pss)
    items.delete()

    pss.delete()

    updateTotalPortStockInMonthByDate(previous_day, tmp_company)#ดึงข้อมูล stock ก่อนหน้ามาเพื่อ update วันถัดไป
    return HttpResponseRedirect(reverse('editStep2PortStock', args=(stock_id,)))


def searchDataWeightToPortStock(request):
    if 'created' in request.GET and 'company' in request.GET and 'stone' in request.GET:
        created =  request.GET.get('created')
        company =  request.GET.get('company')
        stone =  request.GET.get('stone')

        if stone:
            stone_name = BaseStoneType.objects.get(base_stone_type_id = stone).base_stone_type_name

        cus_id = BaseCustomer.objects.filter(is_port_stock = True).values_list('customer_id', flat=True)

        alert = ""

        #ยกมา
        try:
            latest_date = PortStockStone.objects.filter(
                ps__created__lt=created, ps__company=company, stone=stone
            ).aggregate(max_date=Max('ps__created'))['max_date']

            # Get the records with that latest date
            quot = PortStockStoneItem.objects.filter(
               pss__ps__created=latest_date, pss__ps__company=company, pss__stone=stone
            ).values('cus__customer_id', 'total')

        except TypeError or StockStone.DoesNotExist:
            quot = PortStockStoneItem.objects.none()

        #รับเข้า
        receive = Weight.objects.filter(
            stone_type=stone,
            customer__in=cus_id,
            bws__company=company,
            bws__weight_type=1,
            date=created
        ).exclude(
            mill_name__contains='สต็อก'
        ).exclude(
            mill_name__contains='สต๊อก'
        ).exclude(
            mill_name__contains='สต็อค'
        ).values('customer__customer_id').annotate(total=Sum("weight_total"))

        #จ่ายภายลงเรือ ดึงจำนวนที่ลงเรือทั้งหมดตามชนิดหิน
        pay = Weight.objects.filter(stone_type = stone, site__store = 3, bws__company = company, bws__weight_type = 1, date = created).aggregate(total=Sum("weight_total"))['total'] or Decimal('0.00')

        if stone:
            if not quot:
                alert += "ยกมา : ไม่มียอดยกมาของ "+ str(stone_name) +" วันก่อนหน้านี้<br>"
            if not receive:
                alert += "รับเข้า : ไม่มีการ uplode รายการชั่ง หรือไม่มีการรับเข้าของ "+ str(stone_name) +" ในวันนี้<br>"

    data = {'list_quot': list(quot), 'list_receive': list(receive), 'pay': pay, 'alert' : alert}
    return JsonResponse(data)

def exportExcelTransport(request):
    active = request.session['company_code']
    company_in = findCompanyIn(request)
    company = BaseCompany.objects.get(code = active)

    start_created = request.GET.get('start_created') or None
    end_created = request.GET.get('end_created') or None

    current_date_time = datetime.today()
    previous_date_time = current_date_time - timedelta(days=1)

    if start_created is None and end_created is None:
        start_created = previous_date_time.strftime("%Y-%m-%d")
        end_created = previous_date_time.strftime("%Y-%m-%d")

    my_q = Q()
    if start_created is not None:
        my_q &= Q(date__gte=start_created)
    if end_created is not None:
        my_q &= Q(date__lte=end_created)

    my_q &= Q(car_team__isnull = False, bws__weight_type=1, bws__company__code__in=company_in)

    queryset = Weight.objects.filter(my_q).annotate(
        weight_range=Case(
            When(weight_total__lt=35, then=Value('น้อยกว่า 35')),
            When(weight_total__gte=35, weight_total__lt=40, then=Value('แบก 35 - 40')),
            When(weight_total__gte=40, then=Value('แบก 40 up')),
            output_field=models.CharField(),
        )
    ).values(
        'car_team__car_team_name',
        'customer__customer_name',
        'bws__company__name',
        'weight_range',
        'stone_type__base_stone_type_name',
    ).annotate(
        num_rows=Count('weight_id'),
        ori_sum_weight=Sum('origin_weight'),
        sum_weight=Sum('weight_total'),
    ).annotate(
        pay_weight=Sum(
            Case(
                When(origin_weight__lt=F('weight_total'), then=F('origin_weight')),
                default = F('weight_total'),
                output_field = models.DecimalField(),
            )
        ),
        diff_weight = ExpressionWrapper(Sum('weight_total') - Sum('origin_weight'), output_field= models.DecimalField()) 
    ).order_by('car_team__car_team_name')
    

    if not queryset.exists():
        return HttpResponse("No data to export.")

    # Convert to DataFrame
    df = pd.DataFrame.from_records(queryset)

    # Rename fields
    df.rename(columns={
        'car_team__car_team_name': 'ทีม',
        'customer__customer_name': 'ลูกค้า',
        'bws__company__name': 'บริษัท',
        'stone_type__base_stone_type_name': 'ชนิดหิน',
        'num_rows': 'จำนวนเที่ยว',
        'ori_sum_weight': 'น้ำหนักต้นทางรวม (ตัน)',
        'sum_weight': 'น้ำหนักปลายทางรวม (ตัน)',
        'pay_weight': 'น้ำหนักที่จ่าย (ตัน)',
        'diff_weight': 'ส่วนต่าง (ตัน)',
        'weight_range': 'ช่วงน้ำหนัก'
    }, inplace=True)

    # Add column "ต้นทาง - ปลายทาง"
    if company.biz.id == 1: #ธุรกิจเหมือง
        df['ต้นทาง - ปลายทาง'] = df['บริษัท'] + ' - ' + df['ลูกค้า']
    elif company.biz.id == 2: #ธุรกิจท่าเรือ
        df['ต้นทาง - ปลายทาง'] = df['ลูกค้า'] + ' - ' + df['บริษัท']

    # Keep only needed columns
    df = df[['ทีม', 'ต้นทาง - ปลายทาง', 'ช่วงน้ำหนัก', 'ชนิดหิน', 'จำนวนเที่ยว', 'น้ำหนักต้นทางรวม (ตัน)', 'น้ำหนักปลายทางรวม (ตัน)', 'น้ำหนักที่จ่าย (ตัน)', 'ส่วนต่าง (ตัน)']]
    df['ทีม'].fillna('(ไม่มีทีม)', inplace=True)

    # Group by ทีม
    grouped = df.groupby('ทีม', dropna=False)
    result = []

    for name, group in grouped:
        team_header = pd.DataFrame({
            'ทีม': [name],
            'ต้นทาง - ปลายทาง': [''],
            'ช่วงน้ำหนัก': [''],
            'ชนิดหิน': [''],
            'จำนวนเที่ยว': [''],
            'น้ำหนักต้นทางรวม (ตัน)': [''],
            'น้ำหนักปลายทางรวม (ตัน)': [''],
            'น้ำหนักที่จ่าย (ตัน)': [''],
            'ส่วนต่าง (ตัน)': [''],
        })
        result.append(team_header)
        result.append(group.assign(ทีม=''))

        subtotal_row = pd.DataFrame({
            'ทีม': [f'รวมทีม {name}'],
            'ต้นทาง - ปลายทาง': [''],
            'ช่วงน้ำหนัก': [''],
            'ชนิดหิน': [''],
            'จำนวนเที่ยว': [group['จำนวนเที่ยว'].sum()],
            'น้ำหนักต้นทางรวม (ตัน)': [group['น้ำหนักต้นทางรวม (ตัน)'].sum()],
            'น้ำหนักปลายทางรวม (ตัน)': [group['น้ำหนักปลายทางรวม (ตัน)'].sum()],
            'น้ำหนักที่จ่าย (ตัน)': [group['น้ำหนักที่จ่าย (ตัน)'].sum()],
            'ส่วนต่าง (ตัน)': [group['ส่วนต่าง (ตัน)'].sum()],
        })
        result.append(subtotal_row)

    df_final = pd.concat(result, ignore_index=True)

    # Convert numeric columns (in case they are str)
    df_final['จำนวนเที่ยว'] = pd.to_numeric(df_final['จำนวนเที่ยว'], errors='coerce')
    df_final['น้ำหนักต้นทางรวม (ตัน)'] = pd.to_numeric(df_final['น้ำหนักต้นทางรวม (ตัน)'], errors='coerce')
    df_final['น้ำหนักปลายทางรวม (ตัน)'] = pd.to_numeric(df_final['น้ำหนักปลายทางรวม (ตัน)'], errors='coerce')
    df_final['น้ำหนักที่จ่าย (ตัน)'] = pd.to_numeric(df_final['น้ำหนักที่จ่าย (ตัน)'], errors='coerce')
    df_final['ส่วนต่าง (ตัน)'] = pd.to_numeric(df_final['ส่วนต่าง (ตัน)'], errors='coerce')

    # Grand total row
    data_rows = df_final[~df_final['ทีม'].str.contains('รวมทีม', na=False)]
    grand_total_row = pd.DataFrame({
        'ทีม': ['รวมทั้งหมด'],
        'ต้นทาง - ปลายทาง': [''],
        'ช่วงน้ำหนัก': [''],
        'ชนิดหิน': [''],
        'จำนวนเที่ยว': [data_rows['จำนวนเที่ยว'].sum()],
        'น้ำหนักต้นทางรวม (ตัน)': [data_rows['น้ำหนักต้นทางรวม (ตัน)'].sum()],
        'น้ำหนักปลายทางรวม (ตัน)': [data_rows['น้ำหนักปลายทางรวม (ตัน)'].sum()],
        'น้ำหนักที่จ่าย (ตัน)': [data_rows['น้ำหนักที่จ่าย (ตัน)'].sum()],
        'ส่วนต่าง (ตัน)': [data_rows['ส่วนต่าง (ตัน)'].sum()],
    })

    # Append grand total to bottom
    df_final = pd.concat([df_final, grand_total_row], ignore_index=True)

    output = BytesIO()
    output.seek(0)

    response = HttpResponse(
        output.getvalue(),
        content_type='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet'
    )
    response['Content-Disposition'] = f'attachment; filename=Transport({active}) {start_created} to {end_created}.xlsx'

    # Write Excel to memory buffer
    with BytesIO() as buffer:
        with pd.ExcelWriter(buffer, engine='openpyxl') as writer:
            df_final.to_excel(writer, index=False, sheet_name='รายงาน', startrow=1)  # ขยับข้อมูลลงไปเริ่มแถวที่ 1

            workbook = writer.book
            sheet = writer.sheets['รายงาน']
            sheet.freeze_panes = "A3" #freeze

            str_start = datetime.strptime(start_created, '%Y-%m-%d').strftime('%d/%m/%Y')
            str_end = datetime.strptime(end_created, '%Y-%m-%d').strftime('%d/%m/%Y')
            
            # เพิ่มชื่อรายงานในแถวแรก
            sheet.merge_cells('A1:I1')  # ปรับช่วงตามจำนวนคอลัมน์ของคุณ
            title_cell = sheet['A1']
            title_cell.value = f'รายงานค่าบรรทุก {company.name} วันที่ {str_start} - {str_end}'
            title_cell.font = Font(size=14, bold=True)
            title_cell.alignment = Alignment(horizontal='center', vertical='center')

            # Font styling
            bold_red_font = Font(bold=True, color="FF0000")
            right_align = Alignment(horizontal="right")
            thin_border = Border(
                left=Side(style='thin'),
                right=Side(style='thin'),
                top=Side(style='thin'),
                bottom=Side(style='thin')
            )

            for row in sheet.iter_rows(min_row=3, max_row=sheet.max_row):

                team_value = str(row[0].value)
                row_num = row[0].row

                #แถวที่เป็นชื่อทีม (ไม่ใช่ subtotal หรือ รวมทั้งหมด)
                if team_value and not team_value.startswith('รวม'):
                    # merge A:E
                    sheet.merge_cells(start_row=row_num, start_column=1, end_row=row_num, end_column=9)
                    for col in range(1, 10):  # A=1 ถึง E=10
                        cell = sheet.cell(row=row_num, column=col)
                        cell.font = Font(bold=True)
                        cell.alignment = Alignment(horizontal="left", vertical="center")
                        cell.border = thin_border

                #แถวรวมทีม / รวมทั้งหมด = สีแดงตัวหนา
                elif 'รวมทีม' in team_value or 'รวมทั้งหมด' in team_value:
                    for col_letter in ['A', 'B', 'C', 'D', 'E', 'F', 'G', 'H', 'I']:
                        sheet.column_dimensions[col_letter].width = 25
                        cell = sheet[f'{col_letter}{row_num}']
                        cell.font = bold_red_font

            #ชิดขวาเฉพาะตัวเลข
            for col_letter in ['E', 'F', 'G', 'H', 'I']:
                for cell in sheet[col_letter][1:]:  # [1:] เพื่อข้าม header
                    cell.alignment = right_align

        # Save to response
        response.write(buffer.getvalue())

    return response

def exportExcelTransportByCompanyInDashboard(request):
    active = request.session['company_code']
    company_in = findCompanyIn(request)

    end_created = request.session['db_end_date']
    start_created = request.session['db_start_date']

    my_q = Q()
    if start_created is not None:
        my_q &= Q(date__gte = start_created)
    if end_created is not None:
        my_q &=Q(date__lte = end_created)

    my_q &= Q(car_team__isnull = False, bws__weight_type=1)
    my_q &= ~Q(customer_name ='ยกเลิก')

    #เปลี่ยนออกเป็น ดึงรายงานของเดือนนั้นๆเท่านั้น
    startDate = datetime.strptime(start_created, "%Y-%m-%d").date()
    endDate = datetime.strptime(end_created, "%Y-%m-%d").date()

    response = excelTransportByCompany(request, my_q, start_created, end_created)
    return response

def excelTransportByCompany(request, my_q, start_created, end_created):
    str_start = datetime.strptime(start_created, '%Y-%m-%d').strftime('%d/%m/%Y')
    str_end = datetime.strptime(end_created, '%Y-%m-%d').strftime('%d/%m/%Y')

    transport_comp = ['SLC', 'SLT', 'CTM', 'KT', 'UNI', 'STPS', 'STPK', 'TYM']
    all_comp = BaseCompany.objects.filter(code__in=transport_comp).values('code', 'name')

    output = BytesIO()
    writer = pd.ExcelWriter(output, engine='openpyxl')
    has_data = False

    for comp in all_comp:
        sheet_name = comp['code'] + "-" + comp['name']
        my_q_with_comp = my_q & Q(bws__company__code=comp['code'], carry_type_name='ส่งให้')

        queryset = Weight.objects.filter(my_q_with_comp).values(
            'car_team__car_team_name', 'date', 'customer__customer_name',
            'site__base_site_name', 'stone_type__base_stone_type_name'
        ).annotate(
            num_rows=Count('weight_id'), 
            sum_weight=Sum('weight_total'),
            sum_amount_vat=Sum('amount_vat'),
        ).order_by('car_team__car_team_name')

        if queryset.exists():
            has_data = True

            df = pd.DataFrame(list(queryset))

            df.columns = [
                'ทีม','วันที่', 'ลูกค้า', 'ปลายทาง', 'ชนิดหิน', 
                'จำนวนเที่ยว', 'น้ำหนักรวม (ตัน)' , 'จำนวนเงินสุทธิ'
            ]

            if not df.empty:
                df['วันที่'] = pd.to_datetime(df['วันที่']).dt.strftime('%d/%m/%Y')
            
            df.fillna({'ทีม': '(ไม่มีทีม)'}, inplace=True)

            grouped = df.groupby('ทีม', dropna=False)
            result = []

            for name, group in grouped:
                result.append(group)
                subtotal = pd.DataFrame({
                    'ทีม': [f'รวมทีม {name}'],
                    'วันที่': [''],
                    'ลูกค้า': [''], 'ปลายทาง': [''], 'ชนิดหิน': [''],
                    'จำนวนเที่ยว': [group['จำนวนเที่ยว'].sum()],
                    'น้ำหนักรวม (ตัน)': [group['น้ำหนักรวม (ตัน)'].sum()],
                    'จำนวนเงินสุทธิ': [group['จำนวนเงินสุทธิ'].sum()],
                })
                result.append(subtotal)

            df = pd.concat(result, ignore_index=True)

            total_row = pd.DataFrame({
                'ทีม': ['รวมทั้งหมด'], 'วันที่': [''], 'ลูกค้า': [''], 'ปลายทาง': [''], 'ชนิดหิน': [''],
                'จำนวนเที่ยว': [df.loc[df['ทีม'].str.contains('รวมทีม', na=False) == False, 'จำนวนเที่ยว'].sum()],
                'น้ำหนักรวม (ตัน)': [df.loc[df['ทีม'].str.contains('รวมทีม', na=False) == False, 'น้ำหนักรวม (ตัน)'].sum()],
                'จำนวนเงินสุทธิ': [df.loc[df['ทีม'].str.contains('รวมทีม', na=False) == False, 'จำนวนเงินสุทธิ'].sum()],
            })

            df = pd.concat([df, total_row], ignore_index=True)

            df[['น้ำหนักรวม (ตัน)']] = df[[
                'น้ำหนักรวม (ตัน)'
            ]].applymap(lambda x: f"{x:,.2f}" if pd.notna(x) else "")

            df[['จำนวนเงินสุทธิ']] = df[[
                'จำนวนเงินสุทธิ'
            ]].applymap(lambda x: f"{x:,.2f}" if pd.notna(x) else "")

            safe_sheet_name = sheet_name[:31]  # Excel จำกัดชื่อ sheet 31 ตัวอักษร
            df.to_excel(writer, index=False, sheet_name=safe_sheet_name, startrow=1)  # เขียนเริ่มแถวที่ 2

    writer.close()

    # กลับไปอ่าน workbook จาก BytesIO เพื่อแก้ไขหัวตาราง
    output.seek(0)
    workbook = openpyxl.load_workbook(output)
    for comp in all_comp:
        sheet_name = (comp['code'] + "-" + comp['name'])[:31]
        if sheet_name in workbook.sheetnames:
            sheet = workbook[sheet_name]
            sheet.insert_rows(1)  # แทรกแถวก่อนหน้า
            sheet.merge_cells('A1:H1')  # ปรับช่วงตามจำนวนคอลัมน์
            sheet.freeze_panes = "A4" #freeze
            title_cell = sheet['A1']
            title_cell.value = f"รายงานขนส่งตามบริษัท {comp['name']}  วันที่ {str_start} - {str_end}"
            title_cell.font = Font(size=14, bold=True)
            title_cell.alignment = Alignment(horizontal='center', vertical='center')

            # Bold subtotal and total row
            for row in sheet.iter_rows(min_row=4, max_row=sheet.max_row):
                for cell in row:
                    if 'รวมทีม' in str(cell.value) or 'รวมทั้งหมด' in str(cell.value):
                        row_number = cell.row  # Get the row number
                        # Bold and red font
                        bold_red_font = Font(bold=True, color="FF0000")

                        # Apply to columns A, G, H, I, J, K in the same row
                        for col in ['A', 'F', 'G', 'H']:
                            sheet[f"{col}{row_number}"].font = bold_red_font

            right_align = Alignment(horizontal="right")
            for col in ['H', 'F', 'G', 'H']:  # Columns for numbers
                for cell in sheet[col]:  # Iterate through all cells in that column
                    cell.alignment = right_align

            for col_letter in ['A', 'B', 'C', 'D', 'E', 'F', 'G', 'H']:
                sheet.column_dimensions[col_letter].width = 25

    final_output = BytesIO()
    workbook.save(final_output)
    final_output.seek(0)

    response = HttpResponse(final_output.read(), content_type='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet')
    response['Content-Disposition'] = 'attachment; filename="transport_by_company.xlsx"'
    return response

def exportExcelTranToSellInDashboard(request):
    active = request.session['company_code']
    company_in = findCompanyIn(request)

    end_created = request.session['db_end_date']
    start_created = request.session['db_start_date']

    my_q = Q()
    if start_created is not None:
        my_q &= Q(date__gte = start_created)
    if end_created is not None:
        my_q &=Q(date__lte = end_created)

    my_q &= Q(bws__company__code__in = company_in)
    my_q &= ~Q(customer_name ='ยกเลิก')

    #เปลี่ยนออกเป็น ดึงรายงานของเดือนนั้นๆเท่านั้น
    startDate = datetime.strptime(start_created, "%Y-%m-%d").date()
    endDate = datetime.strptime(end_created, "%Y-%m-%d").date()

    #สร้าง list ระหว่าง start_date และ end_date
    list_date = [startDate+timedelta(days=x) for x in range((endDate-startDate).days + 1)]

    response = excelTranToSell(request, my_q, list_date)
    return response

def excelTranToSell(request, my_q, list_date):
    active = request.session['company_code']
    company_in = findCompanyIn(request)
    company = BaseCompany.objects.get(code = active)

    if company.biz.id == 1: #ธุรกิจเหมือง
        data1 = Weight.objects.filter(my_q, ~Q(site = '200PL') & ~Q(site = '300PL'), Q(customer__customer_name__contains='พอร์ท') | Q(customer__customer_name__contains='พอร์ต') | Q(customer__customer_name__contains='ท่าเรือ') , bws__weight_type = 1).order_by(
                                'date','customer','stone_type').values_list(
                                'date','customer_name', 'stone_type_name').annotate(
                                sum_weight_total = Sum('weight_total'))
        
        data2 = Weight.objects.filter(my_q, Q(site = '200PL') | Q(site = '300PL'), bws__weight_type = 1).order_by(
                                'date','site','stone_type').values_list(
                                'date','site_name', 'stone_type_name').annotate(
                                sum_weight_total = Sum('weight_total'))
        data = list(data1) + list(data2)

    # Create a new workbook and get the active worksheet
    workbook = openpyxl.Workbook()
    worksheet = workbook.active

    if data:
        worksheet.cell(row=1, column=1, value='Date')
        worksheet.merge_cells(start_row=1, start_column = 1, end_row=2, end_column=1)

        date_style = NamedStyle(name='custom_datetime', number_format='DD/MM/YYYY')
        
        # Create a set of all unique mill and cus values
        customer = set()
        stones = set()
        customer_data1 = [item[1] for item in data1]
        customer_data2 = [item[1] for item in data2]
        # ลบซ้ำภายในแต่ละกลุ่มก่อน
        customer_data1_unique = list(dict.fromkeys(customer_data1))
        customer_data2_unique = list(dict.fromkeys(customer_data2))

        # รวม โดยให้ data1 มาก่อน data2
        customer = customer_data1_unique + [st for st in customer_data2_unique if st not in customer_data1_unique]

        stones = list(dict.fromkeys([item[2] for item in data]))

        cus_col_list = []
        cus_colors = [generate_pastel_color() for _ in range(len(customer) + 1)]

        column_index = 2
        for st in customer:
            worksheet.cell(row=1, column=column_index, value=f'ยอดขนไป {st}')
            worksheet.merge_cells(start_row=1, start_column = column_index, end_row=1, end_column=(column_index + len(stones) + 1) -1 )
            
            cell = worksheet.cell(row=1, column=column_index)
            cell.alignment = Alignment(horizontal='center')

            info = {}
            info['st'] = st
            info['strat_col'] = column_index
            info['end_col'] = column_index + len(stones) + 1
            cus_col_list.append(info)

            #อัพเดทจำนวน col ตามที่มา
            column_index += len(stones) + 1

        #set color in header in row 1-2
        for row in worksheet.iter_rows(min_row=1, max_row=2):
            # Set the background color for each cell in the column
            for cell in row:
                #cell.border = Border(top=side, bottom=side, left=side, right=side)
                cell.alignment = Alignment(horizontal='center')
                line_index = (cell.column - 2) // (len(stones) + 1 )
                fill_color = cus_colors[line_index % len(cus_colors)]
                fill = PatternFill(start_color=fill_color, fill_type="solid")
                cell.fill = fill

        # Write headers row 2 to the worksheet
        column_index = 2
        for st in customer:
            for sou in stones:
                worksheet.cell(row=2, column=column_index, value=sou).alignment = Alignment(horizontal='center')
                column_index += 1
                
            worksheet.cell(row=2, column=column_index, value= 'Total').alignment = Alignment(horizontal='center')
            worksheet.cell(row=2, column=column_index).font = Font(bold=True, color="FF0000")
            column_index += 1


        # Create a dictionary to store data by date, mill, and cus
        date_data = {}

        # Loop through the data and populate the dictionary  
        for item in data:
            date = item[0]
            cus = item[1]
            stone = item[2]
            quantity = item[3]

            if date not in date_data:
                date_data[date] = {}

            if cus not in date_data[date]:
                date_data[date][cus] = {'stones': {}, 'total': 0}

            date_data[date][cus]['stones'][stone] = quantity
            date_data[date][cus]['total'] += quantity  # Store the total for this cus

        row_index = 3
        for idl, ldate in enumerate(list_date):
            #เขียนวันที่ใน worksheet column 1
            worksheet.cell(row=idl+3, column=1, value=ldate).style = date_style
            worksheet.cell(row=idl+3, column=1).alignment = Alignment(horizontal='center')

            for date, cus_data in date_data.items():
                #เขียน weight total ของแต่ละหินใน worksheet
                if worksheet.cell(row=idl+3, column = 1).value == date:
                    column_index = 2
                    for st in customer:
                        stone_data = cus_data.get(st, {}).get('stones', {})
                        total_value = cus_data.get(st, {}).get('total', '')

                        # Write quantities by stone
                        for sou in stones:
                            value = stone_data.get(sou, '')
                            worksheet.cell(row=idl + 3, column=column_index, value=value).number_format = '#,##0.00'
                            column_index += 1

                        # Write the ssn__total value for the cus
                        worksheet.cell(row=idl + 3, column=column_index, value=total_value).number_format = '#,##0.00'
                        worksheet.cell(row=idl + 3, column=column_index).font = Font(bold=True, color="FF0000")
                        column_index += 1
            row_index += 1

        worksheet.cell(row=row_index, column=1, value='รวมทั้งสิ้น')
        sum_by_col = Decimal('0.00')
        for col in range(2, column_index):
            for row in range(3, row_index):
                sum_by_col = sum_by_col + Decimal( worksheet.cell(row=row, column=col).value or '0.00' )
            worksheet.cell(row=row_index, column=col, value=sum_by_col).number_format = '#,##0.00'
            worksheet.cell(row=row_index, column=col).font = Font(bold=True, color="FF0000")
            sum_by_col = Decimal('0.00')

        # Set the column widths
        for column_cells in worksheet.columns:
            max_length = 0
            column = column_cells[2].column_letter
            for cell in column_cells:
                try:
                    if len(str(cell.value)) > max_length:
                        max_length = len(cell.value)
                except:
                    pass
            adjusted_width = (max_length + 2) * 1.2
            worksheet.column_dimensions[column].width = adjusted_width
            worksheet.column_dimensions[column].height = 20

        side = Side(border_style='thin', color='000000')
        set_border(worksheet, side)

    else:
        worksheet.cell(row = 1, column = 1, value = f'ไม่มีข้อมูลขนหินไปจำหน่ายหินของเดือนนี้')

    # Save workbook into memory
    output = BytesIO()
    workbook.save(output)
    output.seek(0)

    size = output.getbuffer().nbytes

    # Generator to stream file in chunks
    def file_iterator(buffer, chunk_size=8192):
        while True:
            data = buffer.read(chunk_size)
            if not data:
                break
            yield data

    response = StreamingHttpResponse(
        file_iterator(output),
        content_type="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
    )
    response["Content-Disposition"] = f'attachment; filename="tran_to_sell({active}).xlsx"'
    response["Content-Length"] = str(size)
    return response

@login_required(login_url='login')
def viewLoadingRate(request):
    #active : active คือแท็ปบริษัท active
    try:
        active = request.session['company_code']
        company_in = findCompanyIn(request)
    except:
        return redirect('logout')

    base_qs = LoadingRate.objects.filter(
        company__code__in=company_in
    )

    myFilter = LoadingRateFilter(request.GET, queryset=base_qs)
    data = myFilter.qs

    start_created = myFilter.form.cleaned_data.get('start_created')
    end_created = myFilter.form.cleaned_data.get('end_created')

    # fallback เฉพาะกรณี filter แล้วไม่เจอข้อมูล
    if not data.exists() and start_created:
        last_item = base_qs.order_by('-date_start_rate').first()

        # แสดงเฉพาะกรณี date_start_rate >= start_created
        if last_item.date_start_rate > start_created and last_item.date_start_rate > end_created:
            data = LoadingRate.objects.none()
        else:
            data = LoadingRate.objects.filter(pk=last_item.pk)

    #สร้าง page
    p = Paginator(data, 10)
    page = request.GET.get('page')
    lr = p.get_page(page)

    context = {'ldr_page':'active', 'lr': lr,'filter':myFilter, active :"active",}
    return render(request, "loadingRate/viewLoadingRate.html",context)

@login_required(login_url='login')
def createLoadingRate(request):
    active = request.session['company_code']
    company = BaseCompany.objects.get(code = active)

    base_weight_rang = BaseWeightRange.objects.filter(company = company).order_by('rate_min', 'rate_max')
    LoadingRateItemFormSet = modelformset_factory(LoadingRateItem, fields=('wt_range', 'tru_scoop', 'tru_shipp', 'chi_scoop', 'chi_shipp', 'bh_tru_scoop', 'bh_chi_scoop'), extra=len(base_weight_rang), widgets={})
    
    if request.method == 'POST':
        form = LoadingRateForm(request.POST)
        lrl_form = LoadingRateLocForm(request, request.POST or None)
        formset = LoadingRateItemFormSet(request.POST)
        if form.is_valid() and lrl_form.is_valid() and formset.is_valid():
            form = form.save()

            if  lrl_form.cleaned_data.get('site') or lrl_form.cleaned_data.get('mill'):
                lrl = lrl_form.save()
                lrl.Lr = form
                lrl.save()

                formset_instances = formset.save(commit=False)
                for instance in formset_instances:
                    instance.Lrl = lrl
                    instance.Lr = lrl.Lr
                    instance.save()

            return HttpResponseRedirect(reverse('editStep2LoadingRate', args=(lrl.Lr,)))

    else:
        form = LoadingRateForm(initial={'company': company})
        lrl_form = LoadingRateLocForm(request)
        formset = LoadingRateItemFormSet(queryset=LoadingRateItem.objects.none())

    context = {'ldr_page':'active', 'form': form, 'lrl_form': lrl_form, 'formset' : formset, 'base_stock_source': base_weight_rang, active :"active", 'disabledTab' : 'disabled', 'is_edit_stock': is_edit_stock(request.user)}
    return render(request, "loadingRate/createLoadingRate.html",context)


@login_required(login_url='login')
def editStep2LoadingRate(request, lr_id):
    active = request.session['company_code']
    company = BaseCompany.objects.get(code = active)

    base_weight_rang = BaseWeightRange.objects.filter(company = company).order_by('rate_min', 'rate_max')
    LoadingRateItemFormSet = modelformset_factory(LoadingRateItem, fields=('wt_range', 'tru_scoop', 'tru_shipp', 'chi_scoop', 'chi_shipp', 'bh_tru_scoop', 'bh_chi_scoop'), extra=len(base_weight_rang), widgets={})
    
    try:
        lr_data = LoadingRate.objects.get(id=lr_id)
    except LoadingRate.DoesNotExist:
        return redirect('viewLoadingRate')

    lrl_data = LoadingRateLoc.objects.filter(Lr=lr_data).prefetch_related(
        Prefetch(
            'loadingrateitem_set',
            queryset=LoadingRateItem.objects.select_related('wt_range')
            .order_by('wt_range__rate_min', 'wt_range__rate_max')
        )
    )

    if request.method == 'POST':
        form = LoadingRateForm(request.POST, instance=lr_data)
        lrl_form = LoadingRateLocForm(request, request.POST or None)
        formset = LoadingRateItemFormSet(request.POST)
        
        if form.is_valid() and lrl_form.is_valid() and formset.is_valid():
            form = form.save()

            if  lrl_form.cleaned_data.get('site') or lrl_form.cleaned_data.get('mill'):
                lrl = lrl_form.save()
                lrl.Lr = form
                lrl.save()

                formset_instances = formset.save(commit=False)
                for instance in formset_instances:
                    instance.Lrl = lrl
                    instance.Lr = lrl.Lr
                    instance.save()

            return HttpResponseRedirect(reverse('editStep2LoadingRate', args=(lr_id,)))
    else:
        form = LoadingRateForm(instance=lr_data)
        lrl_form = LoadingRateLocForm(request)
        formset = LoadingRateItemFormSet(queryset=LoadingRateItem.objects.none())

    context = {'ldr_page':'active', 'form': form, 'lrl_form': lrl_form, 'formset' : formset, 'base_weight_rang': base_weight_rang, 'lrl_data': lrl_data,'lr_data':lr_data, active :"active", 'disabledTab' : 'disabled',}
    return render(request, "loadingRate/editStep2LoadingRate.html",context)

@login_required(login_url='login')
def editLoadingRateItem(request, lr_id, lrl_id):
    active = request.session['company_code']
    company = BaseCompany.objects.get(code = active)

    base_weight_rang = BaseWeightRange.objects.filter(company = company).order_by('rate_min', 'rate_max')
    
    try:
        lr_data = LoadingRate.objects.get(id=lr_id)
    except LoadingRate.DoesNotExist:
        return redirect('viewLoadingRate')

    lrl_data = LoadingRateLoc.objects.filter(Lr=lr_data).prefetch_related(
        Prefetch(
            'loadingrateitem_set',
            queryset=LoadingRateItem.objects.select_related('wt_range')
            .order_by('wt_range__rate_min', 'wt_range__rate_max')
        )
    )#ssn all in stock id
    data = LoadingRateLoc.objects.get(id = lrl_id)#id edit

    if data.mill and data.site:
        lrl_ms = f"{data.mill.mill_id}{data.site.base_site_id}"
    elif data.mill:
        lrl_ms = f"{data.mill.mill_id}"
    elif data.site:
        lrl_ms = f"{data.site.base_site_id}"

    if request.method == 'POST':
        form = LoadingRateForm(request.POST, instance=lr_data)
        lrl_form = LoadingRateLocForm(request, request.POST, instance=data)
        formset = LoadingRateItemInlineFormset(request.POST, instance=data)
        
        if form.is_valid() and lrl_form.is_valid() and formset.is_valid():
            form = form.save()

            lrl = lrl_form.save(commit=False)
            if  lrl_form.cleaned_data.get('site') or lrl_form.cleaned_data.get('mill'):
                lrl.Lr = form
                lrl.save()

                formset_instances = formset.save(commit=False)
                for instance in formset_instances: #อันนี้ไม่มี deleted_objects นะ
                    instance.save()

            return HttpResponseRedirect(reverse('editStep2LoadingRate', args=(lr_id,)))
    else:
        form = LoadingRateForm(instance=lr_data)
        lrl_form = LoadingRateLocForm(request,instance=data)
        formset = LoadingRateItemInlineFormset(instance=data)

    context = {'ldr_page':'active', 'form': form, 'lrl_form': lrl_form, 'formset' : formset, 'base_weight_rang': base_weight_rang, 'lrl_data': lrl_data, 'lr_data':lr_data, 'lrl_id': data.id, 'lrl_ms' : lrl_ms, active :"active", 'disabledTab' : 'disabled',}
    return render(request, "loadingRate/editLoadingRateItem.html",context)


@login_required(login_url='login')
def removeLoadingRate(request, lr_id):
    lr = LoadingRate.objects.get(id = lr_id)

    #ลบ LoadingRateLoc ใน LoadingRate ด้วย
    all_lrl = LoadingRateLoc.objects.filter(Lr = lr)
    for lrl in all_lrl:
        items = LoadingRateItem.objects.filter(Lrl = lrl)
        items.delete()

    all_lrl.delete()
    lr.delete()

    #updateTotalStockInMonthByDate(previous_day, tmp_company)#ดึงข้อมูล stock ก่อนหน้ามาเพื่อ update วันถัดไป
    return redirect('viewLoadingRate')

@login_required(login_url='login')
def removeLoadingRateLoc(request, lrl_id):
    #ลบ LoadingRateItem ใน LoadingRateLoc ด้วย
    lrl = LoadingRateLoc.objects.get(id = lrl_id)
    lr_id = lrl.Lr

    items = LoadingRateItem.objects.filter(Lrl = lrl)
    items.delete()

    lrl.delete()

    #updateTotalStockInMonthByDate(previous_day, tmp_company)#ดึงข้อมูล stock ก่อนหน้ามาเพื่อ update วันถัดไป
    return HttpResponseRedirect(reverse('editStep2LoadingRate', args=(lr_id,)))

def searchLRInDay(request):
    if 'date_start_rate' in request.GET and 'company' in request.GET and 'lr_id' in request.GET:
        date_start_rate =  request.GET.get('date_start_rate')
        company =  request.GET.get('company')
        lr_id =  request.GET.get('lr_id')

        if lr_id == '':
            have_lr = LoadingRate.objects.filter(company = company, date_start_rate = date_start_rate).exists()
        else:
            have_lr = LoadingRate.objects.filter(~Q(id = lr_id), company = company, date_start_rate = date_start_rate).exists()
    data = {
        'have_lr' :have_lr,
    }
    return JsonResponse(data)

def rate_subquery(value_field, ignore_mill=False, ignore_site=False):
    filters = {
        'Lr__date_start_rate__lte': OuterRef('date'),
        'wt_range__rate_min__lte': OuterRef('weight_total'),
        'wt_range__rate_max__gt': OuterRef('weight_total'),
        'Lrl__weight_type': OuterRef('bws__weight_type'),
    }

    if not ignore_site:
        filters['Lrl__site'] = OuterRef('site')

    if not ignore_mill:
        filters['Lrl__mill'] = OuterRef('mill')

    return (
        LoadingRateItem.objects
        .filter(**filters)
        .order_by('-Lr__date_start_rate')
        .values(value_field)[:1]
    )
    
def exportWeightLoadingRate(request):
    active = request.session['company_code']
    company_in = findCompanyIn(request)
    comp = BaseCompany.objects.get(code = active)

    start_created = request.GET.get('start_created') or None
    end_created = request.GET.get('end_created') or None

    current_date_time = datetime.today()
    previous_date_time = current_date_time - timedelta(days=1)

    if start_created is None and end_created is None:
        start_created = previous_date_time.strftime("%Y-%m-%d")
        end_created = previous_date_time.strftime("%Y-%m-%d")

    str_start = datetime.strptime(start_created, '%Y-%m-%d').strftime('%d/%m/%Y')
    str_end = datetime.strptime(end_created, '%Y-%m-%d').strftime('%d/%m/%Y')

    my_q = Q()
    if start_created is not None:
        my_q &= Q(date__gte = start_created)
    if end_created is not None:
        my_q &=Q(date__lte = end_created)

    my_q &=Q(bws__company__code__in = company_in, is_cancel = False)

    ''' ดึง weight เฉพาะ ต้นทาง - ปลายทางที่ set ไว้
    # LR มีทั้ง mill + site
    lr_mill_site = (
        LoadingRateLoc.objects
        .filter(
            Lr__company__code__in=company_in,
            Lr__date_start_rate__lte=start_created,   # ✅ เอาก่อนหรือเท่ากับ
            weight_type=OuterRef('bws__weight_type'),
            mill=OuterRef('mill'),
            site=OuterRef('site'),
        )
        .order_by('-Lr__date_start_rate')   # ✅ ล่าสุด
        [:1]
    )

    # LR มีเฉพาะ site (mill ต้อง NULL)
    lr_site_only = (
        LoadingRateLoc.objects
        .filter(
            Lr__company__code__in=company_in,
            Lr__date_start_rate__lte=start_created,
            weight_type=OuterRef('bws__weight_type'),
            site=OuterRef('site'),
            mill__isnull=True,
        )
        .order_by('-Lr__date_start_rate')
        [:1]
    )

    # LR มีเฉพาะ mill (site ต้อง NULL)
    lr_mill_only = (
        LoadingRateLoc.objects
        .filter(
            Lr__company__code__in=company_in,
            Lr__date_start_rate__lte=start_created,
            weight_type=OuterRef('bws__weight_type'),
            mill=OuterRef('mill'),
            site__isnull=True,
        )
        .order_by('-Lr__date_start_rate')
        [:1]
    )

    queryset = (
        Weight.objects
        .filter(my_q)
        .annotate(
            has_lr=Case(
                # CASE 1: MILL + SITE (เฉพาะที่สุด ต้องมาก่อน)
                When(
                    Exists(lr_mill_site),
                    then=True,
                ),

                # CASE 2: SITE ONLY
                When(
                    Q(site__in=['200PL','300PL']) & Exists(lr_site_only),
                    then=True,
                ),

                # CASE 3: MILL ONLY
                When(
                    Exists(lr_mill_only),
                    then=True,
                ),

                default=False,
                output_field=models.BooleanField(),
            )
        )
        .filter(has_lr=True)
    )    
    
    '''

    #ดึงข้อมูลทั้งหมด ของ weight
    queryset = (
        Weight.objects
        .filter(my_q)
    )

    if queryset:
        ########## อัตราค่าขน/บรรทุก ##########
        shipping_tru = Case(
            # 🟢 CASE 1: WT1 + SITE (LR มีเฉพาะ site)
            When(
                site__in=['200PL', '300PL'],
                then=Subquery(
                    rate_subquery('tru_shipp', ignore_mill=True),
                    output_field=models.DecimalField()
                ),
            ),

            # 🟢 CASE 2: WT1 + MILL (LR มีเฉพาะ mill)
            When(
                bws__weight_type__id=1,
                then=Subquery(
                    rate_subquery('tru_shipp', ignore_site=True),
                    output_field=models.DecimalField()
                ),
            ),

            default=Subquery(
                rate_subquery('tru_shipp'),
                output_field=models.DecimalField()
            ),
            output_field=models.DecimalField(),
        )
        
        ########## อัตราค่าขน/บรรทุก ##########
        shipping_chi_sub = (
            LoadingRateItem.objects
            .filter(
                Lr__date_start_rate__lte=OuterRef('date'),
                wt_range__rate_min__lte=OuterRef('weight_total'),
                wt_range__rate_max__gt=OuterRef('weight_total'),
                Lrl__mill=OuterRef('mill'),
                Lrl__site=OuterRef('site'),
                Lrl__weight_type=OuterRef('bws__weight_type'),
            )
            .order_by('-Lr__date_start_rate')
            .values('chi_shipp')[:1]
        )

        ########## อัตราค่าตักจากรถแบ็คโฮ ##########
        bh_scoop_tru = Case(
            # 🟢 CASE 1: WT1 + SITE (LR มีเฉพาะ site)
            When(
                site__in=['200PL', '300PL'],
                then=Subquery(
                    rate_subquery('bh_tru_scoop', ignore_mill=True),
                    output_field=models.DecimalField()
                ),
            ),

            # 🟢 CASE 2: WT1 + MILL (LR มีเฉพาะ mill)
            When(
                bws__weight_type__id=1,
                then=Subquery(
                    rate_subquery('bh_tru_scoop', ignore_site=True),
                    output_field=models.DecimalField()
                ),
            ),
            default=Subquery(
                rate_subquery('bh_tru_scoop'),
                output_field=models.DecimalField()
            ),
            output_field=models.DecimalField(),
        )
        
        ########## อัตราค่าตักจากรถแบ็คโฮ ##########
        bh_scoop_chi_sub = (
            LoadingRateItem.objects
            .filter(
                Lr__date_start_rate__lte=OuterRef('date'),
                wt_range__rate_min__lte=OuterRef('weight_total'),
                wt_range__rate_max__gt=OuterRef('weight_total'),
                Lrl__mill=OuterRef('mill'),
                Lrl__site=OuterRef('site'),
                Lrl__weight_type=OuterRef('bws__weight_type'),
            )
            .order_by('-Lr__date_start_rate')
            .values('bh_chi_scoop')[:1]
        )

        ########## อัตราค่าตักจากรถตัก ##########
        scoop_tru = Case(
            # 🟢 CASE 1: WT1 + SITE (LR มีเฉพาะ site)
            When(
                site__in=['200PL', '300PL'],
                then=Subquery(
                    rate_subquery('tru_scoop', ignore_mill=True),
                    output_field=models.DecimalField()
                ),
            ),

            # 🟢 CASE 2: WT1 + MILL (LR มีเฉพาะ mill)
            When(
                bws__weight_type__id=1,
                then=Subquery(
                    rate_subquery('tru_scoop', ignore_site=True),
                    output_field=models.DecimalField()
                ),
            ),
            # 🔹 default: mill + site ปกติ
            default=Subquery(
                rate_subquery('tru_scoop'),
                output_field=models.DecimalField()
            ),
            output_field=models.DecimalField(),
        )
        
        ########## อัตราค่าตักจากรถตัก ##########
        scoop_chi_sub = (
            LoadingRateItem.objects
            .filter(
                Lr__date_start_rate__lte=OuterRef('date'),
                wt_range__rate_min__lte=OuterRef('weight_total'),
                wt_range__rate_max__gt=OuterRef('weight_total'),
                Lrl__mill=OuterRef('mill'),
                Lrl__site=OuterRef('site'),
                Lrl__weight_type=OuterRef('bws__weight_type'),
            )
            .order_by('-Lr__date_start_rate')
            .values('chi_scoop')[:1]
        )
        
        qs = (
            queryset
            .annotate(
                scoop_tru=scoop_tru,
                scoop_chi=Subquery(scoop_chi_sub, output_field=models.DecimalField()),

                bh_scoop_tru=bh_scoop_tru,
                bh_scoop_chi=Subquery(bh_scoop_chi_sub, output_field=models.DecimalField()),

                shipping_tru=shipping_tru,
                shipping_chi=Subquery(shipping_chi_sub, output_field=models.DecimalField()),
            )
            .annotate(
                shipping_rate=Case(
                    When(car_registration__car_type='สิบล้อ', then=F('shipping_tru')),
                    When(car_registration__car_type='จีน', then=F('shipping_chi')),
                    default=F('shipping_tru'),
                    output_field=models.DecimalField(),
                ),
                bh_scoop_rate=Case(
                    When(car_registration__car_type='สิบล้อ', then=F('bh_scoop_tru')),
                    When(car_registration__car_type='จีน', then=F('bh_scoop_chi')),
                    default=F('bh_scoop_tru'),
                    output_field=models.DecimalField(),
                ),
                scoop_rate=Case(
                    When(car_registration__car_type='สิบล้อ', then=F('scoop_tru')),
                    When(car_registration__car_type='จีน', then=F('scoop_chi')),
                    default=F('scoop_tru'),
                    output_field=models.DecimalField(),
                ),
            )
        )

        rows = queryset.values(
            'date',
            'doc_id',
            'car_registration_name',
            'driver_name',
            'scoop_name',
            'customer__customer_id',
            'customer__customer_name',
            'mill_name',
            'site_name',
            'weight_total',
            'bws__weight_type__name'
        )

        data = {
            'วันที่': [],
            'เลขที่ใบชั่ง': [],
            'ทะเบียนรถ': [],
            'ชื่อคนขับ': [],
            'ชื่อผู้ตัก': [],
            'รหัสลูกค้า': [],
            'ชื่อลูกค้า': [],
            'ต้นทาง': [],
            'ปลายทาง': [],
            'น้ำหนักสุทธิ': [],
            'เครื่องชั่ง': [],
        }

        for r in rows:
            data['วันที่'].append(r['date'])
            data['เลขที่ใบชั่ง'].append(r['doc_id'])
            data['ทะเบียนรถ'].append(r['car_registration_name'])
            data['ชื่อคนขับ'].append(r['driver_name'])

            data['ชื่อผู้ตัก'].append(r['scoop_name'])
            data['รหัสลูกค้า'].append(r['customer__customer_id'])
            data['ชื่อลูกค้า'].append(r['customer__customer_name'])

            data['ต้นทาง'].append(r['mill_name'])
            data['ปลายทาง'].append(r['site_name'])
            data['น้ำหนักสุทธิ'].append(to_float(r['weight_total']))
            data['เครื่องชั่ง'].append(r['bws__weight_type__name'])

        
        data2 = {
            'อัตราค่าขน/บรรทุก': [],
            'อัตราค่าตักจากรถแบ็คโฮ': [],
            'อัตราค่าตักจากรถตัก': [],
        }

        for row in qs.values(
            'shipping_rate',
            'bh_scoop_rate',
            'scoop_rate',
            'weight_total'
        ):

            data2['อัตราค่าขน/บรรทุก'].append(to_float(row['shipping_rate']))

            data2['อัตราค่าตักจากรถแบ็คโฮ'].append(to_float(row['bh_scoop_rate']))

            data2['อัตราค่าตักจากรถตัก'].append(to_float(row['scoop_rate']))
    else:
        data = {'ข้อความ': ['ไม่มีข้อมูลรายการชั่งจาก วันที่เลือก']}
        data2 = {'' : []}

    data.update(data2)
    df = pd.DataFrame(data)

    output = BytesIO()
    with pd.ExcelWriter(output, engine='openpyxl') as writer:
        sheet_name = 'Sheet1'

        # Write DataFrame (start from row 2)
        df.to_excel(writer, index=False, sheet_name=sheet_name, startrow=1)

        ws = writer.book[sheet_name]

        # Report Header
        ws['A1'] = f"รายงานค่าขน/ค่าตัก {comp.name}  วันที่ {str_start} - {str_end}"
        ws.merge_cells(
            start_row=1,
            start_column=1,
            end_row=1,
            end_column=len(df.columns)
        )

        ws['A1'].font = Font(bold=True, size=16)
        ws['A1'].alignment = Alignment(horizontal='center')
        ws.freeze_panes = ws["A3"]

        for col_letter in ['A', 'B', 'C', 'D', 'E', 'F', 'J', 'K']:
            ws.column_dimensions[col_letter].width = 13
        
        for col_letter in ['G', 'H','I', 'L', 'M', 'N']:
            ws.column_dimensions[col_letter].width = 23

    output.seek(0)

    response = HttpResponse(
        output.getvalue(),
        content_type='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet'
    )
    response['Content-Disposition'] = f'attachment; filename=weight_loading_rate({active}) '+ start_created + " to "+ end_created +'.xlsx'
    return response

def to_float(val):
    try:
        return float(val)
    except (TypeError, ValueError):
        return None

def cal_ld_rate(rate, weight_total):
    result = None
    if rate:
        result = Decimal(rate) * Decimal(weight_total)
        result = round(result, 2)
    return result

def exportLoadingRate(request):
    active = request.session['company_code']
    company_in = findCompanyIn(request)
    comp = BaseCompany.objects.get(code = active)

    start_created = request.GET.get('start_created') or None
    end_created = request.GET.get('end_created') or None

    current_date_time = datetime.today()
    previous_date_time = current_date_time - timedelta(days=1)

    if start_created is None and end_created is None:
        start_created = previous_date_time.strftime("%Y-%m-%d")
        end_created = previous_date_time.strftime("%Y-%m-%d")

    str_start = datetime.strptime(start_created, '%Y-%m-%d').strftime('%d/%m/%Y')
    str_end = datetime.strptime(end_created, '%Y-%m-%d').strftime('%d/%m/%Y')

    my_q = Q()
    if start_created is not None:
        my_q &= Q(date_start_rate__gte = start_created)
    if end_created is not None:
        my_q &=Q(date_start_rate__lte = end_created)

    my_q &=Q(company__code = active)

    base_wt = BaseWeightRange.objects.filter(company__code=active).order_by('rate_min', 'rate_max')
    lr_data = LoadingRate.objects.filter(my_q)

    if not lr_data.exists():
        lr_data = LoadingRate.objects.filter(date_start_rate__lte = start_created, company__code = active)

    workbook = openpyxl.Workbook()

    # =========================
    # Border style
    # =========================
    thin_border = Border(
        left=Side(style='thin'),
        right=Side(style='thin'),
        top=Side(style='thin'),
        bottom=Side(style='thin'),
    )

    if lr_data.exists():
        for lr in lr_data:
            sheet = workbook.create_sheet(title=lr.date_start_rate.strftime('%d-%m-%Y'))
            # Freeze row 1–2
            sheet.freeze_panes = "B4"

            # Header ซ้าย
            sheet.cell(row=1, column=1, value="น้ำหนักรถ")
            sheet.merge_cells(start_row=1, start_column=1, end_row=3, end_column=1)
            sheet.cell(row=1, column=1).alignment = Alignment(horizontal='center',vertical='center')

            # น้ำหนักรถ (แนวตั้ง)
            data_start_row = 4
            for i, wt in enumerate(base_wt):
                sheet.cell(row=data_start_row + i, column=1, value=wt.name)

            # Location rate
            lr_loc = LoadingRateLoc.objects.filter(Lr=lr)

            hd_colors = [generate_pastel_color() for i  in range(len(lr_loc) + 1)]
            col1_fill = PatternFill(start_color=hd_colors[0],end_color=hd_colors[0],fill_type="solid")

            column_index = 2
            color_index = 1
            for loc in lr_loc:
                fill = PatternFill(start_color=hd_colors[color_index],end_color=hd_colors[color_index],fill_type="solid")

                start_col = column_index
                end_col = column_index + 5
                
                # header
                if loc.mill and loc.site:
                    header = f"เครื่องชั่ง{loc.weight_type} : {loc.mill.mill_name} - {loc.site.base_site_name}"
                elif loc.mill:
                    header = f"เครื่องชั่ง{loc.weight_type} : {loc.mill.mill_name} -"
                elif loc.site:
                    header = f"เครื่องชั่ง{loc.weight_type} : - {loc.site.base_site_name}"

                sheet.cell(row=1, column=start_col, value=header)
                sheet.merge_cells(start_row=1,start_column=start_col,end_row=1,end_column=end_col)

                # color header
                for col in range(start_col, end_col + 1):
                    cell = sheet.cell(row=1, column=col)
                    cell.fill = fill
                    cell.alignment = Alignment(horizontal="center", vertical="center")

                sub_col = start_col
                # sub header
                sub_headers1 = ["อัตราค่าขน/บรรทุก","อัตราค่าตักจากแบ็คโฮ","อัตราค่าตักจากรถตัก",]
                for i, text in enumerate(sub_headers1):
                    cell1 = sheet.cell(row=2, column=sub_col + i, value=text)
                    cell2 = sheet.cell(row=2, column=sub_col + i + 1, value=text)
                    sheet.merge_cells(start_row=2, start_column=sub_col + i, end_row=2 ,end_column=sub_col + i + 1)

                    cell1.fill = fill
                    cell1.alignment = Alignment(horizontal="center", vertical="center")

                    cell2.fill = fill
                    cell2.alignment = Alignment(horizontal="center", vertical="center")

                    sub_col += 1

                # sub header
                sub_headers2 = ["สิบล้อ","รถจีน","สิบล้อ","รถจีน","สิบล้อ","รถจีน",]
                for i, text in enumerate(sub_headers2):
                    cell = sheet.cell(row=3, column=start_col + i, value=text)
                    cell.fill = fill
                    cell.alignment = Alignment(horizontal="center", vertical="center")

                # -------- Data --------
                for wt_index, wt in enumerate(base_wt):
                    try:
                        item = LoadingRateItem.objects.get(Lrl=loc,wt_range=wt)
                    except LoadingRateItem.DoesNotExist:
                        item = None

                    current_row = data_start_row + wt_index

                    sheet.cell(current_row, start_col, item.tru_shipp if item else None)
                    sheet.cell(current_row, start_col + 1, item.chi_shipp if item else None)

                    sheet.cell(current_row, start_col + 2, item.bh_tru_scoop if item else None)
                    sheet.cell(current_row, start_col + 3, item.bh_chi_scoop if item else None)

                    sheet.cell(current_row, start_col + 4,     item.tru_scoop if item else None)
                    sheet.cell(current_row, start_col + 5, item.chi_scoop if item else None)

                column_index += 6
                color_index += 1

            # border (ทั้ง sheet)
            for row in sheet.iter_rows(min_row=1, max_row=sheet.max_row,min_col=1,max_col=sheet.max_column):
                for cell in row:
                    cell.border = thin_border

            # Auto width column
            for col in range(1, sheet.max_column + 1):
                col_letter = get_column_letter(col)
                max_length = 0

                for cell in sheet[col_letter]:
                    if cell.value:
                        max_length = max(max_length, 16)

                sheet.column_dimensions[col_letter].width = max_length + 3

            # add color colunm 1 
            for r in (1, 2):
                cell = sheet.cell(row=r, column=1)
                cell.fill = col1_fill
                cell.alignment = Alignment(horizontal="center", vertical="center")
                cell.font = Font(bold=True)

            for r in range(4, sheet.max_row + 1):
                cell = sheet.cell(row=r, column=1)
                cell.fill = col1_fill

        workbook.remove(workbook['Sheet'])
    else:
        worksheet = workbook.active
        worksheet.cell(row = 1, column = 1, value = f'ไม่มีข้อมูลบันทึกเรทราคาค่าขน/ตัก')

    # Save workbook into memory
    output = BytesIO()
    workbook.save(output)
    output.seek(0)

    size = output.getbuffer().nbytes

    # Generator to stream file in chunks
    def file_iterator(buffer, chunk_size=8192):
        while True:
            data = buffer.read(chunk_size)
            if not data:
                break
            yield data

    response = StreamingHttpResponse(
        file_iterator(output),
        content_type="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
    )
    response["Content-Disposition"] = f'attachment; filename="loading_rate({active}).xlsx"'
    response["Content-Length"] = str(size)
    return response

class CapacityExceeded(Exception):
    """รถเกินจำนวนที่ใบสั่งสินค้ารับได้ message คือข้อความคงที่ที่ส่งกลับให้โปรแกรมตาชั่ง

    เก็บข้อความไว้ที่ class ไม่ส่ง str(e) กลับไปตรง ๆ (CodeQL : stack trace exposure)
    """
    message = 'capacity exceeded'


class CarCompanyLimitExceeded(CapacityExceeded):
    message = 'car_company limit exceeded'


class CarCustomerLimitExceeded(CapacityExceeded):
    message = 'car_customer limit exceeded'

######## update or create WeightDelivery จาก จากตาชั่ง local เก็บข้อมูลตามรายการชั่งที่มีใบสั่งสินค้า ########
@csrf_exempt
def uc_weight_delivery(request):

    if request.method != 'POST':
        return JsonResponse({
            'error': 'invalid method'
        }, status=400)

    try:
        data = json.loads(request.body)
        weight_id = data.get('weight_id')

        if not weight_id:
            return JsonResponse({
                'status': 'fail',
                'message': 'weight_id is required'
            }, status=400)
        
        base_ws = BaseWeightStation.objects.get(id = data.get('bws'))
        comp_code = data.get('comp_code') or (base_ws.company.code if base_ws and base_ws.company else None)

        do_doc_no = data.get('do_doc_no')
        weight_doc_id = data.get('weight_doc_id')
        delivery_date = data.get('delivery_date')
        carry_type_name = data.get('carry_type_name')
        is_cancel = data.get('is_cancel') in [True, 'true', 'True', 1, '1']

        from django.db import transaction

        with transaction.atomic():
            # Get or create DeliveryOrder to serialize concurrent requests for same DO
            delivery_order, _ = DeliveryOrder.objects.get_or_create(
                doc_no=do_doc_no,
                comp_code=comp_code,
                delivery_date=delivery_date,
            )
            # Lock the DeliveryOrder row
            DeliveryOrder.objects.select_for_update().filter(id=delivery_order.id).first()

            if not is_cancel and carry_type_name in ['ส่งให้', 'รับเอง']:
                car_company = data.get('car_company')
                car_customer = data.get('car_customer')

                if car_company is None:
                    car_company = delivery_order.car_company
                if car_customer is None:
                    car_customer = delivery_order.car_customer

                car_company = int(car_company or 0)
                car_customer = int(car_customer or 0)

                if carry_type_name == 'ส่งให้':
                    other_count = WeightDelivery.objects.filter(
                        do_doc_no=do_doc_no,
                        comp_code=comp_code,
                        delivery_date=delivery_date,
                        carry_type_name='ส่งให้',
                        is_cancel=False
                    ).exclude(weight_id=weight_id).count()

                    if other_count >= car_company:
                        raise CarCompanyLimitExceeded()

                elif carry_type_name == 'รับเอง':
                    other_count = WeightDelivery.objects.filter(
                        do_doc_no=do_doc_no,
                        comp_code=comp_code,
                        delivery_date=delivery_date,
                        carry_type_name='รับเอง',
                        is_cancel=False
                    ).exclude(weight_id=weight_id).count()

                    if other_count >= car_customer:
                        raise CarCustomerLimitExceeded()

            # จำ DO เดิมของรายการนี้ไว้ ถ้ารายการถูกย้ายไป DO อื่น ต้องคำนวณ DO เดิมใหม่ด้วย
            # ไม่งั้น DO เดิมจะค้างยอดเที่ยว/ตันของรายการที่ย้ายออกไปแล้ว
            previous = WeightDelivery.objects.filter(
                weight_id=weight_id
            ).values('do_doc_no', 'comp_code', 'delivery_date').first()

            # UPDATE FIRST
            # QuerySet.update() ไม่อัปเดต auto_now ให้ ต้องใส่ v_stamp เอง ตาชั่งดึงรายการแก้ไขตาม v_stamp
            updated = WeightDelivery.objects.filter(
                weight_id=weight_id
            ).update(
                v_stamp=django_timezone.now(),
                delivery_date=delivery_date,
                bws=data.get('bws'),
                comp_code=comp_code,
                do_id=data.get('do_id'),
                do_doc_no=do_doc_no,
                weight_doc_id=weight_doc_id,
                carry_type_name=carry_type_name,
                weight_ton=data.get('weight_ton'),
                weight_q=data.get('weight_q'),
                unit_name=data.get('unit_name'),
                is_cancel=is_cancel
            )

            # CREATE IF NOT EXISTS
            if not updated:
                # ต้องส่ง is_cancel ด้วย: รายการชั่งใหม่ที่เปลี่ยน DO ก่อนบันทึก ตาชั่งจะส่ง cancel DO เดิมมาก่อน
                # ถ้าไม่ส่ง is_cancel รายการจะถูกสร้างเป็น active และไปนับเป็นเที่ยวของ DO เดิม
                wd = WeightDelivery.objects.create(
                    weight_id=weight_id,
                    delivery_date=delivery_date,
                    bws=data.get('bws'),
                    comp_code=comp_code,

                    do_id=data.get('do_id'),
                    do_doc_no=do_doc_no,
                    weight_doc_id=weight_doc_id,
                    carry_type_name=carry_type_name,

                    weight_ton=data.get('weight_ton'),
                    weight_q=data.get('weight_q'),
                    unit_name=data.get('unit_name'),
                    is_cancel=is_cancel
                )

                status = 'Create New Item'

            else:
                wd = WeightDelivery.objects.get(weight_id=weight_id)
                status = 'Update Item'

            if 'comp_code' not in data or not data['comp_code']:
                data = {**data, 'comp_code': comp_code}
            uc_delivery_order(data) #คำนวน delivery_order ทั้งหมดตามสาขาบริษัท

            # รายการถูกย้ายออกจาก DO เดิม -> คำนวณ DO เดิมใหม่ (ค่า car_company/car_customer/qty/status เดิมจะถูกคงไว้)
            if previous and (
                previous['do_doc_no'] != do_doc_no
                or previous['comp_code'] != comp_code
                or str(previous['delivery_date']) != str(delivery_date)
            ):
                uc_delivery_order({
                    'do_doc_no': previous['do_doc_no'],
                    'comp_code': previous['comp_code'],
                    'delivery_date': previous['delivery_date'],
                })

        return JsonResponse({
            'status': status,
            'weight_id': wd.weight_id,
            'do_id': wd.do_id
        })

    except CarCompanyLimitExceeded:
        return JsonResponse({'status': 'fail', 'message': CarCompanyLimitExceeded.message}, status=422)
    except CarCustomerLimitExceeded:
        return JsonResponse({'status': 'fail', 'message': CarCustomerLimitExceeded.message}, status=422)

    except Exception:
        # รายละเอียดเก็บใน log ไม่ส่ง str(e) กลับไป (CodeQL : stack trace exposure)
        logger.exception('update/create WeightDelivery failed')
        return JsonResponse({
            'status': 'fail',
            'message': 'internal error'
        }, status=500)


#คำนวน delivery_order ทั้งหมดตามสาขาบริษัท
def uc_delivery_order(data):
    try:
        delivery_date = data.get('delivery_date')
        bws = data.get('bws')
        comp_code = data.get('comp_code')
        '''
        if not comp_code and bws:
            company = BaseWeightStation.objects.filter(id=bws).values('company__code').first()
            if company:
                comp_code = company['company__code']
        '''
        doc_no = data.get('do_doc_no')
        unit_name = data.get('unit_name')
        qty = data.get('qty')
        status = data.get('status')

        # Fetch existing DeliveryOrder to preserve values if not provided in request
        existing_do = DeliveryOrder.objects.filter(
            doc_no=doc_no,
            comp_code=comp_code,
            delivery_date=delivery_date,
        ).first()

        if status is None and existing_do is not None:
            status = existing_do.status

        if qty is None and existing_do is not None:
            qty = existing_do.qty

        if unit_name is None and existing_do is not None:
            unit_name = existing_do.unit_name

        # credit_type มาจากตาชั่ง (k2m creditType) ส่งมาว่าง/ไม่ส่ง (ตาชั่งเวอร์ชันเก่า) ให้คงค่าเดิม
        credit_type = (data.get('credit_type') or '').strip()
        if not credit_type and existing_do is not None:
            credit_type = existing_do.credit_type
        credit_type = credit_type or None

        # For car_company and car_customer, if not provided, try to preserve existing values
        raw_car_company = data.get('car_company')
        if raw_car_company is None and existing_do is not None:
            car_company = existing_do.car_company or 0
        else:
            car_company = int(raw_car_company or 0)

        raw_car_customer = data.get('car_customer')
        if raw_car_customer is None and existing_do is not None:
            car_customer = existing_do.car_customer or 0
        else:
            car_customer = int(raw_car_customer or 0)

        # QUERY รอบเดียว
        sum_do = WeightDelivery.objects.filter(
            do_doc_no = doc_no,
            comp_code = comp_code,
            delivery_date = delivery_date,
            is_cancel = False,
        ).aggregate(
            sum_weight_ton = Sum("weight_ton"),
            sum_weight_q = Sum("weight_q"),
            # เปลี่ยนชื่อเล่นตอน Aggregate ไม่ให้ซ้ำกับตัวแปรด้านบน
            car_customer_count = Count('id', filter=Q(carry_type_name='รับเอง')),
            car_company_count = Count('id', filter=Q(carry_type_name='ส่งให้'))
        )

        # แก้ไขจุดที่ 2: ป้องกันค่าจาก Database เป็น None โดยให้สลับเป็น 0 แทน
        db_car_customer = sum_do['car_customer_count'] or 0
        db_car_company = sum_do['car_company_count'] or 0

        qty_tot = 0
        if unit_name == 'ตัน':
            qty_tot = sum_do['sum_weight_ton'] or 0
        elif unit_name == 'คิว':
            qty_tot = sum_do['sum_weight_q'] or 0

        # แก้ไขจุดที่ 3: แยกคำนวณคณิตศาสตร์ออกมาให้ชัดเจนก่อนบันทึก
        car_company_rem = car_company - db_car_company
        car_customer_rem = car_customer - db_car_customer

        DeliveryOrder.objects.update_or_create(
            doc_no=doc_no,
            comp_code=comp_code,
            delivery_date=delivery_date,

            defaults={
                'unit_name': unit_name,
                'car_company': car_company,
                'car_customer': car_customer,

                'car_company_rem': car_company_rem,
                'car_customer_rem': car_customer_rem,  # ผลลัพธ์จะเป็น 0 ตามที่ต้องการ

                'qty_tot': qty_tot,
                'car_company_tot': db_car_company,
                'car_customer_tot': db_car_customer,

                'qty': qty,
                'status': status,
                'credit_type': credit_type,
            }
        )
    except Exception as e:
        print(f"เกิดข้อผิดพลาดใน uc_delivery_order: {str(e)}")

@csrf_exempt
def uc_status_cancel_do(request):
    try:
        if request.method == 'POST':
            try:
                data = json.loads(request.body)
            except (json.JSONDecodeError, ValueError):
                data = request.POST
        else:
            data = request.GET

        if isinstance(data, list):
            items = data
        else:
            items = [data]

        updated_count_total = 0
        for item in items:
            if not hasattr(item, 'get'):
                continue
            delivery_date = item.get('delivery_date')
            comp_code = item.get('comp_code')
            doc_no = item.get('doc_no')
            status = item.get('status')

            #print(f"Parsed parameters - delivery_date: {delivery_date}, comp_code: {comp_code}, doc_no: {doc_no}, status: {status}")

            if doc_no and comp_code and delivery_date:
                updated_count = DeliveryOrder.objects.filter(
                    doc_no=doc_no,
                    comp_code=comp_code,
                    delivery_date=delivery_date
                ).update(status=status)
                updated_count_total += updated_count
                # print(f"Successfully updated status of doc_no {doc_no} to {status} ({updated_count} rows)")

        return JsonResponse({
            'status': 'success',
            'updated_count': updated_count_total
        })

    except Exception:
        # รายละเอียดเก็บใน log ไม่ส่ง str(e) กลับไป (CodeQL : stack trace exposure)
        logger.exception('uc_status_cancel_do failed')
        return JsonResponse({
            'status': 'fail',
            'message': 'internal error'
        }, status=500)

########################################################################################
###########################       รายการ คำนวน Do รายวัน   ###############################
########################################################################################
################# api delivery Order สำหรับ update table ตาชั่ง local #####################
@api_view(['GET'])
@permission_classes([IsAuthenticated])
def deliveryOrderSummaryByComp(request):
    date = request.query_params.get('date')
    comp_code = request.query_params.get('comp_code')

    queryset = DeliveryOrder.objects.filter(delivery_date = date, comp_code = comp_code).order_by('id')

    paginator = SmallResultsSetPagination()
    result_page = paginator.paginate_queryset(queryset, request)
    
    serializer = DeliveryOrderSerializer(result_page, many = True)
    return paginator.get_paginated_response(serializer.data)

############ api weigh Delivery สำหรับ update table ตาชั่ง local ไว้เช็คจำนวนรถคงเหลือ ########
@api_view(['GET'])
@permission_classes([IsAuthenticated])
def weightDeliverySummaryByComp(request):
    date = request.query_params.get('date')
    comp_code = request.query_params.get('comp_code')

    queryset = WeightDelivery.objects.filter(delivery_date = date, comp_code = comp_code).order_by('id')

    paginator = SmallResultsSetPagination()
    result_page = paginator.paginate_queryset(queryset, request)

    serializer = WeightDeliverySerializer(result_page, many = True)
    return paginator.get_paginated_response(serializer.data)

############ api สังกัดของเหมือง ให้ตาชั่ง local ใช้เป็น company ตอนดึง DO จาก k2m ########
# request : comp_code = เหมือง (Windows base_api id=2 comp_code = BaseCompany.code)
# response: aff   = BaseCompany.aff_so.name  -> Windows ส่งเป็น k2m company
#           mines = BaseCompany.code ทุกเหมืองที่ aff_so เดียวกัน -> Windows ใช้เดาเหมืองตอน k2m mine_code ว่าง
# key "aff" และ URL นี้ Blue/Pink อ่านอยู่ (DeliveryOrderMine.AffInfo) ถ้าเปลี่ยนต้องแก้ทั้งสองฝั่ง
@api_view(['GET'])
@permission_classes([IsAuthenticated])
def companyAffByComp(request):
    comp_code = (request.query_params.get('comp_code') or '').strip()
    if not comp_code:
        return Response({'detail': 'comp_code is required'}, status=400)

    company = BaseCompany.objects.select_related('aff_so').filter(code=comp_code).first()
    if not company or not company.aff_so:
        return Response({'detail': f'ไม่พบสังกัดของเหมือง {comp_code}'}, status=404)

    mines = list(
        BaseCompany.objects.filter(aff_so=company.aff_so).order_by('id').values_list('code', flat=True)
    )
    return Response({
        'comp_code': company.code,
        'aff': company.aff_so.name,
        'mines': mines,
    })

########################################################################################
###########################     คุณกิตติ รายการ DO จากตาชั่ง   #############################
########################################################################################
################ api delivery Order to web ออกใบสั่งขาย K Kitti ##########################
@api_view(['GET'])
@permission_classes([IsAuthenticated])
def deliveryOrderByComp(request):

    date = request.query_params.get('date')
    comp_code = request.query_params.get('comp_code')

    queryset = DeliveryOrder.objects.filter(
        delivery_date=date,
        comp_code=comp_code
    ).order_by('id')

    paginator = SmallResultsSetPagination()
    result_page = paginator.paginate_queryset(queryset, request)

    serializer = K2MDSerializer(result_page, many=True)

    return paginator.get_paginated_response(serializer.data)

########################################################################################
#############  รายการแก้ไข weight python GUI download รายการแก้ไข  ########################
########################################################################################
################# api delivery Order สำหรับ รายการแก้ไข weight บนหน้าเว็ป ##################
@api_view(['GET'])
@permission_classes([IsAuthenticated])
def deliveryOrderVStamp(request):
    v_stamp = request.query_params.get('v_stamp')
    comp_code = request.query_params.get('comp_code')

    queryset = DeliveryOrder.objects.filter(v_stamp__gte = v_stamp, comp_code = comp_code)

    paginator = SmallResultsSetPagination()
    result_page = paginator.paginate_queryset(queryset, request)

    serializer = DeliveryOrderSerializer(result_page, many = True)
    return paginator.get_paginated_response(serializer.data)

################# api weigh Delivery สำหรับ รายการแก้ไข weight บนหน้าเว็ป #################
@api_view(['GET'])
@permission_classes([IsAuthenticated])
def weightDeliveryVStamp(request):
    v_stamp = request.query_params.get('v_stamp')
    comp_code = request.query_params.get('comp_code')

    queryset = WeightDelivery.objects.filter(v_stamp__gte = v_stamp, comp_code = comp_code)

    paginator = SmallResultsSetPagination()
    result_page = paginator.paginate_queryset(queryset, request)

    serializer = WeightDeliverySerializer(result_page, many = True)
    return paginator.get_paginated_response(serializer.data)

################# App Update / Release API สำหรับ WinForms client เช็คและโหลดอัพเดท #################
@api_view(['GET'])
@permission_classes([IsAuthenticated])
def appReleaseLatest(request):
    product_code = request.query_params.get('product', 'slcblue')
    # รหัสตาชั่งของเครื่องที่ถาม (base_weight_station.id) ถ้าไม่ส่งมา จะได้เฉพาะเวอร์ชันที่ปล่อยให้ทุกตาชั่ง
    station_code = (request.query_params.get('station') or '').strip()

    station_filter = Q(target_stations__isnull=True)
    if station_code:
        station_filter |= Q(target_stations__id=station_code)

    release = AppRelease.objects.filter(
        station_filter,
        product_code = product_code,
        is_active = True,
        released_at__lte = django_timezone.now(),
    ).distinct().order_by('-released_at').first()

    if not release:
        return Response({'detail': 'No active release found'}, status=status.HTTP_404_NOT_FOUND)

    serializer = AppReleaseSerializer(release, context={'request': request})
    return Response(serializer.data)


@api_view(['POST'])
@permission_classes([IsAuthenticated])
def appUpdateLog(request):
    serializer = ClientUpdateLogSerializer(data=request.data)
    if serializer.is_valid():
        serializer.save()
        return Response(serializer.data, status=status.HTTP_201_CREATED)
    return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

@api_view(['POST'])
@permission_classes([])
def baseCompanyCustomerMapCreate(request):
    serializer = BaseCompanyMapBaseCustomerSerializer(data=request.data)
    if serializer.is_valid():
        serializer.save()
        return Response(serializer.data, status=status.HTTP_201_CREATED)
    return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


@api_view(['DELETE'])    
@permission_classes([])
def baseCompanyCustomerMapDelete(request, id):
    try:
        obj = BaseCompanyMapBaseCustomer.objects.get(id=id)
        obj.delete() # ลบข้อมูลจาก id นั้น
        return Response({"message": "ลบสำเร็จ"}, status=status.HTTP_200_OK)
    except BaseCompanyMapBaseCustomer.DoesNotExist:
        return Response({"error": "ไม่พบข้อมูล"}, status=status.HTTP_404_NOT_FOUND)


@api_view(['POST'])
@permission_classes([])
def internationalFreightRateCreate(request):
    _ifrContractAlertClearCache()
    try:
        print(request.data)
        # ส่ง request เข้าไปด้วย serializer จะได้รู้ว่าใครเป็นคนออกใบ/ขออนุมัติ
        serializer = InternationalFreightRateSerializer(
            data=request.data, context={'request': request})
        if serializer.is_valid():
            # atomic : ถ้าทีมใดทีมหนึ่งสร้างไม่สำเร็จ ให้ rollback รายการหลักด้วย
            # กันไม่ให้เหลือรายการค่าขนส่งที่ไม่มีทีมค้างอยู่ใน db
            with transaction.atomic():
                serializer.save()
            return Response(serializer.data, status=status.HTTP_201_CREATED)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
    except Exception:
        # รายละเอียดเก็บใน log ไม่ส่ง str(e) กลับไป (CodeQL : stack trace exposure)
        logger.exception('internationalFreightRateCreate failed')
        return Response({"error": "บันทึกไม่สำเร็จ เกิดข้อผิดพลาดในระบบ"}, status=status.HTTP_400_BAD_REQUEST)


@api_view(['PUT', 'PATCH'])
@permission_classes([])
def internationalFreightRateUpdate(request, id):
    _ifrContractAlertClearCache()
    try:
        obj = InternationalFreightRate.objects.get(id=id)
    except InternationalFreightRate.DoesNotExist:
        return Response({"error": "ไม่พบข้อมูล"}, status=status.HTTP_404_NOT_FOUND)

    try:
        # PATCH = แก้เฉพาะฟิลด์ที่ส่งมา / PUT = ต้องส่งมาให้ครบทุกฟิลด์
        serializer = InternationalFreightRateSerializer(
            obj, data=request.data, partial=(request.method == 'PATCH'),
            context={'request': request}
        )
        if serializer.is_valid():
            # atomic : ถ้าทีมใดทีมหนึ่งพัง ให้ย้อนกลับทั้งหมด ไม่ให้ทีมเดิมถูกลบทิ้งฟรีๆ
            with transaction.atomic():
                serializer.save()
            return Response(serializer.data, status=status.HTTP_200_OK)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
    except Exception:
        # รายละเอียดเก็บใน log ไม่ส่ง str(e) กลับไป (CodeQL : stack trace exposure)
        logger.exception('internationalFreightRateUpdate failed')
        return Response({"error": "บันทึกไม่สำเร็จ เกิดข้อผิดพลาดในระบบ"}, status=status.HTTP_400_BAD_REQUEST)


@api_view(['DELETE'])
@permission_classes([])
def internationalFreightRateDelete(request, id):
    """ลบเส้นทาง = ลบทุกเวอร์ชันของเส้นทางนั้น พร้อมประวัติราคาน้ำมัน

    ลบใบเดียวไม่ได้ เพราะ root ใช้ on_delete=PROTECT กันประวัติหายโดยไม่ตั้งใจ
    ลำดับสำคัญ : ลบเวอร์ชันลูกก่อน แล้วค่อยตัดการชี้ตัวเองของใบแรกก่อนลบใบแรก
    """
    _ifrContractAlertClearCache()
    try:
        obj = InternationalFreightRate.objects.get(id=id)
    except InternationalFreightRate.DoesNotExist:
        return Response({"error": "ไม่พบข้อมูล"}, status=status.HTTP_404_NOT_FOUND)

    root_id = obj.root_id or obj.id
    with transaction.atomic():
        family = InternationalFreightRate.objects.filter(root_id=root_id)
        removed = family.count()
        family.exclude(id=root_id).delete()
        # ใบแรกชี้ตัวเอง ต้องตัดออกก่อน ไม่งั้น PROTECT จะกันการลบตัวเอง
        InternationalFreightRate.objects.filter(id=root_id).update(root=None)
        InternationalFreightRate.objects.filter(id=root_id).delete()

    return Response({"message": "ลบสำเร็จ (ลบไป %s รายการ)" % removed},
                    status=status.HTTP_200_OK)


################# ราคาน้ำมันเฉลี่ยรายวัน (แยกเป็นหน้าของตัวเอง) #################
# แยกออกมาจากหน้าค่าขนส่ง เพราะราคาน้ำมันเป็นของ "บริษัท" ไม่ใช่ของ "เส้นทาง"
# ถ้ากรอกในหน้าค่าขนส่ง บริษัทที่มี 10 เส้นทางต้องกรอกราคาเดียวกัน 10 รอบ
# และถ้ากรอกไม่ครบทุกเส้นทาง ราคาของบริษัทเดียวกันจะไม่ตรงกันโดยไม่มีใครรู้


@login_required(login_url='login')
def viewInternationalFreightRateFuelPrice(request):
    """หน้ากรอกราคาน้ำมันรายวัน แยกตามบริษัท

    หน้าเดียวทำ 3 อย่าง
      1. ฟอร์มกรอกราคาของ 1 วัน ทีเดียวครบทุกบริษัท (คนกรอกคิดเป็นวัน ไม่ได้คิดเป็นบริษัท)
      2. ตารางราคาที่กรอกไว้แล้วในเดือนที่เลือก
      3. สรุปค่าเฉลี่ยของเดือน ซึ่งเป็นตัวเลขที่ export เอกสารจะหยิบไปใช้จริง
         แสดงไว้ให้เห็นกับตา จะได้ไม่ต้องเดาว่าไฟล์ที่ออกมาใช้ราคาเท่าไร
    """
    try:
        active = request.session['company_code']
    except KeyError:
        return redirect('logout')

    # บริษัทที่ step เป็น NULL คือแถวพิเศษ (เช่น ALL = ทุกบริษัท) ไม่ใช่บริษัทจริง
    # ให้กรอกราคาไม่ได้ ไม่งั้นจะมีราคาของ "บริษัททั้งหมด" ที่ไม่มีเส้นทางไหน map ถึง
    companies = list(BaseCompany.objects.exclude(step__isnull=True).order_by('step', 'id'))

    # ทุกตารางในหน้านี้เดินตามแท็บบริษัทด้านบน เหมือนหน้าอื่นในระบบ
    # แท็บที่อยู่ใน COMPANY_TAB_SEES_ALL (ร้อยเกาะ) เห็นครบทุกบริษัท กรอกรวดเดียวจบได้
    # แท็บอื่นเห็นเฉพาะของตัวเอง
    # กรองทั้งฟอร์ม ตารางราคาที่กรอกแล้ว และการ์ดสรุป ให้ตรงกัน
    # ถ้ากรองแค่ฟอร์มอย่างเดียว จะเห็นราคาของบริษัทที่แก้ไม่ได้ค้างอยู่ในตารางด้านล่าง
    if active not in COMPANY_TAB_SEES_ALL:
        companies = [c for c in companies if c.code == active]
    company_ids = [c.id for c in companies]

    selected_month = request.GET.get('month') or date.today().strftime('%Y-%m')
    first_day = _exportDocumentMonthDate(selected_month)
    if first_day is None:
        first_day = date.today().replace(day=1)
        selected_month = first_day.strftime('%Y-%m')
    last_day = first_day.replace(
        day=calendar.monthrange(first_day.year, first_day.month)[1])

    # วันที่ตั้งต้นของฟอร์ม : วันนี้ถ้ายังอยู่ในเดือนที่เลือก ไม่งั้นใช้วันแรกของเดือนนั้น
    # กันไม่ให้เลื่อนไปดูเดือนเก่าแล้วเผลอบันทึกราคาลงวันนี้ของเดือนปัจจุบัน
    today = date.today()
    form_date = today if first_day <= today <= last_day else first_day
    form_date = _ifrFuelFormDate(request, form_date)

    # ช่วงวันคุมทั้งการ์ดสรุปและตารางราคาที่กรอกแล้ว ให้ตัวเลขบนจอตรงกันทั้งหน้า
    range_from, range_to = _ifrFuelDateRange(request, first_day, last_day)

    rows = list(InternationalFreightRateFuelPrice.objects
                .select_related('base_comp')
                .filter(base_comp_id__in=company_ids,
                        date__gte=range_from, date__lte=range_to))
    for r in rows:
        r.date_th = _thaiDate(r.date)

    # ราคาของวันที่กำลังกรอก เอาไปเติมในฟอร์มให้ครบ จะได้เห็นว่ากรอกไปแล้วเท่าไร
    price_of_form_date = {r.base_comp_id: r for r in rows if r.date == form_date}
    form_rows = [{
        'company': c,
        'price': price_of_form_date[c.id].average_fuel_price if c.id in price_of_form_date else '',
        'note': (price_of_form_date[c.id].note or '') if c.id in price_of_form_date else '',
    } for c in companies]

    # เฉลี่ยตามช่วงวันที่เลือกไว้ด้านบน ไม่ใช่ทั้งเดือน
    # ตอน export ใช้กติกาเดียวกัน ต่างแค่ที่นั่นรู้วันที่วิ่งจริงจากข้อมูลการชั่ง
    avg_by_comp = _ifrFuelRangeAverage(range_from, range_to)
    summary = [{
        'company': c,
        'avg_price': avg_by_comp[c.id][0] if c.id in avg_by_comp else None,
        'day_count': avg_by_comp[c.id][1] if c.id in avg_by_comp else 0,
    } for c in companies]

    context = {
        'ifr_fuel_page': 'active',
        'fuel_rows': rows,
        'fuel_form_rows': form_rows,
        'fuel_summary': summary,
        'fuel_selected_month': selected_month,
        'fuel_selected_month_th': _exportDocumentThaiMonth(selected_month),
        'fuel_prev_month': (first_day - timedelta(days=1)).strftime('%Y-%m'),
        'fuel_next_month': (last_day + timedelta(days=1)).strftime('%Y-%m'),
        'fuel_form_date': form_date.strftime('%Y-%m-%d'),
        'fuel_form_date_th': _thaiDate(form_date),
        'fuel_date_from': range_from.strftime('%Y-%m-%d'),
        'fuel_date_to': range_to.strftime('%Y-%m-%d'),
        'fuel_range_days': (range_to - range_from).days + 1,
        'fuel_range_label': (_thaiDate(range_from) if range_from == range_to
                             else '%s ถึง %s' % (_thaiDate(range_from), _thaiDate(range_to))),
        'fuel_range_is_full_month': range_from == first_day and range_to == last_day,
        'fuel_tab_code': active,
        'fuel_tab_is_all': active in COMPANY_TAB_SEES_ALL,
        active: 'active',
    }
    return render(request,
                  'internationalFreightRate/viewInternationalFreightRateFuelPrice.html',
                  context)


def _ifrFuelDateRange(request, first_day, last_day):
    """ช่วงวันที่ใช้คิดค่าเฉลี่ยบนหน้าราคาน้ำมัน ไม่กรอก = ทั้งเดือน

    สลับให้เองถ้าใส่กลับหัว (เช่นเลือก 10 ถึง 5) เพราะเจตนาชัดว่าอยากได้ช่วงนั้น
    ไม่ควรเด้ง error ใส่หน้าคนกรอก
    หนีบไม่ให้หลุดออกนอกเดือนที่เลือก เพราะเดือนเป็นตัวคุมขอบเขตของทั้งหน้าอยู่แล้ว
    """
    def parse(key, fallback):
        raw = request.GET.get(key)
        if not raw:
            return fallback
        try:
            return datetime.strptime(raw, '%Y-%m-%d').date()
        except (ValueError, TypeError):
            return fallback

    start = parse('date_from', first_day)
    end = parse('date_to', last_day)
    if start > end:
        start, end = end, start
    return max(start, first_day), min(end, last_day)


def _ifrFuelFormDate(request, fallback):
    """วันที่ที่ฟอร์มกำลังกรอกอยู่ มาจาก query string ถ้าส่งมาถูกรูปแบบ"""
    raw = request.GET.get('date')
    if not raw:
        return fallback
    try:
        return datetime.strptime(raw, '%Y-%m-%d').date()
    except (ValueError, TypeError):
        return fallback


@api_view(['POST'])
@permission_classes([])
def internationalFreightRateFuelPriceSaveDay(request):
    """บันทึกราคาน้ำมันของ 1 วัน ทีเดียวหลายบริษัท

    payload = {"date": "YYYY-MM-DD",
               "prices": [{"base_comp": 1, "average_fuel_price": "33.20", "note": "..."}, ...]}

    ช่องราคาที่เว้นว่าง = สั่งลบราคาของบริษัทนั้นในวันนั้น ไม่ใช่ "ข้ามไป"
    เพราะฟอร์มเติมค่าที่มีอยู่มาให้แล้ว การลบข้อความออกจึงเป็นเจตนาชัดเจนของคนกรอก
    ถ้าตีความว่า "ข้ามไป" คนกรอกจะลบราคาที่ใส่ผิดไม่ได้เลยจากหน้านี้

    ตรวจทั้งชุดให้ผ่านก่อนแล้วค่อยเขียน (atomic) กรอกผิดบริษัทเดียวไม่ควรทำให้
    บริษัทอื่นบันทึกไปครึ่ง ๆ กลาง ๆ แล้วคนกรอกไม่รู้ว่าอันไหนเข้าอันไหนไม่เข้า
    """
    raw_date = request.data.get('date')
    try:
        target_date = datetime.strptime(raw_date, '%Y-%m-%d').date()
    except (ValueError, TypeError):
        return Response({"error": "กรุณาเลือกวันที่ให้ถูกต้อง"},
                        status=status.HTTP_400_BAD_REQUEST)

    prices = request.data.get('prices')
    if not isinstance(prices, list):
        return Response({"error": "รูปแบบข้อมูลไม่ถูกต้อง"},
                        status=status.HTTP_400_BAD_REQUEST)

    valid_company_ids = set(BaseCompany.objects
                            .exclude(step__isnull=True)
                            .values_list('id', flat=True))

    to_save = []     # (id บริษัท, ราคา, หมายเหตุ)
    to_delete = []   # id บริษัทที่ลบราคาของวันนี้ทิ้ง
    for item in prices:
        try:
            company_id = int(item.get('base_comp'))
        except (TypeError, ValueError):
            return Response({"error": "ไม่รู้จักบริษัทที่ส่งมา"},
                            status=status.HTTP_400_BAD_REQUEST)
        if company_id not in valid_company_ids:
            return Response({"error": "ไม่รู้จักบริษัท (id %s)" % company_id},
                            status=status.HTTP_400_BAD_REQUEST)

        raw_price = item.get('average_fuel_price')
        if raw_price is None or str(raw_price).strip() == '':
            to_delete.append(company_id)
            continue
        try:
            price = Decimal(str(raw_price).strip())
        except (InvalidOperation, ValueError):
            return Response({"error": "ราคาน้ำมันต้องเป็นตัวเลข"},
                            status=status.HTTP_400_BAD_REQUEST)
        if price <= 0:
            return Response({"error": "ราคาน้ำมันต้องมากกว่า 0"},
                            status=status.HTTP_400_BAD_REQUEST)

        note = item.get('note')
        note = note.strip() if isinstance(note, str) and note.strip() else None
        to_save.append((company_id, price, note))

    with transaction.atomic():
        for company_id, price, note in to_save:
            InternationalFreightRateFuelPrice.objects.update_or_create(
                base_comp_id=company_id, date=target_date,
                defaults={'average_fuel_price': price, 'note': note})
        if to_delete:
            InternationalFreightRateFuelPrice.objects.filter(
                base_comp_id__in=to_delete, date=target_date).delete()

    return Response({"message": "บันทึกสำเร็จ %s บริษัท" % len(to_save),
                     "saved": len(to_save), "removed": len(to_delete)},
                    status=status.HTTP_200_OK)


@api_view(['DELETE'])
@permission_classes([])
def internationalFreightRateFuelPriceDelete(request, id):
    """ลบราคาของบริษัทเดียว วันเดียว (ปุ่มลบในตาราง)"""
    try:
        InternationalFreightRateFuelPrice.objects.get(id=id).delete()
    except InternationalFreightRateFuelPrice.DoesNotExist:
        return Response({"error": "ไม่พบข้อมูล"}, status=status.HTTP_404_NOT_FOUND)
    return Response({"message": "ลบสำเร็จ"}, status=status.HTTP_200_OK)


def _ifrLatestFuelPriceByCompany(company_ids=None):
    """{id บริษัท -> ราคาน้ำมันล่าสุดที่กรอกไว้} ไม่จำกัดว่าต้องเป็นวันไหน

    ใช้กับหน้าจอที่ถามว่า "ตอนนี้ราคาเท่าไร" เท่านั้น
    ส่วนการ export เอกสารใช้ราคาของวันที่วิ่งแต่ละเที่ยว (_exportDocumentAssignFuelPrice)
    ไม่หยิบราคาวันอื่นมาปน
    """
    qs = InternationalFreightRateFuelPrice.objects.all()
    if company_ids is not None:
        qs = qs.filter(base_comp_id__in=list(company_ids))
    # เรียงเก่าไปใหม่แล้วให้ตัวหลังทับตัวหน้าใน dict ที่เหลือคือแถวล่าสุดของแต่ละบริษัท
    latest = {}
    for comp_id, price in (qs.order_by('date', 'id')
                             .values_list('base_comp_id', 'average_fuel_price')):
        latest[comp_id] = price
    return latest


################# หน้าเว็ป อัตราค่าขนส่งไปนอกประเทศ (ใช้ api create/delete ด้านบน) #################
@login_required(login_url='login')
def viewInternationalFreightRate(request):
    #active : active คือแท็ปบริษัท active
    try:
        active = request.session['company_code']
    except:
        return redirect('logout')

    # prefetch ทีม (พร้อมข้อมูล base_car_team) มาในทีเดียว ไม่งั้นตารางจะยิง query ต่อ 1 แถว
    # select_related ต้นทาง/ปลายทาง ด้วย เพราะตารางเรียก .name ทุกแถว
    # เรียงตามทีม เพราะ template ใช้ {% regroup %} จับกลุ่ม ซึ่งจับได้เฉพาะแถวที่ติดกันเท่านั้น
    # ถ้าไม่เรียงมาก่อน ทีมเดียวกันที่อยู่คนละที่ในลิสต์จะกลายเป็นคนละกลุ่ม
    # แสดงเส้นทางละ 1 บรรทัด = ใบที่ใช้อยู่ตอนนี้ ไม่เอาทุกเวอร์ชันมากองรวมกัน
    # ราคาน้ำมันไม่อยู่ในตารางนี้แล้ว ย้ายไปหน้า "ราคาน้ำมันเฉลี่ยรายวัน" ซึ่งเก็บต่อบริษัท
    # ไม่ใช่ต่อเส้นทาง เอามาแปะตรงนี้จะเข้าใจผิดว่าแต่ละเส้นทางมีราคาน้ำมันของตัวเอง
    data = InternationalFreightRate.effectiveOn(
        date.today(),
        InternationalFreightRate.objects
        .select_related('origin', 'destination', 'root')
        .prefetch_related(Prefetch(
            'teams',
            queryset=InternationalFreightRateTeam.objects
                .select_related('team', 'weight_carried')
                .order_by('team_id', 'id'),
        )))

    # ไม่แบ่งหน้าแล้ว : จับกลุ่มตามต้นทาง ถ้าตัดหน้าละ 10 แถว กลุ่มเดียวกันจะขาดข้ามหน้า
    # เส้นทางที่ใช้อยู่มีหลักสิบ (ต้นทาง x ท่าเรือ) แสดงหน้าเดียวไหว และมีตัวเลือกต้นทางไว้กรองแทน
    rows = list(data)

    # ชื่อต้นทาง/ปลายทางใช้กติกาเดียวกับหน้ารายงาน : base_customer -> base_comp -> name ในตาราง map
    map_names = _baseCompanyMapDisplayNameById()

    # นับจำนวนเวอร์ชันของทุกเส้นทางในครั้งเดียว ไม่ยิง query ต่อ 1 แถว
    version_counts = dict(InternationalFreightRate.objects
                          .values_list('root_id')
                          .annotate(n=Count('id'))
                          .values_list('root_id', 'n'))

    for row in rows:
        teams = _ifrSortTeams(row.teams.all())
        row.sorted_teams = teams
        # แถว team = NULL ครอบคลุม "ทุกทีม" ก็ต่อเมื่อไม่มีแถวไหนระบุทีมเจาะจง
        # ถ้ามี แถวนั้นเหลือแค่ "ทีมที่เหลือ" ใช้ flag นี้ไปเลือกคำที่แสดงในตาราง
        row.has_specific_team = any(t.team_id for t in teams)
        # นับจำนวน "ทีม" ไม่ใช่จำนวนแถว เพราะทีมเดียวอาจมีหลายช่วงน้ำหนัก
        row.team_group_count = len({t.team_id for t in teams})
        row.origin_display = map_names.get(row.origin_id)
        row.destination_display = map_names.get(row.destination_id)
        # ป้ายสถานะคำนวณสด ไม่เก็บใน DB : ใบที่ effectiveOn เลือกมาคือใบที่ใช้อยู่
        # ส่วนเวอร์ชันก่อนหน้ายังเป็น approved เหมือนกัน แต่แสดงว่า "เวอร์ชันเก่า"
        row.version_count = version_counts.get(row.root_id, 1)
        row.version_th = _ifrVersionLabel(row.version)
        # จำนวน "ครั้งที่ปรับ" = จำนวนรายการทั้งหมด ลบครั้งที่สร้าง
        row.change_count = max(row.version_count - 1, 0)
        row.effective_th = _ifrEffectiveLabel(row.effective_date)

    def originName(origin_id):
        return map_names.get(origin_id) or IFR_NO_ORIGIN_NAME

    def nameSortKey(name):
        # แถวที่หาชื่อไม่เจอไปไว้ท้ายสุด ไม่ให้ขึ้นมาคั่นกลางรายการที่มีชื่อจริง
        return (name == IFR_NO_ORIGIN_NAME, _thaiSortKey(name))

    # ตัวเลือกต้นทาง : เอาเฉพาะต้นทางที่มีเส้นทางใช้อยู่ ไม่ใช่ทุกแถวในตาราง map
    # เพราะตาราง map ปนทั้งเหมืองและท่าเรือ ใส่ครบจะเลือกเจอแล้วว่างเปล่า
    route_count = {}
    for row in rows:
        route_count[row.origin_id] = route_count.get(row.origin_id, 0) + 1
    origin_options = sorted(
        ({'id': origin_id, 'name': originName(origin_id), 'count': count}
         for origin_id, count in route_count.items()),
        key=lambda option: nameSortKey(option['name']))

    # ต้นทางที่เลือกเก็บไว้ใน URL (?origin=) กดแก้ไขแล้วย้อนกลับยังอยู่ที่เดิม ส่งลิงก์ต่อก็เปิดเจอหน้าเดียวกัน
    # ค่าที่ไม่ใช่ตัวเลขถือว่าไม่ได้เลือก ส่วนตัวเลขที่ไม่มีเส้นทาง จะขึ้นกล่องบอกว่าไม่พบ
    try:
        selected_origin = int(request.GET.get('origin') or '')
    except ValueError:
        selected_origin = None
    shown = rows if selected_origin is None else [r for r in rows if r.origin_id == selected_origin]

    groups_by_origin = {}
    for row in shown:
        groups_by_origin.setdefault(row.origin_id, []).append(row)
    groups = [
        {'origin_id': origin_id,
         'origin_name': originName(origin_id),
         # ปลายทางในกลุ่มเรียงตามชื่อ ไม่ใช่ตามลำดับที่เพิ่มเข้าระบบ
         'rows': sorted(group_rows, key=lambda r: nameSortKey(r.destination_display or IFR_NO_ORIGIN_NAME))}
        for origin_id, group_rows in groups_by_origin.items()
    ]
    groups.sort(key=lambda group: nameSortKey(group['origin_name']))

    context = {
        'ifr_page': 'active',
        'ifr_groups': groups,
        'ifr_origin_options': origin_options,
        'ifr_selected_origin': selected_origin,
        'ifr_route_total': len(rows),
        # ตัวเลือกเดือนของปุ่ม "รายงานค่าขนส่งเฉลี่ย" (ค่าตั้งต้น = เดือนก่อน เหมือนแผงเตือน)
        'ifr_report_months': [(m, _exportDocumentThaiMonth(m)) for m in _ifrContractAlertMonthOptions()],
        active: "active",
    }
    return render(request, "internationalFreightRate/viewInternationalFreightRate.html", context)


IFR_NO_ORIGIN_NAME = 'ไม่ระบุชื่อ'
# สระหน้า : เขียนก่อนพยัญชนะแต่ในพจนานุกรมเรียงตามพยัญชนะตัวถัดไป
_THAI_LEADING_VOWELS = 'เแโใไ'


def _thaiSortKey(text):
    """คีย์เรียงข้อความไทยให้ใกล้ลำดับพจนานุกรม โดยไม่ต้องลง ICU

    เรียงด้วย unicode ตรง ๆ จะพลาดเรื่องสระหน้า เพราะรหัสของ เ แ โ ใ ไ อยู่หลังพยัญชนะทุกตัว
    เช่น "โชคพนา" จะไปอยู่หลัง "ศิลา" ทั้งที่ ช มาก่อน ศ
    แก้โดยสลับสระหน้ากับพยัญชนะตัวถัดไปก่อนเทียบ ("โช" -> "ชโ") ลำดับที่เหลือเป็นไปตาม unicode
    """
    chars = text or ''
    out = []
    i = 0
    while i < len(chars):
        if chars[i] in _THAI_LEADING_VOWELS and i + 1 < len(chars):
            out.append(chars[i + 1])
            out.append(chars[i])
            i += 2
        else:
            out.append(chars[i])
            i += 1
    return ''.join(out)

################# export ตารางอัตราค่าขนส่งส่งออก เป็นรูปแบบบันทึกขออนุมัติ #################
# ทำตามหน้าตาไฟล์ "ค่าขนส่ง ส่งออก 2568.xlsx" ของฝ่ายโลจิสติกส์ (sheet กันยายน 68)
# หัวเป็นบันทึกถึงประธาน แล้วตามด้วยตารางที่แตกคอลัมน์ตามช่วงน้ำหนัก ช่วงละ 3 คอลัมน์
# (เดิม / ใหม่ / น้ำมัน ± 1) ปิดท้ายด้วยบาทต่อตันต่อกม. กับหมายเหตุ
#
# issue #125 : ราคาน้ำมันฐานไม่ได้เป็นของเส้นทางแล้ว ใช้ "น้ำมันฐานวันทำสัญญา" ของแต่ละแถวทีม
# (ทีม + ช่วงน้ำหนัก) แทน จึงไม่มีกลุ่มคอลัมน์ราคาน้ำมันฐานของเส้นทาง
# และไม่มีช่อง "ค่าขนส่ง" รายแถวแล้ว ตัวตั้งคือค่าขนส่งตามสัญญา
#   ค่าขนส่งที่จ่าย = ค่าขนส่งตามสัญญา + (ราคาน้ำมันเฉลี่ย − น้ำมันฐานวันทำสัญญา) × ปรับตามน้ำมัน
# ช่อง "เดิม / ใหม่" ของแต่ละช่วงจึงเป็นค่าขนส่งตามสัญญาของฉบับก่อนหน้า / ฉบับนี้

IFR_EXPORT_SHEET = 'อัตราค่าขนส่งส่งออก'
IFR_EXPORT_HEAD_ROW = 8          # แถวหัวกลุ่มช่วงน้ำหนัก
IFR_EXPORT_SUBHEAD_ROW = 9       # แถวหัวย่อย เดิม/ใหม่/น้ำมัน
IFR_EXPORT_FIRST_DATA_ROW = 10
IFR_EXPORT_FIXED_COLS = 4        # ที่ / ต้นทาง / ปลายทาง / ระยะทาง
# ตามสัญญา (เดิม / ใหม่) / น้ำมันฐานวันทำสัญญา / วันทำสัญญา / น้ำมัน ± 1 / ค่าขนส่ง บาท/ตัน/กม. / ลดบาท/ตัน / หมายเหตุ
IFR_EXPORT_BAND_WIDTH = 8

IFR_EXPORT_SUBJECT = '( ****ใส่เรื่อง**** )'
IFR_EXPORT_TO = '( ****ใส่ชื่อผู้รับบันทึก**** )       ( ****ใส่ตำแหน่ง**** )'
IFR_EXPORT_INTRO = '( ****ใส่เนื้อหาบันทึก**** )'
IFR_EXPORT_SIGNER = '( ****ใส่ชื่อผู้มีอำนาจอนุมัติ**** )'
IFR_EXPORT_SIGNER_TITLE = '( ****ใส่ตำแหน่งผู้ลงนาม**** )'
IFR_EXPORT_FOOTNOTE = '( ****ใส่หมายเหตุ**** )'


def _ifrExportPreviousRates(rates):
    """อัตรารายทีมของ "ฉบับก่อนหน้า" ของแต่ละเส้นทาง เอาไว้เติมช่อง "เดิม" ในบันทึกขออนุมัติ

    ตั้งแต่มีระบบเวอร์ชัน ทุกฉบับเก็บแถวทีมของตัวเองไว้ครบ (international_freight_rate_team)
    อัตราเก่ารายทีมจึงดึงได้แล้ว ต่างจากตอนที่ยังใช้ตาราง log ซึ่งเก็บแค่ระดับเส้นทาง

    "ฉบับก่อนหน้า" = ใบที่ผ่านอนุมัติของเส้นทางเดียวกัน ที่ id น้อยกว่าใบที่ใช้อยู่ แต่มากที่สุด
    ใช้ id ไม่ใช่ effective_date เพราะกติกากลางของระบบคือ "ออกทีหลังชนะ" (ดู effectiveOn)
    ถ้าเรียงด้วยวันที่ ใบที่ย้อนวันเริ่มใช้จะสลับลำดับกับความเป็นจริง

    คืน (อัตราเดิม, ป้ายบอกที่มา, ใบฉบับก่อนหน้า)
      อัตราเดิม     = {id ใบที่ใช้อยู่ -> {(id ทีม, id ช่วงแบก นน.) -> อัตราเดิม}}
      ป้าย          = {id ใบที่ใช้อยู่ -> 'ช่อง "เดิม" = ราคาเริ่มต้น (1 ม.ค. 2543)'}
      ใบฉบับก่อนหน้า = {id ใบที่ใช้อยู่ -> InternationalFreightRate} เอาไว้อ่านช่องอื่น
                      (ยังไม่มีที่ใช้ เก็บไว้เผื่ออ่านช่องระดับใบของฉบับก่อน)
    """
    roots = {r.root_id for r in rates}
    if not roots:
        return {}, {}, {}

    versions_by_root = defaultdict(list)
    for v in (InternationalFreightRate.objects
              .filter(root_id__in=roots, status=InternationalFreightRateStatus.APPROVED)
              .order_by('root_id', 'id')):
        versions_by_root[v.root_id].append(v)

    previous_of = {}
    for rate in rates:
        previous = None
        for v in versions_by_root.get(rate.root_id, []):
            if v.id == rate.id:
                break
            previous = v
        if previous is not None:
            previous_of[rate.id] = previous

    rates_by_previous = defaultdict(dict)
    if previous_of:
        for team_rate in (InternationalFreightRateTeam.objects
                          .filter(international_freight_rate_id__in=
                                  [p.id for p in previous_of.values()])):
            rates_by_previous[team_rate.international_freight_rate_id][
                (team_rate.team_id, team_rate.weight_carried_id)] = team_rate.contract_freight_rate

    previous_rates, previous_labels = {}, {}
    for rate_id, previous in previous_of.items():
        previous_rates[rate_id] = rates_by_previous.get(previous.id, {})
        previous_labels[rate_id] = 'ช่อง "เดิม" = %s (%s)' % (
            _ifrVersionLabel(previous.version), _ifrEffectiveLabel(previous.effective_date))
    return previous_rates, previous_labels, previous_of


def _ifrExportBands(rates):
    """คืนช่วงน้ำหนักที่ใช้จริงในข้อมูล เรียงจากเบาไปหนัก

    ไม่ fix คอลัมน์ไว้ในโค้ด เพราะช่วงมาจากตาราง carryingweight_rate ที่เพิ่มลบได้
    ถ้า fix ไว้จะมีทั้งคอลัมน์ว่างและช่วงที่ตกหล่นเวลาบัญชีแก้ตาราง
    """
    bands = {}
    for rate in rates:
        for team_rate in rate.teams.all():
            band = team_rate.weight_carried
            if band is not None:
                bands[band.id] = band
    used = sorted(bands.values(), key=lambda b: (b.min_weight, b.max_weight, b.name))

    # ช่วงแบบเหมา (เช่น 0 ถึง 999999.99) ครอบช่วงย่อยอื่นไว้ทั้งหมด ไม่ควรได้คอลัมน์ของตัวเอง
    # ราคาของมันจะถูกกระจายไปลงทุกคอลัมน์ย่อยแทน ตอนเขียนแถว
    columns = [b for b in used
               if not any(o.id != b.id and b.min_weight <= o.min_weight
                          and o.max_weight <= b.max_weight for o in used)]
    return columns or used


def _ifrExportLayout(rates):
    """ตำแหน่งคอลัมน์ของตารางอัตราแบบเอกสาร : ช่วงน้ำหนักเรียงไปทางขวา กลุ่มละ IFR_EXPORT_BAND_WIDTH ช่อง

    ใช้ร่วมกันสองที่ : ไฟล์ export ของหน้า /internationalFreightRate/ (บันทึกขออนุมัติ)
    กับชีต อัตราค่าขนส่ง ในไฟล์รายงานรายเที่ยวของหน้า /exportDocument/

    คืน (bands, band_col, payment_col, note_col, last_col)
    """
    bands = _ifrExportBands(rates)
    band_col = {}   # CarryingweightRate -> คอลัมน์เริ่มต้นของกลุ่ม (เดิม/ใหม่/น้ำมัน/บาทต่อตันต่อกม.)
    col = IFR_EXPORT_FIXED_COLS + 1
    for band in bands:
        band_col[band] = col
        col += IFR_EXPORT_BAND_WIDTH
    if not bands:
        col += IFR_EXPORT_BAND_WIDTH
    # บาท/ตัน/กม. กับ ลดบาท/ตัน ไม่มีคอลัมน์เดี่ยว เป็นช่องย่อยของแต่ละช่วงน้ำหนัก
    # เพราะสองค่านี้แยกตามช่วงน้ำหนัก (บาท/ตัน/กม. คิดจากค่าขนส่งของช่วงนั้นหารระยะทาง)
    #
    # ส่วนเงื่อนไขการชำระเงินเป็นข้อตกลงระดับทีม ทุกช่วงของทีมเดียวกันต้องเป็นค่าเดียวกัน
    # (serializer บังคับไว้) จึงให้คอลัมน์เดียวต่อแถวทีม ไม่ต้องซ้ำทุกช่วง
    payment_col = col
    note_col = col + 1
    last_col = note_col
    return bands, band_col, payment_col, note_col, last_col


def _ifrExportWriteTable(worksheet, rates, map_names, layout, previous_rates, previous_labels):
    """เขียนตารางอัตรา (หัว 2 ชั้นที่แถว IFR_EXPORT_HEAD_ROW + แถวเส้นทาง/ทีม + เส้นกรอบ + ความกว้างคอลัมน์)

    ไม่แตะแถวก่อน IFR_EXPORT_HEAD_ROW ผู้เรียกใส่หัวเอกสารของตัวเอง
    คืนแถวถัดจากแถวสุดท้ายของตาราง
    """
    bands, band_col, payment_col, note_col, last_col = layout
    thin = Side(style='thin')
    box = Border(left=thin, right=thin, top=thin, bottom=thin)
    center = Alignment(horizontal='center', vertical='center', wrap_text=True)
    head_fill = PatternFill(start_color='D9E1F2', end_color='D9E1F2', fill_type='solid')

    # ---- หัวตาราง 2 ชั้น ----
    for band in bands:
        start = band_col[band]
        worksheet.merge_cells(start_row=IFR_EXPORT_HEAD_ROW, start_column=start,
                              end_row=IFR_EXPORT_HEAD_ROW,
                              end_column=start + IFR_EXPORT_BAND_WIDTH - 1)
        cell = worksheet.cell(row=IFR_EXPORT_HEAD_ROW, column=start)
        # ใช้คำอธิบายที่บัญชีเขียนไว้ในตาราง จะได้อ่านรู้เรื่องเป็นประโยค ไม่ต้องต่อคำเอง
        cell.value = band.description or ('นน. %s ตัน' % band.name)
        cell.font = Font(bold=True)
        cell.alignment = center
        cell.fill = head_fill
        for i, sub in enumerate(('ตามสัญญา\nเดิม', 'ตามสัญญา\nใหม่', 'น้ำมันฐาน\nวันทำสัญญา',
                                 'วันทำ\nสัญญา', 'น้ำมัน\n± 1',
                                 'ค่าขนส่ง\nบาท/ตัน/กม.', 'ลด\nบาท/ตัน', 'หมายเหตุ')):
            sub_cell = worksheet.cell(row=IFR_EXPORT_SUBHEAD_ROW, column=start + i)
            sub_cell.value = sub
            sub_cell.font = Font(bold=True)
            sub_cell.alignment = center
            sub_cell.fill = head_fill

    fixed_heads = [(1, 'ที่'), (2, 'ต้นทาง'), (3, 'ปลายทาง'), (4, 'ระยะทาง (กม.)')]
    for column, text in fixed_heads + [(payment_col, 'เงื่อนไขการชำระเงิน'),
                                       (note_col, 'หมายเหตุของเส้นทาง')]:
        worksheet.merge_cells(start_row=IFR_EXPORT_HEAD_ROW, start_column=column,
                              end_row=IFR_EXPORT_SUBHEAD_ROW, end_column=column)
        cell = worksheet.cell(row=IFR_EXPORT_HEAD_ROW, column=column)
        cell.value = text
        cell.font = Font(bold=True)
        cell.alignment = center
        cell.fill = head_fill

    # ---- ตัวตาราง ----
    row = IFR_EXPORT_FIRST_DATA_ROW
    for index, rate in enumerate(rates, start=1):
        team_rows = list(rate.teams.all())
        shared = [t for t in team_rows if not t.team_id]
        specific = [t for t in team_rows if t.team_id]

        # แถวหลักของเส้นทาง : แค่ต้นทาง/ปลายทาง/ระยะทาง/หมายเหตุของเส้นทาง ไม่มีอัตรา
        # เดิมเอาอัตราของแถว "ทุกทีม" (team = NULL) มาใส่แถวนี้ คนอ่านแยกไม่ออกว่าเป็นราคาของใคร
        # ตอนนี้แถวนั้นลงไปเป็นทีมลำดับแรกเหมือนทีมอื่น
        worksheet.cell(row=row, column=1).value = index
        worksheet.cell(row=row, column=2).value = map_names.get(rate.origin_id)
        worksheet.cell(row=row, column=3).value = map_names.get(rate.destination_id)
        worksheet.cell(row=row, column=4).value = float(rate.distance) if rate.distance is not None else None
        # ป้ายบอกที่มาของช่อง "เดิม" ใส่แค่แถวหลักของเส้นทาง ไม่ใส่ซ้ำทุกแถวทีม
        _ifrExportWriteTeamRow(worksheet, row, [], band_col,
                               payment_col, note_col, rate,
                               previous_rates.get(rate.id), previous_labels.get(rate.id),
                               is_route_row=True)
        for cell in worksheet[row][:last_col]:
            cell.font = Font(bold=True)
        row += 1

        # ทีมเดียวกันที่มีหลายช่วงน้ำหนัก ต้องยุบเป็นแถวเดียวแล้วกระจายค่าไปตามคอลัมน์ช่วง
        # ไม่ใช่แตกเป็นแถวละ record ไม่งั้นชื่อทีมจะซ้ำหลายบรรทัดในตารางเดียว
        # แถว team = NULL ขึ้นก่อน (ลำดับเดียวกับหน้าจอ) ชื่อเรียกตามหน้ารายการ :
        # มีทีมเจาะจงอยู่ด้วย = "ทีมที่เหลือ" / ไม่มี = "ทุกทีม"
        team_groups = []
        if shared:
            team_groups.append(('ทีมที่เหลือ' if specific else 'ทุกทีม', shared))
        by_team = OrderedDict()
        for team_rate in specific:
            by_team.setdefault(team_rate.team_id, []).append(team_rate)
        team_groups += [(team_rates[0].team.car_team_name, team_rates)
                        for team_rates in by_team.values()]

        for team_index, (team_name, team_rates) in enumerate(team_groups, start=1):
            worksheet.cell(row=row, column=2).value = '%d. %s' % (team_index, team_name)
            _ifrExportWriteTeamRow(worksheet, row, team_rates, band_col,
                                   payment_col, note_col, rate,
                                   previous_rates.get(rate.id))
            row += 1

    last_data_row = row - 1
    for r in range(IFR_EXPORT_HEAD_ROW, last_data_row + 1):
        for c in range(1, last_col + 1):
            worksheet.cell(row=r, column=c).border = box

    worksheet.column_dimensions['A'].width = 5
    worksheet.column_dimensions['B'].width = 38
    worksheet.column_dimensions['C'].width = 22
    worksheet.column_dimensions['D'].width = 12
    for c in range(IFR_EXPORT_FIXED_COLS + 1, payment_col):
        worksheet.column_dimensions[get_column_letter(c)].width = 11
    # ช่องหมายเหตุของแต่ละช่วงน้ำหนักเป็นข้อความ ต้องกว้างกว่าช่องตัวเลข
    for start in band_col.values():
        # วันทำสัญญาเป็นวันที่ไทย "15/06/2569" กว้าง 11 จะโดนตัด
        worksheet.column_dimensions[get_column_letter(start + 3)].width = 13
        worksheet.column_dimensions[get_column_letter(start + 7)].width = 22
    worksheet.column_dimensions[get_column_letter(payment_col)].width = 18
    worksheet.column_dimensions[get_column_letter(note_col)].width = 34
    worksheet.row_dimensions[IFR_EXPORT_HEAD_ROW].height = 32
    worksheet.row_dimensions[IFR_EXPORT_SUBHEAD_ROW].height = 32
    worksheet.freeze_panes = 'A%d' % IFR_EXPORT_FIRST_DATA_ROW
    worksheet.page_setup.orientation = 'landscape'
    worksheet.page_setup.fitToWidth = 1
    worksheet.sheet_properties.pageSetUpPr.fitToPage = True
    return row


@login_required(login_url='login')
def exportExcelInternationalFreightRate(request):
    try:
        active = request.session['company_code']
    except KeyError:
        return redirect('logout')

    # เอกสารนี้เป็นตารางอัตราที่ใช้อยู่ปัจจุบัน จึงเอาใบที่มีผล ณ ตอนนี้ เส้นทางละใบ
    rates = InternationalFreightRate.effectiveOn(
        date.today(),
        InternationalFreightRate.objects
        .select_related('origin', 'destination', 'root')
        .prefetch_related('teams__team', 'teams__weight_carried'))
    if not rates:
        return HttpResponse("ยังไม่มีข้อมูลอัตราค่าขนส่งให้ export")

    # ชื่อต้นทาง/ปลายทางใช้กติกาเดียวกับหน้ารายงาน : base_customer -> base_comp -> name ในตาราง map
    map_names = _baseCompanyMapDisplayNameById()

    # อัตราของฉบับก่อนหน้า เอาไว้เติมช่อง "เดิม" ให้เห็นว่าปรับจากเท่าไรเป็นเท่าไร
    previous_rates, previous_labels, previous_versions = _ifrExportPreviousRates(rates)

    bands, band_col, payment_col, note_col, last_col = _ifrExportLayout(rates)

    workbook = openpyxl.Workbook()
    worksheet = workbook.active
    worksheet.title = IFR_EXPORT_SHEET

    # ---- หัวบันทึก ----
    worksheet.merge_cells(start_row=1, start_column=1, end_row=1, end_column=last_col)
    title = worksheet.cell(row=1, column=1)
    title.value = 'บันทึก'
    title.font = Font(bold=True, size=16)
    title.alignment = Alignment(horizontal='center')

    today = date.today()
    worksheet.cell(row=2, column=1).value = 'ที่ LT. ........./%s' % (today.year + 543)
    worksheet.cell(row=2, column=max(1, last_col - 5)).value = 'วันที่ %s %s %s' % (
        today.day, EXPORT_DOC_THAI_MONTHS[today.month - 1], today.year + 543)
    worksheet.cell(row=3, column=1).value = 'เรื่อง       %s' % IFR_EXPORT_SUBJECT
    worksheet.cell(row=4, column=1).value = 'เรียน      %s' % IFR_EXPORT_TO
    worksheet.cell(row=5, column=2).value = IFR_EXPORT_INTRO

    # ราคาน้ำมันอ้างอิง ถ้าทุกบริษัทต้นทางใช้ราคาเดียวกันก็เขียนตัวเลขให้เลย
    # ราคาน้ำมันผูกกับบริษัท ไม่ได้ผูกกับเส้นทาง จึงหยิบราคาล่าสุดของบริษัทต้นทางแต่ละราย
    # หน้านี้เป็นตารางอัตราปัจจุบัน ไม่ได้ผูกกับเดือนใดเดือนหนึ่ง จึงใช้ "ล่าสุด" ไม่ใช่ค่าเฉลี่ยรายเดือน
    company_ids = {r.origin.base_company_id for r in rates
                   if r.origin_id and r.origin.base_company_id}
    fuel_prices = set(_ifrLatestFuelPriceByCompany(company_ids).values())
    worksheet.cell(row=6, column=2).value = 'ราคานี้มีผลตั้งแต่วันที่ ................'
    if len(fuel_prices) == 1:
        worksheet.cell(row=6, column=4).value = 'ราคาน้ำมันลิตรละ %.2f บาท' % fuel_prices.pop()
    else:
        worksheet.cell(row=6, column=4).value = 'ราคาน้ำมันลิตรละ ............ บาท'

    row = _ifrExportWriteTable(worksheet, rates, map_names,
                               (bands, band_col, payment_col, note_col, last_col),
                               previous_rates, previous_labels)

    # ---- ท้ายบันทึก ----
    row += 1
    worksheet.cell(row=row, column=2).value = 'จึงเรียนมาเพื่อโปรดพิจารณา'
    sign_col = max(1, last_col - 5)
    worksheet.cell(row=row + 1, column=sign_col).value = 'ขอแสดงความนับถือ'
    worksheet.cell(row=row + 3, column=sign_col).value = IFR_EXPORT_SIGNER
    worksheet.cell(row=row + 4, column=sign_col).value = IFR_EXPORT_SIGNER_TITLE
    worksheet.cell(row=row + 6, column=1).value = IFR_EXPORT_FOOTNOTE

    stream = BytesIO()
    workbook.save(stream)
    response = HttpResponse(
        stream.getvalue(),
        content_type='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet')
    response['Content-Disposition'] = 'attachment; filename="freight_rate_export_%s_%s.xlsx"' % (
        active, today.strftime('%Y%m%d'))
    return _exportDocumentMarkDownloadDone(request, response)


def _ifrExportWriteTeamRow(worksheet, row, team_rates, band_col, payment_col,
                           note_col, rate, previous_rates=None, previous_label=None,
                           is_route_row=False):
    """ลงอัตราของทีมหนึ่ง (หรือของแถว "ทุกทีม") ลงในแถวเดียว กระจายไปตามคอลัมน์ช่วงน้ำหนัก

    team_rates คือทุก record ของทีมนั้นในเส้นทางนี้ ทีมเดียวอาจมีหลายช่วงน้ำหนัก

    ช่อง "เดิม" ดึงอัตราของฉบับก่อนหน้ามาจาก previous_rates ซึ่งจับคู่ด้วย (ทีม, ช่วงแบก นน.)
    เว้นว่างได้ 2 กรณี : เป็นเส้นทางที่เพิ่งสร้าง (ยังไม่เคยปรับ)
    หรือทีม/ช่วงนี้เพิ่งเพิ่มเข้ามาในฉบับนี้ ซึ่งทั้งคู่แปลว่า "ไม่มีอัตราเดิม" จริง ๆ
    """
    for team_rate in team_rates:
        band = team_rate.weight_carried
        if band is None:
            continue
        # เติมลงทุกคอลัมน์ที่ช่วงของ record นี้ครอบคลุม
        # ช่วงปกติจะครอบแค่คอลัมน์ตัวเอง ส่วนช่วงแบบเหมาจะครอบทุกคอลัมน์ ราคาเลยเท่ากันทั้งแถว
        targets = [start for column_band, start in band_col.items()
                   if band.min_weight <= column_band.min_weight
                   and column_band.max_weight <= band.max_weight]
        previous_rate = (previous_rates or {}).get((team_rate.team_id, band.id))
        for start in targets:
            # ค่าขนส่งตามสัญญา : เดิม = ฉบับก่อนหน้า / ใหม่ = ฉบับนี้ ผู้อนุมัติเห็นว่าปรับจากเท่าไรเป็นเท่าไร
            if previous_rate is not None:
                worksheet.cell(row=row, column=start).value = float(previous_rate)
            if team_rate.contract_freight_rate is not None:
                worksheet.cell(row=row, column=start + 1).value = float(team_rate.contract_freight_rate)
            # น้ำมันฐานวันทำสัญญา = จุดตั้งต้นของส่วนปรับน้ำมัน เป็นของแถวทีม (ทีม + ช่วงแบก นน.)
            # ตกลงเป็นช่วงได้ ใส่เป็นข้อความ "30.00 - 30.99" ราคาเดียวใส่เป็นตัวเลข
            # ไฟล์นี้เป็นเอกสารขออนุมัติ ไม่มีสูตรไหนเอาช่องนี้ไปคำนวณ
            if team_rate.contract_base_fuel_price is not None:
                fuel_cell = worksheet.cell(row=row, column=start + 2)
                if team_rate.contractFuelIsSingle():
                    fuel_cell.value = float(team_rate.contract_base_fuel_price)
                else:
                    fuel_cell.value = team_rate.contractFuelLabel()
                    fuel_cell.alignment = Alignment(horizontal='right')
            if team_rate.contract_date is not None:
                date_cell = worksheet.cell(row=row, column=start + 3)
                date_cell.value = _thaiShortDate(team_rate.contract_date)
                date_cell.alignment = Alignment(horizontal='center')
            if team_rate.fuel_freight_adjustment is not None:
                worksheet.cell(row=row, column=start + 4).value = (
                    '± %.2f' % team_rate.fuel_freight_adjustment)
            # บาท/ตัน/กม. ของช่วงนี้ คิดจากค่าขนส่งตามสัญญาของช่วงนี้หารระยะทาง จึงต้องลงทีละช่วง
            # คิดสดตอน export ไม่อ่านค่าที่เก็บไว้ เพราะแถวที่บันทึกก่อน issue #125 เก็บค่าที่คิดจาก
            # "ค่าขนส่ง" รายแถวเดิม (เลิกใช้แล้ว) ตัวเลขจะไม่ตรงกับค่าสัญญาที่โชว์ข้าง ๆ
            per_ton_km = _perTonKm(team_rate.contract_freight_rate, rate.distance)
            if per_ton_km is not None:
                worksheet.cell(row=row, column=start + 5).value = float(per_ton_km)
            if team_rate.discount_per_ton is not None:
                worksheet.cell(row=row, column=start + 6).value = float(team_rate.discount_per_ton)
            # หมายเหตุผูกกับ (ทีม + ช่วงน้ำหนัก) จึงต้องอยู่ในกลุ่มของช่วงนั้น
            # ถ้ารวมไว้ช่องเดียวแล้วต่อกันด้วย | จะอ่านไม่ออกว่าข้อความไหนเป็นของช่วงไหน
            if team_rate.note:
                note_cell = worksheet.cell(row=row, column=start + 7)
                note_cell.value = team_rate.note
                note_cell.alignment = Alignment(wrap_text=True, vertical='top')
        # เงื่อนไขการชำระเงินเป็นของทีม ทุกช่วงค่าเท่ากัน เขียนทับซ้ำได้ไม่มีปัญหา
        payment = team_rate.paymentTermLabel()
        if payment:
            worksheet.cell(row=row, column=payment_col).value = payment

    # หมายเหตุของเส้นทางเป็นของทั้งใบ ไม่ใช่ของทีมใดทีมหนึ่ง ใส่แค่แถวหลักของเส้นทาง
    # เดิมใส่ท้ายช่องเดียวกับหมายเหตุของทีม แล้วถูกทับหายไปเมื่อทีมนั้นกรอกหมายเหตุของตัวเอง
    if is_route_row:
        parts = [text for text in (rate.note, previous_label) if text]
        if parts:
            route_note = worksheet.cell(row=row, column=note_col)
            route_note.value = '\n'.join(parts)
            route_note.alignment = Alignment(wrap_text=True, vertical='top')


@login_required(login_url='login')
def internationalFreightRate(request):
    #active : active คือแท็ปบริษัท active
    try:
        active = request.session['company_code']
    except:
        return redirect('logout')
    

    context = {
        'ifr_page': 'active',
        # ส่ง choices ไปให้ template render dropdown ประเภทการแบกน้ำหนัก
        'weight_carried_choices': _ifrWeightCarriedChoices(),
        'ifr_obj': None,
        'ifr_teams_json': [],
        'ifr_versions': [],
        'ifr_version_count': 0,
        'ifr_change_count': 0,
        'ifr_version_th': '',
        'ifr_is_in_use': False,
        # เว้นว่างไว้ = ตั้งแต่เริ่มระบบ ใช้ได้กับทุกเดือนย้อนหลัง
        'ifr_effective_date_value': '',
        'ifr_effective_date_hint': 'เว้นว่าง = ใช้ได้ตั้งแต่เดือนแรกสุดที่มีข้อมูล (แนะนำสำหรับเส้นทางที่วิ่งมาก่อนแล้ว)',
        active: "active",
    }
    return render(request, "internationalFreightRate/viewInternationalFreightRateCreate.html", context)


def _ifrWeightCarriedChoices():
    """[[id, คำอธิบาย, ชื่อ, นน.ต่ำสุด, นน.สูงสุด], ...] ให้หน้า create/edit ทำ dropdown ช่วงแบก นน.

    น้ำหนักต่ำสุด/สูงสุดใช้เรียงแถวของทีมเดียวกันจากช่วงน้อยไปมาก ส่งเป็นข้อความ
    (Decimal ลง JSON ตรง ๆ ไม่ได้) ฝั่ง JS แปลงเป็นตัวเลขเอง
    """
    return [[band_id, description, name, str(min_weight), str(max_weight)]
            for band_id, description, name, min_weight, max_weight
            in CarryingweightRate.objects.values_list('id', 'description', 'name',
                                                       'min_weight', 'max_weight')]


@login_required(login_url='login')
def editInternationalFreightRate(request, id):
    #active : active คือแท็ปบริษัท active
    try:
        active = request.session['company_code']
    except:
        return redirect('logout')

    obj = get_object_or_404(InternationalFreightRate, id=id)

    # ส่งทีมเดิมไปให้ JS สร้างแถวรอไว้ตอนเปิดหน้า
    teams = list(obj.teams.values(
        'team_id', 'weight_carried', 'fuel_freight_adjustment',
        'discount_per_ton', 'freight_rate_per_ton_km', 'note', 'credit_days',
        'contract_freight_rate', 'contract_base_fuel_price', 'contract_base_fuel_price_max',
        'contract_date',
    ))
    


    # ราคาน้ำมันเฉลี่ยไม่อยู่ในหน้านี้แล้ว ย้ายไปหน้าของตัวเองที่เก็บเป็นรายวันต่อบริษัท
    # (ดู viewInternationalFreightRateFuelPrice) ใบค่าขนส่งจึงเหลือแต่ตัวสัญญาล้วน ๆ

    version_rows, in_use = _ifrVersionRows(obj)

    context = {
        'ifr_page': 'active',
        'weight_carried_choices': _ifrWeightCarriedChoices(),
        'ifr_obj': obj,
        'ifr_teams_json': teams,
        'ifr_version_count': len(version_rows),
        'ifr_change_count': max(len(version_rows) - 1, 0),
        'ifr_version_th': _ifrVersionLabel(obj.version),
        'ifr_is_in_use': in_use is not None and in_use.id == obj.id,
        # เติมวันของราคาที่กำลังเปิดอยู่มาให้เลย ไม่ปล่อยว่าง
        # ไม่แก้อะไร = ราคาใหม่เริ่มใช้วันเดียวกับราคาเดิม ซึ่งใช้ได้เพราะกฎคือ "อันล่าสุดชนะ"
        # ถ้าปล่อยว่างแล้ว default เป็นวันนี้ คนที่แค่แก้ราคาจะเผลอเลื่อนวันเริ่มใช้ไปข้างหน้าโดยไม่รู้ตัว
        'ifr_effective_date_value': (
            obj.effective_date.strftime('%Y-%m-%d') if obj.effective_date else ''),
        'ifr_effective_date_hint': (
            'ดึงมาจาก%s (%s) — แก้ได้ · ไม่แก้ = ราคาใหม่เริ่มใช้วันเดียวกัน แล้วใช้แทนราคาเดิมทันที'
            % (_ifrVersionLabel(obj.version), _ifrEffectiveLabel(obj.effective_date))),
        active: "active",
    }
    return render(request, "internationalFreightRate/viewInternationalFreightRateCreate.html", context)


# จำนวนเวอร์ชันที่กางให้เห็นทันทีในหน้าประวัติ ที่เหลืออยู่หลังปุ่ม "ดูเวอร์ชันเก่ากว่านี้"
IFR_VERSIONS_SHOWN = 5


def _ifrVersionRows(obj):
    """ทุกเวอร์ชันของเส้นทางเดียวกัน ใหม่ไปเก่า พร้อมทีมและบทสนทนาการอนุมัติ

    ป้าย "ใช้อยู่" คำนวณจากใบที่กฎกลางเลือกมา ไม่ได้อ่านจากคอลัมน์ status
    เพราะทุกใบที่ผ่านอนุมัติเป็น approved เหมือนกันหมด ต่างกันแค่วันที่เริ่มใช้

    คืนค่าเป็น (รายการเวอร์ชัน, ใบที่ใช้อยู่)
    """
    in_use = next((r for r in InternationalFreightRate.effectiveOn(date.today())
                   if r.root_id == obj.root_id), None)
    rows = []
    for v in (InternationalFreightRate.objects
              .filter(root_id=obj.root_id)
              .select_related('user_created', 'origin', 'destination')
              .prefetch_related('teams__team', 'teams__weight_carried', Prefetch(
                  'approvals',
                  queryset=InternationalFreightRateApproval.objects.select_related('user')))
              .order_by('-version')):
        rows.append({
            'obj': v,
            'is_in_use': in_use is not None and v.id == in_use.id,
            'is_open': v.id == obj.id,
            'approvals': list(v.approvals.all()),
            'teams': _ifrSortTeams(v.teams.all()),
            'effective_th': _ifrEffectiveLabel(v.effective_date),
            'version_th': _ifrVersionLabel(v.version),
        })
    return rows, in_use


@login_required(login_url='login')
def viewInternationalFreightRateVersions(request, id):
    """หน้าประวัติเวอร์ชันของเส้นทาง แยกออกมาจากหน้าแก้ไข

    แยกหน้าเพราะหน้าแก้ไขยาวมากอยู่แล้ว (ฟอร์ม + ทีม + ราคาน้ำมัน + ประวัติราคา)
    ประวัติเวอร์ชันเป็นข้อมูลอ่านอย่างเดียว ไม่ได้ใช้ตอนกรอก จึงไม่ควรแทรกอยู่ในฟอร์ม
    """
    try:
        active = request.session['company_code']
    except KeyError:
        return redirect('logout')

    obj = get_object_or_404(InternationalFreightRate, id=id)
    version_rows, in_use = _ifrVersionRows(obj)

    # แสดง 5 เวอร์ชันล่าสุดเลย ที่เหลือซ่อนไว้หลังปุ่มเดียว จะได้ไม่ยาวเกินไปตอนมีหลายสิบเวอร์ชัน
    shown = version_rows[:IFR_VERSIONS_SHOWN]
    more = version_rows[IFR_VERSIONS_SHOWN:]

    map_names = _baseCompanyMapDisplayNameById()
    context = {
        'ifr_page': 'active',
        'ifr_obj': obj,
        'ifr_versions': shown,
        'ifr_versions_more': more,
        'ifr_versions_more_count': len(more),
        'ifr_version_count': len(version_rows),
        'ifr_change_count': max(len(version_rows) - 1, 0),
        'ifr_origin_display': map_names.get(obj.origin_id),
        'ifr_destination_display': map_names.get(obj.destination_id),
        'ifr_in_use_id': in_use.id if in_use else None,
        active: "active",
    }
    return render(request, "internationalFreightRate/viewInternationalFreightRateVersions.html", context)


################# api dropdown สำหรับฟอร์มสร้างอัตราค่าขนส่งไปนอกประเทศ #################
@api_view(['GET'])
@permission_classes([IsAuthenticated])
def baseCarTeamOptions(request):
    data = BaseCarTeam.objects.all().order_by('car_team_id').values('car_team_id', 'car_team_name')
    return Response(list(data))


@api_view(['GET'])
@permission_classes([IsAuthenticated])
def baseCompanyCustomerMapOptions(request):
    # ต้นทาง/ปลายทาง เลือกจากรายชื่อที่ผูกไว้ในตาราง map ไม่ใช่ base_customer ทั้งก้อน
    # ชื่อที่โชว์ใช้กติกาเดียวกับหน้ารายงาน : base_customer -> base_comp -> name ในตาราง map
    data = [{'id': r['id'], 'name': r['display']} for r in _baseCompanyMapRows()]
    data.sort(key=lambda x: x['name'] or '')
    return Response(data)

################# หน้า export เอกสาร : บันทึกรายเที่ยว (เคส 1 ลงท่าเรือของตัวเอง) #################
# หน้านี้ทำตารางให้ตรงกับ sheet "บันทึกรายเที่ยว" ของไฟล์ รายเที่ยว_template_v11.xlsx
# คอลัมน์ A-K เป็นข้อมูลดิบ ส่วน L (ส่วนต่าง) และ M (จ่ายค่าบรรทุก) เป็นค่าที่คิดจาก J/K ตามสูตรในไฟล์
# ตอน export จะไม่เขียน L/M ลงไฟล์ ปล่อยให้สูตรในไฟล์คิดเอง หน้าเว็บคำนวณให้ดูเฉย ๆ

# ท่าเรือของตัวเอง : bws ที่บริษัทเจ้าของมี biz = 2 (ขายหินส่งออก) ตอนนี้ได้ K1V กับ P1V
# เก็บเป็นค่าคงที่ไว้เผื่อมีท่าใหม่ จะได้ไม่ต้องไล่แก้หลายที่
EXPORT_DOC_OWN_PORT_BIZ_ID = 2
EXPORT_DOC_CARRY_TYPE = 'ส่งให้'
# นับเข้ารายงานเฉพาะ "ส่งให้" (รับเอง / ว่าง / ค่าอื่นไม่นับ)
# ใบที่ประเภทการบรรทุกว่าง (ตาชั่งไม่ได้บันทึก เช่น โมบาย E1V) ใบชั่งบอกไม่ได้ว่าเป็นส่งให้หรือรับเอง
# ช่วงหนึ่งเคยนับเข้ามาแล้วไฮไลต์ให้ตรวจ ตอนนี้กลับไปไม่นับ แต่ไม่ปล่อยให้หายเงียบ
# ขึ้นเป็นคำเตือนด้านบนพร้อมปุ่มดูรายการ (problem=carry_empty) ให้ไปแก้ใบชั่งเป็น "ส่งให้"
# แก้แล้วเที่ยวจะกลับเข้ารายงานเอง
EXPORT_DOC_CARRY_EMPTY_LABEL = '(ว่าง)'


def _exportDocumentCarryEmptyQ():
    return Q(carry_type_name__isnull=True) | Q(carry_type_name='')


# ใบ "รับเอง" ที่มีทีมรถร่วม : ไม่นับในรายงาน (กติกาเดิม ไม่เปลี่ยน) แต่ถ้าเส้นทางมีใบราคาแล้ว ขึ้นเป็นคำเตือน
# เส้นทางที่มีใบราคา = เส้นที่จ่ายค่าขนส่งให้รถร่วม ใบ "รับเอง" บนเส้นนี้จึงน่าจะกดผิด
# (พ.ย. 2569 ตาชั่งท่าเรือกดทีมร้อยเกาะขนส่งเป็น "รับเอง" เดือนละ 26-33 ใบ ทั้งที่ทีมเดียวกันเส้นเดียวกันเป็น "ส่งให้")
# ตัดสินจากตัวใบเองใบเดียว ไม่ดูประวัติของทีม ต้นเดือนที่ยังไม่มีใบอื่นให้เทียบก็เตือนได้
# เตือนอย่างเดียว : ไม่ทำให้วันนั้นอนุมัติไม่ได้ (ต่างจากใบประเภทการบรรทุกว่าง)
EXPORT_DOC_SELF_PICKUP = 'รับเอง'


def _exportDocumentSelfPickupQ():
    return (Q(carry_type_name=EXPORT_DOC_SELF_PICKUP)
            & ~Q(car_team_name__isnull=True) & ~Q(car_team_name=''))


def _exportDocumentCarryQ():
    """ประเภทการบรรทุกที่นับเข้ารายงาน : ส่งให้ เท่านั้น"""
    return Q(carry_type_name=EXPORT_DOC_CARRY_TYPE)


def _exportDocumentCarryIsEmpty(value):
    # ต้องตรงกับ _exportDocumentCarryEmptyQ : NULL หรือข้อความว่างเท่านั้น
    return value is None or value == ''


def _exportDocumentCarryCounted(value):
    """ตัวเดียวกับ _exportDocumentCarryQ แต่ใช้กับใบชั่งที่โหลดมาแล้ว"""
    return value == EXPORT_DOC_CARRY_TYPE

# sheet บันทึกรายเที่ยว : ข้อมูลเริ่มแถว 6 และไฟล์รองรับ 10000 เที่ยว (แถว 6-10005)
# ตัวเลขนี้ต้องตรงกับพื้นที่จริงในไฟล์ template (ดู xlsx_template.TRIP_REPORT_TEMPLATE)
# ถ้าตั้งเกินพื้นที่จริง ข้อมูลส่วนเกินจะถูกเขียนลงชีตแต่ไม่มีสูตรไหนมองเห็น ยอดสรุปจะขาดไปโดยไม่มี error
EXPORT_DOC_FIRST_DATA_ROW = 6
EXPORT_DOC_MAX_TRIPS = 10000

# ทีมรถร่วมห้ามเว้นว่างเด็ดขาด ต้องใส่ชื่อแทนเสมอ
# sheet สรุปจ่ายรถร่วม จัดกลุ่มด้วย MATCH ชื่อทีม ถ้าเจอช่องว่าง INDEX จะคืน 0 แล้ว MATCH เป็น #N/A
# ตัว #N/A ตัวเดียวจะไหลเข้า SMALL() ที่ใช้เรียงลำดับทั้งตาราง ทำให้ทั้ง sheet ว่างหมด
# ไม่ใช่ว่างแค่แถวที่ทีมหาย และหน้าปะหน้าที่ดึงยอดจาก sheet นั้นก็เป็น 0 ตามไปด้วย
EXPORT_DOC_NO_TEAM = 'ไม่ระบุทีม'

# sheet รายการมาตรฐาน : dropdown อ้างช่วงแถว 2-302 ชื่อที่เราสร้างเองต้องไปลงทะเบียนในนี้
EXPORT_DOC_STD_LIST_SHEET = 'รายการมาตรฐาน'
EXPORT_DOC_STD_TEAM_COL = 6
EXPORT_DOC_STD_LAST_ROW = 302

# sheet อัตราค่าขนส่ง : ข้อมูลแถว 5-204 (200 ชุดราคา)
# เขียนแค่ A-J ส่วน K (ส่วนปรับน้ำมัน) L (อัตราสุทธิ) M (คีย์ค้นหา) เป็นสูตรที่มีอยู่แล้ว
# คีย์ที่ sheet สรุปจ่ายรถร่วมใช้จับคู่คือ M = ทีม|ต้นทาง - ปลายทาง(แบก นน.)|ชนิดหิน
# v20 : ชีตอัตราเดิม (1 แถว = 1 ชุดราคา สูตรทุกชีตอ้างถึง) เปลี่ยนชื่อเป็น คำนวณค่าขนส่ง
# ส่วนชื่อ อัตราค่าขนส่ง ใช้กับชีตตารางอัตราแบบเอกสารที่สร้างตอน export (ไว้อ่าน ไม่มีสูตรอ้างถึง)
EXPORT_DOC_RATE_SHEET = 'คำนวณค่าขนส่ง'
EXPORT_DOC_RATE_VIEW_SHEET = 'อัตราค่าขนส่ง'
EXPORT_DOC_RATE_FIRST_ROW = 5
EXPORT_DOC_RATE_MAX_ROWS = 200

# ช่วงน้ำหนักของประเภทแบก นน. อ่านจากตาราง carryingweight_rate ไม่ hardcode ในโค้ด
# เพิ่มช่วงใหม่ = เพิ่มแถวในตาราง ไม่ต้องแก้โค้ดและไม่ต้อง migrate
# ขอบเขตนับแบบรวมปลายทั้งสองข้าง (min <= นน.ต้นทาง <= max) ตามที่ชื่อช่วงเขียนไว้

# ไฟล์แก้ไขรายเที่ยว : เป็นคนละไฟล์กับรายงาน template ตั้งใจให้เรียบ ๆ ไม่มีสูตร
# จะได้แก้แล้วอัปกลับได้โดยไม่เสี่ยงไปทับสูตรของไฟล์รายงาน
EXPORT_DOC_EDIT_SHEET = 'แก้ไขรายเที่ยว'
EXPORT_DOC_EDIT_HEADER_ROW = 2
EXPORT_DOC_EDIT_FIRST_ROW = 3
# ให้เท่ากับ EXPORT_DOC_MAX_TRIPS ไม่งั้นเดือนที่ export ได้ จะอัปไฟล์แก้ไขกลับไม่ได้
EXPORT_DOC_EDIT_MAX_ROWS = EXPORT_DOC_MAX_TRIPS
EXPORT_DOC_EDIT_ID_COL = 1       # A weight_id ห้ามแก้ ใช้เป็นตัว map ตอนอัปกลับ
EXPORT_DOC_EDIT_TEAM_COL = 10    # J ทีมรถร่วม (ดูได้อย่างเดียว)
EXPORT_DOC_EDIT_ORIGIN_COL = 6   # F นน.ต้นทาง
EXPORT_DOC_EDIT_DEST_COL = 7     # G นน.ปลายทาง
EXPORT_DOC_EDIT_KIND_COL = 11    # K ประเภทเที่ยว ส่งออก / ในประเทศ (เลือกได้)
EXPORT_DOC_EDIT_COLUMNS = [
    'weight_id (ห้ามแก้)', 'วันที่', 'เหมืองต้นทาง', 'ท่าปลายทาง', 'ชนิดแร่/หิน',
    'นน.ต้นทาง (ตัน)', 'นน.ปลายทาง (ตัน) *แก้ได้', 'ทะเบียนรถ', 'เลขที่ชั่ง',
    'ทีมรถร่วม', 'ประเภทเที่ยว *เลือกได้',
]
# ประเภทเที่ยวในคอลัมน์ K : หน้าเหมืองเลือก "ในประเทศ" = เที่ยวนี้ไม่ใช่ส่งออก ไม่นับในรายงาน (ดู ExportDocumentTripExclusion)
# ระบบใส่ค่าปัจจุบันของแต่ละเที่ยวไว้ให้ ช่องว่าง = ไม่เปลี่ยน (กติกาเดียวกับคอลัมน์ G) ไฟล์เก่าที่ไม่มีคอลัมน์นี้จึงอัปได้เหมือนเดิม
EXPORT_DOC_TRIP_KIND_EXPORT = 'ส่งออก'
EXPORT_DOC_TRIP_KIND_DOMESTIC = 'ในประเทศ'
EXPORT_DOC_TRIP_KIND_LABEL = 'ประเภทเที่ยว'

# ช่องที่แก้แล้วมีผลจริง : (คอลัมน์, ป้ายที่โชว์ตอนพรีวิว, ฟิลด์ใน Weight, ชนิด)
# ชื่อฟิลด์น้ำหนักในตารางสลับกับความหมาย weight_total = ต้นทาง / origin_weight = ปลายทาง
#
# นน.ต้นทาง (คอลัมน์ F) ตั้งใจไม่ให้แก้ เพราะเป็นค่าที่ชั่งจากเหมืองต้นทางซึ่งถือเป็นต้นฉบับ
# ฝั่งที่ต้องแก้จริงคือปลายทางที่ท่าเรือ ถ้าอยากให้แก้ต้นทางได้อีก ให้เพิ่มบรรทัดกลับเข้ามา
# แล้วเปลี่ยนสีช่องในตัว export ให้เป็น edit_fill ด้วย
# ช่องน้ำหนักบอกเป็น "บทบาท" ไม่ใช่ชื่อฟิลด์ เพราะฟิลด์จริงสลับตามเคส
# (ดู _exportDocumentRows : เคส 1 ตาชั่งอยู่ปลายทาง เคส 2 ตาชั่งอยู่ต้นทาง)
# ถ้าตรึงชื่อฟิลด์ไว้ จะกลายเป็นเทียบผิดฝั่งแล้วมองว่าทุกแถวถูกแก้
#
# ทีมรถร่วม (คอลัมน์ J) เลิกให้แก้ผ่านไฟล์นี้แล้ว เหลือไว้ในไฟล์ให้ดูประกอบว่าเป็นเที่ยวของใคร
EXPORT_DOC_EDIT_FIELDS = [
    (EXPORT_DOC_EDIT_DEST_COL, 'นน.ปลายทาง', 'dest_ton', 'ton'),
]
# กันพิมพ์ตกจุดทศนิยม (เช่น 5885 แทน 58.85) รถบรรทุกจริงหนักสุดที่เคยเจอ 76.82 ตัน
EXPORT_DOC_EDIT_MAX_TON = Decimal('500')
# เก็บรายการที่จะแก้ไว้ใน session ระหว่างพรีวิวกับกดยืนยัน
EXPORT_DOC_EDIT_SESSION_KEY = 'export_document_pending_team_changes'
EXPORT_DOC_EDIT_MAX_CHANGES = 2000

EXPORT_DOC_THAI_MONTHS = [
    'มกราคม', 'กุมภาพันธ์', 'มีนาคม', 'เมษายน', 'พฤษภาคม', 'มิถุนายน',
    'กรกฎาคม', 'สิงหาคม', 'กันยายน', 'ตุลาคม', 'พฤศจิกายน', 'ธันวาคม',
]


def _exportDocumentMonthDate(selected_month):
    """แปลง 'YYYY-MM' ที่มาจากตัวกรองหน้าเว็บ เป็นวันที่ 1 ของเดือนนั้น"""
    if not selected_month:
        return None
    try:
        year, month = selected_month.split('-')
        return datetime(int(year), int(month), 1).date()
    except (ValueError, TypeError):
        return None


def _exportDocumentRateAsOf(selected_month):
    """วันที่ที่ใช้ตัดสินว่าเอกสารเดือนนี้ต้องใช้อัตราใบไหน

    เดือนปัจจุบัน   -> วันนี้                = ได้ใบล่าสุดที่อนุมัติแล้ว
    เดือนย้อนหลัง   -> วันสุดท้ายของเดือนนั้น = ได้ใบที่ใช้อยู่ในเดือนนั้น ไม่ใช่ราคาวันนี้

    ที่ใช้วันสุดท้ายของเดือน ไม่ใช่วันที่ 1 เพราะใบที่เริ่มใช้กลางเดือนก็ต้องนับเข้าเดือนนั้น
    ถ้าเทียบวันที่ 1 ใบที่อนุมัติวันที่ 23 จะตกไปทั้งที่มีผลไปแล้วในเดือนนั้น

    ครอบไม่ให้เกินวันนี้ เผื่อมีคนเลือกเดือนอนาคต จะได้ไม่หยิบใบที่ยังไม่ถึงวันมีผล
    """
    first = _exportDocumentMonthDate(selected_month)
    if first is None:
        return date.today()
    last_day = calendar.monthrange(first.year, first.month)[1]
    return min(first.replace(day=last_day), date.today())


def _exportDocumentAssignFuelPrice(trip_rows, rate_rows):
    """ราคาน้ำมันของแต่ละเที่ยว = ราคารายวัน ณ วันที่วิ่ง ใช้คิดอัตรารายเที่ยว (สูตร O ในไฟล์)

    ใช้ราคาของบริษัทต้นทางก่อน ถ้าวันนั้นต้นทางไม่มีราคา ใช้ของบริษัทปลายทาง
    ไม่มีทั้งคู่ = ว่าง ไม่เดาราคาจากวันอื่น (กรอกในไฟล์ช่อง N ได้ แล้วสูตรคิดอัตราให้ทันที)

    เที่ยวที่ "ต้องใช้" ราคา คือเที่ยวที่มีแถวอัตรา และสัญญามีเงื่อนไขน้ำมันครบ (ค่าสัญญา + น้ำมันฐาน + ปรับ)
    เที่ยวแบบนี้ที่ราคาว่าง อัตราในไฟล์จะว่าง = ยังคิดเงินไม่ได้ จึงติดธง fuel_missing ไว้เตือน
    เที่ยวที่ไม่ต้องใช้ราคา (ไม่มีสัญญา / สัญญาไม่ปรับตามน้ำมัน) ราคาว่างก็ไม่กระทบเงิน

    ต้องกำหนดช่วงแบก นน. ให้เที่ยวก่อน (_exportDocumentAssignWeightCarried) ถึงจะรู้ว่าเที่ยวตกแถวอัตราไหน

    คืน {'trips': จำนวนเที่ยวที่ขาดราคา, 'routes': [{route, trips, days}]} เรียงตามจำนวนเที่ยว
    """
    needs_fuel = {
        (r['team'], r['origin'], r['destination'], r['weight_carried'], r['stone']):
            all(r.get(k) is not None for k in ('contract_freight_rate', 'contract_base_fuel_price',
                                               'fuel_freight_adjustment'))
        for r in rate_rows}

    map_ids = {r[k] for r in trip_rows for k in ('origin_map_id', 'destination_map_id') if r.get(k)}
    company_by_map = dict(BaseCompanyMapBaseCustomer.objects
                          .filter(id__in=map_ids)
                          .values_list('id', 'base_company_id')) if map_ids else {}
    dates = {r['date'] for r in trip_rows if r.get('date')}
    companies = {c for c in company_by_map.values() if c}
    price_of = {
        (comp_id, day): price
        for comp_id, day, price in (
            InternationalFreightRateFuelPrice.objects
            .filter(base_comp_id__in=list(companies), date__in=list(dates))
            .values_list('base_comp_id', 'date', 'average_fuel_price'))
    } if companies and dates else {}

    missing = {}
    for r in trip_rows:
        price = None
        for side in ('origin_map_id', 'destination_map_id'):
            company_id = company_by_map.get(r.get(side))
            if company_id and (company_id, r.get('date')) in price_of:
                price = price_of[(company_id, r['date'])]
                break
        r['fuel_price'] = price
        key = (r['team'], r['origin'], r['destination'], r.get('weight_carried'), r['stone'])
        r['fuel_missing'] = price is None and needs_fuel.get(key, False)
        if r['fuel_missing']:
            entry = missing.setdefault('%s - %s' % (r['origin'], r['destination']),
                                       {'trips': 0, 'days': set()})
            entry['trips'] += 1
            if r.get('date'):
                entry['days'].add(r['date'])

    routes = [{'route': route, 'trips': e['trips'], 'days': _exportDocumentDayRanges(e['days'])}
              for route, e in missing.items()]
    routes.sort(key=lambda x: (-x['trips'], x['route']))
    return {'trips': sum(x['trips'] for x in routes), 'routes': routes}


# ---------- ราคาน้ำมันเฉลี่ยรายเดือนของทีม (หน้า /exportDocument/ และไฟล์ export) ----------
# ราคา = เงินรวม ÷ ลิตรรวม ของบิลเติมน้ำมันจริงใน Express (ชุดเดียวกับ sheet oil / express)
# ยึดสาขาของบริษัทต้นทางของเที่ยวเสมอ (ไปวิ่งที่ไหนใช้ราคาที่นั่น ไม่มีราคา "รวมทุกสาขา")
#   1) ทีมมีบิลที่สาขานั้น = ราคาเฉลี่ยของทีมที่สาขานั้น
#   2) ทีมไม่ได้เติมที่สาขานั้น = ราคาเฉลี่ยของสาขานั้น (บิลทุกทีมที่เติมที่สาขานั้นในเดือนนั้น)
#   3) สาขาไม่มีบิลเลย (เช่น กงตาก) / ต้นทางไม่ใช่บริษัทเรา = ไม่มีราคา ผู้ใช้กรอกเองในไฟล์
#      (ชีต ราคาน้ำมันเฉลี่ย ช่องกรอกเอง) ส่วนใหญ่ต้นทางนอกบริษัทรวมค่าขนส่งในราคาหินแล้ว
# หน้ารายงานค่าขนส่ง (_freightReportTrips) ยังใช้ราคารายวัน _exportDocumentAssignFuelPrice อยู่
EXPORT_DOC_FUEL_SOURCE_TEAM = 'team'       # ราคาของทีมเองที่สาขาต้นทาง
EXPORT_DOC_FUEL_SOURCE_BRANCH = 'branch'   # ทีมไม่ได้เติมที่นั่น ใช้ราคาเฉลี่ยของสาขา


def _exportDocumentFuelAverage(litre, amount):
    """เงินรวม ÷ ลิตรรวม ปัด 2 ตำแหน่งแบบ Excel (ปัดครึ่งขึ้น) ให้ตรงกับสูตร N ในชีตคำนวณค่าขนส่ง"""
    if not litre:
        return None
    return (Decimal(amount) / Decimal(litre)).quantize(Decimal('0.01'), rounding=ROUND_HALF_UP)


def _exportDocumentTeamFuel(lines, teams=None):
    """ยุบบิลเติมน้ำมันรายบรรทัดเป็นยอดของ ทีม x บริษัทของสาขาที่ไปเติม

    จับคู่กับต้นทางของเที่ยวด้วย id บริษัท ไม่ใช่ชื่อ เพราะชื่อสาขา (ชื่อแถว map) ไม่ตรงกับชื่อต้นทาง
    บริษัทเดียวมีหลายแถว map ที่กรอกโค้ดขายเชื่อไว้ ชื่อจะต่อกันด้วย ' / '

    teams = ชุดชื่อทีมที่ต้องการ (None = ทุกทีม)
    คืน {ทีม: {'by_company': {id บริษัท: [ชื่อสาขา, ลิตร, เงิน]}, 'litre': ลิตรรวม, 'amount': เงินรวม}}
    ชื่อสาขาคิดจากบิลทุกบรรทัดเสมอ (ไม่กรองทีม) จะได้ตรงกับช่อง M ของแถวอัตราที่คิดจากบิลทั้งหมด
    """
    labels = _exportDocumentFuelBranchLabels(lines)
    team_fuel = {}
    for ln in lines or []:
        if teams is not None and ln['team'] not in teams:
            continue
        fuel = team_fuel.setdefault(ln['team'], {'by_company': {}, 'litre': Decimal(0), 'amount': Decimal(0)})
        branch = fuel['by_company'].setdefault(ln['company_id'], [labels[ln['company_id']], Decimal(0), Decimal(0)])
        branch[1] += ln['litre']
        branch[2] += ln['amount']
        fuel['litre'] += ln['litre']
        fuel['amount'] += ln['amount']
    return team_fuel


def _exportDocumentFuelBranchLabels(lines):
    """ชื่อสาขาของบริษัท = ชื่อสาขาในบิลต่อกันด้วย ' / ' (บริษัทเดียวมีหลายแถว map ที่กรอกโค้ดขายเชื่อไว้)"""
    names = defaultdict(set)
    for ln in lines or []:
        names[ln['company_id']].add(ln['branch'])
    return {company_id: ' / '.join(sorted(n)) for company_id, n in names.items()}


def _exportDocumentBranchFuel(lines):
    """ยอดบิลของแต่ละสาขา รวมทุกทีม (ราคาเฉลี่ยของสาขา ใช้กับทีมที่ไม่ได้เติมที่นั่น)
    คืน {id บริษัท: [ชื่อสาขา, ลิตร, เงิน]}"""
    labels = _exportDocumentFuelBranchLabels(lines)
    branches = {}
    for ln in lines or []:
        branch = branches.setdefault(ln['company_id'], [labels[ln['company_id']], Decimal(0), Decimal(0)])
        branch[1] += ln['litre']
        branch[2] += ln['amount']
    return branches


def _exportDocumentAssignMonthlyFuelPrice(trip_rows, rate_rows, lines):
    """ราคาน้ำมันเฉลี่ยทั้งเดือน ยึดสาขาของบริษัทต้นทาง ใส่ให้ทั้งแถวเที่ยวและแถวอัตรา
    (fuel_price, fuel_branch, fuel_source) กติกาอยู่ที่หัวหมวดนี้

    fuel_branch = ชื่อสาขาของต้นทาง (ต้นทางไม่ใช่บริษัทเรา = ชื่อต้นทาง) มีค่าเสมอเมื่อรู้ต้นทาง
    ชีตคำนวณค่าขนส่งใช้เป็นช่อง M : สูตร N หาราคาของทีมที่สาขานี้ (ตาราง T-W) ผ่านชีต ราคาน้ำมันเฉลี่ย ไม่มี = ราคาของสาขา
    fuel_source = 'team' / 'branch' / None (ไม่มีราคา ต้องกรอกเองในไฟล์)

    เที่ยวที่ "ต้องใช้" ราคา คือเที่ยวที่มีแถวอัตรา และสัญญามีเงื่อนไขน้ำมันครบ (ค่าสัญญา + น้ำมันฐาน + ปรับ)
    เที่ยวแบบนี้ที่ไม่มีราคา ติดธง fuel_missing (อัตราในไฟล์จะว่างจนกว่าจะกรอกราคาของสาขา)

    คืน {'trips': จำนวนเที่ยวที่ขาดราคา, 'teams': [{team, trips}], 'branches': [{branch, trips}]}
    เรียงตามจำนวนเที่ยว
    """
    team_fuel = _exportDocumentTeamFuel(lines)
    branch_fuel = _exportDocumentBranchFuel(lines)
    map_ids = {r.get('origin_map_id') for r in list(trip_rows) + list(rate_rows) if r.get('origin_map_id')}
    company_by_map = dict(BaseCompanyMapBaseCustomer.objects
                          .filter(id__in=map_ids)
                          .values_list('id', 'base_company_id')) if map_ids else {}
    # สาขาที่ไม่มีบิลเลย (เช่น กงตาก) ไม่มีชื่อจากบิล ใช้ชื่อบริษัทแทน จะได้มีแถวในชีต ราคาน้ำมันเฉลี่ย ให้กรอกราคา
    no_bill = {cid for cid in company_by_map.values() if cid and cid not in branch_fuel}
    company_names = dict(BaseCompany.objects.filter(id__in=no_bill).values_list('id', 'name')) if no_bill else {}

    def pick(team, origin_map_id, origin):
        company_id = company_by_map.get(origin_map_id)
        if not company_id:
            # ต้นทางไม่ใช่บริษัทเรา : ไม่มีสาขาให้ยึด ใช้ชื่อต้นทางเป็นแถวให้กรอกราคาเอง
            return origin or '', None, None
        branch = branch_fuel.get(company_id)
        label = branch[0] if branch else company_names.get(company_id, '')
        fuel = team_fuel.get(team)
        mine = fuel['by_company'].get(company_id) if fuel else None
        if mine and mine[1]:
            return label, _exportDocumentFuelAverage(mine[1], mine[2]), EXPORT_DOC_FUEL_SOURCE_TEAM
        if branch and branch[1]:
            return label, _exportDocumentFuelAverage(branch[1], branch[2]), EXPORT_DOC_FUEL_SOURCE_BRANCH
        return label, None, None

    needs_fuel = {
        (r['team'], r['origin'], r['destination'], r['weight_carried'], r['stone']):
            all(r.get(k) is not None for k in ('contract_freight_rate', 'contract_base_fuel_price',
                                               'fuel_freight_adjustment'))
        for r in rate_rows}

    for r in rate_rows:
        r['fuel_branch'], r['fuel_price'], r['fuel_source'] = pick(r['team'], r.get('origin_map_id'), r['origin'])
        r['fuel_needed'] = needs_fuel.get(
            (r['team'], r['origin'], r['destination'], r['weight_carried'], r['stone']), False)

    missing = defaultdict(int)
    missing_branch = defaultdict(int)
    for r in trip_rows:
        r['fuel_branch'], r['fuel_price'], r['fuel_source'] = pick(r['team'], r.get('origin_map_id'), r['origin'])
        key = (r['team'], r['origin'], r['destination'], r.get('weight_carried'), r['stone'])
        r['fuel_missing'] = r['fuel_price'] is None and needs_fuel.get(key, False)
        if r['fuel_missing']:
            missing[r['team']] += 1
            missing_branch[r['fuel_branch'] or r['origin'] or '-'] += 1

    teams = [{'team': team, 'trips': n}
             for team, n in sorted(missing.items(), key=lambda x: (-x[1], x[0]))]
    branches = [{'branch': branch, 'trips': n}
                for branch, n in sorted(missing_branch.items(), key=lambda x: (-x[1], x[0]))]
    return {'trips': sum(missing.values()), 'teams': teams, 'branches': branches}


def _exportDocumentTripRate(trip, rate_row):
    """อัตราค่าขนส่งของเที่ยวหนึ่ง (บาท/ตัน) กติกาเดียวกับสูตรอัตรา (O ของชุดราคา / AD ของตารางรายเที่ยว) ในชีตคำนวณค่าขนส่งของไฟล์ export

    ไม่มีแถวอัตรา / ไม่มีค่าสัญญา = 0 · สัญญาไม่ปรับตามน้ำมัน = ตามสัญญา
    ต้องปรับแต่ไม่มีราคาน้ำมันวันนั้น = None (ในไฟล์อัตราว่าง)
    ราคาอยู่ในช่วงน้ำมันฐาน = ตามสัญญา / หลุดขอบไหน = ตามสัญญา + (ราคา − ขอบนั้น) × ปรับ
    ปัดแบบ Excel (ปัดครึ่งขึ้น) ส่วนปรับ 2 ตำแหน่งก่อน แล้วปัดอัตราอีกครั้ง ตัวเลขจะตรงกับในไฟล์
    """
    def round2(value):
        return value.quantize(Decimal('0.01'), rounding=ROUND_HALF_UP)

    if rate_row is None or rate_row.get('contract_freight_rate') is None:
        return Decimal(0)
    contract = rate_row['contract_freight_rate']
    low = rate_row.get('contract_base_fuel_price')
    adjust = rate_row.get('fuel_freight_adjustment')
    if low is None or adjust is None:
        return round2(contract)
    price = trip.get('fuel_price')
    if price is None:
        return None
    high = rate_row.get('contract_base_fuel_price_max') or low
    if price < low:
        diff = price - low
    elif price > high:
        diff = price - high
    else:
        diff = Decimal(0)
    return round2(contract + round2(diff * adjust))


def _exportDocumentDayRanges(days):
    """ย่อชุดวันที่ให้อ่านง่าย เช่น {1,2,3,5,7,8} ของ ก.ย. -> '1-3, 5, 7-8 ก.ย.'
    คนอ่านต้องเอาไปกรอกราคาน้ำมันทีละวัน ช่วงวันที่ต่อกันจึงย่อเป็นช่วงเดียว"""
    days = sorted(days)
    if not days:
        return ''
    groups = []
    start = prev = days[0]
    for d in days[1:]:
        if (d - prev).days == 1 and d.month == prev.month:
            prev = d
            continue
        groups.append((start, prev))
        start = prev = d
    groups.append((start, prev))

    def month_th(d):
        return '%s %s' % (EXPORT_DOC_THAI_MONTHS_SHORT[d.month - 1], str(d.year + 543)[-2:])

    one_month = len({(d.year, d.month) for d in days}) == 1
    parts = []
    for a, b in groups:
        text = str(a.day) if a == b else '%s-%s' % (a.day, b.day)
        parts.append(text if one_month else '%s %s' % (text, month_th(a)))
    return ', '.join(parts) + (' ' + month_th(days[0]) if one_month else '')


# ---------- ราคาน้ำมันจากบิลเติมน้ำมันจริงในระบบ Express ----------
# ทุกคอลัมน์ฝั่ง Express เป็น CHAR ค่าที่อ่านมาจึงมี space ต่อท้ายเสมอ
# ('SLC       ', '92-V-012  ') ลืม strip เมื่อไหร่คือจับคู่ไม่เจอทั้งกระดาน
def _pgText(value):
    return (value or '').strip()


def _exportDocumentFuelBranchesByPrefix():
    """คำนำหน้าเลขที่เอกสาร -> สาขาของเราที่ออกบิลนั้น

    Express ไม่ได้แยกสาขาด้วย comcod : ศิลาชัย 3 กับ ทุ่งใหญ่ ไม่มี comcod ของตัวเอง
    ไปออกบิลใต้ SLC และ CMC ตามลำดับ สิ่งที่แยกสาขาได้จริงคือคำนำหน้าเลขที่เอกสาร
    ซึ่งเก็บไว้ในคอลัมน์ oi_soc_code ของตาราง map (เช่น 'IL' -> 'IL6907001')

    คำนำหน้าเดียวใช้ได้หลายสาขา (ศิลาชัย กับ 39 ศิลาทอง ใช้ 'IO' ทั้งคู่)
    เคสนั้นค่อยแยกด้วย comcod ตอนอ่านบิล ดู _exportDocumentFuelBranchOf

    คืน {คำนำหน้า -> [(id บริษัท, โค้ดบริษัท, ชื่อสาขา), ...]}
    """
    company_code = dict(BaseCompany.objects.values_list('id', 'code'))
    branches = defaultdict(list)
    for row in (BaseCompanyMapBaseCustomer.objects
                .exclude(oi_soc_code__isnull=True).exclude(oi_soc_code='')
                .values('name', 'oi_soc_code', 'base_company_id')):
        company_id = row['base_company_id']
        if not company_id:
            # ไม่รู้บริษัท = หาราคาน้ำมันไม่ได้ ใส่เข้าไปก็ได้แต่ None
            continue
        branches[row['oi_soc_code'].strip()].append(
            (company_id, company_code.get(company_id), row['name']))
    return branches


def _exportDocumentFuelBranchOf(branches, docnum, comcod):
    """หาว่าบิลใบนี้เป็นของสาขาไหน คืน (id บริษัท, ชื่อสาขา) หรือ None

    คำนำหน้าตรงกับสาขาเดียว = จบ ไม่ต้องดู comcod
    จำเป็นต้องยอมแบบนี้ เพราะ comcod ของ Express ไม่ได้ตรงกับโค้ดบริษัทฝั่งเราเสมอไป
    (ทุ่งใหญ่ ฝั่งเราเป็น TYM แต่ Express ออกบิลใต้ CMC)

    ตรงหลายสาขา = ตัดสินด้วย comcod ที่ตรงกับโค้ดบริษัท
    """
    for length in (2, 3, 1):
        found = branches.get(docnum[:length])
        if not found:
            continue
        if len(found) == 1:
            return found[0][0], found[0][2]
        for company_id, code, name in found:
            if code == comcod:
                return company_id, name
        return None
    return None


def _exportDocumentFuelRefills(selected_month):
    """รายการเติมน้ำมันรายบรรทัดของทีมรถร่วม ในเดือนที่ระบุ

    ส่วนนี้แยกออกมาเพราะเป็นส่วนเดียวที่ต้องยิงข้ามไป Postgres ของ Express
    ซึ่งอยู่คนละเครื่องและกินเวลาหลายวินาที จึง cache ไว้สั้น ๆ
    ส่วนการคูณราคาไม่ cache เพราะราคาอยู่ฐานเรา แก้แล้วต้องเห็นผลทันที

    คืนรายบรรทัด ไม่ยุบเป็นตัวเลขสรุป เพราะมีคนใช้ 3 ที่ที่ต้องการคนละหน้าตา
      ราคาน้ำมันเฉลี่ย -> ยุบเป็นจำนวนครั้ง ต่อ (ทีม, บริษัท, วัน)
      sheet oil        -> ยุบเป็น ลิตร/เงิน ต่อ (ทีม, สาขา)
      sheet express    -> ใช้รายบรรทัดตรง ๆ ให้ตรวจย้อนได้ถึงเลขที่บิล

    คืน ([{date, docnum, comcod, branch, company_id, team, stkdes,
           litre, unit_price, amount}, ...], stats)
    """
    cache_key = 'exportdoc:fuelrefill:%s' % selected_month
    cached = cache.get(cache_key)
    if cached is not None:
        return cached

    result = _exportDocumentFuelRefillsUncached(selected_month)
    # 5 นาทีพอ : บิลเติมน้ำมันของเดือนที่ปิดไปแล้วแทบไม่ขยับ
    # ส่วนเดือนปัจจุบันช้าไป 5 นาทีก็ไม่มีใครเดือดร้อน เพราะเอกสารออกทีเดียวตอนสิ้นเดือน
    # แต่ถ้าอ่าน Express ไม่ได้ (ใช้สำเนาหรือไม่มีอะไรเลย) จำไว้แค่ 1 นาที
    # Express กลับมาเมื่อไหร่ จะได้กลับไปใช้ข้อมูลล่าสุดเร็ว ๆ และไม่ต้องรอต่อไม่ติดซ้ำทุกคลิก
    timeout = 300 if result[1].get('source') == 'express' else 60
    cache.set(cache_key, result, timeout)
    return result


def _exportDocumentFuelRefillsUncached(selected_month):
    """ตัวจริงของ _exportDocumentFuelRefills — อย่าเรียกตรง ๆ ให้เรียกตัวที่ cache แทน

    บิลเติมน้ำมันอยู่ในระบบ Express (Postgres) คนละฐานกับระบบชั่ง เชื่อมกันด้วย
      ทีม  : BaseCarTeam.oil_customer_id  ==  OEINVH.cuscod
      สาขา : BaseCompanyMapBaseCustomer.oi_soc_code  ==  คำนำหน้า OEINVH.docnum

    คำนำหน้า docnum คัดบิลน้ำมันออกจากบิลอื่นได้ 100% อยู่แล้ว
    (ตรวจกับข้อมูลจริงแล้ว รายการใต้บิลชุดนี้เป็น OL-* น้ำมันดีเซล ล้วน ไม่มีหิน/อะไหล่ปน)
    จึงไม่ต้องไปกรองชนิดสินค้าใน OEINVD ซ้ำอีก

    นับ "ครั้ง" จากบรรทัดใน OEINVD แต่ต้องนับ (docnum, seqnum) ที่ไม่ซ้ำ
    เพราะบิลของสาขาทุ่งใหญ่ถูกบันทึกซ้ำสองบริษัท (comcod 'CMC' กับ '01') เลขที่ วันที่
    จำนวนลิตร เท่ากันหมด เดือนเดียวมี 325 ใบ ถ้านับตรง ๆ ทุ่งใหญ่จะถูกนับสองเท่า

    ฐานข้อมูล Express อยู่นอกเน็ตเวิร์กเรา ต่อไม่ได้เมื่อไหร่ก็ได้ จึงห้ามปล่อยให้ error
    หลุดขึ้นไป ไม่งั้นหน้า export พังทั้งหน้าเพราะเรื่องราคาน้ำมัน

    อ่านได้  -> เขียนทับสำเนาของเดือนนั้นในฐานข้อมูลเรา แล้วใช้ข้อมูลที่เพิ่งอ่าน (source = 'express')
    อ่านไม่ได้ -> ใช้สำเนาล่าสุดของเดือนนั้นแทน (source = 'snapshot') พร้อมบอกเวลาของสำเนา
                ไม่มีสำเนาเลย คืนรายการว่าง ผู้เรียกจะถอยไปเฉลี่ยราคารายวันจากวันที่วิ่งแทน
    ทั้งสองกรณีที่อ่านไม่ได้ stats['error'] จะมีข้อความเสมอ
    """
    stats = {'bills': 0, 'refills': 0, 'teams': 0, 'no_team': 0,
             'no_branch': 0, 'duplicate': 0, 'no_price': 0, 'error': None,
             'source': None, 'snapshot_at': None, 'snapshot_at_th': None}

    first = _exportDocumentMonthDate(selected_month)
    if first is None:
        return {}, stats
    last = first.replace(day=calendar.monthrange(first.year, first.month)[1])

    branches = _exportDocumentFuelBranchesByPrefix()
    if not branches:
        stats['error'] = 'ยังไม่ได้กรอกโค้ดขายเชื่อน้ำมัน (oi_soc_code) ให้สาขาไหนเลย'
        return {}, stats

    team_name = {
        row['oil_customer_id'].strip(): row['car_team_name']
        for row in (BaseCarTeam.objects
                    .exclude(oil_customer_id__isnull=True).exclude(oil_customer_id='')
                    .values('oil_customer_id', 'car_team_name'))}

    try:
        raw_lines, fetched = _exportDocumentFetchExpressFuel(first, last, branches, team_name)
    except _ExpressFuelFetchError as exc:
        # อ่านไม่ได้ขั้นไหนก็ตาม ถือว่าอ่านไม่สำเร็จทั้งก้อน ห้ามเอาผลครึ่ง ๆ กลาง ๆ ไปเขียนทับสำเนา
        stats['error'] = str(exc)
        snapshot = _exportDocumentLoadFuelSnapshot(first)
        if snapshot is None:
            return [], stats
        raw_lines, saved = snapshot
        stats.update(saved)
        stats['source'] = 'snapshot'
    else:
        stats.update(fetched)
        stats['source'] = 'express'
        _exportDocumentSaveFuelSnapshot(first, raw_lines, fetched)

    return _exportDocumentResolveFuelLines(raw_lines, branches, team_name), stats


class _ExpressFuelFetchError(Exception):
    """อ่านบิลจาก Express ไม่สำเร็จ ข้อความในตัวบอกแล้วว่าพังตอนอ่านหัวบิลหรือรายการ"""


def _exportDocumentFetchExpressFuel(first, last, branches, team_name):
    """อ่านบิลเติมน้ำมันของทีมรถร่วมจาก Express คืนเป็นรายการดิบ (ยังไม่แปลงเป็นชื่อทีม/สาขา)

    คัดเฉพาะบิลที่รหัสลูกค้าเป็นทีมรถร่วม และระบุสาขาได้ เพื่อไม่ต้องอ่านรายการของบิลอื่น
    ตัดบิลซ้ำด้วยเลขที่บิล และตัดรายการซ้ำด้วย (docnum, seqnum) ตามเหตุผลใน docstring ผู้เรียก

    คืน ([{docnum, seqnum, docdate, cuscod, comcod, stkdes, ordqty, unitpr, trnval}, ...],
         {bills, no_team, no_branch, duplicate})
    อ่านไม่ได้ขั้นไหนก็ตาม raise _ExpressFuelFetchError
    """
    fetched = {'bills': 0, 'no_team': 0, 'no_branch': 0, 'duplicate': 0}

    prefix_filter = Q()
    for prefix in branches:
        prefix_filter |= Q(docnum__startswith=prefix)

    try:
        headers = list(ExOEINVH.objects.using('pg_db')
                       .filter(prefix_filter, docdate__gte=first, docdate__lte=last)
                       .values_list('docnum', 'docdate', 'cuscod', 'comcod'))
    except Exception as exc:
        raise _ExpressFuelFetchError('ต่อฐานข้อมูล Express ไม่ได้ : %s' % exc)

    # เลขที่เอกสารดิบ (มี space ต่อท้าย) เอาไว้ยิง query ต่อ ห้าม strip ก่อนถึงตอนนั้น
    # ส่วนคีย์ใน dict ใช้ตัวที่ strip แล้ว จะได้เทียบกับที่อ่านจาก OEINVD ได้ตรง
    bill_of = {}
    raw_docnums = []
    for docnum, docdate, cuscod, comcod in headers:
        fetched['bills'] += 1
        key = _pgText(docnum)
        customer = _pgText(cuscod)
        company = _pgText(comcod)
        if not team_name.get(customer):
            # Express ขายน้ำมันให้ลูกค้าทั่วไปด้วย ไม่ใช่แค่ทีมรถร่วม
            fetched['no_team'] += 1
            continue
        if _exportDocumentFuelBranchOf(branches, key, company) is None:
            fetched['no_branch'] += 1
            continue
        if key in bill_of:
            fetched['duplicate'] += 1
            continue
        bill_of[key] = (docdate, customer, company)
        raw_docnums.append(docnum)

    raw_lines = []
    if not bill_of:
        return raw_lines, fetched

    seen = set()
    try:
        # ยิงทีละก้อน เผื่อบิลเยอะจน IN (...) ยาวเกินจนฐานข้อมูลไม่รับ
        for start in range(0, len(raw_docnums), 900):
            chunk = raw_docnums[start:start + 900]
            for row in (ExOEINVD.objects.using('pg_db')
                        .filter(docnum__in=chunk)
                        .values('docnum', 'seqnum', 'stkdes',
                                'ordqty', 'unitpr', 'trnval')):
                key = _pgText(row['docnum'])
                if (key, row['seqnum']) in seen:
                    fetched['duplicate'] += 1
                    continue
                seen.add((key, row['seqnum']))
                bill = bill_of.get(key)
                if bill is None:
                    continue
                docdate, customer, company = bill
                raw_lines.append({
                    'docnum': key,
                    'seqnum': row['seqnum'],
                    'docdate': docdate,
                    'cuscod': customer,
                    'comcod': company,
                    'stkdes': _pgText(row['stkdes']),
                    'ordqty': row['ordqty'] or Decimal(0),
                    'unitpr': row['unitpr'] or Decimal(0),
                    'trnval': row['trnval'] or Decimal(0),
                })
    except Exception as exc:
        raise _ExpressFuelFetchError('อ่านรายการเติมน้ำมันจาก Express ไม่ได้ : %s' % exc)

    return raw_lines, fetched


def _exportDocumentResolveFuelLines(raw_lines, branches, team_name):
    """แปลงรายการดิบเป็นรายการที่ผู้ใช้ปลายทางต้องการ (ชื่อทีม / สาขา / id บริษัท)

    ใช้ร่วมกันทั้งข้อมูลที่เพิ่งอ่านจาก Express และข้อมูลจากสำเนา ผลจึงออกมาหน้าตาเดียวกัน
    แปลงด้วยการผูกรหัสล่าสุดเสมอ ถ้าหลังทำสำเนาไปแก้รหัสทีมหรือสาขาจนแปลงไม่ได้ ให้ข้ามบรรทัดนั้น
    """
    lines = []
    for raw in raw_lines:
        team = team_name.get(raw['cuscod'])
        branch = _exportDocumentFuelBranchOf(branches, raw['docnum'], raw['comcod'])
        if not team or branch is None:
            continue
        company_id, branch_name = branch
        lines.append({
            'date': raw['docdate'],
            'docnum': raw['docnum'],
            'comcod': raw['comcod'],
            'branch': branch_name,
            'company_id': company_id,
            'team': team,
            'stkdes': raw['stkdes'],
            'litre': raw['ordqty'],
            'unit_price': raw['unitpr'],
            'amount': raw['trnval'],
        })

    # เรียงให้คงที่ ไม่งั้น sheet express สลับแถวไปมาทุกครั้งที่ export
    lines.sort(key=lambda x: (x['team'], x['date'], x['docnum']))
    return lines


def _exportDocumentSaveFuelSnapshot(month, raw_lines, fetched):
    """เขียนทับสำเนาบิลของเดือนนั้นทั้งก้อน เรียกเฉพาะตอนอ่าน Express สำเร็จครบทุกขั้นเท่านั้น

    ลบของเดือนนั้นแล้วใส่ใหม่ใน transaction เดียว ไม่มีช่วงไหนที่สำเนาหายไปครึ่งก้อน
    บันทึกไม่สำเร็จไม่ถือว่าไฟล์พัง (ข้อมูลที่ใช้ออกไฟล์รอบนี้อ่านมาครบแล้ว) แค่เขียน log ไว้
    """
    try:
        with transaction.atomic():
            ExpressFuelBillLine.objects.filter(month=month).delete()
            ExpressFuelBillLine.objects.bulk_create(
                [ExpressFuelBillLine(month=month, **raw) for raw in raw_lines],
                batch_size=1000)
            ExpressFuelBillSync.objects.update_or_create(
                month=month,
                defaults=dict(fetched, synced_at=dj_timezone.now(), lines=len(raw_lines)))
    except Exception:
        logger.exception('บันทึกสำเนาบิลเติมน้ำมันของเดือน %s ไม่สำเร็จ', month)


def _exportDocumentLoadFuelSnapshot(month):
    """สำเนาบิลล่าสุดของเดือนนั้น คืน (รายการดิบ, ตัวนับ + เวลาทำสำเนา) หรือ None ถ้ายังไม่เคยทำสำเนา"""
    sync = ExpressFuelBillSync.objects.filter(month=month).first()
    if sync is None:
        return None
    raw_lines = list(ExpressFuelBillLine.objects.filter(month=month).order_by('id').values(
        'docnum', 'seqnum', 'docdate', 'cuscod', 'comcod', 'stkdes',
        'ordqty', 'unitpr', 'trnval'))
    saved = {
        'bills': sync.bills,
        'no_team': sync.no_team,
        'no_branch': sync.no_branch,
        'duplicate': sync.duplicate,
        'snapshot_at': sync.synced_at,
        'snapshot_at_th': '%s เวลา %s น.' % (_thaiDate(sync.synced_at), sync.synced_at.strftime('%H:%M')),
    }
    return raw_lines, saved


def _ifrFuelRangeAverage(start, end):
    """ค่าเฉลี่ยของราคาที่กรอกไว้ในช่วงวันที่กำหนด ใช้แสดงบนหน้าราคาน้ำมัน

    หน้าจอเลือกช่วงวันได้เอง เพื่อให้ลองดูได้ว่า "ถ้าวิ่งวันที่ 5-10 ราคาเฉลี่ยจะเป็นเท่าไร"
    ส่วน export ใช้ราคาของวันที่วิ่งแต่ละเที่ยวตรง ๆ (ดู _exportDocumentAssignFuelPrice)

    คืน {id บริษัท -> (ราคาเฉลี่ย, จำนวนวันที่กรอกไว้ในช่วงนั้น)}
    """
    if start is None or end is None:
        return {}
    rows = (InternationalFreightRateFuelPrice.objects
            .filter(date__gte=start, date__lte=end)
            .values('base_comp_id')
            .annotate(avg_price=Avg('average_fuel_price'), day_count=Count('id')))
    return {r['base_comp_id']: (r['avg_price'], r['day_count']) for r in rows}


def _exportDocumentRatePlan(trip_rows, selected_month=None):
    """เตรียมข้อมูลสำหรับ sheet อัตราค่าขนส่ง จากตาราง international_freight_rate

    ใช้อัตราของ "เดือนที่ export" ไม่ใช่อัตราล่าสุด — 1 เส้นทางได้ 1 ใบเท่านั้น
    export เดือน พ.ค. จึงได้ราคาที่ใช้ตอน พ.ค. ถึงแม้วันนี้จะขึ้นราคาไปแล้ว
    ราคาน้ำมันก็หยิบจากเดือนเดียวกันนี้ จะได้ไม่มีทางหลุดไปคนละเดือนกับอัตรา

    ปัญหาที่ต้องแก้ตอน map : ตารางในระบบเก็บอัตราด้วยคีย์ 4 ช่อง
    (ต้นทาง + ปลายทาง + ทีม + ประเภทแบก นน.) แต่ sheet ใช้คีย์ 5 ช่อง คือมี "ชนิดหิน" เพิ่มมาด้วย
    เลยต้องขยายแถว 1 อัตรา ออกเป็นหลายแถวตามชนิดหินที่วิ่งจริงในเส้นทางนั้น
    ไม่งั้นคีย์ M จะไม่ตรงกับคีย์ฝั่งรายเที่ยว แล้วอัตราขึ้น 0 ทุกแถว

    team = NULL ในตารางแปลว่า "ทุกทีม" ขยายเป็นทุกทีมที่วิ่งเส้นทางนั้นในรอบที่ export

    การจับคู่ใช้ pk ของแถว base_company_map_base_customer ตรง ๆ ทั้งต้นทางและปลายทาง
    เพราะ rate.origin / rate.destination เป็น FK ชี้มาที่แถวนั้นอยู่แล้ว
    และฝั่งรายเที่ยวก็สลับข้างมาให้เรียบร้อยแล้วตามเคส (เคส 1 ท่าเรืออยู่ปลายทาง เคส 2 อยู่ต้นทาง)
    ห้ามจับด้วยชื่อ เพราะชื่อในตาราง map ไม่ได้ unique
    ส่วนชื่อที่เขียนลง sheet ดึงจากแถวรายเที่ยวโดยตรง จึงตรงกับ sheet บันทึกรายเที่ยวเสมอ
    (ไฟล์ excel ผูกกันด้วยข้อความอย่างเดียว เลี่ยงไม่ได้ แต่บังคับให้สองฝั่งใช้ข้อความเดียวกันได้)

    คืน (rate_rows, weight_carried_by_key, stats)
      weight_carried_by_key ใช้ย้อนไปเติมคอลัมน์ E ของ sheet บันทึกรายเที่ยว
    """
    # เก็บว่าเส้นทางไหนมีทีมอะไรวิ่ง และมีหินอะไรบ้าง ใช้ขยายแถว — คีย์ทั้งหมดเป็น id
    teams_by_route = defaultdict(set)
    stones_by_route = defaultdict(set)
    # id -> ข้อความที่ sheet บันทึกรายเที่ยวใช้จริง เอาไว้เขียนลง sheet อัตราให้ตรงกันเป๊ะ
    origin_label = {}
    dest_label = {}
    team_label = {}
    for r in trip_rows:
        route = (r['origin_map_id'], r['destination_map_id'])
        origin_label[r['origin_map_id']] = r['origin']
        dest_label[r['destination_map_id']] = r['destination']
        team_label[r['team_id']] = r['team']
        teams_by_route[route].add(r['team_id'])
        if r['stone']:
            stones_by_route[route].add(r['stone'])

    rate_as_of = _exportDocumentRateAsOf(selected_month)
    rates = InternationalFreightRate.effectiveOn(
        rate_as_of,
        InternationalFreightRate.objects
        .select_related('origin', 'destination')
        .prefetch_related('teams__team', 'teams__weight_carried'))

    rate_rows = []
    # (map id ต้นทาง, map id ปลายทาง, id ทีม) -> ชุดประเภทแบก นน. ที่เจอ
    weight_carried_by_key = defaultdict(set)
    # เส้นทาง -> (ใบอัตรา, ชื่อที่เอาไว้แสดง) เก็บไว้ใช้ตอนเติมราคาน้ำมันในรอบที่ 2
    rate_by_route = {}
    stats = {'rate_in_db': 0, 'route_matched': 0, 'route_unmatched': 0, 'truncated': 0,
             # แถวอัตราที่มีเที่ยวรองรับจริง กับแถวที่เตรียมไว้เฉย ๆ เผื่อบัญชีแก้ในไฟล์
             # ดู _exportDocumentSortRateRowsByUsage
             'rate_rows_used': 0, 'rate_rows_empty': 0, 'truncated_used': 0,
             # ใช้บอกในไฟล์กับหน้าเว็บว่าอัตราชุดนี้เป็นข้อมูล ณ วันไหน
             'rate_as_of': rate_as_of,
             'rate_as_of_th': _thaiDate(rate_as_of),
             'rate_versions': [],
             # สรุปการอ่านบิลจาก Express : ใช้ทั้งราคาน้ำมันเฉลี่ยของทีม (ชีตคำนวณค่าขนส่ง)
             # และ sheet oil (ยอดหักค่าน้ำมัน) ดู _exportDocumentAssignMonthlyFuelPrice
             'fuel_bill': {}}

    for rate in rates:
        stats['rate_in_db'] += 1
        origin_id = rate.origin_id
        dest_id = rate.destination_id
        route = (origin_id, dest_id)
        stones = stones_by_route.get(route)
        if origin_id is None or dest_id is None or not stones:
            # อัตราของเส้นทางที่ไม่มีเที่ยววิ่งในรอบนี้ ไม่ต้องใส่ลง sheet ให้เปลืองแถว
            stats['route_unmatched'] += 1
            continue
        stats['route_matched'] += 1

        # แถว team = NULL คือ "ทีมที่เหลือ" : ใช้กับทีมที่ไม่มีแถวของตัวเองในใบนี้เท่านั้น
        # ถ้าขยายไปทับทีมที่ระบุชื่อด้วย คีย์ในชีตอัตราจะซ้ำ แล้วสูตรในไฟล์หยิบแถวที่มาก่อน
        # (เคยเจอ : สายฟ้าตกลงไว้ 200 แต่ไฟล์ได้ 180 ของทีมที่เหลือ)
        named_teams = {t.team_id for t in rate.teams.all() if t.team_id}

        for team_rate in rate.teams.all():
            if team_rate.weight_carried is None:
                # แถวที่ยังไม่ได้เลือกประเภทแบก นน. เอาไปทำอะไรต่อไม่ได้ คีย์ของ sheet ต้องมีช่องนี้
                continue
            if team_rate.team_id:
                team_ids = [team_rate.team_id]
            else:
                # ทุกทีม/ทีมที่เหลือ : ขยายเป็นทุกทีมที่วิ่งเส้นทางนี้ รวมแถวที่ไม่มีทีม (team_id = None)
                # ยกเว้นทีมที่มีราคาของตัวเองในใบนี้
                team_ids = sorted(teams_by_route.get(route, set()) - named_teams,
                                  key=lambda x: (x is None, x))

            for team_id in team_ids:
                if team_id not in team_label:
                    continue
                weight_carried_by_key[(origin_id, dest_id, team_id)].add(team_rate.weight_carried)
                for stone in sorted(stones):
                    version_note = '%s - %s : %s (%s)' % (
                        origin_label[origin_id], dest_label[dest_id],
                        _ifrVersionLabel(rate.version),
                        _ifrEffectiveLabel(rate.effective_date))
                    if version_note not in stats['rate_versions']:
                        stats['rate_versions'].append(version_note)
                    rate_rows.append({
                        'team': team_label[team_id],                # A
                        'origin': origin_label[origin_id],          # B
                        'destination': dest_label[dest_id],         # C
                        'weight_carried': team_rate.weight_carried.name,  # D
                        'stone': stone,                             # E
                        'distance': rate.distance,                  # F
                        # เงื่อนไขในสัญญา : อัตราคิดที่ช่อง O ของชีตคำนวณค่าขนส่ง จากราคาน้ำมันเฉลี่ยของทีม (N)
                        #   ตามสัญญา G + (ราคาเฉลี่ย − ขอบที่หลุด H/I) × ปรับ J , อยู่ในช่วง = ตามสัญญา
                        'contract_freight_rate': team_rate.contract_freight_rate,              # G
                        'contract_base_fuel_price': team_rate.contract_base_fuel_price,        # H
                        'contract_base_fuel_price_max': team_rate.contract_base_fuel_price_max,  # I
                        'fuel_freight_adjustment': team_rate.fuel_freight_adjustment,    # J
                        # ไม่ลงไฟล์ : ใช้หาราคาน้ำมันเฉลี่ยของทีมที่สาขาของบริษัทต้นทาง
                        'origin_map_id': origin_id,
                        'team_id': team_id,
                    })

    # เลือกแถวที่จะลงไฟล์ + จำกัดจำนวน + เรียงตามตัวอักษร ทำในฟังก์ชันเดียวกัน
    # เพราะสามอย่างนี้ต้องตัดสินใจพร้อมกัน (ดูเหตุผลในนั้น)
    rate_rows = _exportDocumentSortRateRowsByUsage(rate_rows, trip_rows,
                                                   weight_carried_by_key, stats)

    return rate_rows, weight_carried_by_key, stats


def _exportDocumentMissingRoutes(trip_rows, weight_carried_by_key):
    """เส้นทางที่ยังไม่มีอัตราค่าขนส่งเลย จัดกลุ่มเป็น "ปลายทาง แล้วแจกแจงต้นทาง"

    จัดหัวข้อด้วยปลายทาง เพราะเป็นมุมที่ฝ่ายบัญชีใช้คุยกัน (ท่าไหนยังไม่ได้ตั้งราคา)
    แต่ต้องบอกต้นทางกำกับด้วยเสมอ เพราะราคาตั้งเป็น "คู่ ต้นทาง-ปลายทาง"
    ปลายทางเดียวกันจึงมีทั้งเส้นที่ตั้งราคาแล้วและยังไม่ได้ตั้ง
    ถ้าโชว์แต่ชื่อท่า คนอ่านจะไปเปิดดูแล้วงงว่าก็ตั้งไว้แล้วนี่

    นับเฉพาะเที่ยวที่ "ไม่มีสัญญาเลย" (wc_no_contract) ไม่รวมเที่ยวที่มีสัญญาแล้วแต่
    น้ำหนักไม่เข้าช่วง (wc_out_of_range) เพราะสองอย่างนี้แก้คนละที่
    อันแรกต้องเพิ่มเส้นทางใหม่ อันหลังแค่เพิ่มช่วงน้ำหนักในเส้นทางที่มีอยู่แล้ว
    หน้าเว็บมีกล่องแยกให้อยู่แล้ว เอามาปนกันจะทำให้ไปแก้ผิดที่

    ตั้งแต่กรองด้วยเส้นทางที่มีในหน้าค่าขนส่ง (_exportDocumentRouteQ) ทุกเที่ยวที่เหลือ
    มีเส้นทางอยู่แล้ว ที่ยังไม่มีสัญญาจึงเหลือแค่ "ทีมนี้ยังไม่อยู่ในสัญญาของเส้นทางนั้น"
    แจกแจงเป็น เส้นทาง -> ทีม คนแก้จะรู้ทันทีว่าต้องไปเพิ่มทีมไหนในเส้นทางไหน

    คืน [{'route': 'ต้นทาง - ปลายทาง', 'trips': n, 'teams': [{'name':..., 'trips': n}, ...]}, ...]
    เรียงจากเส้นทางที่มีเที่ยวค้างมากไปน้อย
    """
    pending = defaultdict(lambda: defaultdict(int))
    for row in trip_rows:
        if weight_carried_by_key.get(
                (row['origin_map_id'], row['destination_map_id'], row['team_id'])):
            continue
        pending['%s - %s' % (row['origin'], row['destination'])][row['team']] += 1

    result = []
    for route, teams in pending.items():
        result.append({
            'route': route,
            'trips': sum(teams.values()),
            'teams': [{'name': name, 'trips': n}
                      for name, n in sorted(teams.items(), key=lambda x: -x[1])],
        })
    result.sort(key=lambda x: -x['trips'])
    return result


def _exportDocumentRateRowSortKey(row):
    """ลำดับการเรียงของ sheet อัตราค่าขนส่ง : ทีม -> ต้นทาง -> ปลายทาง -> แบก นน. -> ชนิดหิน

    เรียงตามชื่อทีมเป็นหลัก เพราะฝ่ายบัญชีไล่จ่ายเงินทีละทีม ทีมเดียวกันต้องอยู่ติดกันหมด
    ไม่งั้นต้องกวาดตาหาทั้งหน้าว่าทีมนี้มีอีกกี่แถวและอยู่ตรงไหนบ้าง

    เรียงข้อความไทยด้วยลำดับ unicode ตรง ๆ ซึ่งเรียงพยัญชนะไทยได้ตามตัวอักษรอยู่แล้ว
    (ก < ข < ค ... < ฮ) พอสำหรับการไล่อ่าน ไม่ได้ต้องการ collation ตามราชบัณฑิตฯ
    """
    return (row['team'] or '', row['origin'] or '', row['destination'] or '',
            row['weight_carried'] or '', row['stone'] or '')


def _exportDocumentSortRateRowsByUsage(rate_rows, trip_rows, weight_carried_by_key, stats):
    """เลือกแถวอัตราที่จะใส่ลงไฟล์ แล้วเรียงตามตัวอักษร

    1 อัตราถูกขยายออกเป็นหลายแถวตาม ทีม x ช่วงแบก นน. x ชนิดหิน ซึ่งได้คู่ผสมเยอะมาก
    แต่คู่ผสมส่วนใหญ่ไม่เคยเกิดขึ้นจริง (ทีมนั้นไม่เคยขนหินชนิดนั้นในช่วงน้ำหนักนั้น)
    ของจริงเดือน ก.ค. 2026 สร้างออกมา 427 แถว มีเที่ยวรองรับแค่ 178 แถว

    แถวเปล่าเองไม่ได้ทำอะไรผิด สูตรในไฟล์หาอัตราด้วยคีย์ของ "เที่ยว" เสมอ
    แถวที่ไม่มีเที่ยวตรงกับมันก็แค่ไม่มีใครเรียกใช้ ยอดเงินไม่เพี้ยน
    และยังมีประโยชน์ด้วย : ถ้าบัญชีแก้น้ำหนักหรือชนิดหินในไฟล์จนเที่ยวย้ายคีย์
    แถวเปล่าที่เตรียมไว้จะรองรับให้พอดี ไม่ต้องกลับมา export ใหม่

    ปัญหาอยู่ที่ sheet รับได้แค่ EXPORT_DOC_RATE_MAX_ROWS แถว และตัวตัดส่วนเกิน
    ตัดตามลำดับที่สร้าง ไม่ได้ดูว่าแถวไหนจำเป็น จึงเผลอตัดแถวที่มีเที่ยวจริงทิ้ง
    แล้วเที่ยวพวกนั้นกลายเป็นเงิน 0 ในไฟล์โดยไม่มีใครสังเกต

    จึงต้อง "เลือกก่อน แล้วค่อยเรียง" ไม่ใช่ "เรียงแล้วค่อยตัดท้าย"
      เลือก : แถวที่มีเที่ยวเอาทั้งหมด แล้วเติมแถวเปล่าเท่าที่ที่ว่างเหลือ
      เรียง : เรียงตามตัวอักษรทั้งก้อน (ดู _exportDocumentRateRowSortKey)

    ถ้าเรียงก่อนแล้วตัดท้าย จะได้ sheet ที่ทีมเดียวกันแยกอยู่คนละที่
    (แถวที่มีเที่ยวอยู่ต้นไฟล์ แถวเปล่าของทีมเดียวกันไปโผล่ท้ายไฟล์)
    ฝ่ายบัญชีไล่จ่ายเงินทีละทีม เจอแบบนั้นแล้วหาไม่เจอว่าทีมนี้มีอีกกี่แถว

    ต้องกำหนดช่วงแบก นน. ให้เที่ยวก่อน ถึงจะรู้ว่าเที่ยวไหนตกคีย์ไหน
    """
    _exportDocumentAssignWeightCarried(trip_rows, weight_carried_by_key)

    used = {(r['team'], r['origin'], r['destination'], r.get('weight_carried'), r['stone'])
            for r in trip_rows}

    def hasTrip(row):
        return (row['team'], row['origin'], row['destination'],
                row['weight_carried'], row['stone']) in used

    for row in rate_rows:
        # ติดธงไว้ให้ขั้นตอนถัดไปแยกออกว่าแถวไหน "ไม่มีเที่ยว" กับแถวไหน "มีเที่ยวแต่ขาดราคา"
        # สองอย่างนี้ต้องรายงานคนละแบบ ไม่งั้นหน้าเว็บจะฟ้องผิดสาเหตุ
        row['has_trip'] = hasTrip(row)

    with_trip = [row for row in rate_rows if row['has_trip']]
    empty = [row for row in rate_rows if not row['has_trip']]
    stats['rate_rows_used'] = len(with_trip)
    stats['rate_rows_empty'] = len(empty)

    # แถวที่มีเที่ยวต้องได้ไปทั้งหมดก่อน ที่เหลือค่อยแบ่งให้แถวเปล่า
    # ตัดแถวเปล่าจากท้ายรายการที่เรียงแล้ว จะได้ตัดแบบเดิมทุกครั้งที่ export ซ้ำ
    empty.sort(key=_exportDocumentRateRowSortKey)
    room = max(0, EXPORT_DOC_RATE_MAX_ROWS - len(with_trip))
    kept = with_trip + empty[:room]
    stats['truncated'] = len(rate_rows) - len(kept)
    # เกินเพราะแถวที่มีเที่ยวล้นเอง = เที่ยวจริงจะกลายเป็นเงิน 0 ต้องเตือนคนละแบบ
    stats['truncated_used'] = max(0, len(with_trip) - EXPORT_DOC_RATE_MAX_ROWS)

    kept.sort(key=_exportDocumentRateRowSortKey)
    return kept


def _exportDocumentPickWeightCarried(options, pay_weight):
    """เลือกประเภทแบก นน. ให้เที่ยวหนึ่ง จากช่วงที่สัญญาเส้นทาง+ทีมนั้นมี

    options เป็น CarryingweightRate ที่ผูกอยู่กับสัญญานั้น
    เทียบด้วย "นน.จ่ายค่าบรรทุก" (คอลัมน์ M) ซึ่งเป็นน้ำหนักที่ใช้จ่ายเงินจริง
    ไม่ใช่ นน.ต้นทาง เพราะช่วงในสัญญาหมายถึงช่วงที่ใช้คิดเงิน
    M = ค่าที่น้อยกว่าระหว่างต้นทางกับปลายทาง ถ้าชั่งมาข้างเดียวก็ใช้ข้างที่มี

    ปกติช่วงในตารางต่อกันพอดีไม่ทับกัน แต่กันไว้เผื่อมีคนเพิ่มช่วงที่ทับกันทีหลัง
    ถ้าเข้าได้หลายช่วงให้เลือกช่วงที่แคบที่สุด ผลลัพธ์จะได้คงที่ ไม่แล้วแต่ลำดับ
    คืนชื่อช่วง (ข้อความที่ต้องเขียนลง excel) หรือ None ถ้าตัดสินไม่ได้
    """
    if pay_weight is None:
        return None

    matched = [o for o in options
               if o.min_weight <= pay_weight <= o.max_weight]
    if not matched:
        return None
    return min(matched, key=lambda o: o.max_weight - o.min_weight).name


def _exportDocumentTonAttr(role, weighed_at):
    """บทบาทน้ำหนัก (ต้นทาง/ปลายทาง) -> ชื่อฟิลด์จริงใน Weight ตาม "ชั่งที่ไหน"

    ต้องตรงกับที่ _exportDocumentRows ใช้เป๊ะ ๆ ไม่งั้นไฟล์โชว์ค่าหนึ่งแต่ไปเทียบกับอีกค่าหนึ่ง
      ชั่งที่ท่าเรือ : ต้นทาง = origin_weight | ปลายทาง = weight_total
      ชั่งที่เหมือง  : ต้นทาง = weight_total  | ปลายทาง = origin_weight
    ห้ามใช้เคสแทน : ใบเหมืองก่อนท่าเรือเปิดใช้ตาชั่งเป็นเคส "ลงท่าเรือเรา" แต่ชั่งที่เหมือง
    """
    own_port = weighed_at == EXPORT_DOC_WEIGHED_AT_PORT
    if role == 'origin_ton':
        return 'origin_weight' if own_port else 'weight_total'
    return 'weight_total' if own_port else 'origin_weight'


def _exportDocumentAssignWeightCarried(trip_rows, weight_carried_by_key):
    """เติมคอลัมน์ E (แบก นน.) โดยเทียบ นน.จ่ายค่าบรรทุก (คอลัมน์ M) กับช่วงของสัญญาเที่ยวนั้น

    ช่วงที่เอามาเทียบไม่ใช่ทุกช่วงในตาราง แต่เป็นเฉพาะช่วงที่ "ทีมนี้ ในเส้นทางนี้" มีจริง
    เพราะแต่ละทีมทำสัญญาไว้ไม่เท่ากัน บางทีม 2 ช่วง บางทีม 3 ช่วง
    น้ำหนักเท่ากันแต่คนละทีม จึงตกคนละช่วงได้ ซึ่งเป็นเรื่องปกติ

    weight_carried_by_key มาจาก _exportDocumentRatePlan คีย์เป็น
    (map id ต้นทาง, map id ปลายทาง, id ทีม) และขยายแถว team = NULL (ทุกทีม) ให้แล้ว

    คืน (filled, no_contract, out_of_range)
      no_contract   = ทีมนี้ไม่มีสัญญาในเส้นทางนี้ ไม่มีช่วงให้เลือก จึงเว้นว่าง
      out_of_range  = มีสัญญา แต่น้ำหนักไม่ตกช่วงไหนเลย (หรือไม่มีน้ำหนัก) จึงเว้นว่าง
    """
    filled = 0
    no_contract = 0
    out_of_range = 0
    for r in trip_rows:
        options = weight_carried_by_key.get(
            (r['origin_map_id'], r['destination_map_id'], r['team_id']))
        if not options:
            # ไม่มีสัญญา = ไม่มีอัตรา ใส่ช่วงไปก็ไม่ได้เงิน เว้นว่างไว้ให้เห็นว่าต้องไปเพิ่มสัญญา
            r['wc_status'] = 'no_contract'
            no_contract += 1
            continue
        picked = _exportDocumentPickWeightCarried(options, r['pay_weight'])
        if picked:
            r['weight_carried'] = picked
            r['wc_status'] = 'filled'
            filled += 1
        else:
            # ทำสีแดงทั้งในหน้าเว็บและในไฟล์ แบบเดียวกับ "ไม่ระบุทีม"
            r['wc_status'] = 'out_of_range'
            out_of_range += 1
    return filled, no_contract, out_of_range


# ตำแหน่งคอลัมน์ของ sheet อัตราค่าขนส่งใน template v17 (issue #125)
# v17 ลบคอลัมน์ช่วงราคาน้ำมันฐานของเส้นทาง (I ข้อความ / V ขอบบน / W ส่วนต่าง / X ขอบล่าง)
# กับ J ค่าขนส่ง ณ ราคาน้ำมันฐาน ออก แล้วแทรก I (ขอบบนของน้ำมันฐานวันทำสัญญา) ด้วย Excel จริง
# สูตรข้ามชีตจึงเลื่อนตามให้เอง ถ้าจะแทรก/ลบอีก ต้องทำใน Excel แบบเดียวกัน ห้ามใช้ openpyxl
#   A-F คีย์ + ระยะทาง   G ค่าขนส่งตามสัญญา   H/I น้ำมันฐานวันทำสัญญา ขอบล่าง/ขอบบน
#   J ปรับค่าขนส่ง   K คีย์ (สูตร)   L หมายเหตุ
#   (ตารางกลุ่มจ่าย M-N / ข้อความแถวรวม P-Q ของ v19 ถูกเอาออกใน v20 ย้ายไปเป็นค่าตายตัวในสูตรของสรุปจ่ายรถร่วม)
# v19 ลบ J ราคาน้ำมันเฉลี่ย / L ส่วนปรับ / M อัตราสุทธิ ออก : อัตราคิดรายเที่ยวในหน้าบันทึกรายเที่ยว
#   (N ราคาน้ำมันวันที่วิ่ง / O อัตรา / P ค่าขนส่ง) ชีตนี้เหลือแค่เงื่อนไขในสัญญา
EXPORT_DOC_RATE_CONTRACT_RATE_COL = 7       # G ค่าขนส่งตามสัญญา
EXPORT_DOC_RATE_CONTRACT_FUEL_COL = 8       # H น้ำมันฐานวันทำสัญญา ขอบล่าง
EXPORT_DOC_RATE_CONTRACT_FUEL_MAX_COL = 9   # I น้ำมันฐานวันทำสัญญา ขอบบน (ว่าง = ราคาเดียว)
EXPORT_DOC_RATE_ADJUST_COL = 10             # J ปรับค่าขนส่ง ต่อน้ำมัน 1 บาท/ลิตร
# คอลัมน์ L : ว่างอยู่ ไม่มีสูตรไหนอ้างถึง (K เป็นคีย์)
# ใช้เขียนข้อความบอกว่าแถวไหนไม่มีค่าสัญญา / ไม่ปรับตามน้ำมัน จะได้ไม่ต้องเดาว่าทำไมช่องว่าง
EXPORT_DOC_RATE_NOTE_COL = 12

# v21 ชีตคำนวณค่าขนส่ง (ทำด้วย Excel จริง) : คิดเงินต่อชุดราคาทั้งเดือน ไม่มีตารางรายเที่ยวแล้ว
#   M สาขาที่ใช้ราคาน้ำมัน (ระบบเติม) / N ราคาน้ำมันเฉลี่ย (สูตร) / O อัตรา บาท/ตัน (สูตร)
#   P เที่ยว / Q นน.จ่ายค่าบรรทุกรวมทั้งเดือน / R ค่าขนส่งทั้งเดือน = O x Q (สูตร นับจากบันทึกรายเที่ยว AB)
#   T-W ตารางน้ำมันของเดือน ทีม / สาขาที่ไปเติม / ลิตรรวม / เงินรวม (ระบบเติม) / X เฉลี่ย (สูตร)
#   สรุปจ่ายรถร่วมดึงอัตรา O ตรง ๆ และคิดรายได้ = อัตรา x ตันรวมของกลุ่ม
EXPORT_DOC_RATE_FUEL_BRANCH_COL = 13   # M
EXPORT_DOC_FUEL_TABLE_FIRST_COL = 20   # T ทีม / U สาขา / V ลิตร / W เงิน
EXPORT_DOC_FUEL_TABLE_MAX_ROWS = 200   # แถว 5-204 ตามช่วงที่สูตร N อ้างถึง
# v26 : N = ราคาที่ใช้ของ (ทีม, สาขา M) จากชีต ราคาน้ำมันเฉลี่ย (ดู _exportDocumentWriteFuelSheet)
#   ตาราง T-W ยังอยู่ เป็นข้อมูลดิบให้คอลัมน์ "ราคาจากบิล" ของชีตนั้นอ่าน


EXPORT_DOC_WEIGHT_RANGE_LABEL = 'ช่วงน้ำหนักที่แบก'
EXPORT_DOC_STD_WEIGHT_RANGE_COL = 5   # รายการมาตรฐาน!E : dropdown ของคอลัมน์ D ชีตคำนวณค่าขนส่ง (E2:E302)


def _exportDocumentWeightRangeList(workbook, names):
    """คอลัมน์ D ของชีตคำนวณค่าขนส่ง = ช่วงน้ำหนักที่แบก (ชื่อช่วงจากตาราง carryingweight_rate)

    template เดิมเรียกช่องนี้ว่า "แบก นน." และ dropdown อ่านรายการที่พิมพ์มือไว้ (แบก นน. / ไม่แบก นน. ...)
    ซึ่งไม่ตรงกับค่าที่ระบบเขียนจริง (0-35, 35.01-40 ...) เลือกจาก dropdown แล้วคีย์ราคาจับไม่ติด
    จึงเติมรายการ dropdown ใหม่ทุกครั้งที่ออกไฟล์ ให้ตรงกับหน้า จัดการช่วงน้ำหนัก (เรียงแบบเดียวกัน)
    แก้ตอน export ไม่แก้ไฟล์ template เพื่อให้ไฟล์ที่บัญชีส่งมาวางทับได้เหมือนเดิม
    """
    calc = workbook[EXPORT_DOC_RATE_SHEET]
    calc.cell(row=EXPORT_DOC_RATE_FIRST_ROW - 1, column=4).value = EXPORT_DOC_WEIGHT_RANGE_LABEL
    note = calc['A3'].value
    if isinstance(note, str):
        calc['A3'].value = note.replace('แบก นน.', EXPORT_DOC_WEIGHT_RANGE_LABEL)

    std = workbook[EXPORT_DOC_STD_LIST_SHEET]
    col = EXPORT_DOC_STD_WEIGHT_RANGE_COL
    std.cell(row=1, column=col).value = EXPORT_DOC_WEIGHT_RANGE_LABEL
    names = list(names)   # ชื่อช่วงเรียงแบบหน้า จัดการช่วงน้ำหนัก (min, max, id)
    for i, row in enumerate(range(2, EXPORT_DOC_STD_LAST_ROW + 1)):
        std.cell(row=row, column=col).value = names[i] if i < len(names) else None


def _exportDocumentWriteRateSheet(workbook, rate_rows, rate_stats=None, fuel_lines=None, trip_teams=None):
    """เขียนชีตคำนวณค่าขนส่ง : A-J, L, M ของแถวอัตรา + ตารางน้ำมันเฉลี่ย Q-T
    (K / N / O / U เป็นสูตรในไฟล์ ห้ามทับ)

    ตารางน้ำมันเขียนเฉพาะทีมที่มีเที่ยวในไฟล์ (trip_teams) แบบเดียวกับ sheet oil

    G1/G2 ใช้ประทับว่าอัตราชุดนี้เป็นข้อมูล ณ วันไหน และไฟล์ออกเมื่อไหร่
    เลือก G เพราะแถว 1-2 มีแค่ A1/A2
    """
    worksheet = workbook[EXPORT_DOC_RATE_SHEET]

    if rate_stats:
        worksheet['G1'] = 'อัตราที่ใช้ในไฟล์นี้ : ข้อมูล ณ วันที่ %s' % rate_stats.get('rate_as_of_th', '-')
        worksheet['G1'].font = Font(bold=True)
        worksheet['G2'] = 'ออกไฟล์เมื่อ %s' % _thaiDate(date.today())

    # หัวคอลัมน์หมายเหตุใส่ตอน export ไม่ได้ใส่ไว้ในไฟล์ template เพื่อให้ไฟล์ที่บัญชีส่งมาวางทับได้เลย
    worksheet.cell(row=EXPORT_DOC_RATE_FIRST_ROW - 1,
                   column=EXPORT_DOC_RATE_NOTE_COL).value = 'หมายเหตุ'

    # แถว 5 ในไฟล์ template เป็นแถวตัวอย่างสีเหลือง ต้องล้างก่อน
    for row in range(EXPORT_DOC_RATE_FIRST_ROW,
                     EXPORT_DOC_RATE_FIRST_ROW + EXPORT_DOC_RATE_MAX_ROWS):
        for col in range(1, EXPORT_DOC_RATE_ADJUST_COL + 1):
            worksheet.cell(row=row, column=col).value = None
        worksheet.cell(row=row, column=EXPORT_DOC_RATE_NOTE_COL).value = None
        worksheet.cell(row=row, column=EXPORT_DOC_RATE_FUEL_BRANCH_COL).value = None
        for col in range(EXPORT_DOC_FUEL_TABLE_FIRST_COL, EXPORT_DOC_FUEL_TABLE_FIRST_COL + 4):
            worksheet.cell(row=row, column=col).value = None

    for i, r in enumerate(rate_rows):
        row = EXPORT_DOC_RATE_FIRST_ROW + i
        worksheet.cell(row=row, column=1).value = r['team']
        worksheet.cell(row=row, column=2).value = r['origin']
        worksheet.cell(row=row, column=3).value = r['destination']
        worksheet.cell(row=row, column=4).value = r['weight_carried']
        worksheet.cell(row=row, column=5).value = r['stone']
        for col, key in ((6, 'distance'),
                         (EXPORT_DOC_RATE_CONTRACT_RATE_COL, 'contract_freight_rate'),
                         (EXPORT_DOC_RATE_CONTRACT_FUEL_COL, 'contract_base_fuel_price'),
                         (EXPORT_DOC_RATE_CONTRACT_FUEL_MAX_COL, 'contract_base_fuel_price_max'),
                         (EXPORT_DOC_RATE_ADJUST_COL, 'fuel_freight_adjustment')):
            value = r.get(key)
            worksheet.cell(row=row, column=col).value = float(value) if value is not None else None
        # ใบเก่าที่ไม่มีค่าสัญญา : G ว่าง = อัตรา 0 ทุกเที่ยว / H ว่าง = ไม่ปรับตามน้ำมัน (สูตร O ในชีตคำนวณค่าขนส่ง)
        # ห้ามเขียนข้อความลงช่องตัวเลข สูตรรายเที่ยวอ่านช่องพวกนี้ จะพังทั้งคอลัมน์
        worksheet.cell(row=row, column=EXPORT_DOC_RATE_NOTE_COL).value = (
            _exportDocumentContractNote(r) or _exportDocumentFuelNote(r))
        # สาขาต้นทาง : สูตร N หาราคาที่ใช้ของ (ทีม, สาขานี้) จากชีต ราคาน้ำมันเฉลี่ย
        # ชื่อมาจากข้อมูล (ชื่อสาขา / ชื่อต้นทาง) : กันขึ้นต้นด้วย = แล้วกลายเป็นสูตร
        _mineSummaryText(worksheet.cell(row=row, column=EXPORT_DOC_RATE_FUEL_BRANCH_COL),
                         r.get('fuel_branch') or None)

    _exportDocumentRateSheetSortFilter(worksheet, rate_rows)

    # ตารางน้ำมันเฉลี่ยของเดือน : 1 แถว = ทีม x สาขาที่ไปเติม ตัวเลขชุดเดียวกับ sheet oil
    team_fuel = _exportDocumentTeamFuel(fuel_lines, trip_teams)
    table = sorted((team, branch[0], branch[1], branch[2])
                   for team, fuel in team_fuel.items()
                   for branch in fuel['by_company'].values())
    if rate_stats is not None:
        rate_stats['fuel_table_truncated'] = max(0, len(table) - EXPORT_DOC_FUEL_TABLE_MAX_ROWS)
    col = EXPORT_DOC_FUEL_TABLE_FIRST_COL
    for i, (team, branch, litre, amount) in enumerate(table[:EXPORT_DOC_FUEL_TABLE_MAX_ROWS]):
        row = EXPORT_DOC_RATE_FIRST_ROW + i
        worksheet.cell(row=row, column=col).value = team
        worksheet.cell(row=row, column=col + 1).value = branch
        worksheet.cell(row=row, column=col + 2).value = float(litre)
        worksheet.cell(row=row, column=col + 3).value = float(amount)


# ปุ่มกรอง / เรียงของชีตคำนวณค่าขนส่ง (A-R) : เรียงได้เพราะสูตรไม่ผูกตำแหน่งแถวแบบตายตัว
#   AB ของบันทึกรายเที่ยว = MATCH คีย์ K ใน K5:K204 · P/Q/R นับเที่ยวที่ AB = ROW()-4 : ย้ายแถวแล้วคิดใหม่ตามตำแหน่งใหม่
# เงื่อนไข (ลองใน Excel กับไฟล์ของนาม ต.ค. 69 แล้ว ยอดเท่าเดิมทุกคอลัมน์ที่เรียง)
#   - แถวหลังข้อมูลต้องว่างจริง : ถ้ายังมีสูตร K / N-R ค้าง (ได้ "") Excel ขยายช่วงกรองลงไปถึงแถว 204 เอง
#     เรียงมากไปน้อยแล้วแถวสูตรว่างขึ้นไปบนสุด ข้อมูลไปกองท้ายตาราง -> ล้างสูตรแถวที่ไม่ใช้ออก
#   - แถวต้องอยู่ในช่วงสูตร (<= 200 แถว) : แถวที่ล้นไม่มีสูตร เรียงแล้วแถวที่มีสูตรหลุดออกนอก K5:K204 ยอดเปลี่ยน
#   - คีย์ไม่ซ้ำ : MATCH หยิบแถวแรก คีย์ซ้ำ (ทีมเดียวมี 2 สัญญา) เรียงแล้วแถวที่ได้เที่ยวสลับกัน ยอดเปลี่ยน
#   ไม่ครบเงื่อนไข = ไม่ใส่ปุ่ม คงแถวสูตรไว้เหมือนเดิม
EXPORT_DOC_RATE_FORMULA_COLS = (11, 14, 15, 16, 17, 18)   # K คีย์ / N ราคาน้ำมัน / O อัตรา / P เที่ยว / Q ตัน / R เงิน


def _exportDocumentRateSheetSortFilter(worksheet, rate_rows):
    keys = [_exportDocumentRateRowSortKey(r) for r in rate_rows]
    if not keys or len(keys) > EXPORT_DOC_RATE_MAX_ROWS or len(set(keys)) != len(keys):
        return False
    last = EXPORT_DOC_RATE_FIRST_ROW + len(keys) - 1
    for row in range(last + 1, EXPORT_DOC_RATE_FIRST_ROW + EXPORT_DOC_RATE_MAX_ROWS):
        for col in EXPORT_DOC_RATE_FORMULA_COLS:
            worksheet.cell(row=row, column=col).value = None
    worksheet.auto_filter.ref = 'A%d:R%d' % (EXPORT_DOC_RATE_FIRST_ROW - 1, last)
    return True


# v26 ชีต "ราคาน้ำมันเฉลี่ย" (โครงทำใน Excel จริง ระบบเขียนข้อมูล / หัวกลุ่ม / สูตรของแถวทีม)
#   ส่วนบน แถว 6-25 ราคาของสาขาต้นทาง : B สาขา / C ลิตรรวม / D เงินรวม (ระบบ บิลทุกทีม)
#     E เฉลี่ยจากบิล / F กรอกเอง / G ราคาที่ใช้ เป็นของ template
#   ส่วนล่าง แถว 30-229 : A ลำดับ / B ทีม / กลุ่มละ 5 คอลัมน์ต่อสาขา เริ่ม C
#     เที่ยว / ตันที่แบก / ราคาจากบิล (สูตร อ่านตาราง T-W ของชีตคำนวณ) / กรอกเอง / ราคาที่ใช้ (สูตร)
#   แถว 4 (ซ่อน) = ชื่อสาขาเหนือคอลัมน์ "ราคาที่ใช้" : N ของชีตคำนวณหา (ทีม, สาขา) ด้วย MATCH แถวนี้
EXPORT_DOC_FUEL_SHEET = 'ราคาน้ำมันเฉลี่ย'
EXPORT_DOC_FUEL_KEY_ROW = 4
EXPORT_DOC_FUEL_BRANCH_FIRST_ROW = 6
EXPORT_DOC_FUEL_BRANCH_MAX_ROWS = 20
EXPORT_DOC_FUEL_HEAD_ROW = 28
EXPORT_DOC_FUEL_TEAM_FIRST_ROW = 30
EXPORT_DOC_FUEL_TEAM_MAX_ROWS = 200      # แถว 30-229 ตามช่วงที่ N อ้าง
EXPORT_DOC_FUEL_GROUP_FIRST_COL = 3      # C
EXPORT_DOC_FUEL_GROUP_WIDTH = 5
EXPORT_DOC_FUEL_MAX_GROUPS = 15          # ถึง BW (N อ้างถึง BZ)
EXPORT_DOC_FUEL_SPARE_ROWS = 10          # แถวเปล่าที่มีกรอบ / ช่องเหลือง ต่อท้ายทีมสุดท้าย ให้บัญชีเพิ่มทีมเอง
EXPORT_DOC_FUEL_TEAM_LIST_COL = 82       # CD (ซ่อน) รายชื่อทีมของ dropdown คอลัมน์ B · นอกช่วง A:BZ ที่ N อ้าง
# v27 : N ของชีตคำนวณ = ราคาที่ใช้ของ (ทีม, สาขา) · ไม่มีแถวทีม / ช่องว่าง = ราคาของสาขา (ส่วนบน G) · ไม่มีอีก = ว่าง
#   (เดิมช่องว่างถูก Excel อ่านเป็น 0 อัตราลดผิดแบบเงียบ)


def _exportDocumentWriteFuelSheet(workbook, trip_rows, fuel_lines, rate_stats=None):
    """ชีต ราคาน้ำมันเฉลี่ย : สรุปราคาน้ำมันที่ใช้คิดค่าขนส่ง แยกสาขาต้นทาง และแต่ละทีม (กรอกเองได้ทั้งสองส่วน)

    ทีม x สาขา = ทีมที่มีเที่ยวออกจากสาขานั้นในไฟล์นี้ · เที่ยว / ตันที่แบก = ส่วนที่นามนี้จ่าย (ไฟล์นาม)
    ราคาที่ใช้ของทีม = กรอกเอง > ราคาจากบิลของทีมที่สาขานั้น > ราคาที่ใช้ของสาขา (ส่วนบน)
    ส่วนบนใช้บิลทุกทีม (ไม่กรองเฉพาะทีมในไฟล์) ไฟล์ของนามจะได้ราคาสาขาเท่ากับไฟล์รวม
    """
    from openpyxl.formatting.rule import FormulaRule

    if EXPORT_DOC_FUEL_SHEET not in workbook.sheetnames:
        return
    ws = workbook[EXPORT_DOC_FUEL_SHEET]
    calc = "'%s'!" % EXPORT_DOC_RATE_SHEET

    usage = {}
    for r in trip_rows:
        label = r.get('fuel_branch')
        if not label:
            continue
        share = r.get('payer_share')
        share = Decimal(1) if share is None else Decimal(share)
        u = usage.setdefault((r['team'], label), [Decimal(0), Decimal(0)])
        u[0] += share
        u[1] += (r.get('pay_weight') or Decimal(0)) * share
    labels = sorted({label for _, label in usage}, key=_mineSummaryThaiSortKey)
    teams = sorted({team for team, _ in usage}, key=_mineSummaryThaiSortKey)
    if rate_stats is not None:
        rate_stats['fuel_sheet_truncated'] = (max(0, len(labels) - EXPORT_DOC_FUEL_MAX_GROUPS) +
                                              max(0, len(teams) - EXPORT_DOC_FUEL_TEAM_MAX_ROWS))

    # ---- ส่วนบน : ราคาของสาขาต้นทาง ----
    branch_totals = {label: (litre, amount) for label, litre, amount in _exportDocumentBranchFuel(fuel_lines).values()}
    for i, label in enumerate(labels[:EXPORT_DOC_FUEL_BRANCH_MAX_ROWS]):
        row = EXPORT_DOC_FUEL_BRANCH_FIRST_ROW + i
        _mineSummaryText(ws.cell(row=row, column=2), label)
        litre, amount = branch_totals.get(label, (None, None))
        if litre:
            ws.cell(row=row, column=3).value = float(litre)
            ws.cell(row=row, column=4).value = float(amount)

    # ---- ส่วนล่าง : หัวกลุ่มต่อสาขา ----
    thin = Side(style='thin')
    box = Border(left=thin, right=thin, top=thin, bottom=thin)
    head_fill = PatternFill(start_color='1F4E79', end_color='1F4E79', fill_type='solid')
    head_font = Font(bold=True, color='FFFFFF', size=14)
    center = Alignment(horizontal='center', vertical='center', wrap_text=True)
    input_fill = PatternFill(start_color='FFF2CC', end_color='FFF2CC', fill_type='solid')
    subheads = ('เที่ยว', 'ตันที่แบก', 'ราคาจากบิล\n(ทีม)', 'กรอกเอง', 'ราคาที่ใช้')
    groups = labels[:EXPORT_DOC_FUEL_MAX_GROUPS]
    first = EXPORT_DOC_FUEL_TEAM_FIRST_ROW
    team_rows = teams[:EXPORT_DOC_FUEL_TEAM_MAX_ROWS]
    # แถวเปล่าต่อท้ายให้บัญชีเพิ่มทีมเอง (มีกรอบ / ช่องเหลือง / อยู่ในพื้นที่พิมพ์) · สูตรใส่ไว้ทุกแถวถึงแถว 229
    last = first + min(max(len(team_rows), 1) + EXPORT_DOC_FUEL_SPARE_ROWS, EXPORT_DOC_FUEL_TEAM_MAX_ROWS) - 1
    formula_last = first + EXPORT_DOC_FUEL_TEAM_MAX_ROWS - 1
    for g, label in enumerate(groups):
        col = EXPORT_DOC_FUEL_GROUP_FIRST_COL + g * EXPORT_DOC_FUEL_GROUP_WIDTH
        price_col = col + EXPORT_DOC_FUEL_GROUP_WIDTH - 1
        _mineSummaryText(ws.cell(row=EXPORT_DOC_FUEL_KEY_ROW, column=price_col), label)
        ws.merge_cells(start_row=EXPORT_DOC_FUEL_HEAD_ROW, start_column=col,
                       end_row=EXPORT_DOC_FUEL_HEAD_ROW, end_column=price_col)
        _mineSummaryText(ws.cell(row=EXPORT_DOC_FUEL_HEAD_ROW, column=col), label)
        for i in range(EXPORT_DOC_FUEL_GROUP_WIDTH):
            for row, text in ((EXPORT_DOC_FUEL_HEAD_ROW, None), (EXPORT_DOC_FUEL_HEAD_ROW + 1, subheads[i])):
                cell = ws.cell(row=row, column=col + i)
                if text:
                    cell.value = text
                cell.fill, cell.font, cell.alignment, cell.border = head_fill, head_font, center, box
            # C-G ใช้ร่วมกับตารางสาขาส่วนบน (ลิตรรวมหลักแสน) ต้องกว้างพอทั้งสองตาราง
            width = (8, 12, 12, 11, 12)[i]
            ws.column_dimensions[get_column_letter(col + i)].width = max(width, 15) if col + i <= 7 else width
        # ราคาที่ใช้ : เอียง = ใช้ราคาของสาขา (ทีมไม่ได้เติมเอง และไม่ได้กรอก) · แดง = มีเที่ยวแต่ยังไม่มีราคา
        cnt, bill, inp, used = (get_column_letter(col + k) for k in (0, 2, 3, 4))
        ref = '%s%d:%s%d' % (used, first, used, formula_last)
        ws.conditional_formatting.add(ref, FormulaRule(
            formula=['AND(N($%s%d)>0,$%s%d="")' % (cnt, first, used, first)],
            fill=PatternFill(bgColor='FFC7CE'), stopIfTrue=True))
        ws.conditional_formatting.add(ref, FormulaRule(
            formula=['AND($%s%d="",N($%s%d)=0,$%s%d<>"")' % (bill, first, inp, first, used, first)],
            font=Font(italic=True, color='1F4E79')))
    ws.row_dimensions[EXPORT_DOC_FUEL_HEAD_ROW + 1].height = 40

    # ---- ส่วนล่าง : แถวทีม ----
    # ทุกแถว x ทุกสาขามีสูตร (ว่างถ้า B ว่าง) : ทีมที่ไม่ได้วิ่งสาขานั้น / ทีมที่บัญชีพิมพ์เพิ่มเอง กรอกราคาได้เหมือนกัน
    # ราคาที่ใช้ของช่องที่ไม่มีบิลและไม่ได้กรอก = ราคาของสาขา (ส่วนบน) แบบเดียวกับที่ N ของชีตคำนวณใช้
    branch_first = EXPORT_DOC_FUEL_BRANCH_FIRST_ROW
    branch_last = EXPORT_DOC_FUEL_BRANCH_FIRST_ROW + EXPORT_DOC_FUEL_BRANCH_MAX_ROWS - 1
    for i in range(EXPORT_DOC_FUEL_TEAM_MAX_ROWS):
        row = first + i
        team = team_rows[i] if i < len(team_rows) else None
        framed = row <= last
        if team is not None:
            ws.cell(row=row, column=1).value = i + 1
            _mineSummaryText(ws.cell(row=row, column=2), team)
        if framed:
            for c in (1, 2):
                ws.cell(row=row, column=c).border = box
        for g, label in enumerate(groups):
            col = EXPORT_DOC_FUEL_GROUP_FIRST_COL + g * EXPORT_DOC_FUEL_GROUP_WIDTH
            cnt_col, ton_col, bill_col, in_col, used_col = range(col, col + EXPORT_DOC_FUEL_GROUP_WIDTH)
            key = '%s$%d' % (get_column_letter(used_col), EXPORT_DOC_FUEL_KEY_ROW)
            bill, inp = get_column_letter(bill_col), get_column_letter(in_col)
            team_sum = '%s$%%s$5:$%%s$204,%s$T$5:$T$204,$B%d,%s$U$5:$U$204,%s' % (calc, calc, row, calc, key)
            ws.cell(row=row, column=bill_col).value = (
                '=IF($B%d="","",IFERROR(ROUND(SUMIFS(%s)/SUMIFS(%s),2),""))'
                % (row, team_sum % ('W', 'W'), team_sum % ('V', 'V')))
            ws.cell(row=row, column=used_col).value = (
                '=IF($B%d="","",IF(N(%s%d)>0,ROUND(%s%d,2),IF(%s%d<>"",%s%d,'
                'IFERROR(INDEX($G$%d:$G$%d,MATCH(%s,$B$%d:$B$%d,0)),""))))'
                % (row, inp, row, inp, row, bill, row, bill, row,
                   branch_first, branch_last, key, branch_first, branch_last))
            for c in (bill_col, in_col, used_col):
                ws.cell(row=row, column=c).number_format = '#,##0.00'
            ws.cell(row=row, column=used_col).font = Font(bold=True, size=14)
            if not framed:
                continue
            for c in range(col, col + EXPORT_DOC_FUEL_GROUP_WIDTH):
                ws.cell(row=row, column=c).border = box
            ws.cell(row=row, column=in_col).fill = input_fill
            ws.cell(row=row, column=cnt_col).number_format = '#,##0'
            ws.cell(row=row, column=ton_col).number_format = '#,##0.00'
            u = usage.get((team, label)) if team is not None else None
            if u:
                ws.cell(row=row, column=cnt_col).value = float(round(u[0], 2))
                ws.cell(row=row, column=ton_col).value = float(round(u[1], 3))

    _exportDocumentFuelTeamDropdown(workbook, ws, team_rows)

    last_col = get_column_letter(max(EXPORT_DOC_FUEL_GROUP_FIRST_COL + len(groups) * EXPORT_DOC_FUEL_GROUP_WIDTH - 1, 7))
    # ตรึงแค่คอลัมน์ลำดับ / ทีม : ส่วนบน + หัวตารางสูงเกือบ 30 แถว ถ้าตรึงแถวด้วยจะเต็มจอจนเลื่อนลงไปดูทีมไม่ได้
    ws.freeze_panes = 'C1'
    ws.print_area = 'A1:%s%d' % (last_col, last)
    ws.page_setup.orientation = 'landscape'
    ws.page_setup.paperSize = ws.PAPERSIZE_A4
    ws.page_setup.fitToWidth = 1
    ws.page_setup.fitToHeight = 0
    ws.sheet_properties.pageSetUpPr.fitToPage = True


def _exportDocumentFuelTeamDropdown(workbook, ws, team_rows):
    """dropdown ชื่อทีมในคอลัมน์ B ของแถวทีม (30-229) : บัญชีเลือกทีมที่จะเพิ่ม แทนพิมพ์เอง
    รายการ = ทีมในชีตคำนวณค่าขนส่ง (ชื่อต้องตรงกับคอลัมน์ A ของชีตนั้น N ถึงจะหาเจอ) + ทีมในชีตนี้ ไม่ซ้ำ เรียงแบบพจนานุกรม
    เก็บในคอลัมน์ซ่อน (นอกช่วง A:BZ ที่ N อ้าง) · ไม่ใช้รายการมาตรฐาน : ชื่อทีมในนั้นสะกดไม่ตรงกับชีตคำนวณ
    ทีมที่ไม่อยู่ในรายการ (บัญชีเพิ่มชุดราคาเองในชีตคำนวณ) ยังพิมพ์ได้ แค่ขึ้นเตือน"""
    names = set(team_rows)
    if EXPORT_DOC_RATE_SHEET in workbook.sheetnames:
        calc = workbook[EXPORT_DOC_RATE_SHEET]
        for row in range(EXPORT_DOC_RATE_FIRST_ROW, EXPORT_DOC_RATE_FIRST_ROW + EXPORT_DOC_RATE_MAX_ROWS):
            value = calc.cell(row=row, column=1).value
            if isinstance(value, str) and value.strip():
                names.add(value)
    names = sorted(names, key=_mineSummaryThaiSortKey)
    if not names:
        return
    first = EXPORT_DOC_FUEL_TEAM_FIRST_ROW
    col = EXPORT_DOC_FUEL_TEAM_LIST_COL
    for i, name in enumerate(names):
        _mineSummaryText(ws.cell(row=first + i, column=col), name)
    letter = get_column_letter(col)
    ws.column_dimensions[letter].hidden = True
    dv = DataValidation(type='list', formula1='$%s$%d:$%s$%d' % (letter, first, letter, first + len(names) - 1),
                        allow_blank=True, errorStyle='warning', showErrorMessage=True,
                        errorTitle='ทีมไม่อยู่ในรายการ',
                        error='ชื่อทีมต้องตรงกับชีต %s ถึงจะหาราคาเจอ ควรเลือกจาก dropdown' % EXPORT_DOC_RATE_SHEET,
                        showInputMessage=True, promptTitle='เลือกทีม',
                        prompt='เลือกทีมจาก dropdown แล้วกรอกราคาในช่องกรอกเองของสาขา')
    ws.add_data_validation(dv)
    dv.add('B%d:B%d' % (first, first + EXPORT_DOC_FUEL_TEAM_MAX_ROWS - 1))


def _exportDocumentWriteRateViewSheet(workbook, trip_rows, selected_month):
    """ชีต อัตราค่าขนส่ง : ตารางอัตราแบบเดียวกับไฟล์ export ของหน้า /internationalFreightRate/ ไว้ให้คนอ่าน

    ไม่มีสูตรไหนอ้างถึงชีตนี้ ตัวเลขที่ใช้คิดเงินจริงอยู่ในชีต คำนวณค่าขนส่ง (1 แถว = 1 ชุดราคา)
    ใช้ใบราคาที่มีผล ณ วันเดียวกับชีตคำนวณ (_exportDocumentRateAsOf) เฉพาะเส้นทางที่มีเที่ยวในไฟล์นี้
    """
    rate_as_of = _exportDocumentRateAsOf(selected_month)
    routes = {(r['origin_map_id'], r['destination_map_id']) for r in trip_rows}
    rates = [rate for rate in InternationalFreightRate.effectiveOn(
                 rate_as_of,
                 InternationalFreightRate.objects
                 .select_related('origin', 'destination', 'root')
                 .prefetch_related('teams__team', 'teams__weight_carried'))
             if (rate.origin_id, rate.destination_id) in routes]

    index = (workbook.sheetnames.index(EXPORT_DOC_RATE_SHEET)
             if EXPORT_DOC_RATE_SHEET in workbook.sheetnames else None)
    worksheet = workbook.create_sheet(EXPORT_DOC_RATE_VIEW_SHEET, index)
    worksheet['A1'] = 'อัตราค่าขนส่ง : ใบราคาที่มีผล ณ วันที่ %s' % _thaiDate(rate_as_of)
    worksheet['A1'].font = Font(bold=True, size=14)
    worksheet['A2'] = ('ชีตนี้ไว้อ่านอย่างเดียว ไม่มีสูตรไหนอ้างถึง '
                       '| ตัวเลขที่ใช้คิดเงินอยู่ในชีต %s ถ้าจะแก้อัตราให้แก้ที่นั่น' % EXPORT_DOC_RATE_SHEET)
    if not rates:
        worksheet['A4'] = 'ไม่มีใบราคาของเส้นทางที่มีเที่ยวในไฟล์นี้'
        return
    previous_rates, previous_labels, _ = _ifrExportPreviousRates(rates)
    _ifrExportWriteTable(worksheet, rates, _baseCompanyMapDisplayNameById(),
                         _ifrExportLayout(rates), previous_rates, previous_labels)


def _exportDocumentFuelNote(rate_row):
    """หมายเหตุที่มาของราคาน้ำมัน (เฉพาะแถวที่สัญญาปรับตามน้ำมัน) : บอกว่าทีมไม่ได้เติมเอง / ต้องกรอกราคา"""
    if not rate_row.get('fuel_needed'):
        return None
    if rate_row.get('fuel_source') == EXPORT_DOC_FUEL_SOURCE_BRANCH:
        return 'ทีมไม่ได้เติมน้ำมันที่สาขานี้ ใช้ราคาเฉลี่ยของสาขา (ชีต %s)' % EXPORT_DOC_FUEL_SHEET
    if rate_row.get('fuel_price') is None:
        return 'สาขาต้นทางไม่มีบิลเติมน้ำมันเดือนนี้ กรอกราคาเองที่ชีต %s' % EXPORT_DOC_FUEL_SHEET
    return None


def _exportDocumentContractNote(rate_row):
    """หมายเหตุของแถวอัตราที่ไม่มีค่าสัญญา (ใบเก่าก่อน issue #125 ที่ช่องนี้ยังไม่บังคับกรอก)"""
    if rate_row.get('contract_freight_rate') is None:
        return 'ไม่มีค่าขนส่งตามสัญญา คิดเงินไม่ได้ (แก้ใบราคาเส้นทางนี้แล้วกรอกค่าสัญญา)'
    if rate_row.get('contract_base_fuel_price') is None:
        return 'ไม่มีน้ำมันฐานวันทำสัญญา จึงไม่ปรับตามน้ำมัน'
    return None


# sheet oil : แถวข้อมูลอยู่ 4-63 (60 ทีม) และมีช่องรับได้ 8 "หนังสือที่" ต่อทีม
# แต่ละหนังสือกิน 3 คอลัมน์ (ลิตร / ราคาต่อลิตร / จำนวนเงิน) เริ่มที่คอลัมน์ C
EXPORT_DOC_OIL_FIRST_ROW = 4
EXPORT_DOC_OIL_MAX_ROWS = 60
EXPORT_DOC_OIL_MAX_BOOKS = 8
EXPORT_DOC_OIL_FIRST_COL = 3

EXPORT_DOC_EXPRESS_SHEET = 'express'


def _exportDocumentWriteExpressSheet(workbook, lines, stats):
    """สร้าง sheet express : รายการเติมน้ำมันดิบที่ดึงมาจากระบบ Express

    มีไว้ให้ตรวจย้อนได้ว่าตัวเลขในช่องราคาน้ำมันกับ sheet oil มาจากบิลใบไหนบ้าง
    ไม่มีสูตรไหนอ้างถึง sheet นี้ ลบทิ้งได้ถ้าไม่อยากให้ติดไปกับไฟล์
    """
    index = workbook.sheetnames.index('oil') + 1 if 'oil' in workbook.sheetnames else None
    worksheet = workbook.create_sheet(EXPORT_DOC_EXPRESS_SHEET, index)

    worksheet['A1'] = 'รายการเติมน้ำมันของทีมรถร่วม (ดึงจากระบบ Express)'
    worksheet['A1'].font = Font(bold=True, size=14)
    worksheet['A2'] = ('sheet นี้เป็นข้อมูลดิบไว้ตรวจสอบอย่างเดียว ไม่มีสูตรไหนอ้างถึง '
                       '| คัดบิลด้วยคำนำหน้าเลขที่เอกสาร ซึ่งบอกว่าเติมที่สาขาไหน '
                       '| ราคาน้ำมันเฉลี่ยที่ใช้คิดค่าขนส่ง = เงินรวม ÷ ลิตรรวม ต่อทีม x สาขา '
                       '(ตาราง Q-U ในชีต %s)' % EXPORT_DOC_RATE_SHEET)
    counts = ('บิลทั้งหมด %s ใบ | เป็นของทีมรถร่วม %s รายการ | ไม่ใช่ทีมรถร่วม %s ใบ '
              '| บิลซ้ำที่ตัดออก %s' % (
                  stats.get('bills', 0), len(lines),
                  stats.get('no_team', 0), stats.get('duplicate', 0)))
    if stats.get('error') and stats.get('source') != 'snapshot':
        worksheet['A3'] = ('อ่านข้อมูลไม่ได้ และยังไม่เคยมีสำเนาบิลของเดือนนี้ : %s'
                           % stats['error'])
        worksheet['A3'].font = Font(bold=True, color='9C0006')
        return
    if stats.get('source') == 'snapshot':
        # ใช้สำเนาได้ แต่ต้องบอกให้ชัดว่าเป็นข้อมูล ณ เวลาไหน บิลที่เพิ่มทีหลังไม่อยู่ในนี้
        worksheet['A3'] = ('ต่อ Express ไม่ได้ ใช้สำเนาบิลที่ดึงไว้เมื่อ %s แทน '
                           '(บิลที่เพิ่มหลังจากนั้นไม่อยู่ในไฟล์นี้) | %s | %s'
                           % (stats.get('snapshot_at_th'), counts, stats['error']))
        worksheet['A3'].font = Font(bold=True, color='9C5700')
    else:
        worksheet['A3'] = counts

    headers = ['วันที่', 'เลขที่บิล', 'สาขาที่เติม', 'comcod', 'ทีมรถร่วม',
               'ชนิดน้ำมัน', 'ลิตร', 'ราคา/ลิตร', 'จำนวนเงิน']
    for col, name in enumerate(headers, start=1):
        cell = worksheet.cell(row=4, column=col)
        cell.value = name
        cell.font = Font(bold=True)

    for i, ln in enumerate(lines):
        row = 5 + i
        worksheet.cell(row=row, column=1).value = ln['date']
        worksheet.cell(row=row, column=2).value = ln['docnum']
        worksheet.cell(row=row, column=3).value = ln['branch']
        worksheet.cell(row=row, column=4).value = ln['comcod']
        worksheet.cell(row=row, column=5).value = ln['team']
        worksheet.cell(row=row, column=6).value = ln['stkdes']
        worksheet.cell(row=row, column=7).value = float(ln['litre'])
        worksheet.cell(row=row, column=8).value = float(ln['unit_price'])
        worksheet.cell(row=row, column=9).value = float(ln['amount'])
        worksheet.cell(row=row, column=1).number_format = 'DD/MM/YYYY'
        for col in (7, 8):
            worksheet.cell(row=row, column=col).number_format = '0.00'
        worksheet.cell(row=row, column=9).number_format = '#,##0.00'

    for col, width in zip('ABCDEFGHI', (11, 14, 30, 9, 30, 26, 10, 10, 13)):
        worksheet.column_dimensions[col].width = width
    worksheet.freeze_panes = 'A5'


def _exportDocumentOilBooks(lines):
    """จัดสาขาที่ไปเติมน้ำมัน ลงช่อง "หนังสือที่ 1-8" ของ sheet oil

    1 หนังสือ = 1 สาขาที่ไปเติม ตามที่ฝ่ายบัญชีใช้กันอยู่
    หัวคอลัมน์เป็นของทั้ง sheet ไม่ใช่ของทีมใดทีมหนึ่ง ลำดับสาขาจึงต้องตายตัวทั้งไฟล์
    เรียงตามลิตรรวมมากไปน้อย สาขาที่ใช้บ่อยจะได้อยู่ต้น ๆ อ่านง่าย

    ตอนนี้มีสาขาที่ขายเชื่อน้ำมัน 7 แห่ง ยังพอดีกับช่อง 8 ช่อง
    ถ้าวันหน้าเกิน 8 สาขา ส่วนที่เกินจะไม่มีที่ลง ต้องรายงานให้เห็น ไม่ใช่หายเงียบ

    คืน (รายชื่อสาขาเรียงตามช่อง, ชุดสาขาที่ล้นช่อง)
    """
    litre_of = defaultdict(Decimal)
    for ln in lines:
        litre_of[ln['branch']] += ln['litre']
    ordered = sorted(litre_of, key=lambda b: (-litre_of[b], b))
    return ordered[:EXPORT_DOC_OIL_MAX_BOOKS], set(ordered[EXPORT_DOC_OIL_MAX_BOOKS:])


def _exportDocumentWriteOilSheet(workbook, lines, trip_teams, stats):
    """กรอก sheet oil ด้วยยอดน้ำมันจริงของแต่ละทีม แยกตามสาขาที่ไปเติม

    เดิม sheet นี้ให้ฝ่ายบัญชีกรอกมือ ตอนนี้เติมให้จากบิลใน Express แล้ว แก้ทับได้เหมือนเดิม

    ยอดในนี้ไม่ใช่แค่ข้อมูลประกอบ แต่ถูกหักออกจากเงินที่จ่ายทีมรถร่วมจริง ๆ
    (สรุปจ่ายรถร่วม!AJ = SUMIF(oil!B, ชื่อทีม, oil!AE) แล้วไปโผล่ที่คอลัมน์ "หักค่าใช้จ่าย")
    ก่อนหน้านี้ sheet นี้ว่าง ยอดหักจึงเป็น 0 มาตลอด

    เขียนเฉพาะทีมที่มีเที่ยววิ่งในรอบนี้ เพราะช่องตรวจ AI4 ในไฟล์จะฟ้องทันที
    ถ้ามีชื่อทีมใน oil ที่ไม่มีในสรุปจ่ายรถร่วม (ยอดหักจะหายไปเฉย ๆ)
    ทีมที่เติมน้ำมันแต่ไม่ได้วิ่งงานส่งออกเดือนนี้ ก็ไม่มีเงินให้หักอยู่แล้ว

    ราคาต่อลิตรคิดย้อนจาก เงินรวม ÷ ลิตรรวม เพราะเดือนหนึ่งเติมหลายครั้ง ราคาไม่เท่ากัน

    เก็บราคาไว้ 6 ตำแหน่งแต่ตั้งรูปแบบให้แสดง 2 ตำแหน่ง เพราะช่องตรวจ AF ในไฟล์
    เช็คว่า ลิตร x ราคา ต่างจากเงินได้ไม่เกิน 1 บาท ถ้าปัดราคาเหลือ 2 ตำแหน่งจริง ๆ
    ทีมที่เติมเยอะจะคลาดเกิน 1 บาททันที (เช่น 1,495 ลิตร คลาด 6 บาท) แล้วโดนฟ้องทั้งที่ไม่ผิด
    ยอดเงินต้องเป๊ะเพราะเป็นเงินที่ Express เรียกเก็บจริง จึงยอมให้ราคาเป็นตัวที่ละเอียดแทน
    """
    worksheet = workbook['oil']
    books, overflow = _exportDocumentOilBooks(lines)
    stats['oil_books'] = books
    stats['oil_overflow'] = sorted(overflow)

    # (ทีม, สาขา) -> [ลิตรรวม, เงินรวม]
    total = defaultdict(lambda: [Decimal(0), Decimal(0)])
    for ln in lines:
        if ln['team'] not in trip_teams or ln['branch'] in overflow:
            continue
        bucket = total[(ln['team'], ln['branch'])]
        bucket[0] += ln['litre']
        bucket[1] += ln['amount']

    teams = sorted({team for team, _ in total})
    stats['oil_teams'] = len(teams)
    stats['oil_truncated'] = max(0, len(teams) - EXPORT_DOC_OIL_MAX_ROWS)

    # หัวคอลัมน์ของแต่ละหนังสือ ใส่แค่ชื่อสาขาที่ไปเติม ไม่ต้องมีคำว่า "(หนังสือที่ N)"
    # เลขลำดับไม่ได้บอกอะไรกับคนอ่าน สิ่งที่เขาต้องรู้คือเงินก้อนนี้เติมมาจากที่ไหน
    # ช่องที่เหลือปล่อยข้อความเดิมของ template ไว้ เป็นที่ว่างให้บัญชีกรอกเพิ่มเองได้
    for slot, branch in enumerate(books):
        cell = worksheet.cell(row=2, column=EXPORT_DOC_OIL_FIRST_COL + slot * 3)
        cell.value = branch

    for i, team in enumerate(teams[:EXPORT_DOC_OIL_MAX_ROWS]):
        row = EXPORT_DOC_OIL_FIRST_ROW + i
        worksheet.cell(row=row, column=2).value = team
        for slot, branch in enumerate(books):
            litre, amount = total.get((team, branch), (Decimal(0), Decimal(0)))
            col = EXPORT_DOC_OIL_FIRST_COL + slot * 3
            if not litre:
                # เว้นว่างไว้ ไม่ใส่ 0 เพราะ 0 อ่านเหมือน "เติมแล้วแต่ไม่เสียเงิน"
                for offset in range(3):
                    worksheet.cell(row=row, column=col + offset).value = None
                continue
            worksheet.cell(row=row, column=col).value = float(litre)
            worksheet.cell(row=row, column=col + 1).value = float(
                (amount / litre).quantize(Decimal('0.000001')))
            worksheet.cell(row=row, column=col + 2).value = float(amount)
            worksheet.cell(row=row, column=col).number_format = '#,##0.00'
            worksheet.cell(row=row, column=col + 1).number_format = '0.00'
            worksheet.cell(row=row, column=col + 2).number_format = '#,##0.00'


def _exportDocumentHoistNoTeam(workbook):
    """ดันกลุ่ม "ไม่ระบุทีม" ขึ้นเป็นบล็อกแรกของ sheet สรุปจ่ายรถร่วม (ปะหน้าไล่ตามลำดับนี้เอง)

    sheet นั้นเรียงบล็อกด้วยคอลัมน์ช่วย U = AL*10000000 + T*1000 + ลำดับกลุ่ม
      AL = กลุ่มจ่าย (ปกติ = 1, ร้อยเกาะ = 2)
      T  = MATCH(ชื่อทีม, บันทึกรายเที่ยว!F) คือเลขแถวแรกที่ทีมนั้นโผล่ใน sheet ดิบ
    บังคับให้ทีม "ไม่ระบุทีม" ใช้ T = 0 คีย์จึงต่ำสุดในกลุ่มจ่ายของตัวเอง แล้วขึ้นก่อนทุกทีม

    แก้ตอน export ไม่ได้แก้ลงไฟล์ template ที่เก็บไว้ ไฟล์นั้นจะได้เหมือนที่ฝ่ายบัญชีใช้เป๊ะ
    เวลาเขาส่ง v12 มาก็วางทับได้เลย
    """
    worksheet = workbook['สรุปจ่ายรถร่วม']
    for row in range(5, 405):
        seq = row - 4
        worksheet.cell(row=row, column=21).value = (
            '=IF($Q{r}="","",$AL{r}*10000000+IF($S{r}="{no_team}",0,$T{r})*1000+{seq})'
            .format(r=row, no_team=EXPORT_DOC_NO_TEAM, seq=seq)
        )


# ---------- ความคืบหน้าของการสร้างไฟล์ ----------
# ปุ่มดาวน์โหลดเป็นลิงก์ธรรมดา หน้าเว็บจึงไม่มีทางรู้ว่า server ทำถึงไหนแล้ว
# ให้ view เขียนความคืบหน้าลงไฟล์เล็ก ๆ ตาม token ที่ js แนบมากับ query string (?dl=)
# แล้วหน้าเว็บ poll อ่านผ่าน endpoint แยก (exportDocumentProgress)
#
# ที่เก็บเป็นไฟล์แทน cache เพราะโปรเจกต์นี้ไม่ได้ตั้ง CACHES จึงเป็น LocMemCache
# ซึ่งแยกกันคนละ process ถ้า production รันหลาย worker คำขอ poll อาจไปตกคนละ process
# กับตัวที่กำลังสร้างไฟล์ แล้วอ่านไม่เจอตลอด ส่วนไฟล์ใน temp ใช้ร่วมกันได้ทุก process บนเครื่องเดียวกัน
EXPORT_DOC_PROGRESS_DIR = os.path.join(tempfile.gettempdir(), 'weightapp_export_progress')

# ไฟล์ที่เก่ากว่านี้ถือว่าค้าง (ผู้ใช้ปิดแท็บกลางคัน) เก็บกวาดทิ้งตอนเริ่ม export รอบใหม่
EXPORT_DOC_PROGRESS_MAX_AGE = 1800

# token มาจาก js ต้องกรองก่อนเอาไปต่อเป็นชื่อไฟล์ ไม่งั้นใส่ ../ มาแล้วเขียนทับไฟล์อื่นได้
EXPORT_DOC_PROGRESS_TOKEN_RE = re.compile(r'^[A-Za-z0-9_-]{1,64}$')


def _exportProgressPath(token):
    """path ของไฟล์ความคืบหน้า คืน None ถ้า token ไม่ผ่านการกรอง

    token มาจาก query string : กรองตัวอักษรแล้ว ยังเช็คซ้ำว่า path จริงอยู่ใต้โฟลเดอร์นี้
    (แบบที่ CodeQL รู้จัก) กัน ../ หรือ path แปลก ๆ ที่หลุดการกรองไปเขียนไฟล์อื่น
    """
    if not token or not EXPORT_DOC_PROGRESS_TOKEN_RE.match(token):
        return None
    base = os.path.realpath(EXPORT_DOC_PROGRESS_DIR)
    path = os.path.realpath(os.path.join(base, '%s.json' % token))
    if not path.startswith(base + os.sep):
        return None
    return path


def _exportProgressSet(request, percent, label, done=False):
    """บันทึกว่าตอนนี้ทำถึงไหนแล้ว

    ห้ามให้ขั้นตอนนี้ทำให้ export ล้มเด็ดขาด เขียนไม่ได้ก็แค่ไม่มี % ให้ดู
    ไฟล์ยังต้องโหลดได้ตามปกติ จึงกลืน exception ทั้งหมดไว้ตรงนี้
    """
    path = _exportProgressPath(request.GET.get('dl'))
    if path is None:
        return
    try:
        os.makedirs(EXPORT_DOC_PROGRESS_DIR, exist_ok=True)
        # เขียนลงไฟล์ชั่วคราวก่อนแล้วค่อย replace ทับ เพราะ replace เป็น atomic
        # ถ้าเขียนทับตรง ๆ ฝั่ง poll มีจังหวะอ่านเจอไฟล์ที่เขียนค้างครึ่งทาง
        # แล้ว json.loads พัง กลายเป็น percent = None แถบจะกระตุกเป็นระยะ
        tmp = path + '.tmp'
        with open(tmp, 'w', encoding='utf-8') as f:
            f.write(json.dumps({'percent': percent, 'label': label, 'done': done},
                               ensure_ascii=False))
        os.replace(tmp, path)
    except OSError:
        pass


def _exportProgressSweep():
    """ลบไฟล์ความคืบหน้าที่ค้างไว้ กันไฟล์กองในโฟลเดอร์ temp

    เรียกตอนเริ่ม export รอบใหม่ ซึ่งนาน ๆ ครั้ง ไม่ต้องมี cron แยก
    """
    try:
        now = time.time()
        for name in os.listdir(EXPORT_DOC_PROGRESS_DIR):
            path = os.path.join(EXPORT_DOC_PROGRESS_DIR, name)
            if now - os.path.getmtime(path) > EXPORT_DOC_PROGRESS_MAX_AGE:
                os.remove(path)
    except OSError:
        pass


@login_required(login_url='login')
def exportDocumentProgress(request):
    """ให้หน้าเว็บถามว่าไฟล์สร้างถึงไหนแล้ว

    percent = None แปลว่า "ยังไม่รู้" ซึ่งเกิดได้ 2 กรณี คือยังไม่เริ่มเขียน
    กับเขียนอยู่คนละเครื่อง (กรณีมีหลาย server) หน้าเว็บต้องไม่ตีความว่าเสร็จแล้ว
    ให้หมุนรอต่อไปจนกว่า cookie จะกลับมา
    """
    path = _exportProgressPath(request.GET.get('dl'))
    if path is None or not os.path.exists(path):
        return JsonResponse({'percent': None})
    try:
        with open(path, encoding='utf-8') as f:
            return JsonResponse(json.loads(f.read()))
    except (OSError, ValueError):
        return JsonResponse({'percent': None})


EXPORT_DOC_DOWNLOAD_COOKIE = 'exportDownloadDone'


def _exportDocumentMarkDownloadDone(request, response):
    """ส่ง cookie บอกฝั่งหน้าเว็บว่าไฟล์พร้อมแล้ว

    การกดลิงก์ดาวน์โหลดไม่ทำให้หน้าเปลี่ยน หน้าเว็บเลยไม่มีทางรู้เองว่าเสร็จเมื่อไหร่
    js แนบ token มากับ query string (ใช้ถามความคืบหน้า) แล้วเราตอบกลับด้วย cookie
    js ล้าง cookie ก่อนกดทุกครั้ง แล้วคอยดูว่ามันกลับมาเมื่อไหร่ เพื่อหยุดวงกลมหมุนตอนไฟล์เริ่มโหลดจริง
    ค่าใน cookie เป็นค่าคงที่ ไม่เอา token จาก query string ใส่ลงไปตรง ๆ (CodeQL : cookie injection)
    """
    if request.GET.get('dl'):
        response.set_cookie(EXPORT_DOC_DOWNLOAD_COOKIE, '1', max_age=300, samesite='Lax')
    return response


def _exportDocumentThaiMonth(month_str):
    # '2026-07' -> 'กรกฎาคม 2569' ตามที่ไฟล์ template ใช้ในช่อง B3
    try:
        y, m = month_str.split('-')
        return '%s %s' % (EXPORT_DOC_THAI_MONTHS[int(m) - 1], int(y) + 543)
    except (ValueError, TypeError, IndexError):
        return month_str


EXPORT_DOC_THAI_MONTHS_SHORT = ['ม.ค.', 'ก.พ.', 'มี.ค.', 'เม.ย.', 'พ.ค.', 'มิ.ย.',
                                'ก.ค.', 'ส.ค.', 'ก.ย.', 'ต.ค.', 'พ.ย.', 'ธ.ค.']


def _thaiDate(value):
    """วันที่แบบไทยเต็ม เช่น '23 สิงหาคม 2569'"""
    if value is None:
        return '-'
    return '%s %s %s' % (value.day, EXPORT_DOC_THAI_MONTHS[value.month - 1], value.year + 543)


def _thaiShortDate(value):
    """วันที่แบบไทยสั้น เช่น '15/06/2569' ใช้ในช่องตารางที่แคบ ค่าว่างคืน None"""
    if value is None:
        return None
    return '%02d/%02d/%d' % (value.day, value.month, value.year + 543)


def _ifrSortTeams(teams):
    """เรียงแถวทีมสำหรับแสดงผล : ทีมเดียวกันอยู่ติดกัน แล้วเรียงตามช่วงแบก นน. น้อยไปมาก

    ลำดับเดียวกับตารางทีมในหน้า create/edit (แถวทุกทีม/ทีมที่เหลือขึ้นก่อน)
    ติด contract_date_th (วันทำสัญญาแบบไทย) ไว้กับแต่ละแถวให้ template ใช้ได้เลย
    """
    def key(t):
        band = t.weight_carried
        return (t.team_id is not None, t.team_id or '',
                band.min_weight if band else Decimal('Infinity'),
                band.max_weight if band else Decimal('Infinity'),
                t.id)

    rows = sorted(teams, key=key)
    for t in rows:
        t.contract_date_th = _thaiShortDate(t.contract_date)
    return rows


def _ifrVersionLabel(version):
    """ชื่อที่แสดงบนจอแทนคำว่า "เวอร์ชัน" ให้คนไทยอ่านเข้าใจ

    เลขในฐานข้อมูล (version) เริ่มที่ 1 = ครั้งที่สร้างเส้นทาง ซึ่งยังไม่ได้ปรับอะไร
    บนจอจึงเรียกอันแรกว่า "ราคาเริ่มต้น" แล้วนับการปรับจริงตั้งแต่อันที่ 2 เป็นครั้งที่ 1
    ผลคือ 14 รายการ = สร้าง 1 + ปรับ 13 ครั้ง ซึ่งตรงกับที่คนใช้งานเข้าใจ
    """
    if version is None:
        return '-'
    if version <= 1:
        return 'ราคาเริ่มต้น'
    return 'ปรับครั้งที่ %s' % (version - 1)


def _ifrEffectiveLabel(effective_date):
    """ข้อความ "เริ่มใช้เมื่อไหร่" ของใบอัตรา 1 ใบ

    เวอร์ชันแรกใช้ค่าพิเศษ 2000-01-01 ที่แปลว่า "ครอบคลุมทุกเดือนย้อนหลัง"
    ถ้าแสดงเป็นวันที่จริงจะทำให้เข้าใจผิดว่าเริ่มใช้ปี 2543
    """
    if effective_date == INTERNATIONAL_FREIGHT_RATE_FIRST_DATE:
        return 'ตั้งแต่เริ่มระบบ'
    return _thaiDate(effective_date)


# เคส 2 เอาเฉพาะตาชั่งประเภทที่ 1 (ตาชั่งขาย) ตาชั่งประเภทอื่นของเหมืองไม่เกี่ยวกับการส่งออก
EXPORT_DOC_OTHER_PORT_WEIGHT_TYPE_ID = 1

# หน้างาน (base_site) ที่ไม่ใช่การขนไปขาย จึงไม่ต้องคิดค่าขนส่งส่งออกในหน้านี้
#   200PL = ใช้ภายใน   300PL = อนุเคราะห์
# ตัดด้วยรหัส ไม่ใช่ชื่อ เพราะชื่อแก้ในหน้า admin ได้ตลอด
EXPORT_DOC_EXCLUDED_SITE_IDS = ('200PL', '300PL')

# ชนิดสินค้าที่ไม่ใช่แร่/หิน : ตาชั่งชุดเดียวกันชั่งของอย่างอื่นด้วย ไม่ใช่เที่ยวขนหินที่ต้องคิดค่าขนส่งส่งออก
#   น้ำมัน : 45ST = น้ำมัน   46ST = น้ำมันปาล์ม
#   ปุ๋ย   : 001S = ปุ๋ย   71ST = ปุ๋ยน้ำ bulk   40ST/41ST/42ST/43ST = ปุ๋ยโดโลไมท์ 80/150/300/325 เมช
#   อื่น ๆ : 61ST = แอมโมเนียมไนเตรต   44ST = เศษเหล็ก   47ST = บริการชั่งน้ำหนัก
#   ขี้แร่ (37ST) ยังนับอยู่ ตามที่ตกลง
# ตัดด้วยรหัสเป็นหลัก แต่ดูชื่อด้วย เพราะมีใบเก่าที่ใส่แต่ชื่อไว้โดยไม่ได้ผูกรหัส (stone_type_id ว่าง)
# รวมถึงชื่อที่สะกดผิด เช่น "นำมัน"
# ใบที่ไม่ได้ระบุชนิดเลย ยังนับอยู่ (บอกไม่ได้ว่าเป็นอะไร ตัดทิ้งอาจทำเที่ยวหินจริงหาย)
# แร่ (แอนไฮไดรต์ / ยิปซั่ม / แร่ก้อน) ยังนับ เพราะเป็นสินค้าส่งออกตามชื่อคอลัมน์ "ชนิดแร่/หิน"
EXPORT_DOC_EXCLUDED_STONE_IDS = ('45ST', '46ST',
                                 '001S', '71ST', '40ST', '41ST', '42ST', '43ST',
                                 '61ST', '44ST', '47ST')
EXPORT_DOC_EXCLUDED_STONE_NAMES = ('น้ำมัน', 'น้ำมันปาล์ม', 'นำมัน',
                                   'ปุ๋ย', 'ปุ๋ยน้ำ bulk', 'ปุ๋ยโดโลไมท์ 80 เมช', 'ปุ๋ยโดโลไมท์ 150 เมช',
                                   'ปุ๋ยโดโลไมท์ 300 เมช', 'ปุ๋ยโดโลไมท์ 325 เมช',
                                   'แอมโมเนียมไนเตรต', 'เศษเหล็ก', 'บริการชั่งน้ำหนัก')


def _exportDocumentExcludedStoneQ():
    """ใบที่ต้องตัดออกเพราะไม่ใช่สินค้าแร่/หิน (ใช้กับ .exclude)"""
    return (Q(stone_type_id__in=EXPORT_DOC_EXCLUDED_STONE_IDS)
            | Q(stone_type_name__in=EXPORT_DOC_EXCLUDED_STONE_NAMES))

# เคส = เที่ยวนี้ "ไปลงท่าเรือไหน" ดูจากปลายทาง (ใช้เป็นป้ายและตัวกรอง)
EXPORT_DOC_CASE_OWN_PORT = '1'     # ลงท่าเรือของบริษัท
EXPORT_DOC_CASE_OTHER_PORT = '2'   # ลงท่าเรือบริษัทอื่น
EXPORT_DOC_CASE_LABELS = {
    EXPORT_DOC_CASE_OWN_PORT: 'ลงท่าเรือของบริษัท',
    EXPORT_DOC_CASE_OTHER_PORT: 'ลงท่าเรือบริษัทอื่น',
}

# ชั่งที่ไหน = ใบนี้ออกจากตาชั่งฝั่งไหนของเที่ยว (ใช้สลับต้นทาง/ปลายทาง และเลือกช่องน้ำหนัก)
# แยกจากเคส เพราะเที่ยวลงท่าเรือเราที่เกิดก่อนท่าเรือเปิดใช้ตาชั่ง มีแต่ใบที่ชั่งที่เหมือง
EXPORT_DOC_WEIGHED_AT_PORT = 'port'   # ชั่งที่ท่าเรือเรา : bws = ปลายทาง, customer = ต้นทาง
EXPORT_DOC_WEIGHED_AT_MINE = 'mine'   # ชั่งที่เหมืองเรา  : bws = ต้นทาง, customer = ปลายทาง


# แหล่งใบชั่ง (?source=) : เที่ยวไปท่าเรือเรามีใบชั่ง 2 ใบ (ใบเหมือง + ใบท่าเรือ) จะนับจากใบไหน
# มีผลแค่เที่ยวที่ปลายทางเป็นท่าเรือเรา เที่ยวไปท่าเรือบริษัทอื่นมีใบเหมืองใบเดียว ใช้ใบเหมืองทุกแบบ
# ท่าเรือ -> ท่าเรือ ตัดทุกแบบ · ดูกติกาเต็มที่ _exportDocumentDuplicateTicketsQ
# มีให้เลือกเพราะบางทีท่าเรือออกใบไม่สำเร็จ (ใบไม่เข้าระบบ) หรือตาชั่งท่าเรือเชื่อไม่ได้
EXPORT_DOC_SOURCE_DEDUP = 'dedup'   # 1. เที่ยวตัดใบซ้ำ : แบบเดิม (ค่าเริ่มต้น)
EXPORT_DOC_SOURCE_MINE = 'mine'     # 2. เหมืองต้นทาง : นับใบเหมือง ตัดใบท่าเรือ
EXPORT_DOC_SOURCE_PORT = 'port'     # 3. แค่ท่าเรือ   : นับใบท่าเรือ ตัดใบเหมืองทุกใบ
EXPORT_DOC_SOURCE_LABELS = {
    EXPORT_DOC_SOURCE_DEDUP: 'เที่ยวตัดใบซ้ำ',
    EXPORT_DOC_SOURCE_MINE: 'เหมืองต้นทาง',
    EXPORT_DOC_SOURCE_PORT: 'แค่ท่าเรือ',
}
EXPORT_DOC_SOURCE_OPTIONS = (EXPORT_DOC_SOURCE_DEDUP, EXPORT_DOC_SOURCE_MINE, EXPORT_DOC_SOURCE_PORT)


def _exportDocumentSourceNote(filters):
    """ชื่อแหล่งใบชั่งที่ต้องบอกไว้ในไฟล์ Excel คืน '' ถ้าเป็นแบบเดิม (ไฟล์แบบเดิมหน้าตาไม่เปลี่ยน)
    เปิดไฟล์ทีหลังจะได้รู้ว่าออกจากแหล่งไหน ตัวเลขของแต่ละแหล่งไม่เท่ากัน"""
    source = filters.get('selected_source') or EXPORT_DOC_SOURCE_DEDUP
    return '' if source == EXPORT_DOC_SOURCE_DEDUP else EXPORT_DOC_SOURCE_LABELS[source]


def _exportDocumentSourceFilePart(filters):
    """ท้ายชื่อไฟล์ Excel บอกแหล่งใบชั่ง แบบเดิมไม่ต่อท้าย (ชื่อไฟล์เดิมไม่เปลี่ยน)"""
    note = _exportDocumentSourceNote(filters)
    return ' แหล่ง%s' % note if note else ''


def _exportDocumentSourceOf(params):
    """แหล่งใบชั่งที่เลือกใน query string ค่าว่าง / ค่าแปลก = แบบเดิม (ลิงก์เก่าที่ bookmark ไว้ได้ผลเหมือนเดิม)"""
    source = (params.get('source') or '') if params is not None else ''
    return source if source in EXPORT_DOC_SOURCE_OPTIONS else EXPORT_DOC_SOURCE_DEDUP


def _exportDocumentWeighedAt(bws_id, own_port_bws):
    """ใบนี้ชั่งที่ท่าเรือเรา หรือชั่งที่เหมือง ดูจากบริษัทเจ้าของตาชั่ง (biz = ขายหินส่งออก)"""
    return EXPORT_DOC_WEIGHED_AT_PORT if bws_id in own_port_bws else EXPORT_DOC_WEIGHED_AT_MINE


def _exportDocumentCaseOf(bws_id, customer_id, own_port_bws, own_port_customers):
    """เที่ยวนี้ลงท่าเรือไหน ดูจากปลายทาง ไม่ใช่ดูจากตาชั่งที่ออกใบ

    - ใบที่ชั่งที่ท่าเรือเรา : ปลายทางคือตาชั่งเอง = ลงท่าเรือเราแน่นอน
    - ใบที่ชั่งที่เหมือง     : ปลายทางคือ customer ถ้า customer เป็นท่าเรือเรา = ลงท่าเรือเรา
    ใบเหมืองที่ไปท่าเรือเราและเหลือรอดมาถึงตรงนี้ คือเที่ยวก่อนท่าเรือเปิดใช้ตาชั่ง
    หรือเลือกแหล่งใบชั่งเป็นเหมืองต้นทาง (ดู _exportDocumentDuplicateTicketsQ)
    """
    if bws_id in own_port_bws or customer_id in own_port_customers:
        return EXPORT_DOC_CASE_OWN_PORT
    return EXPORT_DOC_CASE_OTHER_PORT


def _exportDocumentApplyCaseFilter(qs, selected_case, own_port_bws, own_port_customers):
    # กติกาเดียวกับ _exportDocumentCaseOf แต่เขียนเป็นเงื่อนไข query
    own_port = Q(bws_id__in=own_port_bws) | Q(customer_id__in=list(own_port_customers))
    if selected_case == EXPORT_DOC_CASE_OWN_PORT:
        return qs.filter(own_port)
    if selected_case == EXPORT_DOC_CASE_OTHER_PORT:
        return qs.exclude(own_port)
    return qs


def _exportDocumentOwnPortCustomers():
    """{รหัสลูกค้าที่เป็นท่าเรือเรา : วันเปิดใช้ตาชั่งของท่าเรือนั้น}

    ท่าเรือเรา = บริษัทที่ biz เป็นขายหินส่งออก รหัสลูกค้าของท่าเรือหาจากตาราง map
    (แถวที่ base_company เป็นท่าเรือเรา) ตอนนี้คือ 06-V-013 สุราษฎร์ กับ 06-V-018 กระบี่

    วันเปิดใช้ = วันที่ของใบชั่งใบแรกสุดที่ตาชั่งของท่าเรือนั้นเคยออก หาเองจากข้อมูล ไม่ hardcode
    ท่าเรือที่ยังไม่เคยออกใบเลยได้ None = ยังไม่เปิดใช้ ใบเหมืองที่ไปท่าเรือนั้นจะถูกเก็บไว้ทั้งหมด

    วันเปิดใช้เปลี่ยนแค่ตอนมีท่าเรือใหม่ แต่ MIN(date) ต้องกวาดใบของตาชั่งนั้นทั้งหมด จึง cache ไว้
    """
    cached = cache.get(EXPORT_DOC_OWN_PORT_CUSTOMERS_CACHE_KEY)
    if cached is not None:
        return cached

    port_rows = list(BaseCompanyMapBaseCustomer.objects
                     .filter(base_company__biz_id=EXPORT_DOC_OWN_PORT_BIZ_ID)
                     .values_list('id', 'base_customer_id', 'base_company_id'))
    company_by_customer = {customer_id: company_id
                           for _, customer_id, company_id in port_rows if customer_id}
    # ท่าเรือเราที่มีรหัสลูกค้าสำรอง ก็ต้องนับรหัสสำรองเป็นท่าเรือเราด้วย
    company_by_row = {row_id: company_id for row_id, _, company_id in port_rows}
    for customer_id, row_id in _baseCompanyMapCustomerAliases().items():
        if row_id in company_by_row:
            company_by_customer.setdefault(customer_id, company_by_row[row_id])

    go_live_by_company = {}
    for company_id in set(company_by_customer.values()):
        station_ids = list(BaseWeightStation.objects.filter(company_id=company_id)
                           .values_list('id', flat=True))
        go_live_by_company[company_id] = (
            Weight.objects.filter(bws_id__in=station_ids)
            .aggregate(first=Min('date'))['first'] if station_ids else None)

    result = {customer_id: go_live_by_company.get(company_id)
              for customer_id, company_id in company_by_customer.items()}
    cache.set(EXPORT_DOC_OWN_PORT_CUSTOMERS_CACHE_KEY, result, 60 * 60)
    return result


def _exportDocumentMineCustomersWithScale(other_bws):
    """รหัสลูกค้า (ฝั่งเหมืองต้นทาง ที่ท่าเรือใส่เป็น customer ในใบท่าเรือ) ของเหมืองที่มีตาชั่งในระบบเรา

    ใช้กับแหล่งใบชั่ง "เหมืองต้นทาง" : ตัดใบท่าเรือได้เฉพาะเที่ยวที่เหมืองต้นทางออกใบของตัวเองด้วย
    ต้นทางที่ไม่มีตาชั่งในระบบ (เช่น เหมืองบริษัทอื่น) มีแต่ใบท่าเรือ ถ้าตัดทิ้งเที่ยวจะหายไปเลย
    แปลงบริษัท -> รหัสลูกค้าผ่านตาราง map และรหัสลูกค้าสำรองของแถว map ด้วย
    """
    company_ids = set(BaseWeightStation.objects.filter(id__in=other_bws)
                      .values_list('company_id', flat=True))
    rows = list(BaseCompanyMapBaseCustomer.objects
                .filter(base_company_id__in=company_ids)
                .values_list('id', 'base_customer_id'))
    customers = {customer_id for _, customer_id in rows if customer_id}
    row_ids = {row_id for row_id, _ in rows}
    customers.update(customer_id for customer_id, row_id in _baseCompanyMapCustomerAliases().items()
                     if row_id in row_ids)
    return customers


def _exportDocumentMineTicketPorts():
    """ท่าเรือเราที่ติ๊ก "ยึดใบเหมือง" ไว้ในตาราง map คืน {รหัสลูกค้าของท่าเรือ (รวมรหัสสำรอง): [ตาชั่งของท่าเรือนั้น]}

    ไม่ cache : ติ๊ก / เอาติ๊กออกในหน้าจัดการต้นทาง / ปลายทางแล้วต้องมีผลทันที (แถวท่าเรือมีไม่กี่แถว query เบา)
    """
    rows = list(BaseCompanyMapBaseCustomer.objects
                .filter(use_mine_ticket=True, base_company__biz_id=EXPORT_DOC_OWN_PORT_BIZ_ID)
                .values_list('id', 'base_customer_id', 'base_company_id'))
    if not rows:
        return {}
    station_ids = {}
    for station_id, company_id in (BaseWeightStation.objects
                                   .filter(company_id__in={company_id for _, _, company_id in rows})
                                   .values_list('id', 'company_id')):
        station_ids.setdefault(company_id, []).append(station_id)
    result = {}
    company_by_row = {row_id: company_id for row_id, _, company_id in rows}
    for row_id, customer_id, company_id in rows:
        if customer_id:
            result[customer_id] = sorted(station_ids.get(company_id, []))
    for customer_id, row_id in _baseCompanyMapCustomerAliases().items():
        if row_id in company_by_row:
            result.setdefault(customer_id, sorted(station_ids.get(company_by_row[row_id], [])))
    return result


def _exportDocumentDuplicateTicketsQ(own_port_bws, own_port_customers,
                                     source=EXPORT_DOC_SOURCE_DEDUP, mine_customers_with_scale=(),
                                     mine_ticket_ports=None):
    """เงื่อนไขของใบที่ต้องตัดออกจากหน้านี้ คืน None ถ้าไม่มีอะไรต้องตัด

    ทุกแหล่ง : ใบท่าเรือที่ customer เป็นท่าเรือเราด้วย = ท่าเรือ -> ท่าเรือ
       เป็นการขนภายในท่าเรือ (กองสต็อก -> เรือ) ไม่ใช่เที่ยวจากเหมือง

    เที่ยวไปท่าเรือเรามี 2 ใบ (ใบเหมือง + ใบท่าเรือ) ต้องนับใบเดียว ไม่งั้นเที่ยวเดียวถูกจ่ายเงินสองครั้ง
    นับใบไหนขึ้นกับแหล่งใบชั่ง (source) :
    - เที่ยวตัดใบซ้ำ (dedup) : ตัดใบเหมืองตั้งแต่วันที่ท่าเรือนั้นเปิดใช้ตาชั่ง นับใบท่าเรือแทน
      เพราะใบท่าเรือมีน้ำหนักครบทั้งสองฝั่ง ก่อนวันเปิดใช้ ท่าเรือยังไม่มีใบ ใบเหมืองคือหลักฐานเดียว จึงเก็บไว้
    - เหมืองต้นทาง (mine) : เก็บใบเหมืองทุกใบ ตัดใบท่าเรือของเที่ยวที่เหมืองต้นทางมีตาชั่งในระบบ
      (mine_customers_with_scale ดู _exportDocumentMineCustomersWithScale) ใช้ตอนท่าเรือออกใบไม่สำเร็จ
      ใบเลยไม่เข้าระบบ หรือตาชั่งท่าเรือเชื่อไม่ได้
    - แค่ท่าเรือ (port) : ตัดใบเหมืองที่ไปท่าเรือเราทุกใบ ไม่ดูวันเปิดใช้ เที่ยวที่ท่าเรือไม่มีใบจะไม่ขึ้นเลย

    mine_ticket_ports (ดู _exportDocumentMineTicketPorts) ใช้กับเที่ยวตัดใบซ้ำเท่านั้น :
    ท่าเรือที่ติ๊ก "ยึดใบเหมือง" ทำตัวแบบเหมืองต้นทางเฉพาะท่าเรือนั้น คือไม่ตัดใบเหมืองที่ไปท่าเรือนั้น
    แต่ตัดใบของตาชั่งท่าเรือนั้นที่ต้นทางเป็นเหมืองที่มีตาชั่งในระบบ ท่าเรืออื่นยังใช้กติกาเดิม
    """
    customers = list(own_port_customers)
    if not customers:
        return None
    if source == EXPORT_DOC_SOURCE_PORT:
        # ครอบท่าเรือ -> ท่าเรือ ไปด้วย (customer เป็นท่าเรือเรา ไม่ว่าชั่งที่ไหน)
        return Q(customer_id__in=customers)
    duplicate = Q(bws_id__in=own_port_bws, customer_id__in=customers)
    if source == EXPORT_DOC_SOURCE_MINE:
        if mine_customers_with_scale:
            duplicate |= Q(bws_id__in=own_port_bws, customer_id__in=list(mine_customers_with_scale))
        return duplicate
    mine_ticket_ports = mine_ticket_ports or {}
    for customer_id, go_live in own_port_customers.items():
        if go_live is not None and customer_id not in mine_ticket_ports:
            duplicate |= Q(customer_id=customer_id, date__gte=go_live)
    port_stations = sorted({b for stations in mine_ticket_ports.values() for b in stations})
    if port_stations and mine_customers_with_scale:
        duplicate |= Q(bws_id__in=port_stations, customer_id__in=list(mine_customers_with_scale))
    return duplicate


def _exportDocumentOwnPortBwsIds():
    # คืน bws ของท่าเรือตัวเอง อ่านจาก biz ของบริษัทเจ้าของตาชั่ง ไม่ hardcode รหัสตาชั่ง
    return list(BaseWeightStation.objects
                .filter(company__biz_id=EXPORT_DOC_OWN_PORT_BIZ_ID)
                .values_list('id', flat=True))


# เคยตัดลูกค้ารหัส 77- ทิ้งทั้งหมด โดยเข้าใจว่าเป็น "ฝากขาย" ที่มีรหัสคู่แฝด 06- อยู่แล้ว
# ยกเลิกแล้ว (2026-09-22) : 77-V-007 สุราษฎร์พอร์ท แอนด์ เทอร์มินอล เป็นท่าเรือปลายทางจริง
# เหมืองกงตาก ทุ่งใหญ่ กงตาก 3 และ 39 ศิลาทอง (ตั้งแต่ ธ.ค. 2025) ส่งหินไปโดยใช้รหัสนี้
# ลูกค้า 77- ที่เป็นการขายในประเทศยังไม่เข้ามา เพราะเคส 2 ต้องเป็นปลายทางที่มีในตารางราคาอยู่แล้ว


def _exportDocumentExportCustomerIds():
    """รหัสลูกค้าที่ถือว่าเป็น "ปลายทางส่งออก"

    เกณฑ์คือแถว map ของลูกค้ารายนั้นติ๊ก "ใช้เป็นปลายทางส่งออก" ไว้หรือเปล่า
    รหัสลูกค้าสำรองใช้ธงของแถวแม่ ไม่มีธงของตัวเอง

    เดิมใช้ปลายทางที่มีในตารางอัตราค่าขนส่งเป็นตัวกำหนด ทำให้เที่ยวที่ยังไม่ได้ทำใบราคา
    หายไปจากหน้านี้ทั้งก้อนโดยไม่มีใครรู้ เปลี่ยนมาใช้ธงแทน เที่ยวจะขึ้นทันทีที่ติ๊ก
    แล้วเส้นทางที่ยังไม่มีใบราคาจะไปโผล่ในแถบเตือน "ยังไม่มีสัญญา" ของหน้านี้แทน

    ยังต้องมีตัวกรองนี้อยู่ เพราะตาชั่งขายของเหมืองออกใบให้ลูกค้าในประเทศด้วย
    ถ้าไม่กรองเลย การขายในประเทศ ~90,000 เที่ยวจะทะลักเข้ามาปนกับเที่ยวส่งออก
    """
    row_ids = set(BaseCompanyMapBaseCustomer.objects
                  .filter(is_export_destination=True)
                  .values_list('id', flat=True))
    customers = set(BaseCompanyMapBaseCustomer.objects
                    .filter(id__in=row_ids)
                    .exclude(base_customer__isnull=True)
                    .values_list('base_customer_id', flat=True))
    customers.update(customer_id for customer_id, map_row_id
                     in _baseCompanyMapCustomerAliases().items() if map_row_id in row_ids)
    return customers


def _exportDocumentUnflaggedDestinations(other_bws, export_customers, selected_month=None):
    """ลูกค้าที่มีเที่ยววิ่งออกจากเหมือง แต่แถว map ยังไม่ได้ติ๊กว่าเป็นปลายทางส่งออก

    เพิ่มท่าเรือใหม่แล้วลืมติ๊ก = เที่ยวหายทั้งก้อนโดยไม่มีอะไรบอก เคยเกิดมาแล้วตอนที่
    ขอบเขตยังผูกกับใบราคา จึงต้องมีตัวนับให้เห็นบนหน้าเว็บ

    ดูเฉพาะลูกค้าที่มีแถว map แล้ว (ตั้งใจผูกไว้แล้วแต่ไม่ได้ติ๊ก) ไม่กวาดลูกค้าในประเทศ
    ที่ไม่เคยผูก map มาด้วย ไม่งั้นจะขึ้นเป็นร้อยรายจนไม่มีใครอ่าน

    คืน [{'name':..., 'customer_id':..., 'trips': n}, ...] เรียงจากเที่ยวมากไปน้อย
    """
    mapped = {}
    for row in BaseCompanyMapBaseCustomer.objects.exclude(base_customer__isnull=True):
        mapped[row.base_customer_id] = row
    alias_rows = {r.base_customer_id: r.map_row
                  for r in BaseCompanyMapCustomerAlias.objects.select_related('map_row')}
    mapped.update(alias_rows)

    candidates = [customer_id for customer_id in mapped if customer_id not in export_customers]
    if not candidates:
        return []

    # นับจากตาราง weight ตรง ๆ ไม่ใช่จาก base_qs เพราะ base_qs กรองปลายทางที่ติ๊กแล้วออกไปก่อน
    # เที่ยวของลูกค้าที่ยังไม่ติ๊กจึงไม่มีทางอยู่ใน base_qs เลย
    names = _baseCompanyMapDisplayNameById()
    trips = (Weight.objects.filter(_exportDocumentCarryQ(), bws_id__in=other_bws,
                                   customer_id__in=candidates, is_cancel=False)
             .exclude(_exportDocumentExcludedStoneQ()))
    if selected_month:
        try:
            year, month = selected_month.split('-')
            trips = trips.filter(date__year=int(year), date__month=int(month))
        except (ValueError, TypeError):
            pass
    rows = (trips.values('customer_id')
            .annotate(trips=Count('weight_id')).order_by('-trips'))
    return [{'customer_id': r['customer_id'],
             'name': names.get(mapped[r['customer_id']].id) or r['customer_id'],
             'trips': r['trips']}
            for r in rows]


def _baseCompanyMapCustomerAliases():
    """{รหัสลูกค้าสำรอง : id แถว map} ดู BaseCompanyMapCustomerAlias

    ทุกที่ที่แปลงรหัสลูกค้าเป็นแถว map ต้องดูตัวนี้ด้วย ไม่งั้นเที่ยวที่ใช้รหัสสำรอง
    จะหาชื่อ / ใบราคา / ตัวกรองต้นทางไม่เจอ
    """
    return dict(BaseCompanyMapCustomerAlias.objects.values_list('base_customer_id', 'map_row_id'))


def _baseCompanyMapRowName(row, customer_names, company_names):
    """ชื่อที่ใช้แสดงของแถว map 1 แถว เรียงลำดับที่มาตามนี้
        1. base_customer.customer_name
        2. ถ้าไม่มี  -> base_comp.name
        3. ถ้าไม่มีอีก -> name ที่ตั้งไว้ในตาราง map เอง
    1 แถว map = 1 ชื่อ เปลี่ยนแค่ที่มาของข้อความ จำนวนชื่อจึงเท่าเดิม
    """
    return (customer_names.get(row['base_customer_id'])
            or company_names.get(row['base_company_id'])
            or row['name'])


def _baseCompanyMapDisplayNameById():
    """{id ของแถว map : ชื่อที่ใช้แสดง} สำหรับที่ที่มี FK ชี้มาตรง ๆ อยู่แล้ว
    เช่นตารางอัตราค่าขนส่งที่เก็บ origin_id / destination_id"""
    return {r['id']: r['display'] for r in _baseCompanyMapRows()}


def _baseCompanyMapRows():
    """แถวในตาราง map พร้อมชื่อที่ resolve แล้ว ใช้ร่วมกันทุกที่ที่ต้องใช้ชื่อ"""
    rows = list(BaseCompanyMapBaseCustomer.objects
                .values('id', 'base_customer_id', 'base_company_id', 'name')
                .order_by('id'))
    customer_names = {cid: nm for cid, nm in
                      BaseCustomer.objects.values_list('customer_id', 'customer_name') if nm}
    company_names = {coid: nm for coid, nm in
                     BaseCompany.objects.values_list('id', 'name') if nm}
    for row in rows:
        row['display'] = _baseCompanyMapRowName(row, customer_names, company_names)
    return rows


# แท็บบริษัทที่เห็นข้อมูลของ "ทุกบริษัท" ไม่ใช่แค่ของตัวเอง
#   ROI = ร้อยเกาะ เป็นบริษัทรถขนส่ง วิ่งให้ทุกเหมืองในเครือ ไม่ได้มีเหมืองเป็นของตัวเอง
#   ALL = แท็บรวม ตอนนี้ยังไม่ได้ผูกกับ UserProfile ของใคร แต่กันไว้เผื่อเปิดใช้
# ใช้ร่วมกันทั้งตัวกรองตาชั่งในหน้า export และตารางราคาน้ำมันรายวัน
# กติกาเดียวกันต้องอยู่ที่เดียว ไม่งั้นแก้ที่หนึ่งแล้วลืมอีกที่
COMPANY_TAB_SEES_ALL = ('ROI', 'ALL')


def _exportDocumentOriginNames(company_code=None):
    """ชื่อต้นทางของแท็บบริษัท = ชื่อของแถว map ที่ผูกกับบริษัทนั้น (1 แถว 1 ชื่อ)

        base_company_map_base_customer.base_company_id == base_comp.id ของแท็บ
    แท็บร้อยเกาะ / ทั้งหมด (COMPANY_TAB_SEES_ALL) ไม่กรอง

    แถวที่ base_company_id เป็น NULL จับคู่กับแท็บไหนไม่ได้ จึงไม่ขึ้นในแท็บใดเลย
    ต้องไปผูก base_comp ให้แถวนั้นก่อนถึงจะเห็น (แท็บร้อยเกาะยังเห็นทุกแถว)
    """
    rows = [r for r in _baseCompanyMapRows() if r['display']]
    if company_code and company_code not in COMPANY_TAB_SEES_ALL:
        company_id = (BaseCompany.objects
                      .filter(code=company_code)
                      .values_list('id', flat=True)
                      .first())
        rows = [r for r in rows if r['base_company_id'] == company_id]
    return sorted({r['display'] for r in rows})


def _exportDocumentOriginFilter(origin_name, own_port_bws, other_bws):
    """เงื่อนไขกรอง "ต้นทาง" ที่ใช้ได้กับทั้งสองเคส

    ต้นทางของสองเคสมาจากคนละฟิลด์ แต่ชื่อมาจากตาราง map เดียวกัน
      เคส 1 ชั่งที่ท่าเรือเรา  -> ต้นทางคือ customer  จึงกรองด้วย customer_id
      เคส 2 ชั่งที่เหมืองเรา   -> ต้นทางคือ bws       จึงกรองด้วยบริษัทเจ้าของตาชั่ง
    คืน Q ที่รวมทั้งสองทางไว้แล้ว
    """
    # หาย้อนจาก "ชื่อที่แสดง" กลับไปเป็น id ด้วยกติกาเดียวกับตอนแสดงผล
    rows = [r for r in _baseCompanyMapRows() if r['display'] == origin_name]
    customer_ids = [r['base_customer_id'] for r in rows if r['base_customer_id']]
    row_ids = {r['id'] for r in rows}
    customer_ids += [customer_id for customer_id, row_id in _baseCompanyMapCustomerAliases().items()
                     if row_id in row_ids]
    company_ids = [r['base_company_id'] for r in rows if r['base_company_id']]

    condition = Q(pk__in=[])   # ไม่ตรงอะไรเลย ใช้เป็นตัวตั้งต้น
    if customer_ids:
        condition |= Q(bws_id__in=own_port_bws, customer_id__in=customer_ids)
    if company_ids:
        condition |= Q(bws_id__in=other_bws, bws__company_id__in=company_ids)
    return condition


def _exportDocumentTabOriginQ(company_code, own_port_bws, other_bws):
    """ขอบเขตของแท็บบริษัท คืน (Q, แท็บนี้ยังไม่มีขอบเขตให้ดูเลย)

    แท็บร้อยเกาะ / ทั้งหมด     : ทุกเที่ยว (Q() = ไม่กรอง)
    แท็บท่าเรือเรา (biz = 2)   : เที่ยวที่ "ชั่งที่" ตาชั่งของท่าเรือนั้น ทุกต้นทาง
                                 ไว้ให้คนที่ท่าเรือตรวจของที่เข้าท่า (ท่าเรือไม่ใช่ต้นทางของเที่ยวไหน
                                 ถ้ากรองด้วยต้นทางแท็บท่าเรือจะว่างเสมอ)
    แท็บเหมือง                 : เที่ยวที่ "ต้นทาง" เป็นของบริษัทนั้น (ทุกต้นทางของแท็บรวมกัน)
                                 ทั้งที่ชั่งออกจากเหมืองเอง และที่ไปชั่งที่ท่าเรือเรา = เที่ยวทั้งหมดของ "นาม" นั้น
                                 ถ้ากรองด้วยตาชั่ง เที่ยวที่ลงท่าเรือเราจะไปอยู่แท็บท่าเรือหมด
    เที่ยวที่เหมืองส่งลงท่าเรือเราจึงเห็นได้ทั้งแท็บเหมืองต้นทางและแท็บท่าเรือ (แท็บเป็นมุมมอง ไม่ได้นับซ้ำในรายงาน)
    """
    if company_code in COMPANY_TAB_SEES_ALL:
        return Q(), False
    port_bws = list(BaseWeightStation.objects
                    .filter(id__in=list(own_port_bws), company__code=company_code)
                    .values_list('id', flat=True))
    if port_bws:
        return Q(bws_id__in=port_bws), False
    origins = _exportDocumentOriginNames(company_code)
    condition = Q(pk__in=[])
    for name in origins:
        condition |= _exportDocumentOriginFilter(name, own_port_bws, other_bws)
    return condition, not origins


def _exportDocumentTabIsPort(company_code, own_port_bws):
    """แท็บนี้เป็นแท็บท่าเรือเราไหม (กติกาเดียวกับ _exportDocumentTabOriginQ)
    แท็บท่าเรือเห็นเฉพาะเที่ยวที่ชั่งที่ท่าเรือนั้น = เห็นเที่ยวของต้นทางไม่ครบ"""
    if not company_code or company_code in COMPANY_TAB_SEES_ALL:
        return False
    return BaseWeightStation.objects.filter(id__in=list(own_port_bws),
                                            company__code=company_code).exists()


def _exportDocumentStationCaseCounts(qs, own_port_bws, own_port_customers):
    """{รหัสตาชั่ง : {เคส : จำนวนเที่ยว}} ใช้กันเลือกตัวกรอง "ชั่งที่" กับ "ส่งออกลงท่าเรือ" ที่ขัดกัน
    (เช่น ตาชั่งท่าเรือเรา + ลงท่าเรือบริษัทอื่น = 0 เที่ยวเสมอ) เคสคิดแบบเดียวกับ _exportDocumentCaseOf"""
    own_q = Q(bws_id__in=own_port_bws) | Q(customer_id__in=list(own_port_customers))
    rows = (qs.order_by().values('bws_id')
            .annotate(own=Count('weight_id', filter=own_q), total=Count('weight_id')))
    return {r['bws_id']: {EXPORT_DOC_CASE_OWN_PORT: r['own'],
                          EXPORT_DOC_CASE_OTHER_PORT: r['total'] - r['own']}
            for r in rows}


def _exportDocumentStationOptions(qs):
    """ตัวเลือกช่อง "ชั่งที่ (ตาชั่ง)" = ตาชั่งที่มีเที่ยวอยู่จริงในขอบเขตของแท็บ+เดือนนี้
    คืน [{'id', 'company', 'label'}] เรียงตามรหัสตาชั่ง"""
    ids = set(qs.order_by().values_list('bws_id', flat=True).distinct())
    return [{'id': b.id,
             'company': b.company.name if b.company else '',
             'label': '%s - %s' % (b.id, b.company.name if b.company else '-')}
            for b in (BaseWeightStation.objects.filter(id__in=ids)
                      .select_related('company').order_by('id'))]


def _exportDocumentOtherBwsIds():
    """ตาชั่งของเคส 2 : บริษัทเจ้าของตาชั่งไม่ใช่ธุรกิจท่าเรือ (biz_id != 2) และ weight_type = 1

    ใช้ exclude แทน filter(company__biz_id__ne) เพราะตาชั่งที่ไม่ได้ผูกบริษัทไว้ (company = NULL)
    ต้องไม่หลุดเข้ามา เนื่องจากยังบอกไม่ได้ว่าเป็นเคสไหน
    """
    return list(BaseWeightStation.objects
                .filter(weight_type_id=EXPORT_DOC_OTHER_PORT_WEIGHT_TYPE_ID)
                .exclude(company__isnull=True)
                .exclude(company__biz_id=EXPORT_DOC_OWN_PORT_BIZ_ID)
                .values_list('id', flat=True))


def _exportDocumentNameMaps():
    # base_company_map_base_customer คือตัวแปลงจากรหัสลูกค้า/บริษัท เป็นชื่อสั้นที่ใช้ในไฟล์ excel
    # เช่น 06-V-011 -> "ศิลาชัย", บริษัท STPS -> "ท่าเรือสุราษฏร์" ซึ่งตรงกับ dropdown ในไฟล์ template
    #
    # ตารางนี้ใช้เป็นคอลัมน์ G (นามที่จ่าย) ไม่ได้ เพราะ map.name กับ base_company.name
    # มีค่าเท่ากันทุกแถว คอลัมน์ G จึงจะกลายเป็นคอลัมน์ B ซ้ำ ไม่ได้ข้อมูลใหม่
    # ของจริงเป็นการยุบหลายเหมืองเข้านิติบุคคลเดียว (กงตาก 1 / กงตาก 3 / ทุ่งใหญ่ -> โชคพนาไมนิ่ง)
    # ซึ่งยังไม่มีที่เก็บใน db จึงเว้นว่างไว้
    # ตารางนี้มี unique แค่ (base_company_id, base_customer_id) และ MySQL ยอมให้มี NULL ซ้ำได้
    # ลูกค้ารายเดียวจึงมีได้หลายแถว เช่น 06-V-009 มีทั้งแถวที่ผูกบริษัทไว้ กับแถวที่ company เป็น NULL
    # ถ้าปล่อยให้แถวหลังทับแถวแรกไปเรื่อย ๆ จะได้แถวไหนก็แล้วแต่ลำดับ id ซึ่งไม่แน่นอน
    # เลือกแถวที่ "ผูกบริษัทไว้" ก่อนเสมอ เพราะตารางอัตราอ้างถึงแถวพวกนั้น
    # เสมอกันค่อยเอา id น้อยสุด ผลลัพธ์จะได้คงที่
    rows = _baseCompanyMapRows()

    def preferred(current, candidate):
        if current is None:
            return True
        if (current['base_company_id'] is None) != (candidate['base_company_id'] is None):
            return candidate['base_company_id'] is not None
        return candidate['id'] < current['id']

    chosen_by_customer = {}
    chosen_by_company = {}
    for r in rows:
        key = r['base_customer_id']
        if preferred(chosen_by_customer.get(key), r):
            chosen_by_customer[key] = r
        if r['base_company_id'] is not None:
            key = r['base_company_id']
            if preferred(chosen_by_company.get(key), r):
                chosen_by_company[key] = r

    # รหัสลูกค้าสำรองได้ชื่อและ id ของแถว map ที่มันสังกัด ใบราคาของแถวนั้นจึงใช้กับรหัสสำรองได้
    # ถ้ารหัสนั้นเป็นรหัสหลักของแถวไหนอยู่แล้ว ให้รหัสหลักชนะ (หน้า admin กันไว้แล้ว แต่กันซ้ำอีกชั้น)
    rows_by_id = {r['id']: r for r in rows}
    for customer_id, row_id in _baseCompanyMapCustomerAliases().items():
        if customer_id not in chosen_by_customer and row_id in rows_by_id:
            chosen_by_customer[customer_id] = rows_by_id[row_id]

    # ชื่อของแถว map ที่ resolve แล้ว (base_customer -> base_comp -> map.name)
    origin_by_customer = {k: v['display'] for k, v in chosen_by_customer.items()}
    port_by_company = {k: v['display'] for k, v in chosen_by_company.items()}
    # id ของแถว map เอาไว้จับคู่กับตารางอัตราโดยตรง เพราะ rate.origin / rate.destination
    # เป็น FK ชี้มาที่แถวนี้อยู่แล้ว จับด้วย pk จึงตรงที่สุด ไม่ต้องแปลงผ่านชื่อหรือรหัสอื่น
    map_id_by_customer = {k: v['id'] for k, v in chosen_by_customer.items()}
    map_id_by_company = {k: v['id'] for k, v in chosen_by_company.items()}
    return origin_by_customer, port_by_company, map_id_by_customer, map_id_by_company


def _exportDocumentRouteQ(own_port_bws, other_bws, rate_as_of):
    """ใบที่ ต้นทาง -> ปลายทาง มีอยู่ในหน้าค่าขนส่งส่งออก (ใบราคาที่ใช้ ณ rate_as_of)

    รายงานส่งออกนับเฉพาะเส้นทางที่ตั้งราคาไว้แล้ว เส้นทางที่ไม่มีในหน้านั้น
    (ขายออกจากกองสต๊อกท่าเรือ / เหมืองชั่งให้ตัวเอง / โอนระหว่างเหมือง / ลูกค้าภายนอก)
    ไม่ใช่เที่ยวที่ต้องจ่ายค่าขนส่งส่งออก ถ้าปล่อยไว้จะไปกองเป็นคำเตือนแดง "ยังไม่ได้ตั้งราคา"
    จนแยกไม่ออกว่าอันไหนต้องทำจริง (สรุปร่วมกับฝ่ายบัญชี 2026-10)
    เที่ยวที่ถูกตัดตรงนี้ยังเตือนอยู่ในกล่องสีเทา ดู _exportDocumentOffRouteSummary

    ดูแค่คู่ ต้นทาง + ปลายทาง ไม่ดูทีม : เส้นทางมีแล้วแต่ทีมไม่อยู่ในสัญญา ยังนับเข้ารายงาน
    และไปขึ้นกล่องแดง เพราะเป็นเที่ยวที่ต้องจ่ายจริง แค่ยังไม่ได้ใส่ทีม

    ใช้ใบราคาชุดเดียวกับที่ไฟล์ใช้ (InternationalFreightRate.effectiveOn) ใบที่ยังไม่อนุมัติไม่นับ
    แปลงแถว map -> รหัสลูกค้า / บริษัท ด้วยตัวเดียวกับ _exportDocumentRows (_exportDocumentNameMaps)
    ต้นทาง/ปลายทางที่ได้จึงตรงกับคอลัมน์ B/C ในไฟล์เสมอ
      ใบท่าเรือเรา : ตาชั่ง = ปลายทาง | ลูกค้า = ต้นทาง
      ใบเหมืองเรา  : ตาชั่ง = ต้นทาง  | ลูกค้า = ปลายทาง
    ต้องแยกตาชั่งสองฝั่งให้ขาด ไม่งั้นเส้น 39 ศิลาทอง -> ครีเอทีฟ จะไปจับใบที่ครีเอทีฟขายให้ 39 ศิลาทอง ด้วย
    """
    routes = {(rate.origin_id, rate.destination_id)
              for rate in InternationalFreightRate.effectiveOn(rate_as_of)
              if rate.origin_id and rate.destination_id}
    nothing = Q(pk__in=[])
    if not routes:
        return nothing

    _, _, map_id_by_customer, map_id_by_company = _exportDocumentNameMaps()
    customers_by_map = defaultdict(set)
    for customer_id, map_id in map_id_by_customer.items():
        customers_by_map[map_id].add(customer_id)
    companies_by_map = defaultdict(set)
    for company_id, map_id in map_id_by_company.items():
        companies_by_map[map_id].add(company_id)
    stations_by_company = defaultdict(list)
    for station_id, company_id in (BaseWeightStation.objects
                                   .filter(id__in=list(own_port_bws) + list(other_bws))
                                   .values_list('id', 'company_id')):
        stations_by_company[company_id].append(station_id)

    own = set(own_port_bws)
    other = set(other_bws)
    port_side = defaultdict(set)   # map id ปลายทาง -> รหัสลูกค้าของต้นทาง (ใบท่าเรือ)
    mine_side = defaultdict(set)   # map id ต้นทาง  -> รหัสลูกค้าของปลายทาง (ใบเหมือง)
    for origin_id, dest_id in routes:
        port_side[dest_id] |= customers_by_map.get(origin_id, set())
        mine_side[origin_id] |= customers_by_map.get(dest_id, set())

    def stations_of(map_id, allowed):
        return sorted(s for c in companies_by_map.get(map_id, ())
                      for s in stations_by_company.get(c, ()) if s in allowed)

    condition = nothing
    for side, allowed in ((port_side, own), (mine_side, other)):
        for map_id, customers in side.items():
            stations = stations_of(map_id, allowed)
            if stations and customers:
                condition |= Q(bws_id__in=stations, customer_id__in=sorted(customers))
    return condition


def _exportDocumentOffRouteSummary(trip_rows):
    """เที่ยวที่ไม่นับเพราะเส้นทางไม่มีในหน้าค่าขนส่ง จัดกลุ่ม "ปลายทาง แล้วแจกแจงต้นทาง"
    รูปแบบเดียวกับกล่องเตือนเดิม คืน [{'destination', 'trips', 'origins': [{'name', 'trips'}]}]"""
    pending = defaultdict(lambda: defaultdict(int))
    for row in trip_rows:
        pending[row['destination'] or '-'][row['origin'] or '-'] += 1
    result = [{'destination': destination,
               'trips': sum(origins.values()),
               'origins': [{'name': name, 'trips': n}
                           for name, n in sorted(origins.items(), key=lambda x: -x[1])]}
              for destination, origins in pending.items()]
    result.sort(key=lambda x: -x['trips'])
    return result


def _exportDocumentDomesticIds():
    """weight_id ของเที่ยวที่หน้าเหมืองติ๊กเป็น "ในประเทศ" (ยังมีผลอยู่) เป็น subquery ใช้ใน filter / exclude ได้เลย"""
    return ExportDocumentTripExclusion.objects.filter(is_excluded=True).values('weight_id')


def _exportDocumentBaseQuerySet(own_port_bws, other_bws, export_customers, own_port_customers,
                                include_carry_empty=False, source=EXPORT_DOC_SOURCE_DEDUP):
    """เที่ยวทั้งหมดที่เข้าข่ายรายงานส่งออก (ทุกเดือน ทุกต้นทาง ยังไม่ตัดใบยกเลิก)

    ใช้ร่วมกันทั้งหน้า export และแผงเที่ยวคิดเงินไม่ได้ในหน้า weight table
    สองหน้าต้องนับจากชุดเดียวกัน ไม่งั้นตัวเลขไม่ตรงกันแล้วไม่รู้จะเชื่อหน้าไหน

    include_carry_empty : ติดใบที่ประเภทการบรรทุกว่าง และใบ "รับเอง" ที่มีทีมมาด้วย (ไม่นับในรายงาน ใช้ทำคำเตือน)
    หน้า export ใช้ไล่ทั้งเดือนรอบเดียวแล้วแยกเป็นรายงาน + คำเตือนเอง ไม่ต้องไล่ตาราง weight สองรอบ
    source : แหล่งใบชั่งของเที่ยวไปท่าเรือเรา (ดู EXPORT_DOC_SOURCE_*) ค่าเริ่มต้น = แบบเดิม
    """
    # หน้านี้รวมทั้ง 2 เคสไว้ด้วยกัน เงื่อนไขร่วมคือประเภทการบรรทุก "ส่งให้"
    # เคส 1 : ชั่งที่ท่าเรือเรา
    # เคส 2 : ชั่งที่เหมืองเรา และปลายทาง (customer) ต้องอยู่ในตารางอัตราค่าขนส่งไปนอกประเทศ
    #         ถ้าไม่กรองด้วยปลายทาง จะกวาดการขายในประเทศเข้ามาทั้งหมด (~150,000 เที่ยว)
    carry_q = _exportDocumentCarryQ()
    if include_carry_empty:
        carry_q |= _exportDocumentCarryEmptyQ() | _exportDocumentSelfPickupQ()
    base_qs = Weight.objects.filter(
        Q(bws_id__in=own_port_bws)
        | Q(bws_id__in=other_bws, customer_id__in=export_customers),
        carry_q,
    # ใบที่หน้างานเป็น "ใช้ภายใน" หรือ "อนุเคราะห์" ไม่ใช่เที่ยวที่ต้องจ่ายค่าขนส่งส่งออก
    # แถวที่ไม่ได้ระบุหน้างาน (site_id เป็น NULL) ยังอยู่ครบ เพราะ exclude ของ Django ไม่ตัด NULL
    ).exclude(site_id__in=EXPORT_DOC_EXCLUDED_SITE_IDS
    # สินค้าที่ไม่ใช่หิน (น้ำมัน / ปุ๋ย / เศษเหล็ก ฯลฯ) ไม่ใช่เที่ยวขนหิน ดู EXPORT_DOC_EXCLUDED_STONE_IDS
    # ใบที่ไม่ได้ระบุชนิด (ทั้งรหัสและชื่อว่าง) ยังอยู่ เพราะ exclude ของ Django ไม่ตัด NULL
    ).exclude(_exportDocumentExcludedStoneQ()
    # เที่ยวที่หน้าเหมืองติ๊กว่าเป็น "ในประเทศ" (ไฟล์กรอก นน.ปลายทาง คอลัมน์ K) ไม่ใช่เที่ยวส่งออก
    # ตัดที่นี่ที่เดียว ทุกหน้า / ไฟล์ที่อ่านเที่ยวส่งออกจึงไม่นับพร้อมกัน ใบชั่งในตาราง weight ไม่ถูกแตะ
    ).exclude(weight_id__in=_exportDocumentDomesticIds())
    # ตัดท่าเรือ -> ท่าเรือ และใบเหมืองที่ซ้ำกับใบท่าเรือ ตั้งแต่ชั้น query
    # หน้าเว็บ (ยอดรวม/แบ่งหน้า) ไฟล์ export และไฟล์แก้ไขรายเที่ยว จะได้ใช้ชุดเดียวกันเสมอ
    # ท่าเรือที่ติ๊ก "ยึดใบเหมือง" มีผลเฉพาะแบบเที่ยวตัดใบซ้ำ แบบ 2 / 3 เลือกฝั่งให้ทุกท่าเรือเองอยู่แล้ว
    mine_ticket_ports = (_exportDocumentMineTicketPorts()
                         if source == EXPORT_DOC_SOURCE_DEDUP else {})
    mine_customers_with_scale = (_exportDocumentMineCustomersWithScale(other_bws)
                                 if source == EXPORT_DOC_SOURCE_MINE or mine_ticket_ports else ())
    duplicate_q = _exportDocumentDuplicateTicketsQ(own_port_bws, own_port_customers,
                                                   source, mine_customers_with_scale,
                                                   mine_ticket_ports)
    if duplicate_q is not None:
        base_qs = base_qs.exclude(duplicate_q)
    return base_qs


def _exportDocumentQuerySet(request, params=None):
    """อ่านตัวกรองจาก query string แล้วคืน (queryset, ตัวกรองที่ใช้จริง, รายชื่อเดือน)
    ใช้ร่วมกันทั้งหน้าเว็บและปุ่ม export จะได้ไม่มีทางที่ไฟล์กับหน้าจอไม่ตรงกัน

    params : ใส่เมื่ออยากได้ขอบเขตด้วยตัวกรองชุดอื่นที่ไม่ใช่ของหน้าจอ (ค่าเริ่มต้น = request.GET)
    เช่น หน้าแบ่งนามส่ง {'month': ...} อย่างเดียว เพื่อให้ได้เที่ยวครบทั้งเดือนเสมอ
    ไม่ว่าบนจอจะกรองทีม / ตาชั่ง / หินไว้หรือไม่ (แท็บบริษัทยังมาจาก session เหมือนเดิม)"""
    if params is None:
        params = request.GET
    _exportProgressSet(request, 3, 'กำลังตรวจรายชื่อตาชั่งและลูกค้าส่งออก')
    own_port_bws = _exportDocumentOwnPortBwsIds()
    other_bws = _exportDocumentOtherBwsIds()
    export_customers = _exportDocumentExportCustomerIds()
    own_port_customers = _exportDocumentOwnPortCustomers()
    # แหล่งใบชั่ง : มาจาก query string เหมือนตัวกรองอื่น ปุ่ม Excel ที่พ่วง query string ไปจึงได้แหล่งเดียวกับบนจอ
    # ส่วนที่ส่ง params เอง (แบ่งนาม / ใบปะหน้า) ไม่มีค่านี้ = แบบเดิมเสมอ
    selected_source = _exportDocumentSourceOf(params)

    # ติดใบที่ประเภทการบรรทุกว่างมาด้วย แล้วแยกออกเป็นคำเตือนก่อนกรองเส้นทาง (ดูด้านล่าง)
    base_qs = _exportDocumentBaseQuerySet(own_port_bws, other_bws, export_customers,
                                          own_port_customers, include_carry_empty=True,
                                          source=selected_source)

    # เดือนที่มีข้อมูล ใช้ทำ dropdown และหาเดือนตั้งต้น
    #
    # DISTINCT ตรงนี้ต้องกวาดทุกเดือนของข้อมูล (ราวแสนแถว) ใช้เวลา ~1.2 วินาที
    # และผลลัพธ์แทบไม่เปลี่ยน (เพิ่มเดือนใหม่เดือนละครั้ง) จึง cache ไว้
    # ผลข้างเคียงที่ยอมรับได้ : เดือนใหม่จะโผล่ใน dropdown ช้าที่สุด 10 นาที
    cache_key = 'exportdoc_month_list_%s' % hash((selected_source,
                                                  tuple(sorted(own_port_bws)),
                                                  tuple(sorted(other_bws)),
                                                  tuple(sorted(export_customers)),
                                                  tuple(sorted(own_port_customers.items(),
                                                               key=lambda kv: kv[0])),
                                                  # ติ๊ก / เอาติ๊ก "ยึดใบเหมือง" ออก รายชื่อเดือนต้องคิดใหม่
                                                  tuple(sorted(_exportDocumentMineTicketPorts()))))
    _exportProgressSet(request, 10, 'กำลังหาเดือนที่มีข้อมูล')
    month_list = cache.get(cache_key)
    if month_list is None:
        month_rows = (base_qs.exclude(date__isnull=True)
                      .annotate(m=TruncMonth('date'))
                      .values_list('m', flat=True)
                      .distinct()
                      .order_by('-m'))
        month_list = [m.strftime('%Y-%m') for m in month_rows]
        cache.set(cache_key, month_list, 600)

    _exportProgressSet(request, 26, 'กำลังกรองรายการชั่งตามเงื่อนไข')

    selected_month = params.get('month') or (month_list[0] if month_list else '')
    # ตัวกรองเคสกับตาชั่งยุบเป็น dropdown เดียว เพราะตาชั่ง 1 ตัวอยู่ได้เคสเดียวอยู่แล้ว
    # ค่าที่ส่งมาเป็นได้ 3 แบบ : ว่าง = ทั้งหมด | 'case:1'/'case:2' = ทุกตาชั่งของเคสนั้น | รหัสตาชั่ง
    # ยังรับพารามิเตอร์ case แยกอยู่ เผื่อลิงก์เก่าที่ bookmark ไว้
    raw_bws = params.get('bws') or ''
    selected_team = params.get('team') or ''
    # ชนิดหินเก็บเป็นชื่อใน Weight ไม่มีตารางอ้างอิง จึงกรองด้วยชื่อตรง ๆ
    selected_stone = params.get('stone') or ''
    # ขอบเขตของแท็บบริษัท (ดู _exportDocumentTabOriginQ) : แท็บเหมือง = ตามต้นทาง · แท็บท่าเรือเรา = ตามที่ชั่ง
    # แท็บร้อยเกาะ / ทั้งหมด เห็นทุกเที่ยว · ช่อง "ชั่งที่ (ตาชั่ง)" กรองต่อจากนี้ด้วย bws_id
    company_code = request.session.get('company_code')
    tab_sees_all = company_code in COMPANY_TAB_SEES_ALL
    tab_q, tab_no_origin = _exportDocumentTabOriginQ(company_code, own_port_bws, other_bws)
    # ค่าว่าง = แสดงทั้งสองเคสรวมกัน
    selected_case = params.get('case') or ''
    selected_bws = ''
    if raw_bws.startswith('case:'):
        selected_case = raw_bws.split(':', 1)[1]
    else:
        selected_bws = raw_bws
    if selected_case not in (EXPORT_DOC_CASE_OWN_PORT, EXPORT_DOC_CASE_OTHER_PORT):
        selected_case = ''
    # ไม่เดาเคสจากตาชั่งแล้ว : ตาชั่งเหมือง 1 ตัวมีได้ทั้งเที่ยวลงท่าเรือเรา (ก่อนท่าเรือเปิดใช้ตาชั่ง)
    # และเที่ยวลงท่าเรือบริษัทอื่น เลือกตาชั่งอย่างเดียวจึงเห็นทุกเที่ยวของตาชั่งนั้น

    # ค่าเริ่มต้นคือไม่เอารายการที่ยกเลิก เพราะไฟล์ excel นับ 1 แถว = 1 เที่ยวที่วิ่งจริง
    include_cancel = params.get('include_cancel') == '1'

    qs = base_qs
    # เที่ยวที่ติ๊กเป็นในประเทศ : base_qs ตัดออกไปแล้ว แต่ยังต้องโชว์ในกล่องเทาและไฟล์กรอก (ไว้เปลี่ยนกลับ)
    # จึงเก็บอีกชุดไว้ แล้วกรองด้วยตัวกรองบนจอชุดเดียวกับ qs (เดือน / วันที่ / แท็บ / ตาชั่ง / ทีม / หิน / เคส / ยกเลิก)
    domestic_qs = Weight.objects.filter(weight_id__in=_exportDocumentDomesticIds())
    if selected_month:
        try:
            y, m = selected_month.split('-')
            qs = qs.filter(date__year=int(y), date__month=int(m))
            domestic_qs = domestic_qs.filter(date__year=int(y), date__month=int(m))
        except (ValueError, TypeError):
            selected_month = ''

    # กรองรายวัน : ต่อยอดจากเดือนที่เลือกไว้แล้ว ไม่ใช่ตัวกรองแยกอิสระ
    # เพราะราคาที่ใช้คิดเงิน (ดู _exportDocumentRateAsOf) อิงกับ "เดือน" ทั้งเดือนอยู่แล้ว
    # เลือกวันที่ได้แค่เพื่อ "ดูย่อยลงไป" ในเดือนนั้น ไม่ได้เปลี่ยนราคาที่ใช้
    # วันที่นอกเดือนที่เลือกจะไม่มีผล เพราะ qs ถูกกรองด้วยเดือนไปก่อนหน้านี้แล้ว
    selected_date_from = params.get('date_from') or ''
    selected_date_to = params.get('date_to') or ''
    try:
        if selected_date_from:
            datetime.strptime(selected_date_from, '%Y-%m-%d')
    except ValueError:
        selected_date_from = ''
    try:
        if selected_date_to:
            datetime.strptime(selected_date_to, '%Y-%m-%d')
    except ValueError:
        selected_date_to = ''
    # ใส่กลับด้านมา (เผลอเอา "ตั้งแต่" ไว้หลัง "ถึง") ไม่ต้องบังคับให้แก้เอง สลับให้เลย
    # ผู้ใช้พิมพ์ 2 วันมาแล้วคาดหวังว่าจะได้ช่วงระหว่างนั้น ไม่ว่าจะพิมพ์ลงช่องไหนก่อน
    if selected_date_from and selected_date_to and selected_date_from > selected_date_to:
        selected_date_from, selected_date_to = selected_date_to, selected_date_from
    if selected_date_from:
        qs = qs.filter(date__gte=datetime.strptime(selected_date_from, '%Y-%m-%d').date())
        domestic_qs = domestic_qs.filter(date__gte=datetime.strptime(selected_date_from, '%Y-%m-%d').date())
    if selected_date_to:
        qs = qs.filter(date__lte=datetime.strptime(selected_date_to, '%Y-%m-%d').date())
        domestic_qs = domestic_qs.filter(date__lte=datetime.strptime(selected_date_to, '%Y-%m-%d').date())

    # ดึงเลขที่ใบของเดือนนี้ครั้งเดียว แล้วให้ query ที่เหลือทั้งหน้าค้นด้วยเลขที่ใบ (primary key)
    # เงื่อนไขของ base_qs มี OR หลายชั้น MySQL เลยไม่ยอมใช้ index แล้วไล่ทั้งตาราง (~1.1 ล้านแถว)
    # ~3 วินาทีต่อ query ทั้งที่เดือนหนึ่งมีไม่กี่พันใบ หน้านี้ยิงแบบนั้น 6-7 ครั้ง (สรุป / dropdown /
    # คำเตือน / กล่องเทา / แบ่งหน้า) รวมเกือบ 25 วินาที พอเหลือไล่ครั้งเดียว ที่เหลือแทบไม่กินเวลา
    # ทำเฉพาะตอนเลือกเดือน (ปกติเลือกเสมอ) ถ้าไม่เลือกเดือน ใบทั้งหมดมีเป็นแสน เก็บเป็นรายการไม่ไหว
    if selected_month:
        scope_ids = list(qs.order_by().values_list('weight_id', flat=True))
        qs = Weight.objects.filter(weight_id__in=scope_ids)

    # ขอบเขตของแท็บก่อนทำ dropdown ตาชั่ง/ทีม/หิน ตัวเลือกจะได้มีแค่ของแท็บนี้
    # แท็บที่ยังไม่ได้ผูกต้นทางไว้ในตาราง map เลย ไม่แสดงอะไร แล้วบอกเหตุผลบนหน้าจอ
    if tab_no_origin:
        qs = qs.none()
        domestic_qs = domestic_qs.none()
    elif not tab_sees_all:
        qs = qs.filter(tab_q)
        domestic_qs = domestic_qs.filter(tab_q)
    bws_options = _exportDocumentStationOptions(qs)
    # ตาชั่งที่ไม่มีเที่ยวในแท็บนี้ (สลับแท็บแล้ว query string เดิมค้างอยู่) ถือว่าไม่ได้เลือก = ทุกตาชั่ง
    if selected_bws not in {b['id'] for b in bws_options}:
        selected_bws = ''

    # ตัวเลือกใน dropdown ทีม/ชนิดหิน คิดจากเดือน+ช่วงวันที่ที่เลือกเท่านั้น
    # ถ้าใช้ base_qs (ทุกเดือน) จะเป็น DISTINCT ทั้งช่วงข้อมูล ~1.5 วินาทีต่อ dropdown
    # และต้องแยกจาก qs ด้วย ไม่งั้นพอเลือกทีมแล้ว dropdown จะเหลือทีมเดียว
    option_qs = qs

    # ชั้นสุดท้าย : ต้นทาง -> ปลายทาง ต้องมีในหน้าค่าขนส่งส่งออก ดู _exportDocumentRouteQ (ใช้ด้านล่าง)
    route_q = _exportDocumentRouteQ(own_port_bws, other_bws,
                                    _exportDocumentRateAsOf(selected_month))

    # กันตัวกรองขัดกัน : นับเที่ยวของแต่ละตาชั่งแยกตามเคส ด้วยเงื่อนไขเดียวกับตาราง (เว้นตาชั่ง / เคส)
    # หน้าเว็บใช้ปิดตัวเลือกที่ได้ 0 เที่ยว · ฝั่ง server ถ้าคู่ที่ส่งมาได้ 0 (ลิงก์เก่า / พิมพ์ URL เอง) ไม่กรองเคสให้
    facet_qs = qs
    if selected_team:
        facet_qs = facet_qs.filter(car_team_id=selected_team)
    if selected_stone:
        facet_qs = facet_qs.filter(stone_type_name=selected_stone)
    if not include_cancel:
        facet_qs = facet_qs.filter(is_cancel=False)
    station_case_counts = _exportDocumentStationCaseCounts(
        facet_qs.filter(_exportDocumentCarryQ()).filter(route_q), own_port_bws, own_port_customers)
    filter_conflict = ''
    if selected_bws and selected_case and not station_case_counts.get(selected_bws, {}).get(selected_case):
        filter_conflict = ('ตาชั่ง %s ไม่มีเที่ยว "%s" ในขอบเขตนี้ ระบบจึงไม่กรอง "ส่งออกลงท่าเรือ" ให้'
                           % (selected_bws, EXPORT_DOC_CASE_LABELS[selected_case]))
        selected_case = ''
    # แหล่งใบชั่งมีผลแค่เที่ยวลงท่าเรือของบริษัท ดูเฉพาะท่าเรือบริษัทอื่น = แหล่งไม่มีผล ถือเป็นแบบเดิม
    # (ชุดเที่ยวเท่ากันทุกแหล่งอยู่แล้ว แค่ไม่ให้ขึ้นแถบเตือน / ชื่อไฟล์ว่าใช้แหล่งอื่น)
    if selected_case == EXPORT_DOC_CASE_OTHER_PORT:
        selected_source = EXPORT_DOC_SOURCE_DEDUP

    if selected_bws:
        qs = qs.filter(bws_id=selected_bws)
        domestic_qs = domestic_qs.filter(bws_id=selected_bws)
    if selected_team:
        qs = qs.filter(car_team_id=selected_team)
        domestic_qs = domestic_qs.filter(car_team_id=selected_team)
    if selected_stone:
        qs = qs.filter(stone_type_name=selected_stone)
        domestic_qs = domestic_qs.filter(stone_type_name=selected_stone)
    qs = _exportDocumentApplyCaseFilter(qs, selected_case, own_port_bws, own_port_customers)
    domestic_qs = _exportDocumentApplyCaseFilter(domestic_qs, selected_case, own_port_bws, own_port_customers)
    if not include_cancel:
        qs = qs.filter(is_cancel=False)
        domestic_qs = domestic_qs.filter(is_cancel=False)
    domestic_qs = domestic_qs.select_related('bws', 'bws__company').order_by('-date', '-weight_id')

    # ประเภทการบรรทุกว่าง : ไม่นับในรายงาน แยกออกไปเป็นคำเตือน (ดู EXPORT_DOC_CARRY_TYPE)
    # แยกหลังตัวกรองบนจอ คำเตือนจะได้ตรงกับที่เลือกไว้
    carry_empty_qs = qs.filter(_exportDocumentCarryEmptyQ())
    # ใบ "รับเอง" ที่มีทีม : ไม่นับเหมือนกัน แยกเป็นคำเตือนอีกกล่อง (ดู EXPORT_DOC_SELF_PICKUP)
    self_pickup_qs = qs.filter(_exportDocumentSelfPickupQ())
    qs = qs.filter(_exportDocumentCarryQ())
    option_qs = option_qs.filter(_exportDocumentCarryQ())

    # ชั้นสุดท้าย : กรองเส้นทาง (route_q ด้านบน) หลังตัวกรองอื่นทั้งหมด
    # เที่ยวที่หลุดตรงนี้ต้องผ่านตัวกรองบนจอชุดเดียวกัน กล่องเตือนจะได้ตรงกับที่เลือกไว้
    off_route_qs = (qs.exclude(route_q)
                    .select_related('bws', 'bws__company')
                    .order_by('-date', '-weight_id'))
    qs = qs.filter(route_q)
    option_qs = option_qs.filter(route_q)
    # เตือนเฉพาะใบว่างที่เส้นทางมีราคาแล้ว = ใบที่ถ้าแก้เป็น "ส่งให้" จะเข้ารายงานทันที
    carry_empty_qs = (carry_empty_qs.filter(route_q)
                      .select_related('bws', 'bws__company')
                      .order_by('-date', '-weight_id'))
    self_pickup_qs = (self_pickup_qs.filter(route_q)
                      .select_related('bws', 'bws__company')
                      .order_by('-date', '-weight_id'))

    # เรียงวันที่ล่าสุดขึ้นก่อน ทั้งหน้าเว็บและ sheet บันทึกรายเที่ยว
    # การดันกลุ่ม "ไม่ระบุทีม" ขึ้นก่อน ทำที่หน้าสรุปจ่ายรถร่วมแทน (ดู _exportDocumentHoistNoTeam)
    # ไม่ทำด้วยการสลับลำดับแถวใน sheet ดิบ ลำดับตรงนี้จึงเปลี่ยนได้อิสระ
    qs = (qs.select_related('bws', 'bws__company')
            .order_by('-date', '-weight_id'))

    filters = {
        'selected_month': selected_month,
        'selected_source': selected_source,
        # {ตาชั่ง : {เคส : เที่ยว}} หน้าเว็บใช้ปิดตัวเลือกที่ขัดกัน · ข้อความเมื่อฝั่ง server ต้องปล่อยตัวกรองที่ขัดกัน
        'station_case_counts': station_case_counts,
        'filter_conflict': filter_conflict,
        'selected_date_from': selected_date_from,
        'selected_date_to': selected_date_to,
        'selected_bws': selected_bws,
        'selected_team': selected_team,
        'selected_stone': selected_stone,
        'tab_no_origin': tab_no_origin,
        'tab_is_port': _exportDocumentTabIsPort(company_code, own_port_bws),
        # ส่งรายการออกไปด้วย ไม่ให้หน้าเว็บไปคำนวณเองซ้ำ ไม่งั้นมีโอกาสที่ตัวเลือกบนจอ
        # กับตัวที่ใช้กรองจริงไม่ตรงกัน เวลาแก้กติกาแล้วลืมแก้อีกฝั่ง
        'bws_options': bws_options,
        'tab_sees_all': tab_sees_all,
        'selected_case': selected_case,
        # ค่าที่ dropdown รวมต้องโชว์ว่าเลือกอยู่
        'bws_filter_value': selected_bws or ('case:%s' % selected_case if selected_case else ''),
        'include_cancel': include_cancel,
        # ใบที่ประเภทการบรรทุกว่าง ผ่านตัวกรองบนจอและเส้นทางมีราคาแล้ว ใช้ทำคำเตือนด้านบน
        'carry_empty_qs': carry_empty_qs,
        # ใบ "รับเอง" ที่มีทีม ผ่านตัวกรองบนจอและเส้นทางมีราคาแล้ว : น่าจะกดผิด ใช้ทำคำเตือน (ไม่บล็อกอะไร)
        'self_pickup_qs': self_pickup_qs,
        'base_qs': base_qs,
        'option_qs': option_qs,
        # เที่ยวที่ผ่านตัวกรองบนจอแต่เส้นทางไม่มีในหน้าค่าขนส่ง ใช้ทำกล่องเตือนสีเทา
        'off_route_qs': off_route_qs,
        # เที่ยวที่หน้าเหมืองติ๊กเป็น "ในประเทศ" (ไม่นับ) ผ่านตัวกรองบนจอชุดเดียวกัน : กล่องเทา + ท้ายไฟล์กรอก
        'domestic_qs': domestic_qs,
        'own_port_bws': own_port_bws,
        'own_port_customers': own_port_customers,
        'export_customers': export_customers,
    }
    return qs, filters, month_list


def _exportDocumentRows(weights, own_port_bws=None, own_port_customers=None):
    """ปั้นแถวให้ตรงคอลัมน์ A-M ของ sheet บันทึกรายเที่ยว

    ต้นทาง/ปลายทางสลับกันตาม "ชั่งที่ไหน" เพราะตาชั่งอยู่คนละฝั่งของเที่ยว
    - ชั่งที่ท่าเรือเรา : customer = ต้นทาง (เหมือง) | bws = ปลายทาง (ท่าเรือ)
    - ชั่งที่เหมืองเรา  : bws = ต้นทาง (เหมือง)      | customer = ปลายทาง (ท่าเรือ)
    ส่วนเคส (ลงท่าเรือไหน) ดูจากปลายทาง ดู _exportDocumentCaseOf
    """
    if own_port_bws is None:
        own_port_bws = _exportDocumentOwnPortBwsIds()
    if own_port_customers is None:
        own_port_customers = _exportDocumentOwnPortCustomers()
    (origin_by_customer, port_by_company,
     map_id_by_customer, map_id_by_company) = _exportDocumentNameMaps()

    rows = []
    for w in weights:
        bws_company_id = w.bws.company_id if w.bws else None
        weighed_at = _exportDocumentWeighedAt(w.bws_id, own_port_bws)
        case = _exportDocumentCaseOf(w.bws_id, w.customer_id, own_port_bws, own_port_customers)

        # weight_total คือน้ำหนักที่ "ตาชั่งใบนั้นชั่งได้เอง" (= weight_in - weight_out)
        # ตาชั่งอยู่คนละฝั่งของเที่ยว การจับคู่จึงต้องสลับตาม "ชั่งที่ไหน" (ไม่ใช่ตามเคส)
        #   ชั่งที่ท่าเรือ (ปลายทาง) : origin_weight = ต้นทาง | weight_total = ปลายทาง
        #   ชั่งที่เหมือง (ต้นทาง)   : weight_total = ต้นทาง
        # ฝั่งที่ไม่ได้ชั่งจะเก็บเป็น 0 ไม่ใช่ NULL ต้องมองว่าเป็น "ไม่มีค่า"
        # ให้ตรงกับไฟล์ excel ที่เว้นช่องว่าง ไม่งั้น M จะกลายเป็น MIN(0, อีกฝั่ง) = 0 แล้วยอดหายทั้งแถว
        if weighed_at == EXPORT_DOC_WEIGHED_AT_PORT:
            origin_weight = w.origin_weight or None
            dest_weight = w.weight_total or None
        else:
            origin_weight = w.weight_total or None
            dest_weight = w.origin_weight or None

        # คอลัมน์ L = J - K | คอลัมน์ M = ค่าที่น้อยกว่าระหว่าง J กับ K
        # ถ้ากรอกมาข้างเดียว M ใช้ข้างที่มี ถ้าไม่มีทั้งคู่ปล่อยว่าง (ตามสูตรในไฟล์ template)
        diff_weight = None
        pay_weight = None
        if origin_weight is not None or dest_weight is not None:
            diff_weight = (origin_weight or 0) - (dest_weight or 0)
            if origin_weight is not None and dest_weight is not None:
                pay_weight = min(origin_weight, dest_weight)
            else:
                pay_weight = origin_weight if origin_weight is not None else dest_weight

        # ชื่อฝั่ง customer กับฝั่ง bws หามาก่อน แล้วค่อยจัดว่าใครเป็นต้นทาง/ปลายทางตามเคส
        customer_side = origin_by_customer.get(w.customer_id) or w.customer_name
        bws_side = port_by_company.get(bws_company_id) or w.bws_id
        # id ของแถว map ที่ใช้จับคู่กับตารางอัตรา สลับข้างตาม "ชั่งที่ไหน" เหมือนกับชื่อ
        customer_map_id = map_id_by_customer.get(w.customer_id)
        bws_map_id = map_id_by_company.get(bws_company_id)
        if weighed_at == EXPORT_DOC_WEIGHED_AT_PORT:
            origin_name, destination_name = customer_side, bws_side
            origin_company_id, destination_company_id = None, bws_company_id
            origin_map_id, destination_map_id = customer_map_id, bws_map_id
        else:
            origin_name, destination_name = bws_side, customer_side
            origin_company_id, destination_company_id = bws_company_id, None
            origin_map_id, destination_map_id = bws_map_id, customer_map_id

        rows.append({
            'weight_id': w.weight_id,
            'case': case,
            'weighed_at': weighed_at,
            'case_label': EXPORT_DOC_CASE_LABELS.get(case, ''),
            'date': w.date,                                                   # A วันที่
            'origin': origin_name,                                            # B ต้นทาง
            'origin_raw': w.customer_name,
            'customer_id': w.customer_id,
            'destination': destination_name,                                  # C ปลายทาง
            'port_company_id': destination_company_id,
            'origin_company_id': origin_company_id,
            # คีย์จับคู่กับตารางอัตรา : เป็น pk ของแถว base_company_map_base_customer
            # ใช้ได้ทั้งสองเคสเพราะสลับข้างมาแล้วตั้งแต่ตรงนี้
            'origin_map_id': origin_map_id,
            'destination_map_id': destination_map_id,
            'bws_id': w.bws_id,
            # ใครเป็นคนชั่งเที่ยวนี้ : บริษัทเจ้าของตาชั่ง (โชว์คู่กับรหัสตาชั่งในตารางหน้าเว็บ)
            'bws_company': w.bws.company.name if w.bws and w.bws.company else '',
            'stone': w.stone_type_name,                                       # D ชนิดแร่/หิน
            'weight_carried': '',                                             # E แบก นน. : ยังไม่มีใน db เว้นว่าง
            'team': w.car_team_name or EXPORT_DOC_NO_TEAM,                    # F ทีมรถร่วม : ห้ามว่าง
            'team_missing': not w.car_team_name,
            'team_id': w.car_team_id,
            'payer': '',                                                      # G นามที่จ่าย : ยังไม่มีใน db เว้นว่าง
            'car_registration': w.car_registration_name,                      # H ทะเบียนรถ
            'doc_id': w.doc_id,                                               # I เลขที่ชั่ง
            'origin_weight': origin_weight,                                   # J นน.ต้นทาง
            'dest_weight': dest_weight,                                       # K นน.ปลายทาง
            'diff_weight': diff_weight,                                       # L นน.ส่วนต่าง
            'pay_weight': pay_weight,                                         # M นน.จ่ายค่าบรรทุก
            'pay_group': 'ร้อยเกาะ' if (w.transport or '').startswith('ร้อยเกาะ') else 'ปกติ',
            'site_name': w.site_name,
            'is_cancel': w.is_cancel,
            # นอกไฟล์ template : โชว์บนหน้าเว็บอย่างเดียว ไม่ได้ลงไฟล์ excel
            'carry_type': w.carry_type_name or EXPORT_DOC_CARRY_EMPTY_LABEL,
            'carry_empty': _exportDocumentCarryIsEmpty(w.carry_type_name),
            'self_pickup': w.carry_type_name == EXPORT_DOC_SELF_PICKUP,
        })
    return rows


# กลุ่มเที่ยวที่อยู่นอกรายงาน (ใช้ queryset ของมันเอง) : ไม่มีคีย์เส้นทาง / ต้นทางให้กรองต่อ
EXPORT_DOC_OUTSIDE_PROBLEMS = ('off_route', 'carry_empty', 'self_pickup', 'domestic')

# ปุ่มในกล่องเตือนหน้า /exportDocument/ (?problem=) : กรองตารางรายเที่ยวให้เหลือเฉพาะเที่ยวกลุ่มนั้น
# ค่า -> (ป้ายที่โชว์ตอนกรองอยู่, เงื่อนไขของแถว) ใช้สถานะที่ _exportDocumentAssignWeightCarried เติมไว้
# off_route / carry_empty ไม่มีเงื่อนไขแถว เพราะเป็นเที่ยวที่อยู่นอกรายงาน ใช้ queryset ของมันตรง ๆ
EXPORT_DOC_PROBLEM_FILTERS = {
    'unpaid': ('เที่ยวที่คิดเงินไม่ได้ (ขึ้นเงิน 0 ในไฟล์)',
               lambda r: r.get('wc_status') in ('no_contract', 'out_of_range')),
    'no_contract': ('มีเส้นทางแล้ว แต่ทีมรถนี้ยังไม่อยู่ในสัญญา',
                    lambda r: r.get('wc_status') == 'no_contract'),
    'out_of_range': ('ตั้งราคาไว้แล้ว แต่น้ำหนักรถไม่เข้าช่วง',
                     lambda r: r.get('wc_status') == 'out_of_range'),
    'no_team': ('ตอนชั่งไม่ได้เลือกทีมรถ', lambda r: r.get('team_missing')),
    'no_dest_weight': ('ยังไม่ได้กรอก นน.ปลายทาง', lambda r: r.get('dest_weight') is None),
    'no_origin_weight': ('ยังไม่มี นน.ต้นทาง', lambda r: r.get('origin_weight') is None),
    'no_fuel': ('สาขาต้นทางไม่มีบิลเติมน้ำมัน (ต้องกรอกราคาเองในไฟล์)', lambda r: r.get('fuel_missing')),
    'off_route': ('เส้นทางยังไม่มีในหน้าค่าขนส่ง (ไม่นับในรายงาน)', None),
    'carry_empty': ('ประเภทการบรรทุกว่าง (ไม่นับในรายงาน)', None),
    'self_pickup': ('ทีมรถร่วม แต่ประเภทการบรรทุกเป็น "รับเอง" (ไม่นับในรายงาน)', None),
    'domestic': ('หน้าเหมืองติ๊กเป็นเที่ยวในประเทศ (ไม่นับในรายงาน)', None),
}


@login_required(login_url='login')
def viewExportDocument(request):
    #active : active คือแท็ปบริษัท active
    try:
        active = request.session['company_code']
    except:
        return redirect('logout')

    qs, filters, month_list = _exportDocumentQuerySet(request)
    base_qs = filters['base_qs']
    selected_month = filters['selected_month']
    selected_date_from = filters['selected_date_from']
    selected_date_to = filters['selected_date_to']
    selected_bws = filters['selected_bws']
    selected_team = filters['selected_team']
    selected_stone = filters['selected_stone']
    selected_case = filters['selected_case']
    own_port_bws = filters['own_port_bws']
    include_cancel = filters['include_cancel']

    # ยอดรวมคิดจากทั้งเดือน ไม่ใช่เฉพาะหน้าที่เปิดอยู่ จะได้เทียบกับช่อง O5/O6 ในไฟล์ excel ได้
    # NullIf(...,0) : ฝั่งที่ไม่ได้ชั่งเก็บเป็น 0 ต้องตัดออกก่อน ไม่งั้นยอดจ่ายค่าบรรทุกจะเพี้ยน
    # ชื่อคอลัมน์ในตารางชั่งสลับกับความหมายที่ใช้ในรายงาน
    # weight_total = นน.ต้นทาง (คอลัมน์ J) | origin_weight = นน.ปลายทาง (คอลัมน์ K)
    ton_field = models.DecimalField(max_digits=10, decimal_places=3)
    origin_val = NullIf('weight_total', Value(0), output_field=ton_field)
    dest_val = NullIf('origin_weight', Value(0), output_field=ton_field)
    pay_val = Least(Coalesce(origin_val, dest_val), Coalesce(dest_val, origin_val))

    summary = qs.aggregate(
        trip_count=Count('weight_id'),
        origin_sum=Sum(origin_val),
        dest_sum=Sum(dest_val),
        pay_sum=Sum(pay_val),
        no_team_count=Count('weight_id', filter=Q(car_team_name__isnull=True) | Q(car_team_name='')),
    )
    # คำเตือน "ประเภทการบรรทุกว่าง" (ไม่นับในรายงาน) : บอกว่ามาจากตาชั่งไหน คนตรวจจะได้รู้ว่าต้องไปตามที่เครื่องไหน
    carry_empty_by_bws = list(filters['carry_empty_qs']
                              .order_by()
                              .values('bws_id')
                              .annotate(trips=Count('weight_id'))
                              .order_by('-trips', 'bws_id'))
    summary['carry_empty_count'] = sum(b['trips'] for b in carry_empty_by_bws)
    # คำเตือน "รับเอง" ที่มีทีม (ไม่นับในรายงาน) : แยกตามตาชั่งแบบเดียวกัน
    self_pickup_by_bws = list(filters['self_pickup_qs']
                              .order_by()
                              .values('bws_id')
                              .annotate(trips=Count('weight_id'))
                              .order_by('-trips', 'bws_id'))
    summary['self_pickup_count'] = sum(b['trips'] for b in self_pickup_by_bws)
    # เที่ยวที่หน้าเหมืองติ๊กเป็นในประเทศ (ไม่นับในรายงาน) : กล่องเทา บอกจำนวนแยกตามต้นทาง
    domestic_rows = _exportDocumentRows(filters['domestic_qs'], filters['own_port_bws'], filters['own_port_customers'])
    summary['domestic_count'] = len(domestic_rows)
    domestic_by_origin = Counter(r['origin'] or '-' for r in domestic_rows).most_common()

    own_port_customers = filters['own_port_customers']

    # เช็คความครอบคลุมของตารางอัตราค่าขนส่ง จากทั้งเดือน ไม่ใช่แค่หน้าที่เปิดอยู่
    # จะได้รู้ก่อนกดปุ่มว่าไฟล์ที่ได้จะมีตัวเงินหรือจะขึ้น 0
    all_rows = _exportDocumentRows(qs, own_port_bws, own_port_customers)
    rate_rows, weight_carried_by_key, rate_stats = _exportDocumentRatePlan(
        all_rows, selected_month)
    # แบก นน. คิดจาก นน.จ่ายค่าบรรทุก เทียบเฉพาะช่วงที่ทีมนั้นมีสัญญาไว้ในเส้นทางนั้น
    wc_filled, wc_no_contract, wc_out_of_range = _exportDocumentAssignWeightCarried(
        all_rows, weight_carried_by_key)
    # ยอดรวม 3 กลุ่มนี้ = ทุกเที่ยวของเดือน ใช้ทำสัดส่วนให้เห็นว่าคิดเงินได้กี่ %
    # ไม่มีสัดส่วนแล้วเลข 429 กับ 2,253 ลอย ๆ ตีความไม่ได้ว่าดีหรือแย่
    wc_total = wc_filled + wc_no_contract + wc_out_of_range
    # ราคาน้ำมันเฉลี่ยทั้งเดือนของทีม จากบิลเติมน้ำมันใน Express (cache ตัวเดียวกับตอน export)
    fuel_lines, fuel_stats = (_exportDocumentFuelRefills(selected_month)
                              if selected_month else ([], {}))
    rate_stats.update({
        'sheet_rows': len(rate_rows),
        'wc_filled': wc_filled,
        'wc_no_contract': wc_no_contract,
        'wc_out_of_range': wc_out_of_range,
        'wc_total': wc_total,
        'wc_filled_pct': round(100.0 * wc_filled / wc_total) if wc_total else 0,
        'wc_no_contract_pct': round(100.0 * wc_no_contract / wc_total) if wc_total else 0,
        'wc_out_of_range_pct': round(100.0 * wc_out_of_range / wc_total) if wc_total else 0,
        'wc_missing_routes': _exportDocumentMissingRoutes(all_rows, weight_carried_by_key),
        # ลูกค้าที่ผูก map ไว้แล้วแต่ยังไม่ได้ติ๊กว่าเป็นปลายทางส่งออก (เที่ยวจึงยังไม่เข้ารายงาน)
        'unflagged_destinations': _exportDocumentUnflaggedDestinations(
            _exportDocumentOtherBwsIds(), filters['export_customers'], selected_month),
        # เที่ยวที่สัญญาปรับตามน้ำมัน แต่ทีมไม่มีบิลเติมน้ำมันเดือนนี้ (อัตราในไฟล์จะว่าง)
        'fuel_missing': _exportDocumentAssignMonthlyFuelPrice(all_rows, rate_rows, fuel_lines),
        # สถานะการอ่านบิลจาก Express : ราคาน้ำมันเฉลี่ย + sheet oil ขึ้นกับตัวนี้ทั้งคู่
        'fuel_bill': dict(fuel_stats),
    })
    # เที่ยวที่เส้นทางไม่มีในหน้าค่าขนส่ง : ไม่นับในรายงาน แต่ต้องโชว์ไว้ ไม่ให้หายเงียบ
    off_route_rows = _exportDocumentRows(filters['off_route_qs'], own_port_bws, own_port_customers)
    rate_stats['off_route_trips'] = len(off_route_rows)
    rate_stats['off_route'] = _exportDocumentOffRouteSummary(off_route_rows)
    # ปุ่มในกล่องเตือน : กรองเฉพาะ "ตารางรายเที่ยว" กล่องเตือน ตัวเลขสรุป และปุ่ม export
    # ยังคิดจากทั้งชุดเหมือนเดิม จะได้ไม่หลอกว่าปัญหาหายไปแล้ว และไฟล์ที่โหลดยังครบทั้งเดือน
    # (ปุ่ม export เรียก _exportDocumentQuerySet ซึ่งไม่รู้จัก ?problem= อยู่แล้ว)
    problem = request.GET.get('problem') or ''
    if problem not in EXPORT_DOC_PROBLEM_FILTERS:
        problem = ''
    table_qs = qs
    if problem == 'off_route':
        table_qs = filters['off_route_qs']
    elif problem == 'carry_empty':
        table_qs = filters['carry_empty_qs']
    elif problem == 'self_pickup':
        table_qs = filters['self_pickup_qs']
    elif problem == 'domestic':
        table_qs = filters['domestic_qs']
    elif problem:
        match = EXPORT_DOC_PROBLEM_FILTERS[problem][1]
        table_qs = qs.filter(weight_id__in=[r['weight_id'] for r in all_rows if match(r)])
    # ?route= : กรองตารางรายเที่ยวเหลือคู่ต้นทาง -> ปลายทางเดียว (กดจากตารางสรุปของหน้าเหมือง)
    # ใช้กับเที่ยวในรายงานเท่านั้น กล่องเทา / ประเภทการบรรทุกว่าง ไม่มีคีย์เส้นทางให้เทียบ
    route_summary, route_totals = _exportDocumentRouteSummary(all_rows)
    # ใบปะหน้าของเดือนนี้ (ต้นทาง -> ปลายทาง ชุดเดียวกับในไฟล์ใบสรุปหน้าเหมือง) + ที่ / วันที่ ที่บันทึกไว้
    cover_rows = []
    if selected_month:
        saved_covers = _mineSummaryCovers(selected_month)
        for pair in sorted({(r['origin'] or '-', r['destination'] or '-') for r in all_rows}, key=lambda p: (str(p[0]), str(p[1]))):
            saved = saved_covers.get(pair)
            cover_rows.append({'origin': pair[0], 'destination': pair[1],
                               'doc_no': saved.doc_no if saved else '',
                               'doc_date': saved.doc_date.isoformat() if saved and saved.doc_date else ''})
    selected_route = request.GET.get('route') or ''
    route_label = ''
    if selected_route and problem not in EXPORT_DOC_OUTSIDE_PROBLEMS:
        picked = next((e for e in route_summary if e['key'] == selected_route), None)
        if picked is None:
            selected_route = ''
        else:
            route_label = '%s → %s' % (picked['origin'], picked['destination'])
            table_qs = table_qs.filter(weight_id__in=[
                r['weight_id'] for r in all_rows if _exportDocumentRouteKey(r) == selected_route])
    else:
        selected_route = ''
    # ?origin= : กรองตารางรายเที่ยวเหลือต้นทางเดียว (ใช้คู่กับ date_from/date_to ได้ ตอนนี้ไม่มีปุ่มในหน้าไหนส่งมาแล้ว แต่ URL ยังใช้ได้)
    selected_origin = request.GET.get('origin') or ''
    origin_label = ''
    if selected_origin.isdigit() and problem not in EXPORT_DOC_OUTSIDE_PROBLEMS:
        origin_id = int(selected_origin)
        origin_rows = [r for r in all_rows if r.get('origin_map_id') == origin_id]
        origin_label = origin_rows[0]['origin'] if origin_rows else ''
        table_qs = table_qs.filter(weight_id__in=[r['weight_id'] for r in origin_rows])
    else:
        selected_origin = ''
    # ลิงก์ของปุ่มต้องกลับไปหน้า 1 เสมอ ไม่งั้นกดจากหน้า 5 ของทั้งเดือนจะไปตกหน้าที่ไม่มีอยู่
    problem_query = request.GET.copy()
    problem_query.pop('page', None)
    problem_query.pop('problem', None)
    # ลิงก์ของตารางเส้นทาง / ปุ่มของหน้าเหมือง : ตัวกรองหลักชุดเดียวกับหน้าจอ ไม่ติด route / problem ค้าง
    route_query = problem_query.copy()
    route_query.pop('route', None)
    route_query.pop('origin', None)

    p = Paginator(table_qs, 100)
    page = request.GET.get('page')
    trips = p.get_page(page)
    rows = _exportDocumentRows(trips, own_port_bws, own_port_customers)
    # เติมให้ rows ที่โชว์บนหน้าเว็บด้วย จะได้ตรงกับไฟล์
    _exportDocumentAssignWeightCarried(rows, weight_carried_by_key)
    _exportDocumentAssignMonthlyFuelPrice(rows, rate_rows, fuel_lines)
    # กด "ดูเที่ยวเหล่านี้" ของกล่องเที่ยวในประเทศ : แถวพื้นเหลืองแบบเดียวกับเที่ยวอื่นที่ไม่นับ
    if problem == 'domestic':
        for r in rows:
            r['domestic'] = True

    option_qs = filters['option_qs']
    team_options = (option_qs.exclude(car_team_id__isnull=True)
                    .values('car_team_id', 'car_team_name')
                    .distinct()
                    .order_by('car_team_name'))
    # ตัวเลือกชนิดหิน ดึงจากข้อมูลที่มีจริงในเดือนที่เลือก
    # ไม่ดึงจากตาราง master ทั้งก้อน จะได้ไม่มีตัวเลือกที่เลือกแล้วไม่เจอข้อมูลเลย
    stone_options = (option_qs.exclude(stone_type_name__isnull=True)
                     .exclude(stone_type_name='')
                     .values_list('stone_type_name', flat=True)
                     .distinct()
                     .order_by('stone_type_name'))

    context = {
        'export_document_page': 'active',
        active: "active",
        'rows': rows,
        'trips': trips,
        'summary': summary,
        'month_list': month_list,
        'selected_month': selected_month,
        'selected_date_from': selected_date_from,
        'selected_date_to': selected_date_to,
        'selected_bws': selected_bws,
        'selected_team': selected_team,
        'selected_stone': selected_stone,
        'tab_no_origin': filters['tab_no_origin'],
        'tab_sees_all': filters['tab_sees_all'],
        'selected_case': selected_case,
        'bws_filter_value': filters['bws_filter_value'],
        'case_options': [
            (EXPORT_DOC_CASE_OWN_PORT, EXPORT_DOC_CASE_LABELS[EXPORT_DOC_CASE_OWN_PORT]),
            (EXPORT_DOC_CASE_OTHER_PORT, EXPORT_DOC_CASE_LABELS[EXPORT_DOC_CASE_OTHER_PORT]),
        ],
        'selected_source': filters['selected_source'],
        'station_case_counts': filters['station_case_counts'],
        'filter_conflict': filters['filter_conflict'],
        'case_other_port': EXPORT_DOC_CASE_OTHER_PORT,
        'source_is_default': filters['selected_source'] == EXPORT_DOC_SOURCE_DEDUP,
        'source_label': EXPORT_DOC_SOURCE_LABELS[filters['selected_source']],
        'source_options': [(value, '%d. %s' % (i, EXPORT_DOC_SOURCE_LABELS[value]))
                           for i, value in enumerate(EXPORT_DOC_SOURCE_OPTIONS, 1)],
        'include_cancel': include_cancel,
        'carry_empty_by_bws': carry_empty_by_bws,
        'self_pickup_by_bws': self_pickup_by_bws,
        'domestic_by_origin': domestic_by_origin,
        'bws_options': filters['bws_options'],
        'team_options': team_options,
        'stone_options': stone_options,
        'rate_stats': rate_stats,
        'problem': problem,
        'problem_label': EXPORT_DOC_PROBLEM_FILTERS[problem][0] if problem else '',
        'problem_count': p.count,
        'problem_query': problem_query.urlencode(),
        'route_query': route_query.urlencode(),
        'route_summary': route_summary,
        'route_totals': route_totals,
        'cover_rows': cover_rows,
        'cover_filled': sum(1 for c in cover_rows if c['doc_no']),
        'cover_missing_no': sum(1 for c in cover_rows if not c['doc_no']),
        'selected_route': selected_route,
        'route_label': route_label,
        'selected_origin': selected_origin,
        'origin_label': origin_label,
        # รายการที่อัปโหลดมารอยืนยัน (ยังไม่เขียน db)
        'pending_edit': request.session.get(EXPORT_DOC_EDIT_SESSION_KEY),
    }
    return render(request, "exportDocument/viewExportDocument.html", context)


# แผงเที่ยวส่งออกที่กรอกข้อมูลไม่ครบในหน้า weight table
# นับแค่ "ช่องที่ต้องกรอกแต่ยังว่าง" ไม่ได้เช็คกับตารางราคา (เรื่องราคาดูที่หน้า /exportDocument/)
INCOMPLETE_NO_TEAM = 'no_team'
INCOMPLETE_NO_ORIGIN_WEIGHT = 'no_origin_weight'
INCOMPLETE_NO_DEST_WEIGHT = 'no_dest_weight'
# ลำดับนี้ = ลำดับการ์ดและป้ายบนหน้าเว็บ
INCOMPLETE_REASONS = (INCOMPLETE_NO_TEAM, INCOMPLETE_NO_ORIGIN_WEIGHT, INCOMPLETE_NO_DEST_WEIGHT)
INCOMPLETE_REASON_LABELS = {
    INCOMPLETE_NO_TEAM: 'ไม่ได้ใส่ทีม',
    INCOMPLETE_NO_ORIGIN_WEIGHT: 'ไม่ได้ใส่ นน.ต้นทาง',
    INCOMPLETE_NO_DEST_WEIGHT: 'ไม่ได้ใส่ นน.ปลายทาง',
}
INCOMPLETE_PAGE_SIZE = 50
# คลิกการ์ด/เปลี่ยนหน้าบ่อย แต่ละครั้งต้องอ่านทั้งเดือนใหม่ จึงพักผลไว้สั้น ๆ
# ผลข้างเคียงที่ยอมรับได้ : แก้ใบชั่งแล้วแผงยังโชว์ของเดิมได้นานสุด 2 นาที
INCOMPLETE_CACHE_SECONDS = 120


def _exportDocumentIncomplete(trip_rows):
    """แยกเที่ยวที่กรอกข้อมูลไม่ครบ พร้อมบอกว่าขาดช่องไหน (ไม่แตะ db)

    ใช้แถวจาก _exportDocumentRows ซึ่งสลับ นน.ต้นทาง/ปลายทาง ตาม "ชั่งที่ไหน" มาแล้ว
    และแปลง 0 (= ไม่ได้ชั่ง) เป็น None ไว้แล้ว ตรงนี้จึงเช็คแค่ว่าเป็น None ไหม

    เที่ยวหนึ่งขาดได้หลายช่อง การ์ดแต่ละใบนับเที่ยวที่ขาดช่องนั้น ส่วน incomplete นับเที่ยวละครั้ง
    คืน (items, counts)
      items  = แถวเดิม + 'reasons' เฉพาะเที่ยวที่ขาดอย่างน้อย 1 ช่อง คงลำดับเดิม
      counts = {'total', 'complete', 'incomplete', 'no_team', 'no_origin_weight', 'no_dest_weight'}
    """
    counts = {reason: 0 for reason in INCOMPLETE_REASONS}
    items = []
    for r in trip_rows:
        reasons = []
        if r['team_missing']:
            reasons.append(INCOMPLETE_NO_TEAM)
        if r['origin_weight'] is None:
            reasons.append(INCOMPLETE_NO_ORIGIN_WEIGHT)
        if r['dest_weight'] is None:
            reasons.append(INCOMPLETE_NO_DEST_WEIGHT)
        if not reasons:
            continue
        for reason in reasons:
            counts[reason] += 1
        item = dict(r)
        item['reasons'] = reasons
        items.append(item)

    counts['total'] = len(trip_rows)
    counts['incomplete'] = len(items)
    counts['complete'] = counts['total'] - counts['incomplete']
    return items, counts


def _weightTableHasExportScope(company_code):
    """เช็คแบบเบา ๆ ว่าแท็บนี้ควรมีแผงเที่ยวกรอกไม่ครบไหม (เรียกทุกครั้งที่เปิด weight table)

    ตัวจริงอยู่ที่ _exportDocumentTabScope ซึ่งต้องโหลดตาราง map ทั้งก้อน
    ตรงนี้แค่กันแท็บที่ไม่เกี่ยวกับงานส่งออกเลยไม่ให้ยิง request เปล่า
    ถ้าผ่านตรงนี้แต่ตัวจริงบอกว่าไม่มีต้นทาง endpoint จะคืน 204 แล้วหน้าเว็บเอากล่องออกเอง
    """
    if not company_code:
        return False
    if company_code in COMPANY_TAB_SEES_ALL:
        return True
    return BaseCompanyMapBaseCustomer.objects.filter(base_company__code=company_code).exists()


def _exportDocumentTabScope(company_code):
    """เที่ยวส่งออกของ "ทั้งแท็บบริษัท" (ทุกต้นทางของแท็บ ไม่รวมใบยกเลิก) ทุกเดือน

    ต่างจากหน้า export ที่เลือกดูทีละตาชั่งได้ : แผงในหน้า weight table ต้องเห็นทุกใบที่ต้องแก้ของแท็บ
    กติกาว่าแท็บไหนเห็นเที่ยวไหนใช้ตัวเดียวกับหน้า export (_exportDocumentTabOriginQ)

    คืน (qs, own_port_bws, own_port_customers) หรือ None ถ้าแท็บนี้ไม่มีต้นทางส่งออกเลย
    """
    own_port_bws = _exportDocumentOwnPortBwsIds()
    other_bws = _exportDocumentOtherBwsIds()
    tab_q, no_origin = _exportDocumentTabOriginQ(company_code, own_port_bws, other_bws)
    if no_origin:
        return None

    own_port_customers = _exportDocumentOwnPortCustomers()
    qs = _exportDocumentBaseQuerySet(own_port_bws, other_bws,
                                     _exportDocumentExportCustomerIds(), own_port_customers)
    qs = qs.filter(tab_q)
    # ค่าตั้งต้นของหน้า export คือไม่เอาใบยกเลิก ตัวเลขจะได้ตรงกัน
    return qs.filter(is_cancel=False), own_port_bws, own_port_customers


def _weightTableIncompleteData(company_code, month):
    """หาเที่ยวกรอกไม่ครบของทั้งเดือน คืน dict ที่ cache ได้ หรือ None ถ้าแท็บไม่มีงานส่งออก"""
    cache_key = 'weighttable_incomplete_%s_%s' % (company_code, month or 'latest')
    data = cache.get(cache_key)
    if data is not None:
        return data

    scope = _exportDocumentTabScope(company_code)
    if scope is None:
        return None
    tab_qs, own_port_bws, own_port_customers = scope

    month_rows = (tab_qs.exclude(date__isnull=True)
                  .annotate(m=TruncMonth('date'))
                  .values_list('m', flat=True)
                  .distinct()
                  .order_by('-m'))
    month_list = [m.strftime('%Y-%m') for m in month_rows]
    if month not in month_list:
        month = month_list[0] if month_list else ''

    items, counts = _exportDocumentIncomplete([])
    if month:
        y, m = month.split('-')
        # นับเฉพาะเส้นทางที่มีในหน้าค่าขนส่ง ให้ตรงกับหน้า export ดู _exportDocumentRouteQ
        route_q = _exportDocumentRouteQ(own_port_bws, _exportDocumentOtherBwsIds(),
                                        _exportDocumentRateAsOf(month))
        # ไล่ตารางครั้งเดียวเอาเลขที่ใบ แล้วค่อยกรองเส้นทาง เหตุผลเดียวกับใน _exportDocumentQuerySet
        month_ids = list(tab_qs.filter(date__year=int(y), date__month=int(m))
                         .order_by().values_list('weight_id', flat=True))
        month_qs = (Weight.objects.filter(weight_id__in=month_ids)
                    .filter(route_q)
                    .select_related('bws', 'bws__company')
                    .order_by('-date', '-weight_id'))
        rows = _exportDocumentRows(month_qs, own_port_bws, own_port_customers)
        items, counts = _exportDocumentIncomplete(rows)

    total = counts['total']
    data = {
        'month': month,
        'month_options': [(mm, _exportDocumentThaiMonth(mm)) for mm in month_list],
        'items': items,
        'counts': counts,
        'complete_pct': round(100.0 * counts['complete'] / total) if total else 0,
    }
    cache.set(cache_key, data, INCOMPLETE_CACHE_SECONDS)
    return data


# ---------- แผงเตือนในหน้า /internationalFreightRate/ ----------
# ให้คนตั้งราคาเห็นเองว่าเส้นทางไหนยังขาดทีม หรือขาดช่วงน้ำหนัก ไม่ต้องรอคนทำเอกสารที่หน้า export มาบอก
# คำนวณด้วยชุดฟังก์ชันเดียวกับหน้า /exportDocument/ (กติกาใบชั่ง -> เส้นทางที่มีใบราคา -> จับคู่สัญญา)
# ตัวเลขจึงตรงกับกล่องแดง / กล่องน้ำหนักไม่เข้าช่วงของหน้านั้นเสมอ
# อ่านทั้งเดือน ~4 วินาที จึงให้หน้าโหลดแผงทีหลังผ่าน fetch และเก็บผลไว้
# ล้างทิ้งทุกครั้งที่มีการเพิ่ม/แก้/ลบใบราคา ด้วยการเลื่อนเลขรุ่นของ cache key
IFR_CONTRACT_ALERT_CACHE_SECONDS = 600
IFR_CONTRACT_ALERT_VERSION_KEY = 'ifr_contract_alert_version'
IFR_CONTRACT_ALERT_MONTHS = 12


def _ifrContractAlertClearCache():
    """เรียกทุกครั้งที่ใบราคาเปลี่ยน คำเตือนที่เก็บไว้ของทุกเดือนจะหมดอายุทันที"""
    try:
        cache.incr(IFR_CONTRACT_ALERT_VERSION_KEY)
    except ValueError:
        cache.set(IFR_CONTRACT_ALERT_VERSION_KEY, 2, None)


def _ifrContractAlertMonthOptions(today=None):
    """12 เดือนล่าสุด (ใหม่ -> เก่า) ไม่ query หาเดือนที่มีข้อมูล เพราะต้องกวาดทั้งตาราง weight"""
    today = today or date.today()
    y, m = today.year, today.month
    months = []
    for _ in range(IFR_CONTRACT_ALERT_MONTHS):
        months.append('%04d-%02d' % (y, m))
        y, m = (y - 1, 12) if m == 1 else (y, m - 1)
    return months


def _ifrContractAlertData(month):
    """คำเตือนของเดือนนั้น
    คืน {'no_contract': [...], 'out_of_range': [...], 'no_contract_trips', 'out_of_range_trips',
         'trip_count'}

    no_contract  : แยกเส้นทาง แจกแจงทีมที่ยังไม่อยู่ในสัญญา
    out_of_range : จัดกลุ่มตามเส้นทาง ในกลุ่มแยกทีม บอกช่วงน้ำหนักจริงเทียบกับช่วงที่ทีมนั้นมีในสัญญา
                   คนตั้งราคาจะรู้ทันทีว่าต้องเพิ่มช่วงไหน
    ทั้งสองแบบแนบ id ใบราคาที่ใช้อยู่วันนี้ไปด้วย ใช้ทำปุ่ม "แก้ไขเส้นทางนี้"
    """
    version = cache.get(IFR_CONTRACT_ALERT_VERSION_KEY) or 1
    cache_key = 'ifr_contract_alert_grouped_%s_v%s' % (month, version)
    data = cache.get(cache_key)
    if data is not None:
        return data

    # ดูทุกต้นทาง ไม่แยกตามแท็บบริษัท เหมือนรายการเส้นทางในหน้านี้ที่โชว์ทุกเส้น
    tab_qs, own_port_bws, own_port_customers = _exportDocumentTabScope(COMPANY_TAB_SEES_ALL[0])
    y, m = month.split('-')
    # ไล่ตารางครั้งเดียวเอาเลขที่ใบ เหตุผลเดียวกับใน _exportDocumentQuerySet
    month_ids = list(tab_qs.filter(date__year=int(y), date__month=int(m))
                     .order_by().values_list('weight_id', flat=True))
    route_q = _exportDocumentRouteQ(own_port_bws, _exportDocumentOtherBwsIds(),
                                    _exportDocumentRateAsOf(month))
    qs = (Weight.objects.filter(weight_id__in=month_ids).filter(route_q)
          .select_related('bws', 'bws__company'))
    rows = _exportDocumentRows(qs, own_port_bws, own_port_customers)
    _, weight_carried_by_key, _ = _exportDocumentRatePlan(rows, month)
    _exportDocumentAssignWeightCarried(rows, weight_carried_by_key)

    rate_id_by_route = {(r.origin_id, r.destination_id): r.id
                        for r in InternationalFreightRate.effectiveOn(date.today())}

    no_contract = {}
    out_of_range = {}
    for r in rows:
        route = (r['origin_map_id'], r['destination_map_id'])
        label = '%s - %s' % (r['origin'], r['destination'])
        if r.get('wc_status') == 'no_contract':
            entry = no_contract.setdefault(route, {'route': label, 'trips': 0, 'teams': defaultdict(int),
                                                   'rate_id': rate_id_by_route.get(route)})
            entry['trips'] += 1
            entry['teams'][r['team']] += 1
        elif r.get('wc_status') == 'out_of_range':
            key = route + (r['team_id'],)
            entry = out_of_range.get(key)
            if entry is None:
                bands = sorted(weight_carried_by_key.get(key) or (), key=lambda b: (b.min_weight, b.max_weight))
                entry = out_of_range[key] = {
                    'route': label, 'team': r['team'], 'trips': 0, 'min': None, 'max': None,
                    'no_weight': 0, 'bands': [b.name for b in bands],
                    'rate_id': rate_id_by_route.get(route)}
            entry['trips'] += 1
            weight = r['pay_weight']
            if weight is None:
                entry['no_weight'] += 1
            else:
                entry['min'] = weight if entry['min'] is None else min(entry['min'], weight)
                entry['max'] = weight if entry['max'] is None else max(entry['max'], weight)

    no_contract_list = []
    for entry in no_contract.values():
        entry['teams'] = [{'name': name, 'trips': n}
                          for name, n in sorted(entry['teams'].items(), key=lambda x: -x[1])]
        no_contract_list.append(entry)
    no_contract_list.sort(key=lambda x: -x['trips'])
    # จัดเป็นกลุ่มตามเส้นทาง : เดือนหนึ่งมีได้หลายสิบคู่ เส้นทาง + ทีม แสดงเรียงกันยาวจนอ่านไม่ไหว
    # หน้าเว็บพับกลุ่มไว้ เห็นแค่หัวเส้นทาง กดแล้วค่อยกางดูรายทีม
    grouped = {}
    for key, entry in out_of_range.items():
        group = grouped.setdefault(key[:2], {'route': entry['route'], 'rate_id': entry['rate_id'],
                                             'trips': 0, 'min': None, 'max': None, 'teams': []})
        group['trips'] += entry['trips']
        group['teams'].append(entry)
        for edge, pick in (('min', min), ('max', max)):
            if entry[edge] is not None:
                group[edge] = entry[edge] if group[edge] is None else pick(group[edge], entry[edge])
    for group in grouped.values():
        group['teams'].sort(key=lambda x: -x['trips'])
    out_of_range_list = sorted(grouped.values(), key=lambda x: -x['trips'])

    data = {
        'trip_count': len(rows),
        'no_contract': no_contract_list,
        'no_contract_trips': sum(e['trips'] for e in no_contract_list),
        'out_of_range': out_of_range_list,
        'out_of_range_trips': sum(e['trips'] for e in out_of_range_list),
    }
    cache.set(cache_key, data, IFR_CONTRACT_ALERT_CACHE_SECONDS)
    return data


@login_required(login_url='login')
def internationalFreightRateAlert(request):
    """fragment HTML ของแผงเตือนในหน้า /internationalFreightRate/ หน้าโหลดมาแทรกทีหลัง"""
    months = _ifrContractAlertMonthOptions()
    month = request.GET.get('month') or ''
    if month not in months:
        # ตั้งต้นที่เดือนก่อน : เดือนที่กำลังจะทำเอกสารจ่าย ข้อมูลครบทั้งเดือนแล้ว
        month = months[1]
    data = _ifrContractAlertData(month)
    return render(request, 'internationalFreightRate/_contractAlert.html', {
        'month': month,
        'month_options': [(mm, _exportDocumentThaiMonth(mm)) for mm in months],
        'alert': data,
    })


# ---------- รายงานค่าขนส่งเฉลี่ยรายเดือน (ปุ่มในหน้า /internationalFreightRate/) ----------
# แทนไฟล์ "เฉลี่ยเปอร์เซ็นต์การขนสินค้า" ที่บัญชีพิมพ์มือจากหน้าสรุปจ่ายรถร่วมทุกเดือน
# ไฟล์เดิมแยก "ตามกฎ (ไม่แบก)" กับ "แบก นน.มาก" ของรายงานนี้แยกตามช่วงน้ำหนักในสัญญาของเราแทน
# ตัวเลขคิดรายเที่ยวด้วยกติกาเดียวกับไฟล์ export (_exportDocumentTripRate) ยอดจึงตรงกับหน้าสรุปจ่าย
FREIGHT_REPORT_SHEET_COMPANY = 'เฉลี่ย'
# ชีตเฉลี่ยเรียงย้อนหลังกี่เดือน (รวมเดือนที่เลือก) เหมือนไฟล์เดิมที่ต่อบล็อกเดือนลงมาเรื่อย ๆ
# อ่านทีละเดือน เดือนละไม่กี่วินาที 6 เดือนยังโหลดทันใจ
FREIGHT_REPORT_MONTHS = 6
FREIGHT_REPORT_SHEET_STONE = 'แยกตามชนิดหิน'
FREIGHT_REPORT_SHEET_BAND = 'แยกตามช่วงน้ำหนัก'


def _freightReportPrevMonth(month):
    y, m = (int(x) for x in month.split('-'))
    y, m = (y - 1, 12) if m == 1 else (y, m - 1)
    return '%04d-%02d' % (y, m)


def _freightReportTrips(month):
    """เที่ยวของเดือน ขอบเขตเดียวกับไฟล์ export (ทุกต้นทาง ส่งให้ ไม่รวมใบยกเลิก เส้นทางที่ตั้งราคาแล้ว)
    เติม rate (บาท/ตัน) / amount (บาท) / paid (คิดเงินได้) / company (บริษัทเจ้าของต้นทาง) ให้ทุกเที่ยว
    """
    tab_qs, own_port_bws, own_port_customers = _exportDocumentTabScope(COMPANY_TAB_SEES_ALL[0])
    y, m = month.split('-')
    # ไล่ตารางครั้งเดียวเอาเลขที่ใบ เหตุผลเดียวกับใน _exportDocumentQuerySet
    ids = list(tab_qs.filter(date__year=int(y), date__month=int(m))
               .order_by().values_list('weight_id', flat=True))
    route_q = _exportDocumentRouteQ(own_port_bws, _exportDocumentOtherBwsIds(),
                                    _exportDocumentRateAsOf(month))
    qs = (Weight.objects.filter(weight_id__in=ids).filter(route_q)
          .select_related('bws', 'bws__company'))
    rows = _exportDocumentRows(qs, own_port_bws, own_port_customers)
    rate_rows, weight_carried_by_key, _ = _exportDocumentRatePlan(rows, month)
    _exportDocumentAssignWeightCarried(rows, weight_carried_by_key)
    _exportDocumentAssignFuelPrice(rows, rate_rows)

    rate_by_key = {(r['team'], r['origin'], r['destination'], r['weight_carried'], r['stone']): r
                   for r in rate_rows}
    company_by_map = {
        row.id: row.base_company.name
        for row in (BaseCompanyMapBaseCustomer.objects
                    .filter(id__in={r['origin_map_id'] for r in rows if r['origin_map_id']})
                    .select_related('base_company'))
        if row.base_company}
    for r in rows:
        rate = _exportDocumentTripRate(r, rate_by_key.get(
            (r['team'], r['origin'], r['destination'], r.get('weight_carried'), r['stone'])))
        r['rate'] = rate
        r['paid'] = bool(rate) and r['pay_weight'] is not None
        r['amount'] = r['pay_weight'] * rate if r['paid'] else Decimal(0)
        # บริษัท = เจ้าของต้นทาง (เหมือง) ต้นทางที่ยังไม่ได้ผูกบริษัทใช้ชื่อต้นทางแทน
        r['company'] = company_by_map.get(r['origin_map_id']) or r['origin'] or '-'
    return rows


def _freightReportNewBucket():
    return {'trips': 0, 'tons': Decimal(0), 'paid_tons': Decimal(0), 'amount': Decimal(0)}


def _freightReportGroup(rows, key_func):
    """รวมเที่ยวเป็นกลุ่ม : เที่ยว / ตัน / ตันที่คิดเงินได้ / เงิน แล้วแยกตามช่วงน้ำหนักด้วยตัวเลขชุดเดียวกัน

    ตันเข้าช่วงน้ำหนักทุกเที่ยวที่ตกช่วงได้ ไม่ว่าจะคิดเงินได้หรือยัง (เช่นยังไม่มีราคาน้ำมันวันนั้น)
    รายงานต้องบอกการกระจายน้ำหนักให้ครบ ส่วนค่าเฉลี่ยคิดจากเที่ยวที่คิดเงินได้ (amount ÷ paid_tons)
    เที่ยวที่ไม่ตกช่วงไหน (ทีมไม่มีสัญญา / น้ำหนักไม่เข้าช่วง) เก็บแยกไว้ที่ no_band_tons
    """
    groups = OrderedDict()
    for r in rows:
        key = key_func(r)
        g = groups.get(key)
        if g is None:
            g = groups[key] = dict(_freightReportNewBucket(), no_band_tons=Decimal(0),
                                   unpaid_tons=Decimal(0), bands=defaultdict(_freightReportNewBucket))
        tons = r['pay_weight'] or Decimal(0)
        targets = [g]
        if r.get('weight_carried'):
            targets.append(g['bands'][r['weight_carried']])
        else:
            g['no_band_tons'] += tons
        if not r['paid']:
            g['unpaid_tons'] += tons
        for bucket in targets:
            bucket['trips'] += 1
            bucket['tons'] += tons
            if r['paid']:
                bucket['paid_tons'] += tons
                bucket['amount'] += r['amount']
    return groups


def _freightReportAvg(amount, tons):
    return float(amount / tons) if tons else None


def _freightReportWorkbook(month):
    """สร้างไฟล์รายงาน 3 ชีต
    เฉลี่ย             : บล็อกรายเดือน FREIGHT_REPORT_MONTHS เดือนจนถึงเดือนที่เลือก (เก่า -> ใหม่ เหมือนไฟล์เดิม)
    แยกตามชนิดหิน     : เดือนที่เลือก เทียบเดือนก่อน
    แยกตามช่วงน้ำหนัก : เดือนที่เลือก
    """
    months = [month]
    for _ in range(FREIGHT_REPORT_MONTHS):          # +1 เดือน ไว้เทียบกับบล็อกแรกสุด
        months.insert(0, _freightReportPrevMonth(months[0]))
    trips = {m: _freightReportTrips(m) for m in months}
    prev_month = months[-2]
    rows = trips[month]
    prev_rows = trips[prev_month]
    month_th = _exportDocumentThaiMonth(month)
    prev_th = _exportDocumentThaiMonth(prev_month)

    # ช่วงน้ำหนักที่มีเที่ยวตกจริง (ทุกเดือนในรายงาน) เรียงจากเบาไปหนัก
    band_names = {r['weight_carried'] for m in months for r in trips[m] if r.get('weight_carried')}
    band_range = {}
    band_label = {}
    for name, lo, hi, description in (CarryingweightRate.objects.filter(name__in=band_names)
                                      .values_list('name', 'min_weight', 'max_weight', 'description')):
        band_range[name] = (lo, hi)
        # คำอธิบายที่บัญชีเขียนไว้ในตารางช่วงน้ำหนัก อ่านเป็นประโยคได้เลย (เหมือนบันทึกขออนุมัติ)
        band_label[name] = description or ('นน. %s ตัน' % name)
    bands = sorted(band_names, key=lambda n: band_range.get(n, (Decimal('Infinity'), 0)) + (n,))

    thin = Side(style='thin')
    box = Border(left=thin, right=thin, top=thin, bottom=thin)
    center = Alignment(horizontal='center', vertical='center', wrap_text=True)
    head_fill = PatternFill(start_color='D9E1F2', end_color='D9E1F2', fill_type='solid')
    sub_fill = PatternFill(start_color='F2F2F2', end_color='F2F2F2', fill_type='solid')
    total_fill = PatternFill(start_color='FFF2CC', end_color='FFF2CC', fill_type='solid')
    fmt = {'tons': '#,##0.00', 'rate': '#,##0.00', 'money': '#,##0.00', 'pct': '0.00%', 'int': '#,##0'}

    def put(ws, row, col, value, kind=None, bold=False, fill=None):
        cell = ws.cell(row=row, column=col)
        cell.value = value
        cell.border = box
        if kind:
            cell.number_format = fmt[kind]
        if bold:
            cell.font = Font(bold=True)
        if fill:
            cell.fill = fill
        return cell

    def header(ws, row, col, text, span_cols=1, span_rows=1):
        if span_cols > 1 or span_rows > 1:
            ws.merge_cells(start_row=row, start_column=col,
                           end_row=row + span_rows - 1, end_column=col + span_cols - 1)
        for r in range(row, row + span_rows):
            for c in range(col, col + span_cols):
                cell = ws.cell(row=r, column=c)
                cell.border = box
                cell.fill = head_fill
        cell = ws.cell(row=row, column=col)
        cell.value = text
        cell.font = Font(bold=True)
        cell.alignment = center

    def title(ws, text, last_col):
        ws.merge_cells(start_row=1, start_column=1, end_row=1, end_column=last_col)
        ws.cell(row=1, column=1).value = text
        ws.cell(row=1, column=1).font = Font(bold=True, size=14)
        ws.cell(row=2, column=1).value = (
            'คิดจากเที่ยวส่งออกทุกต้นทาง (ส่งให้ ไม่รวมใบยกเลิก เส้นทางที่ตั้งราคาแล้ว) '
            'อัตรารายเที่ยวตามราคาน้ำมันวันที่วิ่ง แบบเดียวกับไฟล์ export | '
            'ค่าขนส่งเฉลี่ย = ค่าขนส่งรวม ÷ ตันที่คิดเงินได้ | ออกเมื่อ %s' % _thaiDate(date.today()))
        ws.cell(row=2, column=1).font = Font(italic=True, color='595959')

    workbook = openpyxl.Workbook()

    # ===== ชีต 1 "เฉลี่ย" : บล็อกละเดือน บริษัท -> ต้นทาง/ปลายทาง/ชนิดหิน แยกช่วงน้ำหนัก =====
    ws = workbook.active
    ws.title = FREIGHT_REPORT_SHEET_COMPANY
    line_key = lambda r: (r['company'], r['origin'] or '-', r['destination'] or '-', r['stone'] or '-')

    fixed = ['ลำดับ', 'บริษัท', 'ต้นทาง', 'ปลายทาง', 'ชนิดหิน', 'เที่ยว',
             'ปริมาณรวม\n(ตัน)', 'ค่าขนส่งเฉลี่ย\n(บาท/ตัน)', 'ค่าขนส่งรวม\n(บาท)', 'สัดส่วนในบริษัท\n(% ตัน)']
    band_col = len(fixed) + 1
    no_band_col = band_col + 3 * len(bands)
    unpaid_col = no_band_col + 1
    prev_col = unpaid_col + 1
    last_col = prev_col + 1
    report_months = months[1:]
    title(ws, 'รายงานค่าขนส่งเฉลี่ย แยกตามบริษัทและช่วงน้ำหนัก %s - %s' % (
        _exportDocumentThaiMonth(report_months[0]), month_th), last_col)

    def write_line(row, g, labels, fill=None, bold=False, prev=None):
        for col, value in enumerate(labels, start=1):
            put(ws, row, col, value, bold=bold, fill=fill)
        put(ws, row, 6, g['trips'], 'int', bold, fill)
        put(ws, row, 7, float(g['tons']), 'tons', bold, fill)
        avg = _freightReportAvg(g['amount'], g['paid_tons'])
        put(ws, row, 8, avg, 'rate', bold, fill)
        put(ws, row, 9, float(g['amount']), 'money', bold, fill)
        put(ws, row, 10, None, 'pct', bold, fill)
        for i, name in enumerate(bands):
            band = g['bands'].get(name) or _freightReportNewBucket()
            col = band_col + 3 * i
            put(ws, row, col, float(band['tons']) if band['tons'] else None, 'tons', bold, fill)
            put(ws, row, col + 1, _freightReportAvg(band['amount'], band['paid_tons']), 'rate', bold, fill)
            put(ws, row, col + 2, float(band['tons'] / g['tons']) if band['tons'] and g['tons'] else None,
                'pct', bold, fill)
        put(ws, row, no_band_col, float(g['no_band_tons']) if g['no_band_tons'] else None, 'tons', bold, fill)
        put(ws, row, unpaid_col, float(g['unpaid_tons']) if g['unpaid_tons'] else None, 'tons', bold, fill)
        prev_avg = _freightReportAvg(prev['amount'], prev['paid_tons']) if prev else None
        put(ws, row, prev_col, prev_avg, 'rate', bold, fill)
        put(ws, row, last_col, round(avg - prev_avg, 2) if avg is not None and prev_avg is not None else None,
            'rate', bold, fill)

    row = 4
    for block_month in report_months:
        block_rows = trips[block_month]
        before = trips[_freightReportPrevMonth(block_month)]
        before_th = _exportDocumentThaiMonth(_freightReportPrevMonth(block_month))
        # หัวบล็อก : ชื่อเดือน แล้วหัวคอลัมน์ 2 แถว (ทุกบล็อกมีหัวของตัวเอง เหมือนไฟล์เดิม)
        header(ws, row, 1, 'ประจำเดือน %s' % _exportDocumentThaiMonth(block_month), span_cols=last_col)
        ws.cell(row=row, column=1).alignment = Alignment(horizontal='left', vertical='center')
        row += 1
        for i, text in enumerate(fixed, start=1):
            header(ws, row, i, text, span_rows=2)
        for i, name in enumerate(bands):
            col = band_col + 3 * i
            header(ws, row, col, band_label.get(name, name), span_cols=3)
            for j, text in enumerate(('ตัน', 'บาท/ตัน', '% ของบรรทัด')):
                header(ws, row + 1, col + j, text)
        header(ws, row, no_band_col, 'ไม่เข้าช่วง /\nไม่มีสัญญา (ตัน)', span_rows=2)
        header(ws, row, unpaid_col, 'ยังคิดเงินไม่ได้\nทั้งหมด (ตัน)', span_rows=2)
        header(ws, row, prev_col, 'ค่าขนส่งเฉลี่ย\n%s' % before_th, span_rows=2)
        header(ws, row, last_col, 'เปลี่ยนแปลง\n(บาท/ตัน)', span_rows=2)
        ws.row_dimensions[row].height = 30
        row += 2

        if not block_rows:
            put(ws, row, 1, 'ไม่มีเที่ยวในเดือนนี้')
            row += 2
            continue
        lines = _freightReportGroup(sorted(block_rows, key=line_key), line_key)
        prev_lines = _freightReportGroup(before, line_key)
        companies = _freightReportGroup(block_rows, lambda r: r['company'])
        prev_companies = _freightReportGroup(before, lambda r: r['company'])
        number = 0
        current = None
        for key, g in lines.items():
            company = key[0]
            if company != current:
                if current is not None:
                    write_line(row, companies[current], ['', 'รวม %s' % current, '', '', ''],
                               sub_fill, True, prev_companies.get(current))
                    row += 1
                current = company
                number += 1
            g_company = companies[company]
            write_line(row, g, [number, company, key[1], key[2], key[3]], prev=prev_lines.get(key))
            ws.cell(row=row, column=10).value = (float(g['tons'] / g_company['tons'])
                                                 if g_company['tons'] else None)
            row += 1
        write_line(row, companies[current], ['', 'รวม %s' % current, '', '', ''],
                   sub_fill, True, prev_companies.get(current))
        row += 1
        block_total = _freightReportGroup(block_rows, lambda r: 'all')['all']
        prev_total = _freightReportGroup(before, lambda r: 'all').get('all')
        write_line(row, block_total, ['', 'รวมทั้งสิ้น', '', '', ''], total_fill, True, prev_total)
        row += 2

    grand = _freightReportGroup(rows, lambda r: 'all').get('all')
    for col, width in zip('ABCDEFGHIJ', (6, 30, 30, 30, 22, 8, 12, 12, 15, 12)):
        ws.column_dimensions[col].width = width
    for col in range(band_col, last_col + 1):
        ws.column_dimensions[get_column_letter(col)].width = 11
    ws.freeze_panes = 'F1'

    # ===== ชีต 2 : แยกตามชนิดหิน เทียบเดือนก่อน =====
    ws2 = workbook.create_sheet(FREIGHT_REPORT_SHEET_STONE)
    stone_key = lambda r: r['stone'] or '-'
    stones = _freightReportGroup(sorted(rows, key=stone_key), stone_key)
    prev_stones = _freightReportGroup(prev_rows, stone_key)
    heads = ['ลำดับ', 'ชนิดหิน', 'ปริมาณ (ตัน)', 'สัดส่วนปริมาณ', 'ค่าขนส่งรวม (บาท)', 'สัดส่วนมูลค่า',
             'ค่าขนส่งเฉลี่ย (บาท/ตัน)', 'ปริมาณ %s (ตัน)' % prev_th, 'ปริมาณเพิ่ม/ลด',
             'ค่าขนส่งเฉลี่ย %s' % prev_th, 'ค่าขนส่งเพิ่ม/ลด']
    title(ws2, 'รายงานค่าขนส่ง แยกตามชนิดหิน ประจำเดือน %s เทียบ %s' % (month_th, prev_th), len(heads))
    for i, text in enumerate(heads, start=1):
        header(ws2, 4, i, text)
    total = grand or {'tons': Decimal(0), 'amount': Decimal(0)}
    row = 5
    stone_items = list(stones.items()) + [('รวมทั้งสิ้น', grand)] if grand else list(stones.items())
    for i, (name, g) in enumerate(stone_items, start=1):
        is_total = name == 'รวมทั้งสิ้น' and g is grand
        fill = total_fill if is_total else None
        prev = (_freightReportGroup(prev_rows, lambda r: 'all').get('all') if is_total
                else prev_stones.get(name))
        avg = _freightReportAvg(g['amount'], g['paid_tons'])
        prev_avg = _freightReportAvg(prev['amount'], prev['paid_tons']) if prev else None
        put(ws2, row, 1, '' if is_total else i, fill=fill)
        put(ws2, row, 2, name, bold=is_total, fill=fill)
        put(ws2, row, 3, float(g['tons']), 'tons', is_total, fill)
        put(ws2, row, 4, float(g['tons'] / total['tons']) if total['tons'] else None, 'pct', is_total, fill)
        put(ws2, row, 5, float(g['amount']), 'money', is_total, fill)
        put(ws2, row, 6, float(g['amount'] / total['amount']) if total['amount'] else None, 'pct', is_total, fill)
        put(ws2, row, 7, avg, 'rate', is_total, fill)
        put(ws2, row, 8, float(prev['tons']) if prev else None, 'tons', is_total, fill)
        put(ws2, row, 9, float((g['tons'] - prev['tons']) / prev['tons']) if prev and prev['tons'] else None,
            'pct', is_total, fill)
        put(ws2, row, 10, prev_avg, 'rate', is_total, fill)
        put(ws2, row, 11, (avg - prev_avg) / prev_avg if avg is not None and prev_avg else None,
            'pct', is_total, fill)
        row += 1
    for col, width in zip('ABCDEFGHIJK', (6, 30, 14, 12, 16, 12, 14, 16, 12, 16, 12)):
        ws2.column_dimensions[col].width = width
    ws2.row_dimensions[4].height = 30

    # ===== ชีต 3 : แยกตามช่วงน้ำหนัก (แทน ตามกฎ / แบก นน.มาก ของไฟล์เดิม) =====
    ws3 = workbook.create_sheet(FREIGHT_REPORT_SHEET_BAND)
    heads = ['ช่วงน้ำหนัก', 'เที่ยว', 'ปริมาณ (ตัน)', 'สัดส่วนปริมาณ', 'ค่าขนส่งรวม (บาท)',
             'ค่าขนส่งเฉลี่ย (บาท/ตัน)', 'ยังคิดเงินไม่ได้ (ตัน)']
    title(ws3, 'รายงานค่าขนส่ง แยกตามช่วงน้ำหนักในสัญญา ประจำเดือน %s' % month_th, len(heads))
    for i, text in enumerate(heads, start=1):
        header(ws3, 4, i, text)
    all_tons = grand['tons'] if grand else Decimal(0)
    band_items = [(band_label.get(name, name), grand['bands'][name], None) for name in bands] if grand else []
    no_band = [r for r in rows if not r.get('weight_carried')]
    if no_band:
        band_items.append(('ไม่เข้าช่วง / ทีมไม่มีสัญญา',
                           _freightReportGroup(no_band, lambda r: 'x')['x'], sub_fill))
    row = 5
    for label, g, fill in band_items:
        put(ws3, row, 1, label, fill=fill)
        put(ws3, row, 2, g['trips'], 'int', fill=fill)
        put(ws3, row, 3, float(g['tons']), 'tons', fill=fill)
        put(ws3, row, 4, float(g['tons'] / all_tons) if all_tons else None, 'pct', fill=fill)
        put(ws3, row, 5, float(g['amount']), 'money', fill=fill)
        put(ws3, row, 6, _freightReportAvg(g['amount'], g['paid_tons']), 'rate', fill=fill)
        unpaid = g['tons'] - g['paid_tons']
        put(ws3, row, 7, float(unpaid) if unpaid else None, 'tons', fill=fill)
        row += 1
    if grand:
        put(ws3, row, 1, 'รวมทั้งสิ้น', bold=True, fill=total_fill)
        put(ws3, row, 2, grand['trips'], 'int', True, total_fill)
        put(ws3, row, 3, float(grand['tons']), 'tons', True, total_fill)
        put(ws3, row, 4, 1 if grand['tons'] else None, 'pct', True, total_fill)
        put(ws3, row, 5, float(grand['amount']), 'money', True, total_fill)
        put(ws3, row, 6, _freightReportAvg(grand['amount'], grand['paid_tons']), 'rate', True, total_fill)
        put(ws3, row, 7, float(grand['unpaid_tons']) if grand['unpaid_tons'] else None, 'tons', True, total_fill)
    for col, width in zip('ABCDEFG', (44, 10, 14, 14, 16, 16, 16)):
        ws3.column_dimensions[col].width = width
    ws3.row_dimensions[4].height = 30
    return workbook


@login_required(login_url='login')
def exportFreightAverageReport(request):
    """ปุ่ม "รายงานค่าขนส่งเฉลี่ย" ในหน้า /internationalFreightRate/ เลือกเดือนได้ (ค่าตั้งต้น = เดือนก่อน)"""
    months = _ifrContractAlertMonthOptions()
    month = request.GET.get('month') or ''
    if month not in months:
        month = months[1]
    workbook = _freightReportWorkbook(month)
    stream = BytesIO()
    workbook.save(stream)
    response = HttpResponse(
        stream.getvalue(),
        content_type='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet')
    filename = 'รายงานค่าขนส่งเฉลี่ย_%s.xlsx' % month
    response['Content-Disposition'] = 'attachment; filename*=UTF-8\'\'%s' % quote(filename)
    return response

@login_required(login_url='login')
def weightTableIncomplete(request):
    """fragment HTML ของแผงเที่ยวกรอกไม่ครบ หน้า weight table โหลดมาแทรกทีหลัง
    แยกออกมาเพราะต้องอ่านทั้งเดือน ถ้าทำตอน render หน้าหลักจะทำให้ weight table ช้าทุกครั้ง"""
    company_code = request.session.get('company_code')
    if not company_code:
        return HttpResponse(status=403)

    # เดือนเป็นส่วนหนึ่งของ cache key ห้ามรับข้อความอะไรก็ได้
    month = request.GET.get('month') or ''
    if not re.match(r'^\d{4}-\d{2}$', month):
        month = ''
    data = _weightTableIncompleteData(company_code, month)
    if data is None:
        return HttpResponse(status=204)

    reason = request.GET.get('reason') or 'all'
    if reason not in INCOMPLETE_REASONS:
        reason = 'all'
    items = data['items']
    if reason != 'all':
        items = [i for i in items if reason in i['reasons']]
    page = Paginator(items, INCOMPLETE_PAGE_SIZE).get_page(request.GET.get('page'))

    # ลิงก์ไปหน้าแก้ไขใบชั่ง : ให้เฉพาะใบของบริษัทในแท็บนี้ และคนที่ปุ่ม "แก้ไข" ในตารางหลักให้สิทธิ์
    # editWeight เลือกฟอร์มจากธุรกิจของแท็บที่เปิดอยู่ ถ้าเปิดใบของบริษัทอื่น (เช่นจากแท็บร้อยเกาะ)
    # จะได้ฟอร์มผิดประเภท จึงไม่ให้ลิงก์ ใบพวกนั้นต้องสลับแท็บไปแก้เอง
    can_edit = request.user.is_superuser or is_account(request.user) or is_scale(request.user)
    edit_mode_by_bws = {}
    if can_edit:
        try:
            company_in = findCompanyIn(request)
        except Exception:
            company_in = []
        edit_mode_by_bws = dict(
            BaseWeightStation.objects
            .filter(id__in={i['bws_id'] for i in page.object_list},
                    company__code__in=company_in)
            .values_list('id', 'weight_type_id'))
    rows = []
    for item in page.object_list:
        row = dict(item)
        row['edit_mode'] = edit_mode_by_bws.get(item['bws_id'])
        rows.append(row)

    counts = data['counts']
    # การ์ดโชว์ครบทุกใบแม้เป็น 0 จะได้เห็นว่าช่องนั้นกรอกครบแล้ว
    cards = [{'code': 'all', 'label': 'ทั้งหมด', 'count': counts['incomplete']}]
    for code in INCOMPLETE_REASONS:
        cards.append({'code': code, 'label': INCOMPLETE_REASON_LABELS[code],
                      'count': counts[code]})

    context = dict(data)
    context.update({
        'page': page,
        'rows': rows,
        'reason': reason,
        'cards': cards,
    })
    return render(request, "weight/_incompletePanel.html", context)


@login_required(login_url='login')
def exportExcelTripEdit(request):
    """ไฟล์สำหรับแก้ไขรายเที่ยว แล้วอัปกลับมาอัปเดต db

    เป็นคนละไฟล์กับรายงาน template ตั้งใจให้เรียบ ไม่มีสูตรและมีแค่ sheet เดียว
    คอลัมน์ A เก็บ weight_id ไว้ map ตอนอัปกลับ ช่องอื่นเป็นข้อมูลประกอบให้ดูว่าเป็นเที่ยวไหน
    แก้ได้จริง 2 ช่อง : G นน.ปลายทาง กับ K ประเภทเที่ยว (ส่งออก / ในประเทศ)
    """
    try:
        active = request.session['company_code']
    except KeyError:
        return redirect('logout')

    _exportProgressSweep()
    # ไฟล์นี้ไม่ได้เปิด template ใหญ่เหมือนรายงาน เวลาจึงไปกองที่ดึงข้อมูลกับบันทึกไฟล์
    _exportProgressSet(request, 2, 'กำลังดึงข้อมูลรายเที่ยว')
    qs, filters, _ = _exportDocumentQuerySet(request)
    rows = _exportDocumentRows(qs, filters['own_port_bws'], filters['own_port_customers'])
    # issue #136 : หน้าเหมืองโหลดเฉพาะเที่ยวที่ยังขาด นน.ปลายทาง และ/หรือ เฉพาะคู่ต้นทาง -> ปลายทาง
    route = request.GET.get('route') or ''
    if route:
        rows = [r for r in rows if _exportDocumentRouteKey(r) == route]
    missing_only = request.GET.get('missing_only') == '1'
    if missing_only:
        rows = [r for r in rows if r['dest_weight'] is None]
    # เที่ยวที่ติ๊กเป็นในประเทศไว้แล้ว ต่อท้ายไฟล์ (คอลัมน์ K = ในประเทศ) ไว้เปลี่ยนกลับเป็นส่งออกได้
    # ไฟล์ "เฉพาะเที่ยวที่ขาด" ไม่ใส่ เพราะเป็นไฟล์กรอกน้ำหนักของเที่ยวที่นับอยู่
    domestic_rows = []
    if not missing_only and filters.get('domestic_qs') is not None:
        domestic_rows = _exportDocumentRows(filters['domestic_qs'], filters['own_port_bws'],
                                            filters['own_port_customers'])
        if route:
            domestic_rows = [r for r in domestic_rows if _exportDocumentRouteKey(r) == route]
    if not rows and not domestic_rows:
        if missing_only:
            return HttpResponse("ไม่มีเที่ยวที่ขาด นน.ปลายทาง ตามเงื่อนไขที่เลือก กรอกครบแล้ว")
        return HttpResponse("ไม่พบข้อมูลตามเงื่อนไขที่เลือก จึงยังไม่มีอะไรให้แก้ไข")
    edit_rows = ([(r, EXPORT_DOC_TRIP_KIND_EXPORT) for r in rows]
                 + [(r, EXPORT_DOC_TRIP_KIND_DOMESTIC) for r in domestic_rows])
    if len(edit_rows) > EXPORT_DOC_EDIT_MAX_ROWS:
        return HttpResponse("มี %s เที่ยว เกิน %s ที่ไฟล์แก้ไขรองรับ กรุณากรองให้แคบลงก่อน"
                            % (len(edit_rows), EXPORT_DOC_EDIT_MAX_ROWS))

    _exportProgressSet(request, 50, 'กำลังเขียนข้อมูลลงไฟล์ %s เที่ยว' % len(edit_rows))
    workbook = openpyxl.Workbook()
    worksheet = workbook.active
    worksheet.title = EXPORT_DOC_EDIT_SHEET

    worksheet.cell(row=1, column=1).value = (
        'แก้ได้เฉพาะช่องพื้นเหลือง : G นน.ปลายทาง และ K ประเภทเที่ยว '
        '(เลือก "ในประเทศ" = ไม่ใช่เที่ยวส่งออก ไม่นับในรายงาน ใบชั่งไม่ถูกลบ เปลี่ยนกลับเป็น "ส่งออก" ได้) | '
        'ช่องอื่นรวมถึง F นน.ต้นทาง และ J ทีมรถร่วม แก้แล้วระบบจะไม่นำไปใช้ | '
        'ห้ามแก้หรือลบคอลัมน์ A (weight_id) เพราะใช้เป็นตัวอ้างอิงตอนอัปกลับ | '
        'ห้ามสลับหรือแทรกคอลัมน์ | ช่องที่เว้นว่างไว้ = ไม่เปลี่ยนแปลง')
    worksheet.cell(row=1, column=1).font = Font(color='C00000', italic=True)

    header_fill = PatternFill(start_color='D9E1F2', end_color='D9E1F2', fill_type='solid')
    locked_fill = PatternFill(start_color='E7E6E6', end_color='E7E6E6', fill_type='solid')
    edit_fill = PatternFill(start_color='FFF2CC', end_color='FFF2CC', fill_type='solid')

    for i, title in enumerate(EXPORT_DOC_EDIT_COLUMNS, start=1):
        cell = worksheet.cell(row=EXPORT_DOC_EDIT_HEADER_ROW, column=i)
        cell.value = title
        cell.font = Font(bold=True)
        cell.fill = header_fill

    for i, (r, trip_kind) in enumerate(edit_rows):
        row = EXPORT_DOC_EDIT_FIRST_ROW + i
        worksheet.cell(row=row, column=1).value = r['weight_id']
        worksheet.cell(row=row, column=1).fill = locked_fill
        worksheet.cell(row=row, column=2).value = r['date']
        worksheet.cell(row=row, column=3).value = r['origin']
        worksheet.cell(row=row, column=4).value = r['destination']
        worksheet.cell(row=row, column=5).value = r['stone']
        origin_cell = worksheet.cell(row=row, column=EXPORT_DOC_EDIT_ORIGIN_COL)
        origin_cell.value = float(r['origin_weight']) if r['origin_weight'] is not None else None
        # นน.ต้นทางแสดงไว้ให้เทียบเฉยๆ แก้ไม่ได้ จึงใช้สีเดียวกับช่อง weight_id
        origin_cell.fill = locked_fill
        dest_cell = worksheet.cell(row=row, column=EXPORT_DOC_EDIT_DEST_COL)
        dest_cell.value = float(r['dest_weight']) if r['dest_weight'] is not None else None
        dest_cell.fill = edit_fill
        worksheet.cell(row=row, column=8).value = r['car_registration']
        worksheet.cell(row=row, column=9).value = r['doc_id']
        team_cell = worksheet.cell(row=row, column=EXPORT_DOC_EDIT_TEAM_COL)
        # เที่ยวที่ยังไม่มีทีมให้เว้นว่างไว้จริง ๆ ไม่ต้องใส่คำว่า "ไม่ระบุทีม"
        # ไฟล์นี้เป็นไฟล์กรอกข้อมูล ช่องว่างสื่อว่า "ยังไม่ได้ระบุ" ตรงกว่า
        team_cell.value = None if r['team_missing'] else r['team']
        # ดูได้อย่างเดียว สีเดียวกับช่องที่ห้ามแก้ ทีมรถร่วมเลิกให้แก้ผ่านไฟล์นี้แล้ว
        team_cell.fill = locked_fill
        kind_cell = worksheet.cell(row=row, column=EXPORT_DOC_EDIT_KIND_COL)
        kind_cell.value = trip_kind
        kind_cell.fill = edit_fill

    # คอลัมน์ K เลือกจาก dropdown กันพิมพ์ผิด (พิมพ์เองก็ได้ ต้องตรงคำ ไม่งั้นตอนอัปจะขึ้นเป็นแถวมีปัญหา)
    kind_list = DataValidation(type='list', allow_blank=True,
                               formula1='"%s,%s"' % (EXPORT_DOC_TRIP_KIND_EXPORT, EXPORT_DOC_TRIP_KIND_DOMESTIC))
    kind_list.errorTitle = 'ประเภทเที่ยว'
    kind_list.error = 'เลือกได้แค่ "%s" หรือ "%s"' % (EXPORT_DOC_TRIP_KIND_EXPORT, EXPORT_DOC_TRIP_KIND_DOMESTIC)
    worksheet.add_data_validation(kind_list)
    kind_letter = get_column_letter(EXPORT_DOC_EDIT_KIND_COL)
    kind_list.add('%s%d:%s%d' % (kind_letter, EXPORT_DOC_EDIT_FIRST_ROW,
                                 kind_letter, EXPORT_DOC_EDIT_FIRST_ROW + len(edit_rows) - 1))

    for i, width in enumerate((14, 12, 18, 18, 22, 14, 14, 14, 12, 34, 20), start=1):
        worksheet.column_dimensions[get_column_letter(i)].width = width
    worksheet.freeze_panes = 'A%d' % EXPORT_DOC_EDIT_FIRST_ROW

    _exportProgressSet(request, 72, 'กำลังบันทึกไฟล์')
    stream = BytesIO()
    workbook.save(stream)

    _exportProgressSet(request, 100, 'ไฟล์พร้อมแล้ว กำลังส่งให้เบราว์เซอร์', done=True)
    response = HttpResponse(
        stream.getvalue(),
        content_type='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet')
    filename = 'trip_edit_%s_%s%s%s.xlsx' % (
        active, filters['selected_month'] or 'all', '_missing' if missing_only else '',
        _exportDocumentSourceFilePart(filters))
    response['Content-Disposition'] = 'attachment; filename*=UTF-8\'\'%s' % quote(filename)
    return _exportDocumentMarkDownloadDone(request, response)


def _exportDocumentTripEditScope(request, own_port_bws):
    """ขอบเขตที่ไฟล์กรอก นน.ปลายทาง แก้ได้ : คืน (Q ของแท็บ, ข้อความ error) ใช้ทั้งตอนอัปโหลดและตอนยืนยัน

    แท็บใน session ต้องเป็นแท็บที่ผูกกับผู้ใช้จริง (setSessionCompany ใส่รหัสอะไรก็ได้)
    และใบชั่งต้องอยู่ในแท็บนั้น (กติกาเดียวกับที่หน้าเห็น _exportDocumentTabOriginQ)
    ไม่งั้นคนแท็บเหมืองหนึ่งอัปไฟล์ไปแก้น้ำหนัก / ติ๊กในประเทศ เที่ยวของเหมืองอื่นได้
    """
    company_code = request.session.get('company_code')
    if not _userHasCompanyTab(request.user, company_code):
        return None, 'แท็บบริษัทที่เปิดอยู่ไม่ได้อยู่ในสิทธิ์ของผู้ใช้นี้'
    tab_q, tab_no_origin = _exportDocumentTabOriginQ(company_code, own_port_bws, _exportDocumentOtherBwsIds())
    if tab_no_origin:
        return None, 'แท็บนี้ยังไม่มีต้นทางที่ผูกไว้ จึงยังแก้เที่ยวไม่ได้'
    return tab_q, ''


@login_required(login_url='login')
def uploadTripEdit(request):
    """อ่านไฟล์ที่แก้แล้ว เทียบกับ db แล้วพักรายการที่จะเปลี่ยนไว้ใน session เพื่อให้ดูก่อนยืนยัน
    ขั้นนี้ยังไม่เขียนอะไรลง db"""
    if request.method != 'POST':
        return redirect('viewExportDocument')

    upload = request.FILES.get('trip_edit_file')
    if not upload:
        messages.error(request, 'ยังไม่ได้เลือกไฟล์')
        return redirect('viewExportDocument')
    tab_q, scope_error = _exportDocumentTripEditScope(request, _exportDocumentOwnPortBwsIds())
    if scope_error:
        messages.error(request, 'ยังไม่ได้อ่านไฟล์ : %s' % scope_error)
        return redirect('viewExportDocument')

    _exportProgressSweep()
    _exportProgressSet(request, 5, 'กำลังอ่านไฟล์ที่อัปโหลด')
    try:
        workbook = openpyxl.load_workbook(upload, data_only=True)
        worksheet = workbook[EXPORT_DOC_EDIT_SHEET]
    except KeyError:
        messages.error(request, 'ไม่พบ sheet "%s" ในไฟล์ กรุณาใช้ไฟล์ที่โหลดจากปุ่ม '
                                '"Export ไฟล์สำหรับแก้ไข"' % EXPORT_DOC_EDIT_SHEET)
        return redirect('viewExportDocument')
    except Exception:
        messages.error(request, 'อ่านไฟล์ไม่ได้ ต้องเป็นไฟล์ .xlsx เท่านั้น')
        return redirect('viewExportDocument')

    # อ้างอิงจาก db เสมอ ไม่เชื่อค่าอื่นในไฟล์นอกจาก weight_id กับ นน.ปลายทาง
    # รับได้ทั้ง 2 เคส ตาชั่งที่อยู่นอกทั้งสองลิสต์เท่านั้นที่ถือว่าไม่อยู่ในขอบเขตของหน้านี้
    own_port_bws = _exportDocumentOwnPortBwsIds()
    allowed_bws = set(own_port_bws) | set(_exportDocumentOtherBwsIds())

    changes = []
    errors = []
    seen_ids = set()
    # เที่ยวที่ตอนนี้ติ๊กเป็นในประเทศอยู่ : ใช้เทียบคอลัมน์ K ว่าเปลี่ยนจริงไหม โดยไม่ต้องยิง query ทีละแถว
    domestic_now = set(ExportDocumentTripExclusion.objects.filter(is_excluded=True)
                       .values_list('weight_id', flat=True))

    _exportProgressSet(request, 60, 'กำลังเทียบข้อมูลกับระบบ')
    last_row = worksheet.max_row
    row_span = max(last_row - EXPORT_DOC_EDIT_FIRST_ROW, 1)

    for row in range(EXPORT_DOC_EDIT_FIRST_ROW, last_row + 1):
        # รายงานทุก 200 แถว ไม่ใช่ทุกแถว เพราะแต่ละครั้งเขียนไฟล์ 1 ที
        # ถี่กว่านี้จะเสียเวลาไปกับการเขียนไฟล์มากกว่างานจริง
        if row % 200 == 0:
            _exportProgressSet(
                request,
                60 + int(38 * (row - EXPORT_DOC_EDIT_FIRST_ROW) / row_span),
                'กำลังเทียบข้อมูลกับระบบ แถวที่ %s จาก %s' % (row, last_row))

        raw_id = worksheet.cell(row=row, column=EXPORT_DOC_EDIT_ID_COL).value
        if raw_id in (None, ''):
            continue
        try:
            weight_id = int(raw_id)
        except (TypeError, ValueError):
            errors.append('แถว %s : weight_id "%s" ไม่ใช่ตัวเลข' % (row, raw_id))
            continue
        if weight_id in seen_ids:
            errors.append('แถว %s : weight_id %s ซ้ำกับแถวก่อนหน้า' % (row, weight_id))
            continue
        seen_ids.add(weight_id)

        # อ่านทุกช่องที่แก้ได้ก่อน ถ้าไม่มีช่องไหนกรอกมาเลยก็ข้ามไป ไม่ต้องยิง query
        raw_values = {}
        for col, label, attr, kind in EXPORT_DOC_EDIT_FIELDS:
            value = worksheet.cell(row=row, column=col).value
            if isinstance(value, str):
                value = value.strip()
            # ช่องว่าง = ไม่เปลี่ยน
            if value in (None, ''):
                continue
            raw_values[attr] = (col, label, kind, value)
        # คอลัมน์ K ประเภทเที่ยว : เอาเฉพาะแถวที่ค่าต่างจากสถานะตอนนี้ ช่องว่าง = ไม่เปลี่ยน
        want_domestic = None
        raw_kind = worksheet.cell(row=row, column=EXPORT_DOC_EDIT_KIND_COL).value
        if isinstance(raw_kind, str):
            raw_kind = raw_kind.strip()
        if raw_kind not in (None, ''):
            if raw_kind not in (EXPORT_DOC_TRIP_KIND_EXPORT, EXPORT_DOC_TRIP_KIND_DOMESTIC):
                errors.append('แถว %s : %s "%s" ต้องเป็น "%s" หรือ "%s"'
                              % (row, EXPORT_DOC_TRIP_KIND_LABEL, raw_kind,
                                 EXPORT_DOC_TRIP_KIND_EXPORT, EXPORT_DOC_TRIP_KIND_DOMESTIC))
            elif (raw_kind == EXPORT_DOC_TRIP_KIND_DOMESTIC) != (weight_id in domestic_now):
                want_domestic = raw_kind == EXPORT_DOC_TRIP_KIND_DOMESTIC
        if not raw_values and want_domestic is None:
            continue


        weight = Weight.objects.filter(pk=weight_id).first()
        if weight is None:
            errors.append('แถว %s : ไม่พบ weight_id %s ในระบบ' % (row, weight_id))
            continue
        if not Weight.objects.filter(pk=weight_id).filter(tab_q).exists():
            errors.append('แถว %s : weight_id %s ไม่ได้อยู่ในแท็บบริษัทที่เปิดอยู่' % (row, weight_id))
            continue
        # กันอัปไฟล์ผิดแล้วไปแก้เที่ยวที่ไม่ได้อยู่ในขอบเขตของหน้านี้
        if weight.bws_id not in allowed_bws or not _exportDocumentCarryCounted(weight.carry_type_name):
            errors.append('แถว %s : weight_id %s ไม่ได้อยู่ในเงื่อนไขของหน้านี้ '
                          '(ส่งให้หรือประเภทการบรรทุกว่าง + ตาชั่งของเคส 1 หรือ 2)' % (row, weight_id))
            continue

        # "ชั่งที่ไหน" เป็นตัวกำหนดว่าน้ำหนักฝั่งไหนเก็บอยู่ฟิลด์ไหน ต้องหาก่อนถึงจะเทียบค่าเก่าได้ถูก
        weighed_at = _exportDocumentWeighedAt(weight.bws_id, own_port_bws)

        fields = []
        apply_values = {}
        for attr, (col, label, kind, value) in raw_values.items():
            # ไฟล์นี้แก้ได้แค่น้ำหนักปลายทาง ทีมรถร่วมในคอลัมน์ J เป็นข้อมูลประกอบ ไม่ถูกอ่านกลับ
            if kind == 'ton':
                attr = _exportDocumentTonAttr(attr, weighed_at)
                try:
                    new_ton = Decimal(str(value)).quantize(Decimal('0.001'))
                except (InvalidOperation, TypeError, ValueError):
                    errors.append('แถว %s : %s "%s" ไม่ใช่ตัวเลข' % (row, label, value))
                    continue
                if new_ton < 0:
                    errors.append('แถว %s : %s ติดลบ (%s)' % (row, label, value))
                    continue
                if new_ton > EXPORT_DOC_EDIT_MAX_TON:
                    errors.append('แถว %s : %s = %s เกิน %s ตัน น่าจะพิมพ์ตกจุดทศนิยม'
                                  % (row, label, value, EXPORT_DOC_EDIT_MAX_TON))
                    continue
                old_ton = getattr(weight, attr)
                if old_ton is not None and Decimal(old_ton).quantize(Decimal('0.001')) == new_ton:
                    continue
                apply_values[attr] = str(new_ton)
                fields.append({
                    'label': label,
                    'old': '%.3f' % old_ton if old_ton is not None else '(ว่าง)',
                    'new': '%.3f' % new_ton,
                })

        if want_domestic is not None:
            fields.append({
                'label': EXPORT_DOC_TRIP_KIND_LABEL,
                'old': EXPORT_DOC_TRIP_KIND_EXPORT if want_domestic else EXPORT_DOC_TRIP_KIND_DOMESTIC,
                'new': (EXPORT_DOC_TRIP_KIND_DOMESTIC + ' (ไม่นับในรายงาน)') if want_domestic
                else (EXPORT_DOC_TRIP_KIND_EXPORT + ' (กลับมานับ)'),
            })

        if not fields:
            continue

        changes.append({
            'weight_id': weight_id,
            'date': weight.date.strftime('%d/%m/%Y') if weight.date else '',
            'doc_id': weight.doc_id or '',
            'fields': fields,
            'apply': apply_values,
            # None = ไม่เปลี่ยนประเภทเที่ยว, True = ติ๊กเป็นในประเทศ, False = เปลี่ยนกลับเป็นส่งออก
            'domestic': want_domestic,
        })

    if len(changes) > EXPORT_DOC_EDIT_MAX_CHANGES:
        messages.error(request, 'มีรายการจะเปลี่ยน %s แถว เกิน %s ที่รับได้ในรอบเดียว'
                                % (len(changes), EXPORT_DOC_EDIT_MAX_CHANGES))
        return redirect('viewExportDocument')

    request.session[EXPORT_DOC_EDIT_SESSION_KEY] = {
        'changes': changes,
        'errors': errors[:50],
        'error_count': len(errors),
        'filename': upload.name,
    }
    _exportProgressSet(request, 100,
                       'ตรวจไฟล์เสร็จแล้ว พบรายการจะเปลี่ยน %s แถว' % len(changes),
                       done=True)
    return redirect('viewExportDocument')


@login_required(login_url='login')
def confirmTripEdit(request):
    """เขียนรายการที่พักไว้ลง db จริง

    save ทีละแถวเพราะ signal pre_save บน Weight เป็นตัวเก็บค่าเก่าลง WeightHistory
    ถ้าใช้ bulk_update จะข้าม signal แล้วประวัติหาย
    """
    if request.method != 'POST':
        return redirect('viewExportDocument')

    pending = request.session.get(EXPORT_DOC_EDIT_SESSION_KEY) or {}
    changes = pending.get('changes') or []
    if not changes:
        messages.error(request, 'ไม่มีรายการรอยืนยัน')
        return redirect('viewExportDocument')

    own_port_bws = _exportDocumentOwnPortBwsIds()
    # เช็คแท็บซ้ำตอนยืนยัน : รายการที่พักไว้ใน session อาจมาจากแท็บอื่น (สลับแท็บระหว่างพรีวิว)
    tab_q, scope_error = _exportDocumentTripEditScope(request, own_port_bws)
    if scope_error:
        messages.error(request, 'ยังไม่ได้บันทึก : %s' % scope_error)
        return redirect('viewExportDocument')
    in_tab = set(Weight.objects.filter(pk__in=[c['weight_id'] for c in changes])
                 .filter(tab_q).values_list('weight_id', flat=True))
    allowed_bws = set(own_port_bws) | set(_exportDocumentOtherBwsIds())
    applied = 0
    skipped = 0
    marked_domestic = 0
    marked_export = 0

    with transaction.atomic():
        for change in changes:
            weight = Weight.objects.filter(pk=change['weight_id']).first()
            # ตรวจซ้ำอีกรอบ เผื่อมีคนแก้ระหว่างที่ค้างพรีวิวอยู่
            if (weight is None
                    or weight.pk not in in_tab
                    or weight.bws_id not in allowed_bws
                    or not _exportDocumentCarryCounted(weight.carry_type_name)):
                skipped += 1
                continue

            apply_values = change.get('apply') or {}
            # แถวที่เปลี่ยนแค่ประเภทเที่ยว ไม่ต้อง save ใบชั่ง (ไม่ให้เกิดประวัติการแก้ weight เปล่า ๆ)
            if apply_values:
                for attr, value in apply_values.items():
                    setattr(weight, attr, value)
                weight.save()

                # ค้นด้วย weight_table_id (FK มี index) ไม่ใช่ weight_id ซึ่งไม่มี index
                # ค่าเท่ากันเสมอ (signal ใส่ทั้งคู่จากใบเดียวกัน) แต่ weight_id ต้องไล่ทั้งตาราง ~2.8 แสนแถวทีละเที่ยว
                # ไฟล์ 1,096 เที่ยวเคยค้างใน transaction นี้ 20+ นาที กดซ้ำแล้วเจอ Lock wait timeout (1205)
                history = (WeightHistory.objects.filter(weight_table_id=weight.pk)
                           .order_by('-update', '-id').first())
                if history:
                    history.user_update = request.user
                    history.save()

            # ประเภทเที่ยว : จดในตารางของตัวเอง ไม่แตะใบชั่ง (ดู ExportDocumentTripExclusion)
            want_domestic = change.get('domestic')
            if want_domestic is not None:
                exclusion, created = ExportDocumentTripExclusion.objects.get_or_create(
                    weight_id=weight.pk,
                    defaults={'is_excluded': want_domestic, 'created_by': request.user,
                              'updated_by': request.user})
                if not created and exclusion.is_excluded != want_domestic:
                    exclusion.is_excluded = want_domestic
                    exclusion.updated_by = request.user
                    exclusion.save()
                if want_domestic:
                    marked_domestic += 1
                else:
                    marked_export += 1
            applied += 1

    request.session.pop(EXPORT_DOC_EDIT_SESSION_KEY, None)
    kind_note = []
    if marked_domestic:
        kind_note.append('ติ๊กเป็นในประเทศ %s เที่ยว ไม่นับในรายงานแล้ว' % marked_domestic)
    if marked_export:
        kind_note.append('เปลี่ยนกลับเป็นส่งออก %s เที่ยว' % marked_export)
    messages.success(request, 'อัปเดตแล้ว %s เที่ยว%s%s'
                              % (applied,
                                 ' (%s)' % ', '.join(kind_note) if kind_note else '',
                                 ' (ข้าม %s เที่ยวที่ข้อมูลเปลี่ยนไปแล้ว)' % skipped if skipped else ''))
    return redirect('viewExportDocument')


@login_required(login_url='login')
def cancelTripEdit(request):
    """ทิ้งรายการที่พักไว้ ไม่เขียนอะไร"""
    request.session.pop(EXPORT_DOC_EDIT_SESSION_KEY, None)
    return redirect('viewExportDocument')


# ---------- issue #136 : ขั้นตอนของหน้าเหมือง (กรอก นน.ปลายทาง -> ใบสรุปหน้าเหมือง) ----------
# งานจริงแบ่ง 2 ช่วง : หน้าเหมืองกรอกน้ำหนักปลายทางแล้วทำใบสรุปแยกตามต้นทางส่งบัญชี
# จากนั้นบัญชีถึงทำสรุปจ่าย / ปะหน้า (ไฟล์ Export Excel เดิม) ส่วนนี้เป็นของหน้าเหมืองล้วน ไม่มีตัวเงิน

def _exportDocumentRouteKey(row):
    """คีย์ของคู่ ต้นทาง -> ปลายทาง ใช้ใน ?route= (id แถว map ทั้งสองฝั่ง เพราะชื่อในตาราง map ไม่ unique)"""
    return '%s-%s' % (row.get('origin_map_id') or 0, row.get('destination_map_id') or 0)


def _exportDocumentRouteSummary(trip_rows):
    """ตารางสรุปบนหน้าเว็บ : 1 แถว = 1 คู่ต้นทาง -> ปลายทาง พร้อมจำนวนเที่ยวที่ยังขาดข้อมูล
    เรียงตามต้นทาง แล้วปลายทาง (เหมืองไล่งานทีละต้นทาง)"""
    routes = OrderedDict()
    for r in trip_rows:
        key = _exportDocumentRouteKey(r)
        entry = routes.get(key)
        if entry is None:
            entry = routes[key] = {'key': key, 'origin': r['origin'] or '-',
                                   'destination': r['destination'] or '-', 'trips': 0,
                                   'no_dest_weight': 0, 'no_origin_weight': 0, 'no_team': 0}
        entry['trips'] += 1
        if r['dest_weight'] is None:
            entry['no_dest_weight'] += 1
        if r['origin_weight'] is None:
            entry['no_origin_weight'] += 1
        if r['team_missing']:
            entry['no_team'] += 1
    result = sorted(routes.values(), key=lambda e: (str(e['origin']), str(e['destination'])))
    totals = {k: sum(e[k] for e in result)
              for k in ('trips', 'no_dest_weight', 'no_origin_weight', 'no_team')}
    return result, totals


def _userHasCompanyTab(user, company_code):
    """แท็บใน session เป็นบริษัทที่ผูกกับ UserProfile ของผู้ใช้จริงไหม
    setSessionCompany ใส่รหัสอะไรลง session ก็ได้ งานที่เขียนข้อมูล (บันทึกการแบ่งนาม / ลำดับที่ออกใบปะหน้า)
    จึงเชื่อแท็บใน session อย่างเดียวไม่ได้ · ALL ไม่มีแถวใน BaseCompany : ให้เฉพาะคนที่มีแท็บร้อยเกาะ"""
    codes = set(BaseCompany.objects.filter(userprofile__user=user).values_list('code', flat=True))
    return company_code in codes or (company_code == 'ALL' and 'ROI' in codes)


def _plainText(message, status=200):
    """ข้อความตอบกลับแบบ text ธรรมดา : ข้อความมีชื่อนาม / ชื่อหินจากข้อมูล ห้ามให้เบราว์เซอร์ตีความเป็น HTML"""
    return HttpResponse(message, content_type='text/plain; charset=utf-8', status=status)


# ใบสรุปหน้าเหมือง : ทำตามไฟล์ที่หน้างานทำจริง (ตัวอย่าง "กงตาก3-ปัญจะใหม่ ต.ค69 แร่ยิปซั่ม6นิ้ว.xlsx")
#   สรุป <เหมือง>           : หนังสือสรุปยอดของเหมืองนั้นทุกท่าเรือ (แบบ Sheet1 ของตัวอย่าง)
#   <เหมือง>-<ท่า>          : รายเที่ยวด้านซ้าย + ตารางสรุป เส้นทาง -> สินค้า -> ทีม ด้านขวา (แบบ sheet สินค้าของตัวอย่าง)
#   ปะหน้า <เหมือง>-<ท่า>   : บันทึกถึงผู้อำนวยการฝ่ายผลิต พร้อมตารางสรุปชุดเดียวกัน (แบบ ใบปะหน้า ของตัวอย่าง)
# ตัวเลขในตารางสรุปทุกที่เป็นสูตรที่นับ / รวมจากรายเที่ยว หน้างานแก้ น้ำหนักในไฟล์แล้วยอดตามเอง
# ไม่มีอัตราค่าขนส่ง (เป็นงานของบัญชี)
MINE_SUMMARY_INDEX_SHEET = 'สารบัญ'
MINE_SUMMARY_FONT = 'Angsana New'
MINE_SUMMARY_MISSING_FILL = 'FFF2CC'
MINE_SUMMARY_NUM = '_-* #,##0.00_-;\-* #,##0.00_-;_-* "-"??_-;_-@_-'
MINE_SUMMARY_TRIP_COLUMNS = [   # (หัว, ความกว้าง) แถว 1 = หัว ข้อมูลเริ่มแถว 2 เหมือนตัวอย่าง
    ('ลำดับที่ใบชั่ง', 13), ('ทะเบียนรถ', 12), ('วันที่', 11), ('ทีม', 26), ('ชื่อเหมือง', 30),
    ('ชื่อสินค้า', 22), ('น้ำหนักที่แบก', 14), ('นน.ต้นทาง (ตัน)', 15), ('นน.ปลายทาง (ตัน)', 16),
    ('นน.ส่วนต่าง (ตัน)', 16), ('นน.จ่ายค่าบรรทุก (ตัน)', 19), ('หมายเหตุ', 22),
]
# คอลัมน์ของชีตรายเที่ยว : D ทีม / F ชนิดหิน / G น้ำหนักที่แบก (แยกจากชื่อสินค้า) / H-K น้ำหนัก
MINE_SUMMARY_COL_TEAM = 'D'
MINE_SUMMARY_COL_STONE = 'F'
MINE_SUMMARY_COL_BAND = 'G'
MINE_SUMMARY_COL_ORIGIN_W = 'H'
MINE_SUMMARY_COL_DEST_W = 'I'
MINE_SUMMARY_WEIGHT_COLS = 'HIJK'   # นน.ต้นทาง / ปลายทาง / ส่วนต่าง / จ่ายค่าบรรทุก
MINE_SUMMARY_PIVOT_COL = 14      # N : ตารางสรุปด้านขวาของรายเที่ยว (เว้น M หนึ่งคอลัมน์)
MINE_SUMMARY_PIVOT_ROW = 3       # หัวตารางสรุปแถว 3 เหมือนตัวอย่าง
MINE_SUMMARY_COVER_ROW = 11      # ใบปะหน้า : หัวตารางสรุปแถว 11 เหมือนตัวอย่าง
# คำที่ตัดออกตอนตั้งชื่อ sheet (ชื่อ sheet ยาวได้ 31 ตัว ชื่อเต็มอยู่ในตัว sheet แล้ว)
MINE_SUMMARY_NAME_NOISE = ('บริษัท', 'จำกัด', 'บจก.', 'หจก.', 'บจก', 'หจก', 'ท่าเรือ')


def _mineSummarySheetTitle(name, used):
    """ชื่อ sheet ห้ามเกิน 31 ตัว ห้ามมีอักขระบางตัว และห้ามซ้ำ (ไม่สนตัวพิมพ์เล็กใหญ่)"""
    clean = ''.join(' ' if ch in '[]:*?/\\' else ch for ch in str(name or '-'))
    clean = ' '.join(clean.split()).strip("' ") or '-'
    base = clean[:31]
    title, n = base, 2
    while title.lower() in used:
        suffix = ' (%d)' % n
        title = base[:31 - len(suffix)] + suffix
        n += 1
    used.add(title.lower())
    return title


def _mineSummaryShortName(name):
    short = str(name or '-')
    for word in MINE_SUMMARY_NAME_NOISE:
        short = short.replace(word, ' ')
    return ' '.join(short.split()) or str(name or '-')


def _mineSummaryFit(name, budget):
    """ย่อชื่อให้ไม่เกิน budget ตัว โดยเก็บท้ายชื่อไว้ (วงเล็บ หรือคำสุดท้าย) เพราะเป็นส่วนที่แยกชื่อออกจากกัน
    เช่น 'ศิลาชัยสุราษฎร์ (สาขา 3)' / 'เซาท์เทิร์นพอร์ท กระบี่' กับ 'เซาท์เทิร์นพอร์ท สุราษฎร์'"""
    if len(name) <= budget:
        return name
    match = re.match(r'^(.*?)(\s*\([^()]*\)|\s+\S+)$', name)
    if match:
        head, tail = match.group(1), match.group(2)
        if budget - len(tail) >= 3:
            return head[:budget - len(tail)].rstrip() + tail
        # ที่เหลือไม่พอให้หัวชื่อ : ถ้าท้ายเป็นวงเล็บ เอาวงเล็บอย่างเดียว เช่น '(กงตาก 3)' ยังแยกเหมืองออกจากกันได้
        if tail.strip().startswith('(') and len(tail.strip()) <= budget:
            return tail.strip()
    return name[:budget]


def _mineSummaryPairTitle(origin, destination, used, prefix=''):
    """ชื่อ sheet ของคู่ ต้นทาง-ปลายทาง ให้พอดี 31 ตัว แบ่งความยาวให้สองฝั่ง ฝั่งที่สั้นยกที่เหลือให้อีกฝั่ง"""
    o, d = _mineSummaryShortName(origin), _mineSummaryShortName(destination)
    room = 31 - len(prefix) - 1   # ขีดคั่นกลาง
    if len(o) + len(d) > room:
        o_budget = max(room // 2, room - len(d))
        o = _mineSummaryFit(o, o_budget)
        d = _mineSummaryFit(d, room - len(o))
    return _mineSummarySheetTitle('%s%s-%s' % (prefix, o, d), used)


def _mineSummaryText(cell, value):
    """ใส่ข้อความจากข้อมูลชั่ง (ทีม / ทะเบียน / ชื่อเหมือง ฯลฯ) ลงช่องเป็นข้อความเสมอ
    openpyxl ถือว่าข้อความที่ขึ้นต้นด้วย '=' เป็นสูตร ถ้าใครพิมพ์ชื่อแบบนั้นไว้ในระบบชั่ง
    Excel จะรันเป็นสูตรตอนเปิดไฟล์ (formula injection) จึงบังคับชนิดเป็นข้อความ"""
    cell.value = value
    if isinstance(value, str) and value.startswith('='):
        cell.data_type = 's'


def _mineSummaryStatus(row):
    problems = []
    if row['dest_weight'] is None:
        problems.append('ขาด นน.ปลายทาง')
    if row['origin_weight'] is None:
        problems.append('ขาด นน.ต้นทาง')
    if row['team_missing']:
        problems.append('ไม่ระบุทีม')
    return ' / '.join(problems)


def _mineSummaryProduct(row):
    """ชื่อสินค้า = ชนิดหิน(ช่วงน้ำหนักที่แบก) แบบ 'แร่ยิปซั่ม 6 นิ้ว(แบก นน.)' ของตัวอย่าง ไม่มีช่วง = ชื่อหินเฉย ๆ"""
    band = row.get('weight_carried') or ''
    return '%s(%s)' % (row['stone'] or '', band) if band else (row['stone'] or '-')


def _mineSummaryRouteLabel(origin, destination):
    return '%s-%s' % (origin, destination)


def _mineSummaryBandSortKey(band):
    """เรียงช่วงน้ำหนักที่แบกจากน้อยไปมาก ตามตัวเลขแรกในข้อความ ('0-35' < '35.01 ขึ้นไป')
    ไม่มีช่วง ขึ้นก่อน · ช่วงที่ไม่มีตัวเลข ไว้ท้าย"""
    if not band:
        return (0, 0.0, '')
    match = re.search(r'\d+(?:\.\d+)?', band)
    return (1, float(match.group()), band) if match else (2, 0.0, band)


def _mineSummaryThaiSortKey(text):
    """เรียงชื่อภาษาไทยแบบพจนานุกรมคร่าว ๆ : สระหน้า (เ แ โ ใ ไ) ไม่นับเป็นตัวแรก ให้ไปเรียงตามพยัญชนะที่ตามมา
    ('แร่' อยู่ในหมวด ร ไม่ใช่ไปต่อท้าย ฮ ตามรหัสตัวอักษร)"""
    text = text or ''
    leading = ''
    while text and text[0] in 'เแโใไ':
        leading += text[0]
        text = text[1:]
    return (text, leading)


def _mineSummaryGroups(trips):
    """ลำดับแถวของตารางสรุป : (ชนิดหิน, น้ำหนักที่แบก) -> ทีม
    เรียงตามชนิดหิน แล้วตามช่วงน้ำหนักที่แบก · ทีมตามลำดับที่โผล่ครั้งแรกในรายเที่ยว
    คืน [((ชนิดหิน, น้ำหนักที่แบก), [ทีม, ...]), ...]"""
    groups = {}
    for r in trips:
        key = (r['stone'] or '-', r.get('weight_carried') or '')
        teams = groups.setdefault(key, [])
        if r['team'] not in teams:
            teams.append(r['team'])
    return sorted(groups.items(), key=lambda item: (_mineSummaryThaiSortKey(item[0][0]),
                                                    _mineSummaryBandSortKey(item[0][1])))


def _mineSummaryCriteria(text):
    """ข้อความเงื่อนไขของ COUNTIFS / SUMIFS : กันอักขระ wildcard (* ? ~) และเครื่องหมายคำพูด"""
    text = str(text).replace('~', '~~').replace('*', '~*').replace('?', '~?')
    return '"%s"' % text.replace('"', '""')


def _mineSummaryFont(cell, size=14, bold=False, color=None, fmt=None, align=None, border=None, fill=None):
    cell.font = Font(name=MINE_SUMMARY_FONT, size=size, bold=bold, color=color)
    if fmt:
        cell.number_format = fmt
    if align:
        cell.alignment = align
    if border:
        cell.border = border
    if fill:
        cell.fill = PatternFill(start_color=fill, end_color=fill, fill_type='solid')


def _mineSummaryPivotFormulas(sheet_ref, last_row, product=None, team=None):
    """สูตร [เที่ยว, นน.ต้นทาง, นน.ปลายทาง, นน.ส่วนต่าง, นน.จ่าย] ของแถวสรุปหนึ่งแถว
    อ้างรายเที่ยวในช่วงแถว 2..last_row : F ชนิดหิน + G น้ำหนักที่แบก / D ทีม / H-K น้ำหนัก
    product = (ชนิดหิน, น้ำหนักที่แบก) · sheet_ref = '' (sheet เดียวกัน) หรือ "'ชื่อ sheet'!" (อ้างข้าม sheet)"""
    def rng(col):
        return '%s$%s$2:$%s$%d' % (sheet_ref, col, col, last_row)
    conditions = []
    if product is not None:
        conditions.append(_mineSummaryProductCriteria(rng, product))
    if team is not None:
        conditions.append('%s,%s' % (rng(MINE_SUMMARY_COL_TEAM), _mineSummaryCriteria(team)))
    if not conditions:
        return (['=COUNTA(%s)' % rng(MINE_SUMMARY_COL_STONE)] +
                ['=SUM(%s)' % rng(col) for col in MINE_SUMMARY_WEIGHT_COLS])
    cond = ','.join(conditions)
    return (['=COUNTIFS(%s)' % cond] +
            ['=SUMIFS(%s,%s)' % (rng(col), cond) for col in MINE_SUMMARY_WEIGHT_COLS])


def _mineSummaryProductCriteria(rng, product):
    """เงื่อนไข COUNTIFS / SUMIFS ของสินค้า = ชนิดหิน และน้ำหนักที่แบก (ช่วงว่าง = เงื่อนไข "" ตรงกับช่องว่าง)"""
    stone, band = product
    return '%s,%s,%s,%s' % (rng(MINE_SUMMARY_COL_STONE), _mineSummaryCriteria(stone),
                            rng(MINE_SUMMARY_COL_BAND), _mineSummaryCriteria(band))


# สีของตารางสรุป แยกระดับให้อ่านง่าย (ทำ PivotTable จริงจากโค้ดไม่ได้ Excel ตัดทิ้งตอนเปิดไฟล์)
#   หัวตาราง น้ำเงินเข้ม ตัวขาว · เส้นทาง ฟ้า · สินค้า เขียว · ทีม ขาว (ย่อหน้าเข้าไป) · ผลรวมทั้งหมด เหลือง
MINE_SUMMARY_LEVEL_STYLE = {
    'head': {'fill': '1F4E78', 'color': 'FFFFFF', 'bold': True, 'indent': 0},
    'route': {'fill': 'BDD7EE', 'color': None, 'bold': True, 'indent': 0},
    'product': {'fill': 'E2EFDA', 'color': None, 'bold': True, 'indent': 1},
    'team': {'fill': None, 'color': None, 'bold': False, 'indent': 3},
    'total': {'fill': 'FFE699', 'color': None, 'bold': True, 'indent': 0},
}


def _mineSummaryWritePivot(worksheet, top, left, origin, destination, trips, source_ref, last_row, size=14,
                           total_on_top=False):
    """ตารางสรุป เส้นทาง -> สินค้า -> ทีม + ผลรวมทั้งหมด (ลำดับเดียวกับ pivot ของหน้างาน)
    แต่ละระดับคนละสี ทีมย่อหน้าเข้าไป จะได้ดูออกว่าแถวไหนเป็นหัวข้อ แถวไหนเป็นรายละเอียด
    total_on_top (ใบปะหน้า / ตารางข้างรายเที่ยว) : แถวแรกใต้หัวตาราง = ผลรวมทั้งหมด แทนแถวชื่อเส้นทาง และไม่มีแถวผลรวมท้ายตาราง
    (ยอดเดียวกัน ไม่ต้องขึ้นสองที่ ชื่อเส้นทางอยู่บนหัวตารางแล้ว)
    คืนแถวสุดท้ายของตาราง"""
    thin = Side(style='thin')
    hair = Side(style='hair')
    medium = Side(style='medium')
    route = _mineSummaryRouteLabel(origin, destination)

    def paint(row, labels, level, border):
        style = MINE_SUMMARY_LEVEL_STYLE[level]
        for i, value in enumerate(labels):
            cell = worksheet.cell(row, left + i)
            if i <= 1 or level == 'head':
                _mineSummaryText(cell, value)        # ชื่อเส้นทาง / หิน / ช่วงน้ำหนัก / ทีม มาจากข้อมูล
            else:
                cell.value = value                   # สูตรนับ / รวมที่เราสร้างเอง
            if i == 0:
                align = Alignment(horizontal='left', indent=style['indent'], vertical='center')
                fmt = None
            elif i == 1 or level == 'head':
                align = Alignment(horizontal='center', vertical='center', wrap_text=True)
                fmt = None
            else:
                align = None
                fmt = '#,##0' if i == 2 else '#,##0.00'
            _mineSummaryFont(cell, size=size, bold=style['bold'], color=style['color'], fill=style['fill'],
                             fmt=fmt, align=align, border=border)

    paint(top, [route, 'น้ำหนักที่แบก', 'เที่ยว', 'นน.ต้นทาง (ตัน)', 'นน.ปลายทาง (ตัน)', 'นน.ส่วนต่าง (ตัน)',
                'นน.จ่ายค่าบรรทุก (ตัน)'], 'head',
          Border(left=thin, right=thin, top=thin, bottom=thin))
    worksheet.row_dimensions[top].height = 42   # หัวยาวขึ้น (ตัน) ตัดเป็น 2 บรรทัด

    # แถวสินค้า = ชนิดหิน + คอลัมน์น้ำหนักที่แบกแยก (ไม่ต่อท้ายชื่อหินแล้ว) · แถวทีมเว้นช่องน้ำหนักที่แบกไว้
    grand = ('total', 'ผลรวมทั้งหมด', None, _mineSummaryPivotFormulas(source_ref, last_row))
    rows = [grand if total_on_top else ('route', route, None, _mineSummaryPivotFormulas(source_ref, last_row))]
    for product, teams in _mineSummaryGroups(trips):
        stone, band = product
        rows.append(('product', stone, band or None,
                     _mineSummaryPivotFormulas(source_ref, last_row, product=product)))
        for team in teams:
            rows.append(('team', team, None,
                         _mineSummaryPivotFormulas(source_ref, last_row, product=product, team=team)))
    if not total_on_top:
        rows.append(grand)

    row = top
    for level, label, band, formulas in rows:
        row += 1
        if level == 'team':
            border = Border(left=thin, right=thin, top=hair, bottom=hair)
        elif level == 'total':
            border = Border(left=thin, right=thin, top=medium, bottom=medium)
        else:
            border = Border(left=thin, right=thin, top=thin, bottom=thin)
        paint(row, [label, band] + formulas, level, border)
    return row


def _mineSummaryWriteTripSheet(worksheet, origin, destination, trips, table_name):
    """sheet รายเที่ยวของคู่หนึ่ง : รายเที่ยวด้านซ้าย (ตาราง Excel sort / filter ได้) + ตารางสรุปด้านขวา
    คืนแถวสุดท้ายของรายเที่ยว (ใบปะหน้า / สรุปรวมอ้างช่วงนี้)"""
    from openpyxl.worksheet.table import Table, TableStyleInfo

    thin = Side(style='thin')
    hair = Side(style='hair')
    cell_border = Border(left=thin, right=thin, bottom=hair)
    center = Alignment(horizontal='center')
    route = _mineSummaryRouteLabel(origin, destination)

    for col, (text, width) in enumerate(MINE_SUMMARY_TRIP_COLUMNS, start=1):
        cell = worksheet.cell(1, col)
        cell.value = text
        _mineSummaryFont(cell, align=center, bold=True,
                         border=Border(left=thin, right=thin, top=Side(style='medium'), bottom=Side(style='medium')))
        worksheet.column_dimensions[get_column_letter(col)].width = width

    ordered = sorted(trips, key=lambda r: (r['date'] or date.min, str(r['doc_id'] or ''), r['weight_id']))
    for i, r in enumerate(ordered):
        row = 2 + i
        fill = MINE_SUMMARY_MISSING_FILL if r['dest_weight'] is None else None
        values = [r['doc_id'], r['car_registration'], r['date'], r['team'], route, r['stone'] or '-',
                  r.get('weight_carried') or None,     # ช่วงว่าง = ช่องว่าง (สูตรสรุปจับด้วยเงื่อนไข "")
                  float(r['origin_weight']) if r['origin_weight'] is not None else None,
                  float(r['dest_weight']) if r['dest_weight'] is not None else None,
                  # ส่วนต่าง / จ่ายค่าบรรทุก เป็นสูตรเหมือนตัวอย่าง กรอก นน.ปลายทางในไฟล์แล้วคิดใหม่เอง
                  '=IF(OR(H{0}="",I{0}=""),"",H{0}-I{0})'.format(row),
                  '=IF(AND(H{0}="",I{0}=""),"",MIN(H{0},I{0}))'.format(row),
                  _mineSummaryStatus(r) or None]
        for col, value in enumerate(values, start=1):
            cell = worksheet.cell(row, col)
            if col in (10, 11):
                cell.value = value                   # สูตรส่วนต่าง / จ่ายค่าบรรทุก ที่เราสร้างเอง
            else:
                _mineSummaryText(cell, value)
            fmt = 'DD/MM/YYYY' if col == 3 else ('#,##0.00' if 8 <= col <= 11 else '@' if col in (1, 2, 7) else None)
            _mineSummaryFont(cell, fmt=fmt, border=cell_border, fill=fill,
                             align=center if col in (1, 2, 3, 5, 6, 7) else None)
    last_row = 1 + len(ordered)
    if ordered:
        table = Table(displayName=table_name,
                      ref='A1:%s%d' % (get_column_letter(len(MINE_SUMMARY_TRIP_COLUMNS)), last_row))
        table.tableStyleInfo = TableStyleInfo(name='TableStyleLight1', showRowStripes=False)
        worksheet.add_table(table)

    left = MINE_SUMMARY_PIVOT_COL
    missing = sum(1 for r in trips if r['dest_weight'] is None)
    if missing:
        note = worksheet.cell(1, left)
        note.value = 'ยังขาด นน.ปลายทาง %s เที่ยว (แถวสีเหลือง) กรอกให้ครบก่อนส่งบัญชี' % missing
        _mineSummaryFont(note, bold=True, color='C00000')
    # รูปแบบเดียวกับใบปะหน้า : ผลรวมทั้งหมดบนสุดแถวเดียว
    _mineSummaryWritePivot(worksheet, MINE_SUMMARY_PIVOT_ROW, left, origin, destination, trips, '', last_row,
                           total_on_top=True)
    for i, width in enumerate((30, 14, 8, 13, 13, 13, 15)):
        worksheet.column_dimensions[get_column_letter(left + i)].width = width
    worksheet.column_dimensions[get_column_letter(left - 1)].width = 3
    worksheet.freeze_panes = 'A2'
    return last_row


def _mineSummaryThaiDate(value):
    """date -> '7 ธันวาคม 2569' (แบบที่หน้าเหมืองเขียนในใบปะหน้า)"""
    return '%d %s %d' % (value.day, EXPORT_DOC_THAI_MONTHS[value.month - 1], value.year + 543)


def _mineSummaryCovers(selected_month):
    """เลขที่ / วันที่ใบปะหน้าที่บันทึกไว้ของเดือน -> {(ต้นทาง, ปลายทาง): ExportDocumentCoverNumber}"""
    if not selected_month:
        return {}
    return {(c.origin, c.destination): c for c in ExportDocumentCoverNumber.objects.filter(
        month=_exportDocumentMonthStart(selected_month))}


def _mineSummaryWriteCover(worksheet, origin, destination, trips, month_label, trip_sheet, last_row, saved=None):
    """ใบปะหน้าของคู่หนึ่ง : บันทึกถึงผู้อำนวยการฝ่ายผลิต (ตามใบปะหน้าของตัวอย่าง)
    ที่ / วันที่ : ที่หน้าเหมืองบันทึกไว้บนเว็บ (saved = ExportDocumentCoverNumber) · ยังไม่บันทึก = เว้นจุดไว้เขียนเอง
    ผู้ลงนาม / สำเนาเรียน เว้นให้หน้างานกรอกเองใน Excel"""
    # A ชื่อ / B น้ำหนักที่แบก / C เที่ยว / D-G น้ำหนัก
    for col, width in enumerate((28.3, 14, 9, 15.3, 16, 14, 15.7), start=1):
        worksheet.column_dimensions[get_column_letter(col)].width = width
    products =', '.join(OrderedDict((r['stone'] or '-', None) for r in trips))
    lines = [
        (5, 1, 'ที่ %s' % saved.doc_no if saved and saved.doc_no else 'ที่ ........................................'),
        (6, 4, 'วันที่ %s' % _mineSummaryThaiDate(saved.doc_date) if saved and saved.doc_date
         else 'วันที่ ........................................'),
        # หัวเรื่องไม่ใส่ชนิดหิน (อยู่ในตารางสรุปแล้ว) : รายงานผลการขนส่ง จาก <เหมือง> ไป<ท่าเรือ>
        (7, 1, 'เรื่อง        รายงานผลการขนส่ง จาก %s ไป%s ประจำเดือน %s' % (origin, destination, month_label)),
        (8, 1, 'เรียน        ผู้อำนวยการฝ่ายผลิตฯ'),
        (9, 1, '               ด้วย ทางหน่วยงาน%s ขอส่งรายงานขนส่ง%s จาก %s ไป%s' % (origin, products, origin, destination)),
        (10, 1, 'ประจำเดือน %s ตามรายละเอียดดังนี้' % month_label),
    ]
    for row, col, text in lines:
        worksheet.cell(row, col).value = text
        _mineSummaryFont(worksheet.cell(row, col), size=16)
    worksheet.merge_cells('D6:F6')
    end = _mineSummaryWritePivot(worksheet, MINE_SUMMARY_COVER_ROW, 1, origin, destination, trips,
                                 "'%s'!" % trip_sheet, last_row, size=16, total_on_top=True)
    tail = [
        (end + 1, 1, '             จึงเรียนมาเพื่อโปรดทราบ', None),
        (end + 2, 4, 'ขอแสดงความนับถือ', 'center'),
        (end + 4, 4, '(                                        )', 'center'),
        (end + 5, 4, 'เจ้าหน้าที่ธุรการฝ่ายผลิต', 'center'),
        (end + 6, 1, 'สำเนาเรียน', None),
    ]
    for row, col, text, align in tail:
        cell = worksheet.cell(row, col)
        cell.value = text
        _mineSummaryFont(cell, size=16, align=Alignment(horizontal=align) if align else None)
        if col == 4:
            worksheet.merge_cells(start_row=row, start_column=4, end_row=row, end_column=5)
    missing = sum(1 for r in trips if r['dest_weight'] is None)
    if missing:
        # นอกพื้นที่พิมพ์ (A:F) : เตือนคนทำ ไม่ติดไปในหนังสือ
        note = worksheet.cell(5, 8)
        note.value = 'ยังขาด นน.ปลายทาง %s เที่ยว ยอดในหนังสือยังไม่ครบ' % missing
        _mineSummaryFont(note, bold=True, color='C00000')
    for row in range(5, end + 14):
        worksheet.row_dimensions[row].height = 23.25
    worksheet.print_area = 'A1:G%d' % (end + 13)
    worksheet.page_setup.orientation = 'portrait'
    worksheet.page_setup.paperSize = worksheet.PAPERSIZE_A4
    worksheet.page_setup.fitToWidth = 1
    worksheet.page_setup.fitToHeight = 0
    worksheet.sheet_properties.pageSetUpPr.fitToPage = True


def _mineSummaryWriteOriginSummary(worksheet, origin, pairs, month_label):
    """หนังสือสรุปยอดของเหมืองหนึ่ง ทุกท่าเรือ (ตาม Sheet1 ของตัวอย่าง)
    pairs = [(ปลายทาง, trips, ชื่อ sheet รายเที่ยว, แถวสุดท้าย)] · 1 แถว = 1 ท่าเรือ + สินค้า
    ต้นทาง = เที่ยว / ตัน ที่มี นน.ต้นทาง · ปลายทาง = เที่ยว / ตัน ที่มี นน.ปลายทาง (ขาดเห็นได้จากเที่ยวไม่เท่ากัน)"""
    medium = Side(style='medium')
    box = Border(left=medium, right=medium, top=medium, bottom=medium)
    center = Alignment(horizontal='center', vertical='center', wrap_text=True)
    # A ท่าเรือ + ชนิดหิน / B น้ำหนักที่แบก (แยกจากชื่อสินค้า) / C-G เที่ยว ตัน
    for col, width in enumerate((34, 14, 13, 17, 12.7, 17, 14.6), start=1):
        worksheet.column_dimensions[get_column_letter(col)].width = width
    for row, text in ((7, 'ประจำเดือน %s' % month_label), (8, origin), (9, 'สรุปยอดการขนส่งไปท่าเรือ')):
        worksheet.merge_cells(start_row=row, start_column=1, end_row=row, end_column=7)
        worksheet.cell(row, 1).value = text
        _mineSummaryFont(worksheet.cell(row, 1), size=16, bold=True, align=center)
    heads = [('A10:A11', 'ท่าเรือ'), ('B10:B11', 'น้ำหนักที่แบก'),
             ('C10:D10', 'ต้นทาง (%s)' % _mineSummaryShortName(origin)),
             ('E10:F10', 'ปลายทาง (ท่าเรือ)'), ('G10', 'ส่วนต่าง'),
             ('C11', 'เที่ยว'), ('D11', 'ตัน'), ('E11', 'เที่ยว'), ('F11', 'ตัน'), ('G11', 'ตัน')]
    for ref, text in heads:
        if ':' in ref:
            worksheet.merge_cells(ref)
        first = ref.split(':')[0]
        worksheet[first] = text
    for row in (10, 11):
        for col in range(1, 8):
            _mineSummaryFont(worksheet.cell(row, col), size=16, bold=True, align=center, border=box,
                             fill='1F4E78', color='FFFFFF')

    row = 11
    for destination, trips, sheet, last_row in pairs:
        for product, _ in _mineSummaryGroups(trips):
            row += 1
            ref = "'%s'!" % sheet

            def rng(col):
                return '%s$%s$2:$%s$%d' % (ref, col, col, last_row)
            crit = _mineSummaryProductCriteria(rng, product)
            origin_w, dest_w = rng(MINE_SUMMARY_COL_ORIGIN_W), rng(MINE_SUMMARY_COL_DEST_W)
            _mineSummaryText(worksheet.cell(row, 1), '%s %s' % (destination, product[0]))
            _mineSummaryText(worksheet.cell(row, 2), product[1] or None)
            worksheet.cell(row, 3).value = '=COUNTIFS(%s,%s,"<>")' % (crit, origin_w)
            worksheet.cell(row, 4).value = '=SUMIFS(%s,%s)' % (origin_w, crit)
            worksheet.cell(row, 5).value = '=COUNTIFS(%s,%s,"<>")' % (crit, dest_w)
            worksheet.cell(row, 6).value = '=SUMIFS(%s,%s)' % (dest_w, crit)
            worksheet.cell(row, 7).value = '=D%d-F%d' % (row, row)
            for col in range(1, 8):
                _mineSummaryFont(worksheet.cell(row, col), size=16, border=box,
                                 fmt=MINE_SUMMARY_NUM if col >= 3 else None,
                                 align=Alignment(horizontal='left', vertical='center', wrap_text=True)
                                 if col == 1 else center if col == 2 else None)
    first, last = 12, row
    row += 1
    worksheet.merge_cells(start_row=row, start_column=1, end_row=row, end_column=2)
    worksheet.cell(row, 1).value = 'รวมขนส่งทั้งหมด'
    for col in range(3, 7):
        letter = get_column_letter(col)
        worksheet.cell(row, col).value = '=SUM(%s%d:%s%d)' % (letter, first, letter, last)
    worksheet.cell(row, 7).value = '=D%d-F%d' % (row, row)
    for col in range(1, 8):
        _mineSummaryFont(worksheet.cell(row, col), size=16, bold=True, border=box, fill='FFE699',
                         fmt=MINE_SUMMARY_NUM if col >= 3 else None, align=center if col == 1 else None)
    total_row = row
    for offset, text in ((2, 'ขอแสดงความนับถือ'), (4, '(                                        )'),
                         (5, 'ธุรการฝ่ายผลิต')):
        r = total_row + offset
        worksheet.merge_cells(start_row=r, start_column=4, end_row=r, end_column=7)
        worksheet.cell(r, 4).value = text
        _mineSummaryFont(worksheet.cell(r, 4), size=16, align=Alignment(horizontal='center'))
    worksheet.cell(total_row + 7, 1).value = 'สำเนาเรียน'
    _mineSummaryFont(worksheet.cell(total_row + 7, 1), size=14)
    worksheet.print_area = 'A1:G%d' % (total_row + 14)
    worksheet.page_setup.orientation = 'portrait'
    worksheet.page_setup.paperSize = worksheet.PAPERSIZE_A4
    worksheet.page_setup.fitToWidth = 1
    worksheet.page_setup.fitToHeight = 0
    worksheet.sheet_properties.pageSetUpPr.fitToPage = True


def _mineSummaryWorkbook(trip_rows, month_label, covers=None, source_label=''):
    """ใบสรุปหน้าเหมือง ตามรูปแบบไฟล์ที่หน้างานทำ : สารบัญ -> ต่อเหมือง (สรุป -> ต่อท่า : รายเที่ยว + ใบปะหน้า)
    covers = _mineSummaryCovers (เลขที่ / วันที่ใบปะหน้าที่บันทึกไว้)
    source_label = ชื่อแหล่งใบชั่งที่เลือก (ว่าง = แบบเดิม ไม่เขียน) ลงไว้ที่สารบัญ ใบปะหน้าเป็นหนังสือทางการจึงไม่ใส่

    trip_rows มาจาก _exportDocumentRows ที่เติม weight_carried แล้ว (ดู exportExcelMineSummary)
    """
    from openpyxl.worksheet.hyperlink import Hyperlink

    by_origin = OrderedDict()
    for r in trip_rows:
        by_origin.setdefault(r['origin'] or '-', OrderedDict()).setdefault(r['destination'] or '-', []).append(r)

    workbook = openpyxl.Workbook()
    index = workbook.active
    index.title = MINE_SUMMARY_INDEX_SHEET
    used = {MINE_SUMMARY_INDEX_SHEET.lower()}
    listing = []
    table_no = 0
    for origin in sorted(by_origin, key=str):
        summary_title = _mineSummarySheetTitle('สรุป %s' % _mineSummaryShortName(origin), used)
        summary_ws = workbook.create_sheet(summary_title)
        pairs = []
        for destination in sorted(by_origin[origin], key=str):
            trips = by_origin[origin][destination]
            table_no += 1
            trip_title = _mineSummaryPairTitle(origin, destination, used)
            cover_title = _mineSummaryPairTitle(origin, destination, used, prefix='ปะหน้า ')
            trip_ws = workbook.create_sheet(trip_title)
            cover_ws = workbook.create_sheet(cover_title)
            last_row = _mineSummaryWriteTripSheet(trip_ws, origin, destination, trips, 'Trips%d' % table_no)
            _mineSummaryWriteCover(cover_ws, origin, destination, trips, month_label, trip_title, last_row,
                                   (covers or {}).get((origin, destination)))
            pairs.append((destination, trips, trip_title, last_row))
            listing.append((origin, destination, trips, summary_title, trip_title, cover_title))
        _mineSummaryWriteOriginSummary(summary_ws, origin, pairs, month_label)

    # ---- สารบัญ : ทุกคู่ พร้อมลิงก์ไปแต่ละ sheet ----
    index['A1'] = 'ใบสรุปหน้าเหมือง ประจำเดือน %s' % month_label
    _mineSummaryFont(index['A1'], size=18, bold=True)
    total_missing = sum(1 for r in trip_rows if r['dest_weight'] is None)
    index['A2'] = ('ยังขาด นน.ปลายทางรวม %s เที่ยว — ยังไม่ควรส่งบัญชี' % total_missing
                   if total_missing else 'น้ำหนักปลายทางครบทุกเที่ยว')
    _mineSummaryFont(index['A2'], bold=True, color='C00000' if total_missing else '2E7D32')
    if source_label:
        index['A3'] = 'แหล่งใบชั่ง : %s' % source_label
        _mineSummaryFont(index['A3'], bold=True, color='9C5700')
    heads = ['ต้นทาง', 'ปลายทาง', 'เที่ยว', 'ขาด นน.ปลายทาง', 'สรุปเหมือง', 'รายเที่ยว', 'ใบปะหน้า']
    for col, text in enumerate(heads, start=1):
        _mineSummaryFont(index.cell(4, col), bold=True, fill='1F4E78', color='FFFFFF')
        index.cell(4, col).value = text
    for i, (origin, destination, trips, summary_title, trip_title, cover_title) in enumerate(listing):
        row = 5 + i
        missing = sum(1 for r in trips if r['dest_weight'] is None)
        for col, value in enumerate((origin, destination, len(trips), missing), start=1):
            _mineSummaryText(index.cell(row, col), value)
            _mineSummaryFont(index.cell(row, col), bold=col == 4 and bool(missing),
                             color='C00000' if (col == 4 and missing) else None)
        for col, title in ((5, summary_title), (6, trip_title), (7, cover_title)):
            link = index.cell(row, col)
            _mineSummaryText(link, title)
            link.hyperlink = Hyperlink(ref=link.coordinate, location="'%s'!A1" % title)
            link.font = Font(name=MINE_SUMMARY_FONT, size=14, color='0563C1', underline='single')
    for col, width in enumerate((34, 34, 8, 14, 30, 32, 36), start=1):
        index.column_dimensions[get_column_letter(col)].width = width
    index.freeze_panes = 'A5'
    return workbook


def _mineSummaryCoverPairs(request, selected_month):
    """ใบปะหน้า (ต้นทาง, ปลายทาง) ที่แท็บใน session เห็นในเดือนนั้น : ชุดเดียวกับที่ออกในใบสรุปหน้าเหมือง"""
    qs, filters, _ = _exportDocumentQuerySet(request, {'month': selected_month})
    rows = _exportDocumentRows(qs, filters['own_port_bws'], filters['own_port_customers'])
    return {(r['origin'] or '-', r['destination'] or '-') for r in rows}


# ตัวกรองของหน้า /exportDocument/ ที่พากลับไปได้หลังบันทึก "ที่" ใบปะหน้า (ช่องอื่นทิ้งหมด)
MINE_SUMMARY_COVER_BACK_KEYS = ('month', 'date_from', 'date_to', 'bws', 'case', 'team', 'stone', 'include_cancel')


def _mineSummaryCoverBackUrl(raw):
    """URL กลับหน้า Export เอกสารหลังบันทึก : path ตายตัว ส่วน query แกะจากฟอร์มแล้วเก็บเฉพาะตัวกรองที่รู้จัก
    (ไม่เอาข้อความจากฟอร์มต่อท้าย URL ตรง ๆ กัน redirect ไปที่อื่น)"""
    sent = QueryDict(raw or '')
    keep = QueryDict(mutable=True)
    for key in MINE_SUMMARY_COVER_BACK_KEYS:
        values = [v for v in sent.getlist(key) if v][:1]
        if values:
            keep.setlist(key, values)
    query = keep.urlencode()
    return reverse('viewExportDocument') + ('?' + query if query else '') + '#mine-covers'


@login_required(login_url='login')
def saveMineSummaryCovers(request):
    """บันทึก ที่ / วันที่ ของใบปะหน้า (ฟอร์มในหน้า /exportDocument/ ข้อ ④) · บันทึกทับของเดิมของเดือนนั้น
    ฟอร์ม : month, back (query ของหน้าเดิม), cover-origin-<i>, cover-dest-<i>, cover-no-<i>, cover-date-<i>"""
    if 'company_code' not in request.session:
        return redirect('logout')
    if request.method != 'POST':
        return redirect('viewExportDocument')
    back = _mineSummaryCoverBackUrl(request.POST.get('back'))
    if not _userHasCompanyTab(request.user, request.session['company_code']):
        messages.error(request, 'ยังไม่ได้บันทึก : แท็บบริษัทที่เปิดอยู่ไม่ได้อยู่ในสิทธิ์ของผู้ใช้นี้')
        return redirect(back)
    selected_month = request.POST.get('month') or ''
    try:
        month_start = _exportDocumentMonthStart(selected_month)
    except (ValueError, AttributeError):
        messages.error(request, 'ยังไม่ได้บันทึก : ต้องเลือกเดือนก่อน')
        return redirect(back)
    # บันทึกได้เฉพาะใบปะหน้าที่แท็บนี้เห็นในเดือนนั้น (กันส่งชื่อต้นทาง / ปลายทางของแท็บอื่นมาเขียนทับ)
    allowed = _mineSummaryCoverPairs(request, selected_month)
    items, errors = [], []
    for i in range(500):
        origin = (request.POST.get('cover-origin-%d' % i) or '').strip()
        destination = (request.POST.get('cover-dest-%d' % i) or '').strip()
        if not origin or not destination:
            break
        doc_no = (request.POST.get('cover-no-%d' % i) or '').strip()[:100]
        raw_date = (request.POST.get('cover-date-%d' % i) or '').strip()
        doc_date = None
        if raw_date:
            try:
                doc_date = datetime.strptime(raw_date, '%Y-%m-%d').date()
            except ValueError:
                errors.append('%s -> %s : วันที่ไม่ถูกต้อง' % (origin, destination))
                continue
        if (origin, destination) not in allowed:
            errors.append('%s -> %s : ไม่มีใบปะหน้านี้ในแท็บ / เดือนที่เลือก' % (origin, destination))
            continue
        items.append((origin, destination, doc_no, doc_date))
    if errors:
        messages.error(request, 'ยังไม่ได้บันทึก : ' + ' · '.join(errors))
        return redirect(back)
    with transaction.atomic():
        for origin, destination, doc_no, doc_date in items:
            ExportDocumentCoverNumber.objects.update_or_create(
                month=month_start, origin=origin, destination=destination,
                defaults={'doc_no': doc_no, 'doc_date': doc_date, 'updated_by': request.user})
    messages.success(request, 'บันทึกลำดับที่ออก / วันที่ ใบปะหน้า %d ใบแล้ว ออกไฟล์ใบสรุปหน้าเหมืองแล้วจะขึ้นในใบปะหน้า' % len(items))
    return redirect(back)


@login_required(login_url='login')
def exportExcelMineSummary(request):
    """ใบสรุปหน้าเหมือง (issue #136) : ตัวกรองชุดเดียวกับหน้า /exportDocument/ (เดือน แท็บ ตาชั่ง ช่วงวันที่ ...)
    ไม่สน ?problem= / ?route= ที่ใช้กรองตารางบนหน้าเว็บ ใบสรุปต้องครบทุกเที่ยวของขอบเขตนั้น

    ชื่อสินค้าใช้ ชนิดหิน(ช่วงน้ำหนักที่แบก) ช่วงน้ำหนักคิดจากสัญญาแบบเดียวกับไฟล์บัญชี
    """
    try:
        active = request.session['company_code']
    except KeyError:
        return redirect('logout')

    _exportProgressSweep()
    _exportProgressSet(request, 2, 'กำลังดึงข้อมูลรายเที่ยว')
    qs, filters, _ = _exportDocumentQuerySet(request)
    rows = _exportDocumentRows(qs, filters['own_port_bws'], filters['own_port_customers'])
    if not rows:
        return HttpResponse("ไม่พบข้อมูลตามเงื่อนไขที่เลือก จึงยังไม่มีอะไรให้สรุป")
    selected_month = filters['selected_month']

    _exportProgressSet(request, 30, 'กำลังหาช่วงน้ำหนักที่แบก')
    _, weight_carried_by_key, _ = _exportDocumentRatePlan(rows, selected_month)
    _exportDocumentAssignWeightCarried(rows, weight_carried_by_key)

    _exportProgressSet(request, 60, 'กำลังทำใบสรุป %s เที่ยว' % len(rows))
    workbook = _mineSummaryWorkbook(
        rows, _exportDocumentThaiMonth(selected_month) if selected_month else 'ทุกเดือน',
        _mineSummaryCovers(selected_month),
        _exportDocumentSourceNote(filters))

    _exportProgressSet(request, 85, 'กำลังบันทึกไฟล์')
    stream = BytesIO()
    workbook.save(stream)
    _exportProgressSet(request, 100, 'ไฟล์พร้อมแล้ว กำลังส่งให้เบราว์เซอร์', done=True)
    response = HttpResponse(
        stream.getvalue(),
        content_type='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet')
    filename = 'mine_summary_%s_%s%s.xlsx' % (active, selected_month or 'all',
                                              _exportDocumentSourceFilePart(filters))
    response['Content-Disposition'] = 'attachment; filename*=UTF-8\'\'%s' % quote(filename)
    return _exportDocumentMarkDownloadDone(request, response)


# ชีตสรุปหน้าเหมืองของไฟล์บัญชี : หน้าตาแบบใบปะหน้าของปุ่ม "ใบสรุปหน้าเหมือง" (ดู _mineSummaryWriteCover)
# แทนชีต "สรุปเหมือง" เดิมของ template ที่เป็นสูตร INDEX ซ้อนหลายชั้น + ตัวกรอง dropdown อ่านยาก
# ไม่มีสูตรชีตไหนอ้างชีตเดิม (มีแค่ข้อความแนะนำใน A4 ของบันทึกรายเที่ยว) จึงลบทิ้งได้
# ตั้งชื่อใหม่ไม่ซ้ำชื่อเดิม : save_with_template_extensions ก๊อป dropdown (x14) ของชีตตามชื่อ
# ถ้าใช้ชื่อเดิม dropdown ตัวกรองของชีตเก่าจะติดมากับชีตใหม่
EXPORT_DOC_MINE_SHEET_OLD = 'สรุปเหมือง'
EXPORT_DOC_MINE_SHEET = 'สรุปหน้าเหมือง'
EXPORT_DOC_TRIP_SHEET_REF = "'บันทึกรายเที่ยว'!"


def _exportDocumentMineCoverFormulas(conditions):
    """สูตร [เที่ยว, นน.ต้นทาง, นน.ปลายทาง, นน.ส่วนต่าง, นน.จ่ายค่าบรรทุก] ของแถวสรุปหนึ่งแถว
    นับ / รวมจากชีตบันทึกรายเที่ยวทั้งช่วงของ template (บัญชีแก้น้ำหนักในไฟล์แล้วยอดตามเอง)
    conditions = [(คอลัมน์, ค่า)] ของบันทึกรายเที่ยว : B ต้นทาง / C ปลายทาง / D หิน / E ช่วงน้ำหนัก / F ทีม
    ค่าว่าง = เงื่อนไข "" ซึ่ง COUNTIFS / SUMIFS ตีความว่าช่องว่าง

    รวมจากคอลัมน์ช่วยของ template v22 (= ค่าจริง x สัดส่วนที่นามนี้จ่าย AD) ไม่ใช่ J-M ตรง ๆ
    ไฟล์ของนามที่รับแถวทีมแค่บางส่วนจึงได้ยอดตามส่วนที่รับ · ไฟล์รวม (AD ว่าง) ได้ยอดเท่าค่าจริง
    เที่ยว = ผลรวมสัดส่วน ปัดเป็นจำนวนเต็ม"""
    last = EXPORT_DOC_FIRST_DATA_ROW + EXPORT_DOC_MAX_TRIPS - 1
    trip_col = 'AE'
    sum_cols = ('AG', 'AH', 'AI', 'AF')   # นน.ต้นทาง / ปลายทาง / ส่วนต่าง / จ่ายค่าบรรทุก

    def rng(col):
        return '%s$%s$%d:$%s$%d' % (EXPORT_DOC_TRIP_SHEET_REF, col, EXPORT_DOC_FIRST_DATA_ROW, col, last)
    if not conditions:
        return ['=ROUND(SUM(%s),0)' % rng(trip_col)] + ['=SUM(%s)' % rng(col) for col in sum_cols]
    cond = ','.join('%s,%s' % (rng(col), _mineSummaryCriteria(value)) for col, value in conditions)
    return (['=ROUND(SUMIFS(%s,%s),0)' % (rng(trip_col), cond)]
            + ['=SUMIFS(%s,%s)' % (rng(col), cond) for col in sum_cols])


def _exportDocumentMineCoverNumbers(pairs, covers):
    """ลำดับที่ออก / วันที่ ที่หน้าเหมืองบันทึกไว้ (ขั้น ④ ของหน้า /exportDocument/) ของเส้นทางที่อยู่ในไฟล์นี้
    ใบสรุปหน้าเหมืองมี 1 ใบปะหน้าต่อ 1 เส้นทาง เลขจึงผูกกับเส้นทาง แต่ไฟล์บัญชี 1 ไฟล์รวมหลายเส้นทางในชีตเดียว
    คืน (บรรทัด ที่, บรรทัด วันที่, {เส้นทาง: 'ที่ xx'})
      ที่    = เลขของทุกเส้นทางในไฟล์ต่อกันด้วย "," (เส้นที่ยังไม่บันทึกไม่ใส่) · ไม่มีเลยเว้นจุดไว้เขียนเอง
      วันที่ = ใส่เมื่อทุกเส้นที่บันทึกไว้ลงวันเดียวกัน (ต่างวันกันไม่รู้จะใช้วันไหน เว้นจุดไว้)
      แถวชื่อเส้นทางในตารางต่อท้าย (ที่ xx) ของเส้นนั้น คนอ่านจะได้รู้ว่าเลขไหนเป็นของเส้นไหน"""
    numbers, dates, per_route = [], set(), {}
    for pair in pairs:
        saved = covers.get((pair[0] or '-', pair[1] or '-'))
        if saved and saved.doc_no:
            per_route[pair] = 'ที่ %s' % saved.doc_no
            if saved.doc_no not in numbers:
                numbers.append(saved.doc_no)
        if saved and saved.doc_date:
            dates.add(saved.doc_date)
    dots = '........................................'
    no_line = 'ที่ %s' % (', '.join(numbers) if numbers else dots)
    date_line = 'วันที่ %s' % (_mineSummaryThaiDate(dates.pop()) if len(dates) == 1 else dots)
    return no_line, date_line, per_route


def _exportDocumentWriteMineCover(worksheet, rows, selected_month):
    """บันทึกถึงผู้อำนวยการฝ่ายผลิต + ตารางสรุป เส้นทาง -> สินค้า -> ทีม ทุกเส้นทางต่อกันในชีตเดียว + ผลรวมทั้งหมด
    สีแต่ละระดับชุดเดียวกับใบสรุปหน้าเหมือง (MINE_SUMMARY_LEVEL_STYLE)
    ที่ / วันที่ ใช้ลำดับที่ออกที่หน้าเหมืองบันทึกไว้ (_exportDocumentMineCoverNumbers) ผู้ลงนามเว้นให้กรอกเอง
    หัวคอลัมน์น้ำหนักมี (ตัน) แบบใบสรุปหน้าเหมือง"""
    month_label = _exportDocumentThaiMonth(selected_month) if selected_month else ''
    route_pairs = sorted({(r['origin'] or '', r['destination'] or '') for r in rows})
    no_line, date_line, route_numbers = _exportDocumentMineCoverNumbers(
        route_pairs, _mineSummaryCovers(selected_month))
    thin = Side(style='thin')
    hair = Side(style='hair')
    medium = Side(style='medium')
    for col, width in enumerate((40, 10, 15, 15, 15, 17), start=1):
        worksheet.column_dimensions[get_column_letter(col)].width = width

    lines = [
        (1, 1, no_line),
        (2, 4, date_line),
        (3, 1, 'เรื่อง        รายงานผลการขนส่งหินจากเหมืองไปท่าเรือ ประจำเดือน %s' % month_label),
        (4, 1, 'เรียน        ผู้อำนวยการฝ่ายผลิตฯ'),
        (5, 1, '               ขอส่งรายงานผลการขนส่งหิน ประจำเดือน %s ตามรายละเอียดดังนี้' % month_label),
    ]
    for row, col, text in lines:
        worksheet.cell(row, col).value = text
        _mineSummaryFont(worksheet.cell(row, col), size=16)
    worksheet.merge_cells('D2:F2')

    # เส้นทาง -> สินค้า (หิน + ช่วงน้ำหนัก) -> ทีม เรียงตามชื่อทุกระดับ (ไล่หาง่ายกว่าเรียงตามที่โผล่ในรายเที่ยว)
    pairs = OrderedDict()
    for r in rows:
        pair = pairs.setdefault((r['origin'] or '', r['destination'] or ''), OrderedDict())
        product = pair.setdefault((r['stone'] or '', r['weight_carried'] or ''),
                                  {'label': _mineSummaryProduct(r), 'teams': []})
        if r['team'] not in product['teams']:
            product['teams'].append(r['team'])

    def paint(row, labels, level, border):
        style = MINE_SUMMARY_LEVEL_STYLE[level]
        for i, value in enumerate(labels):
            cell = worksheet.cell(row, 1 + i)
            if i == 0 or level == 'head':
                _mineSummaryText(cell, value)        # ชื่อเส้นทาง / สินค้า / ทีม มาจากข้อมูลชั่ง
            else:
                cell.value = value                   # สูตรนับ / รวมที่เราสร้างเอง
            if i == 0:
                align = Alignment(horizontal='left', indent=style['indent'], vertical='center', wrap_text=True)
                fmt = None
            else:
                align = Alignment(horizontal='center', vertical='center', wrap_text=True) if level == 'head' else None
                fmt = None if level == 'head' else ('#,##0' if i == 1 else '#,##0.00')
            _mineSummaryFont(cell, size=16, bold=style['bold'], color=style['color'], fill=style['fill'],
                             fmt=fmt, align=align, border=border)

    top = 7
    paint(top, ['ต้นทาง - ปลายทาง / สินค้า / ทีม', 'เที่ยว', 'นน.ต้นทาง (ตัน)', 'นน.ปลายทาง (ตัน)',
                'นน.ส่วนต่าง (ตัน)', 'นน.จ่ายค่าบรรทุก (ตัน)'], 'head',
          Border(left=thin, right=thin, top=thin, bottom=thin))
    worksheet.row_dimensions[top].height = 42   # หัวยาวขึ้น (ตัน) ตัดเป็น 2 บรรทัด แบบใบสรุปหน้าเหมือง
    box = Border(left=thin, right=thin, top=thin, bottom=thin)
    row = top
    for (origin, destination) in sorted(pairs):
        products = pairs[(origin, destination)]
        route = [('B', origin), ('C', destination)]
        row += 1
        label = _mineSummaryRouteLabel(origin or '-', destination or '-')
        if (origin, destination) in route_numbers:
            label = '%s (%s)' % (label, route_numbers[(origin, destination)])
        paint(row, [label] + _exportDocumentMineCoverFormulas(route), 'route', box)
        for (stone, band) in sorted(products):
            product = products[(stone, band)]
            product_cond = route + [('D', stone), ('E', band)]
            row += 1
            paint(row, [product['label']] + _exportDocumentMineCoverFormulas(product_cond), 'product', box)
            for team in sorted(product['teams'], key=str):
                row += 1
                paint(row, [team] + _exportDocumentMineCoverFormulas(product_cond + [('F', team)]), 'team',
                      Border(left=thin, right=thin, top=hair, bottom=hair))
    row += 1
    paint(row, ['ผลรวมทั้งหมด'] + _exportDocumentMineCoverFormulas([]), 'total',
          Border(left=thin, right=thin, top=medium, bottom=medium))
    end = row

    tail = [
        (end + 2, 1, '             จึงเรียนมาเพื่อโปรดทราบ', None),
        (end + 3, 4, 'ขอแสดงความนับถือ', 'center'),
        (end + 5, 4, '(                                        )', 'center'),
        (end + 6, 4, 'เจ้าหน้าที่ธุรการฝ่ายผลิต', 'center'),
        (end + 7, 1, 'สำเนาเรียน', None),
    ]
    for row, col, text, align in tail:
        cell = worksheet.cell(row, col)
        cell.value = text
        _mineSummaryFont(cell, size=16, align=Alignment(horizontal=align) if align else None)
        if col == 4:
            worksheet.merge_cells(start_row=row, start_column=4, end_row=row, end_column=6)
    worksheet.freeze_panes = 'A8'
    worksheet.print_area = 'A1:F%d' % (end + 10)
    worksheet.print_title_rows = '7:7'
    worksheet.page_setup.orientation = 'portrait'
    worksheet.page_setup.paperSize = worksheet.PAPERSIZE_A4
    worksheet.page_setup.fitToWidth = 1
    worksheet.page_setup.fitToHeight = 0
    worksheet.sheet_properties.pageSetUpPr.fitToPage = True


def _exportDocumentReplaceMineSheet(workbook, rows, selected_month):
    """ลบชีต สรุปเหมือง เดิมของ template แล้วใส่ชีต สรุปหน้าเหมือง แบบใบปะหน้าไว้ตำแหน่งเดิม"""
    index = (workbook.sheetnames.index('oil') + 1 if 'oil' in workbook.sheetnames
             else len(workbook.sheetnames))
    if EXPORT_DOC_MINE_SHEET_OLD in workbook.sheetnames:
        index = workbook.sheetnames.index(EXPORT_DOC_MINE_SHEET_OLD)
        workbook.remove(workbook[EXPORT_DOC_MINE_SHEET_OLD])
    _exportDocumentWriteMineCover(workbook.create_sheet(EXPORT_DOC_MINE_SHEET, index), rows, selected_month)
    # ข้อความแนะนำขั้นตอนบนหัวบันทึกรายเที่ยว ยังพูดถึงชีตเดิม
    guide = workbook['บันทึกรายเที่ยว']['A4']
    if isinstance(guide.value, str):
        guide.value = guide.value.replace(
            'เปิด sheet "สรุปเหมือง" ตรวจให้ถูกต้อง (ช่อง K11 ต้องขึ้นว่า ยอดตรงกับรายเที่ยว)',
            'เปิด sheet "%s" ตรวจยอดให้ถูกต้อง' % EXPORT_DOC_MINE_SHEET)


def _exportDocumentAccountingWorkbook(request, rows, rate_rows, rate_stats, fuel_lines, fuel_stats,
                                      selected_month):
    """เปิด template ไฟล์บัญชี แล้วเขียนรายเที่ยว + ชีตคำนวณค่าขนส่ง / อัตรา / oil / express
    คืน workbook ที่ยังไม่ได้ save (ใช้ร่วมกันระหว่างไฟล์บัญชีรวม กับไฟล์ของแต่ละนามที่จ่าย)

    rows ต้องผ่าน _exportDocumentAssignWeightCarried + _exportDocumentAssignMonthlyFuelPrice มาแล้ว
    """
    _exportProgressSet(request, 33, 'กำลังเปิดไฟล์ต้นแบบ')
    workbook = openpyxl.load_workbook(xlsx_template.TRIP_REPORT_TEMPLATE)
    worksheet = workbook['บันทึกรายเที่ยว']

    # หัวฟอร์ม : B3 ประจำเดือน (D3 เลขที่หนังสือ กับ F3 นามที่จ่าย ปล่อยให้บัญชีกรอกเอง)
    if selected_month:
        worksheet['B3'] = _exportDocumentThaiMonth(selected_month)

    # ทาสีแดงช่องทีมที่เราเติม "ไม่ระบุทีม" ให้ จะได้ไล่หาแล้วไปตามทีมจริงมาใส่ทีหลังได้
    no_team_fill = PatternFill(start_color='FFC7CE', end_color='FFC7CE', fill_type='solid')
    no_team_font = Font(color='9C0006', bold=True)
    has_no_team = False

    _exportProgressSet(request, 73, 'กำลังเขียนข้อมูลลงไฟล์')

    for i, r in enumerate(rows):
        excel_row = EXPORT_DOC_FIRST_DATA_ROW + i
        # ช่องที่ไม่มีข้อมูลเขียน None ไม่ใช่ '' จะได้เป็นช่องว่างจริง ๆ
        # ถ้าเขียน '' ลงไป excel จะนับว่าเป็นช่องที่มีค่า แล้วช่องตรวจในไฟล์จะรายงานเพี้ยน
        worksheet.cell(row=excel_row, column=1).value = r['date']                     # A วันที่
        worksheet.cell(row=excel_row, column=2).value = r['origin'] or None           # B เหมืองต้นทาง
        worksheet.cell(row=excel_row, column=3).value = r['destination'] or None      # C ท่าปลายทาง
        worksheet.cell(row=excel_row, column=4).value = r['stone'] or None            # D ชนิดแร่/หิน
        worksheet.cell(row=excel_row, column=5).value = r['weight_carried'] or None   # E ช่วงน้ำหนักที่แบก
        team_cell = worksheet.cell(row=excel_row, column=6)                           # F ทีมรถร่วม
        team_cell.value = r['team']
        if r['team_missing']:
            team_cell.fill = no_team_fill
            team_cell.font = no_team_font
            has_no_team = True
        # มีสัญญาแต่น้ำหนักไม่เข้าช่วง : ทาแดงแบบเดียวกับ "ไม่ระบุทีม"
        # E ปล่อยว่าง (เป็นส่วนหนึ่งของคีย์หาราคา และมี dropdown ให้บัญชีเลือกช่วงเอง) ทาแค่พื้น
        # M เป็นสูตรของ template อยู่แล้ว เปลี่ยนแค่สี ไม่แตะค่า
        if r.get('wc_status') == 'out_of_range':
            worksheet.cell(row=excel_row, column=5).fill = no_team_fill
            pay_cell = worksheet.cell(row=excel_row, column=13)
            pay_cell.fill = no_team_fill
            pay_cell.font = no_team_font
        worksheet.cell(row=excel_row, column=7).value = r['payer'] or None            # G นามที่จ่าย (ยังว่าง)
        worksheet.cell(row=excel_row, column=8).value = r['car_registration'] or None # H ทะเบียนรถ
        worksheet.cell(row=excel_row, column=9).value = r['doc_id'] or None           # I เลขที่ชั่ง
        # J/K เป็นตัวเลข ต้องแปลง Decimal เป็น float ไม่งั้น excel มองเป็นข้อความแล้วสูตรไม่คิด
        worksheet.cell(row=excel_row, column=10).value = (
            float(r['origin_weight']) if r['origin_weight'] is not None else None)   # J นน.ต้นทาง
        worksheet.cell(row=excel_row, column=11).value = (
            float(r['dest_weight']) if r['dest_weight'] is not None else None)       # K นน.ปลายทาง
    # AD สัดส่วนที่นามนี้จ่าย : เฉพาะไฟล์ของนามที่มีแถวทีมแบ่งหลายนาม
    _exportDocumentWritePayerShares(workbook, worksheet, rows)

    _exportDocumentReplaceMineSheet(workbook, rows, selected_month)
    trip_teams = {r['team'] for r in rows}
    _exportDocumentWriteRateSheet(workbook, rate_rows, rate_stats, fuel_lines, trip_teams)
    _exportDocumentWeightRangeList(workbook, CarryingweightRate.objects.order_by('min_weight', 'max_weight', 'id')
                                   .values_list('name', flat=True))
    _exportDocumentWriteFuelSheet(workbook, rows, fuel_lines, rate_stats)
    _exportDocumentWriteRateViewSheet(workbook, rows, selected_month)

    # บิลน้ำมันจาก Express ชุดเดียวกับราคาเฉลี่ย : sheet oil (ยอดหักของทีม) และ sheet express (ไว้ตรวจ)
    _exportDocumentWriteOilSheet(workbook, fuel_lines, trip_teams, rate_stats)
    _exportDocumentWriteExpressSheet(workbook, fuel_lines, fuel_stats)

    # "ไม่ระบุทีม" เป็นชื่อที่เราตั้งขึ้นเอง ต้องไปลงทะเบียนใน sheet รายการมาตรฐาน
    # ไม่งั้นช่องตรวจ O10 จะนับเป็น "ชื่อที่ไม่อยู่ในรายการ" ทุกแถวที่เราเติมให้
    if has_no_team:
        _exportDocumentHoistNoTeam(workbook)

        std = workbook[EXPORT_DOC_STD_LIST_SHEET]
        col = EXPORT_DOC_STD_TEAM_COL
        already = any(std.cell(row=row, column=col).value == EXPORT_DOC_NO_TEAM
                      for row in range(2, EXPORT_DOC_STD_LAST_ROW + 1))
        if not already:
            for row in range(2, EXPORT_DOC_STD_LAST_ROW + 1):
                if std.cell(row=row, column=col).value in (None, ''):
                    std.cell(row=row, column=col).value = EXPORT_DOC_NO_TEAM
                    break

    _exportDocumentAddSortFilters(workbook)
    _exportDocumentPaySheetFilter(workbook)
    return workbook


# ปุ่มกรอง / เรียง (AutoFilter) : ใส่เฉพาะชีตที่ 1 แถว = 1 รายการ เรียงแล้วไม่เสีย
#   บันทึกรายเที่ยว มีของ template อยู่แล้ว (A5:M)
#   สรุปจ่ายรถร่วม ใส่แยก (_exportDocumentPaySheetFilter) เพราะต้องเพิ่มคอลัมน์ทีมให้กรองได้ก่อน
#   ไม่ใส่ : ปะหน้า (สูตรคิดจากตำแหน่งแถว) · สรุปหน้าเหมือง / อัตราค่าขนส่ง (หัวข้อซ้อน เรียงแล้วทีมหลุดจากหัวข้อ)
#           รายการมาตรฐาน (สูตรกลุ่มจ่ายหยิบรายการแรกของคอลัมน์ G เป็นค่าเริ่มต้น เรียงแล้วกลุ่มสลับ)
#           oil (แถวรวมติดใต้ตาราง Excel ขยายช่วงกรองไปรวมแถวรวมเอง เรียงแล้วแถวรวมหลุด ลองใน Excel แล้ว)
#   คำนวณค่าขนส่ง ใส่เองตอนเขียนชีต (_exportDocumentRateSheetSortFilter) เฉพาะเมื่อเรียงแล้วยอดไม่เปลี่ยน
# (ชีต, แถวหัวตาราง, คอลัมน์สุดท้าย, แถวสุดท้าย หรือ None = ถึงแถวสุดท้ายที่มีข้อมูล)
EXPORT_DOC_SORT_FILTERS = (
    (EXPORT_DOC_EXPRESS_SHEET, 4, 'I', None),
)


def _exportDocumentAddSortFilters(workbook):
    for name, header, last_col, last_row in EXPORT_DOC_SORT_FILTERS:
        if name not in workbook.sheetnames:
            continue
        ws = workbook[name]
        end = last_row or max(ws.max_row, header + 1)
        ws.auto_filter.ref = 'A%d:%s%d' % (header, last_col, end)


def _exportDocumentPaySheetFilter(workbook):
    """ปุ่มกรองของชีตสรุปจ่ายรถร่วม + คอลัมน์ P ทีม · Q ต้นทาง-ปลายทาง ไว้กรอง

    คอลัมน์ A มีทั้งชื่อทีม (หัวกลุ่ม / แถวรวม) และเส้นทาง (แถวรายละเอียด) ปนกัน กรองแล้วขึ้นเป็นทีม จึงไม่ใส่ปุ่มที่ A
    P ทุกแถวของทีมมีชื่อทีม : กรองทีมเดียว = ได้ทั้งหัวกลุ่ม รายละเอียด และแถวรวมของทีมนั้น
    Q มีเส้นทางเฉพาะแถวรายละเอียด · P-Q อยู่นอกพื้นที่พิมพ์ (A-O)
    เผลอกดเรียงก็ไม่เพี้ยน : สูตร A-Q เหมือนกันทุกแถว อ้างคอลัมน์ช่วยของแถวตัวเอง เรียงแล้วได้ค่าเดิม"""
    ws = workbook['สรุปจ่ายรถร่วม']
    # Q ใน template เป็นคอลัมน์ช่วย (อ้างจาก R-W ของชีตนี้เท่านั้น) : ย้ายไป BB ที่ว่าง
    for row in range(EXPORT_DOC_PAY_FIRST_ROW, EXPORT_DOC_PAY_LAST_ROW + 1):
        ws.cell(row=row, column=54).value = ws.cell(row=row, column=17).value
        for column in range(18, 24):
            cell = ws.cell(row=row, column=column)
            if isinstance(cell.value, str) and cell.value.startswith('='):
                cell.value = re.sub(r'\$Q(?=\$?\d)', '$BB', cell.value)
    # template ซ่อน P ถึง BE เป็นช่วงเดียว : แยก P Q ออกมาโชว์ ที่เหลือซ่อนเหมือนเดิม
    hidden = ws.column_dimensions['P']
    if hidden.max and hidden.max > 17:
        ws.column_dimensions['R'] = ColumnDimension(ws, index='R', min=18, max=hidden.max,
                                                    width=hidden.width, hidden=True)
    for column, title, width, formula in (
            (16, 'ทีม', 26, '=IF($AD{r}="","",IF($AF{r}="",$A{r},$AF{r}))'),
            (17, 'ต้นทาง-ปลายทาง', 48, '=IF($AD{r}="D",INDEX($AY$5:$AY$404,$AC{r}),"")')):
        letter = get_column_letter(column)
        ws.column_dimensions[letter] = ColumnDimension(ws, index=letter, min=column, max=column, width=width)
        for row in range(2, 5):
            ws.cell(row=row, column=column)._style = copy(ws.cell(row=row, column=15)._style)
        ws.cell(row=2, column=column).value = title
        ws.merge_cells(start_row=2, end_row=4, start_column=column, end_column=column)
        for row in range(EXPORT_DOC_PAY_FIRST_ROW, EXPORT_DOC_PAY_LAST_ROW + 1):
            cell = ws.cell(row=row, column=column)
            cell._style = copy(ws.cell(row=row, column=1)._style)
            cell.value = formula.format(r=row)
    # แถบสีหัวกลุ่ม / แถวรวม ให้ต่อเนื่องมาถึงคอลัมน์กรอง : ขยายช่วงของกฎเดิม
    # (ก๊อปกฎเป็นช่วงใหม่ไม่ได้ ลำดับซ้ำกัน Excel เหลือแต่เส้นขอบ ไม่ลงสี)
    old_range = 'A%d:O%d' % (EXPORT_DOC_PAY_FIRST_ROW, EXPORT_DOC_PAY_LAST_ROW)
    for block in list(ws.conditional_formatting):
        if str(block.sqref) == old_range:
            rules = list(block.rules)
            del ws.conditional_formatting[old_range]
            for rule in rules:
                ws.conditional_formatting.add(old_range.replace('O', 'Q'), rule)
    ws.auto_filter.ref = 'A%d:Q%d' % (EXPORT_DOC_PAY_FIRST_ROW - 1, EXPORT_DOC_PAY_LAST_ROW)
    ws.auto_filter.filterColumn.append(FilterColumn(colId=0, hiddenButton=True))


# ไฟล์ของนาม : สัดส่วนของเที่ยวที่อยู่ในแถวทีมที่แบ่งหลายนาม เก็บในชีตซ่อน แล้ว AD ของบันทึกรายเที่ยวเป็นสูตรหา
# จากคีย์ของแถวตัวเอง (เลขที่ชั่ง|ต้นทาง|ทีม) : บัญชีกดเรียงชีตบันทึกรายเที่ยว (ปุ่มกรองครอบแค่ A-M) สัดส่วนก็ยังตามเที่ยวถูก
# ถ้าเขียนเป็นตัวเลขตรง ๆ เรียงแล้วตัวเลขค้างอยู่แถวเดิม ไปคูณกับเที่ยวอื่น
EXPORT_DOC_PAYER_SHARE_SHEET = 'สัดส่วนนาม'


def _exportDocumentPayerShareKey(doc_id, origin, team):
    return '%s|%s|%s' % (doc_id or '', origin or '', team or '')


def _exportDocumentWritePayerShares(workbook, worksheet, rows):
    shares = [(r, r['payer_share']) for r in rows if r.get('payer_share') is not None]
    if not shares:
        return
    table = workbook.create_sheet(EXPORT_DOC_PAYER_SHARE_SHEET)
    table.sheet_state = 'hidden'
    table['A1'] = 'คีย์ (เลขที่ชั่ง|ต้นทาง|ทีม)'
    table['B1'] = 'สัดส่วนที่นามนี้จ่าย'
    for i, (r, share) in enumerate(shares, start=2):
        key = table.cell(row=i, column=1)
        key.value = _exportDocumentPayerShareKey(r['doc_id'], r['origin'], r['team'])
        key.data_type = 's'   # มาจากข้อมูลชั่ง : บังคับเป็นข้อความ กัน formula injection
        table.cell(row=i, column=2).value = float(share)
    last = len(shares) + 1
    for i in range(len(rows)):
        row = EXPORT_DOC_FIRST_DATA_ROW + i
        worksheet.cell(row=row, column=EXPORT_DOC_PAYER_SHARE_COL).value = (
            "=IFERROR(VLOOKUP($I{r}&\"|\"&$B{r}&\"|\"&$F{r},'{s}'!$A$2:$B${n},2,FALSE),\"\")".format(
                r=row, s=EXPORT_DOC_PAYER_SHARE_SHEET, n=last))


@login_required(login_url='login')
def exportExcelExportDocument(request):
    """เติมข้อมูลรายเที่ยวลงไฟล์ template แล้วส่งกลับเป็นไฟล์ให้โหลด

    เขียนแค่คอลัมน์ A-K เท่านั้น คอลัมน์ L/M กับ sheet สรุปทั้งหมดเป็นสูตรที่มีอยู่ในไฟล์แล้ว
    ถ้าเขียนทับจะเสียสูตรถาวร
    """
    try:
        active = request.session['company_code']
    except KeyError:
        return redirect('logout')

    _exportProgressSweep()
    # ตัวเลข % ตั้งจากสัดส่วนเวลาจริงของแต่ละขั้น วัดกับเดือนที่เที่ยวเยอะสุด
    # (3,595 เที่ยว รวม ~31 วินาที) : เตรียมข้อมูล 26% · ดึงรายเที่ยว 3% · เปิด template 40%
    # · เขียน 4% · บันทึกไฟล์ 27%
    # ไม่ได้แบ่งเท่า ๆ กัน เพราะจะทำให้แถบค้างอยู่ที่เดียวนานแล้วกระโดดทีเดียวจบ
    # และเวลาที่เหลือที่หน้าเว็บคำนวณจะเพี้ยนไปด้วย
    _exportProgressSet(request, 2, 'กำลังอ่านเงื่อนไขที่เลือก')
    qs, filters, _ = _exportDocumentQuerySet(request)
    selected_month = filters['selected_month']

    _exportProgressSet(request, 27, 'กำลังนับจำนวนเที่ยว')
    trip_count = qs.count()
    if trip_count == 0:
        return HttpResponse("ไม่พบข้อมูลตามเงื่อนไขที่เลือก จึงยังไม่มีอะไรให้ export")
    if trip_count > EXPORT_DOC_MAX_TRIPS:
        return HttpResponse(
            "มี %s เที่ยว เกินที่ไฟล์ template รองรับ (%s เที่ยว) "
            "กรุณาเลือกท่าปลายทางหรือทีมรถร่วมเพิ่มเพื่อลดจำนวนแถวก่อน"
            % (trip_count, EXPORT_DOC_MAX_TRIPS)
        )

    _exportProgressSet(request, 29, 'กำลังดึงข้อมูลรายเที่ยว %s เที่ยว' % trip_count)
    rows = _exportDocumentRows(qs, filters['own_port_bws'], filters['own_port_customers'])

    # ต้องหาช่วงจากสัญญาก่อน แล้วค่อยเติมคอลัมน์ E เพราะ E มาจากสัญญาของทีมนั้น
    _exportProgressSet(request, 32, 'กำลังคิดอัตราค่าขนส่ง')
    rate_rows, weight_carried_by_key, rate_stats = _exportDocumentRatePlan(
        rows, selected_month)
    _exportDocumentAssignWeightCarried(rows, weight_carried_by_key)
    # ราคาน้ำมันเฉลี่ยทั้งเดือนของทีม (บิล Express) ลงชีตคำนวณค่าขนส่ง ช่อง N + ตาราง T-X
    # อัตรา (O) / ค่าขนส่งทั้งเดือนของชุดราคา (R) เป็นสูตรในชีตเดียวกัน
    fuel_lines, fuel_stats = _exportDocumentFuelRefills(selected_month)
    _exportDocumentAssignMonthlyFuelPrice(rows, rate_rows, fuel_lines)

    workbook = _exportDocumentAccountingWorkbook(request, rows, rate_rows, rate_stats,
                                                 fuel_lines, fuel_stats, selected_month)

    _exportProgressSet(request, 77, 'กำลังบันทึกไฟล์')
    content = xlsx_template.save_with_template_extensions(
        workbook, xlsx_template.TRIP_REPORT_TEMPLATE)

    _exportProgressSet(request, 100, 'ไฟล์พร้อมแล้ว กำลังส่งให้เบราว์เซอร์', done=True)
    response = HttpResponse(
        content,
        content_type='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet')
    # ใส่ชื่อต้นทางลงชื่อไฟล์ด้วย เพราะจุดประสงค์ของการกรองคือแยกไฟล์ตามนาม
    # ถ้าไม่ใส่ ดาวน์โหลดหลายนามแล้วไฟล์จะชื่อซ้ำกันหมด แยกไม่ออกว่าอันไหนของใคร
    # ใส่ตาชั่งที่เลือก (หรือแท็บ) ลงชื่อไฟล์ ดาวน์โหลดหลายตาชั่งแล้วแยกไฟล์ออก
    origin_part = ' ตาชั่ง%s' % filters['selected_bws'] if filters['selected_bws'] else ''
    # ถ้ากรองเฉพาะบางวันในเดือน ใส่ช่วงวันลงชื่อไฟล์ด้วย จะได้แยกออกจากไฟล์เต็มเดือน
    date_part = ''
    if filters['selected_date_from'] or filters['selected_date_to']:
        date_part = ' %sถึง%s' % (filters['selected_date_from'] or 'ต้นเดือน',
                                  filters['selected_date_to'] or 'สิ้นเดือน')
    filename = 'trip_report_%s_%s%s%s%s.xlsx' % (active, selected_month or 'all', date_part, origin_part,
                                                 _exportDocumentSourceFilePart(filters))
    response['Content-Disposition'] = 'attachment; filename*=UTF-8\'\'%s' % quote(filename)
    return _exportDocumentMarkDownloadDone(request, response)


# ---------- issue #137 : บัญชีแบ่งนามที่จ่าย แล้วออกไฟล์บัญชีทีละนาม ----------
# นามไม่ได้ติดมากับเที่ยว บัญชีตัดสินเองทุกเดือน โดยดูจากใบปะหน้าเหมือง (ไม่ได้ดูรายเที่ยว) :
#   1. เป้า : แต่ละนามจ่ายหินชนิดไหนกี่ตัน (ได้มาก่อน · ExportDocumentPayerAllocation)
#   2. แบ่งหินจากกองกลาง = หยิบ "แถวทีม" ของใบปะหน้า (เส้นทาง × หิน + ช่วงน้ำหนัก × ทีม) ให้นามจนครบเป้าพอดี
#      (ExportDocumentPayerRowAllocation) ปกติหยิบทั้งแถว · แถวสุดท้ายตัดเอาเท่าที่ขาด (แบ่งแถวให้หลายนาม)
#      แถว / ส่วนที่ไม่มีใครรับ = ค้าง stock · ห้ามเกินเป้า ห้ามเลือกหินที่ไม่มีเป้า · นามที่ยังไม่ครบเป้าออกไฟล์ไม่ได้
#   เช่น 40-80 แบกนน. 8,044 ตัน : ร้อยเกาะขนส่ง + ฟ้าหลังฝน (3,033 ตัน) ให้ยูนิ ทีมที่เหลือ (5,011 ตัน) ให้โชคพนา
# ทำได้จากแท็บร้อยเกาะ / ทั้งหมดเท่านั้น (ต้องเห็นเที่ยวทุกต้นทาง)
#
# ไฟล์ของนาม = เที่ยวของแถวที่นามนี้รับ น้ำหนักจริง · แถวที่แบ่งหลายนาม เขียนสัดส่วน (ตันที่รับ ÷ ตันของแถว)
# ลงคอลัมน์ AD ของบันทึกรายเที่ยว แล้วชีตสรุปของ template v22 คูณสัดส่วนเอง : ค่าขนส่ง = อัตรา × ตันที่รับ
# oil : ไฟล์ของนามหักค่าน้ำมันทั้งเดือนของทีมที่อยู่ในไฟล์ (สูตร SUMIF ของ template ช่อง "หักค่าใช้จ่าย")
#       ไม่แบ่งตามนาม : ทีมที่แบ่งให้หลายนามโดนหักเต็มทุกไฟล์ หน้าเว็บเตือนให้บัญชีหักไฟล์เดียว

# ไม่ใช่นามที่จ่าย : แท็บรวมทุกบริษัท กับร้อยเกาะ (ผู้รับเงิน)
EXPORT_DOC_PAYER_EXCLUDED_COMPANIES = ('ALL', 'ROI')
EXPORT_DOC_PAYER_NO_STONE = '(ไม่ระบุชนิดหิน)'
EXPORT_DOC_PAYER_TON = Decimal('0.001')
# สรุปจ่ายรถร่วม คอลัมน์ AJ = ยอดหัก oil ของทีม (สูตร SUMIF จากชีต oil) แถว 5-704
EXPORT_DOC_PAY_OIL_COL = 36
EXPORT_DOC_PAY_FIRST_ROW = 5
EXPORT_DOC_PAY_LAST_ROW = 704
# บันทึกรายเที่ยว คอลัมน์ AD = สัดส่วนที่นามนี้จ่าย (template v22 · ว่าง = ทั้งเที่ยว)
EXPORT_DOC_PAYER_SHARE_COL = 30
# กันฟอร์มที่ส่งมาผิดรูปไม่ให้วนไม่จบ (หินในเดือนหนึ่งมีไม่กี่สิบชนิด แถวทีมไม่กี่ร้อย)
EXPORT_DOC_PAYER_MAX_STONES = 500
EXPORT_DOC_PAYER_MAX_ROWS = 5000
# ปุ่มไฟล์รวมทุกนาม : company=all · ชื่อที่ขึ้นหัวเอกสาร (นาม ...) และชื่อไฟล์
EXPORT_DOC_PAYER_ALL = 'all'
EXPORT_DOC_PAYER_ALL_LABEL = 'รวมทุกนาม'
# ค่าในช่องเลือกนามของแถวทีม : '' = ค้าง stock · id บริษัท = ทั้งแถว · split = แบ่งหลายนาม (กรอกตัน)
EXPORT_DOC_PAYER_SPLIT = 'split'


# นามที่จ่ายที่ไม่มีแถวในตารางบริษัท (base_comp) : บัญชีออกนามให้ แต่ไม่ได้เป็นบริษัทที่มีตาชั่ง / แท็บของตัวเอง
# ใส่ตายตัวไว้ตรงนี้ ไม่ต้องไปเพิ่มบริษัท · id ติดลบ กันชนกับ id บริษัทจริง
# เก็บลง company_id ของตารางแบ่งนามได้ เพราะ FK สองตารางนั้นไม่มี constraint (migration 0316)
# ห้ามเปลี่ยน id ของรายการที่ใช้แล้ว (การแบ่งนามที่บันทึกไว้ผูกกับ id) · ชื่อเปลี่ยนได้ ชื่อไฟล์เปลี่ยนตาม
EXPORT_DOC_EXTRA_PAYERS = (
    (-1, 'CHOKPANA_MINING', 'โชคพนาไมนิ่ง'),
    (-2, 'CHOKPANA_2512', 'โชคพนา2512'),
)
ExportDocumentExtraPayer = namedtuple('ExportDocumentExtraPayer', 'id code name')


def _exportDocumentPayerCompanies():
    """นามที่จ่ายที่เลือกได้ = ทุกบริษัท ยกเว้นแท็บรวม กับร้อยเกาะ ต่อท้ายด้วยนามที่ใส่ตายตัว (EXPORT_DOC_EXTRA_PAYERS)"""
    return (list(BaseCompany.objects.exclude(code__in=EXPORT_DOC_PAYER_EXCLUDED_COMPANIES).order_by('id'))
            + [ExportDocumentExtraPayer(*p) for p in EXPORT_DOC_EXTRA_PAYERS])


def _exportDocumentMonthStart(selected_month):
    year, month = selected_month.split('-')
    return date(int(year), int(month), 1)


def _exportDocumentPayerScope(request, selected_month, source=EXPORT_DOC_SOURCE_DEDUP):
    """เที่ยวทั้งเดือนทุกต้นทาง คืน (rows, filters, month_list)
    rows = None ถ้าแท็บนี้ไม่ได้เห็นทุกต้นทาง (ยอดที่แบ่งต้องเป็นยอดของทั้งเดือน ไม่ใช่ของเหมืองเดียว)
    rows เติมช่วงน้ำหนักที่แบกแล้ว เพราะช่วงเป็นส่วนหนึ่งของแถวทีม (สินค้า = หิน(ช่วง) แบบใบปะหน้า)
    source = แหล่งใบชั่ง (ดู _exportDocumentDuplicateTicketsQ) หน้าแบ่งนามเลือกได้ ไฟล์ของนามใช้แหล่งที่บันทึกไว้"""
    qs, filters, month_list = _exportDocumentQuerySet(request, params={'month': selected_month, 'source': source})
    if not filters['tab_sees_all'] or not filters['selected_month']:
        return None, filters, month_list
    rows = _exportDocumentRows(qs, filters['own_port_bws'], filters['own_port_customers'])
    _rate_rows, weight_carried_by_key, _stats = _exportDocumentRatePlan(rows, filters['selected_month'])
    _exportDocumentAssignWeightCarried(rows, weight_carried_by_key)
    credits = _exportDocumentTeamCredits(filters['selected_month'])
    for r in rows:
        r['credit'] = _exportDocumentTripCredit(r, credits)
    return rows, filters, month_list


def _exportDocumentPayerCardSetOf(selected_month):
    """การ์ดที่บันทึกไว้ของเดือน (None = ยังไม่เคยบันทึกจากหน้าการ์ด)"""
    if not selected_month:
        return None
    return (ExportDocumentPayerCardSet.objects.filter(month=_exportDocumentMonthStart(selected_month))
            .select_related('updated_by').first())


def _exportDocumentPayerSavedSource(card_set):
    """แหล่งใบชั่งที่ใช้ตอนบันทึกการแบ่งนามของเดือน : ไฟล์ของนามต้องออกด้วยแหล่งนี้ ตันถึงตรงกับที่แบ่งไว้
    ยังไม่มีการ์ด / บันทึกก่อนมีช่องนี้ / หน้าแบบเดิมบันทึก = แบบเดิม (ตอนนั้นมีแต่แบบเดิม)"""
    source = ((card_set.data or {}).get('source') if card_set else None) or ''
    return source if source in EXPORT_DOC_SOURCE_OPTIONS else EXPORT_DOC_SOURCE_DEDUP


def _exportDocumentPayerSavedScope(request, selected_month):
    """เที่ยวทั้งเดือนด้วยแหล่งใบชั่งที่บันทึกไว้ คืน (rows, filters, month_list, แหล่ง)
    ใช้กับทุกอย่างที่อ่านการแบ่งนามที่บันทึกไว้ (ไฟล์ของนาม / หน้าแบบเดิม) เดือนว่าง = เดือนตั้งต้น"""
    rows, filters, month_list = _exportDocumentPayerScope(request, selected_month)
    source = _exportDocumentPayerSavedSource(_exportDocumentPayerCardSetOf(filters['selected_month']))
    if source != EXPORT_DOC_SOURCE_DEDUP:
        rows, filters, month_list = _exportDocumentPayerScope(request, filters['selected_month'], source)
    return rows, filters, month_list, source


def _exportDocumentTeamCredits(selected_month):
    """เครดิตของทีมจากเงื่อนไขการชำระเงินในสัญญาค่าขนส่งที่มีผลเดือนนั้น
    คืน {(map id ต้นทาง, map id ปลายทาง, id ทีม หรือ None = ทุกทีม/ทีมที่เหลือ): วัน | None}
    0 = เงินสด · None = ยังไม่ระบุ · ทีมเดียวกันในสัญญาเดียวกันเป็นค่าเดียวเสมอ (serializer บังคับ)"""
    rates = InternationalFreightRate.effectiveOn(
        _exportDocumentRateAsOf(selected_month),
        InternationalFreightRate.objects.prefetch_related('teams'))
    credits = {}
    for rate in rates:
        for team_rate in rate.teams.all():
            key = (rate.origin_id, rate.destination_id, team_rate.team_id)
            if credits.get(key) is None:
                credits[key] = team_rate.credit_days
    return credits


def _exportDocumentTripCredit(r, credits):
    """เครดิตของเที่ยว : แถวของทีมนั้นในสัญญาเส้นทางนั้น ไม่มีแถวของทีม = แถวทุกทีม/ทีมที่เหลือ"""
    route = (r['origin_map_id'], r['destination_map_id'])
    key = route + (r['team_id'],)
    if key in credits:
        return credits[key]
    return credits.get(route + (None,))


def _exportDocumentCreditSort(credit):
    """เครดิตน้อยมาก่อน (เงินสด 0 วัน ก่อนสุด) · ยังไม่ระบุไว้ล่างสุด"""
    return (credit is None, credit or 0)


def _exportDocumentCreditLabel(credit):
    if credit is None:
        return 'ไม่ระบุเครดิต'
    if credit == 0:
        return 'เงินสด'
    return 'เครดิต %d วัน' % credit


def _exportDocumentCreditParam(credit):
    """ค่าใน URL ของปุ่มออกไฟล์ : none = ไม่ระบุ / ตัวเลข = วัน"""
    return 'none' if credit is None else str(credit)


def _exportDocumentPayerRowFields(r):
    """แถวทีม = (ต้นทาง, ปลายทาง, ชนิดหิน, ช่วงน้ำหนักที่แบก, ทีม) ตรงกับแถวทีมของชีตสรุปหน้าเหมือง"""
    return (r['origin'] or '', r['destination'] or '', r['stone'] or '', r['weight_carried'] or '', r['team'] or '')


def _exportDocumentPayerRowKey(fields):
    return hashlib.sha256('\x1f'.join(fields).encode('utf-8')).hexdigest()


def _exportDocumentPayerTeamRows(rows):
    """แถวทีมของเดือน เรียง เส้นทาง -> สินค้า ตามชื่อ (ลำดับเดียวกับชีตสรุปหน้าเหมือง) -> ทีมเครดิตน้อยก่อน
    ตัน = นน.จ่ายค่าบรรทุก รวม (เที่ยวที่ไม่มีน้ำหนักนับเที่ยวแต่ไม่นับตัน)
    เครดิตของแถว = ของเที่ยวแรก (rows ต้องผ่าน _exportDocumentPayerScope ที่เติม credit ไว้)"""
    by_fields = {}
    for r in rows:
        fields = _exportDocumentPayerRowFields(r)
        item = by_fields.get(fields)
        if item is None:
            item = by_fields[fields] = {
                'key': _exportDocumentPayerRowKey(fields),
                'origin': fields[0], 'destination': fields[1], 'stone': fields[2],
                'weight_carried': fields[3], 'team': fields[4],
                'route_label': _mineSummaryRouteLabel(fields[0] or '-', fields[1] or '-'),
                'product_label': _mineSummaryProduct(r),
                'credit': r.get('credit'), 'credit_label': _exportDocumentCreditLabel(r.get('credit')),
                'credit_param': _exportDocumentCreditParam(r.get('credit')),
                'origin_map_id': None,
                'trips': 0, 'tons': Decimal('0'),
            }
        if item['origin_map_id'] is None:
            item['origin_map_id'] = r.get('origin_map_id')
        item['trips'] += 1
        if r.get('pay_weight') is not None:
            item['tons'] += Decimal(r['pay_weight'])
    # ในหินกลุ่มเดียวกัน ทีมเครดิตน้อยขึ้นก่อน (บัญชีจ่ายก่อน) ไม่ระบุไว้ล่างสุด แล้วค่อยเรียงชื่อทีม
    return [by_fields[f] for f in sorted(
        by_fields, key=lambda f: f[:4] + (_exportDocumentCreditSort(by_fields[f]['credit']), f[4]))]


def _exportDocumentPayerOriginCompanies(team_rows):
    """บริษัทเจ้าของต้นทางของแถวทีม (origin_company_id) จากแถว map ของต้นทาง แบบเดียวกับกติการาคาน้ำมัน
    ต้นทางที่ไม่ใช่บริษัทเรา = None · ปุ่มแบ่งอัตโนมัติให้นามได้แถวจากต้นทางของตัวเองก่อน"""
    map_ids = {item['origin_map_id'] for item in team_rows if item.get('origin_map_id')}
    company_by_map = dict(BaseCompanyMapBaseCustomer.objects
                          .filter(id__in=map_ids)
                          .values_list('id', 'base_company_id')) if map_ids else {}
    for item in team_rows:
        item['origin_company_id'] = company_by_map.get(item.get('origin_map_id'))
    return team_rows


def _exportDocumentPayerPlan(team_rows, targets, row_allocs, companies):
    """เทียบนามที่บัญชีเลือกไว้กับแถวทีมจริงของเดือน (ไม่เขียน db)

    คืน
      groups    : เส้นทาง -> สินค้า -> แถวทีม แบบใบปะหน้า · แถวมี mode ('' ค้าง / id บริษัท ทั้งแถว / split)
                  splits (ตันของแต่ละบริษัท เรียงตาม companies) assigned / stock / is_over
      stones    : ต่อชนิดหิน + cells ต่อบริษัท (target เป้า / chosen ที่เลือกแล้ว / diff) + chosen / stock
      companies : ต่อบริษัท + tons (ที่เลือกแล้วรวม) / target / selected
      orphans   : นามที่เลือกไว้ แต่เดือนนี้ไม่มีแถวทีมนั้นแล้ว (ข้อมูลเปลี่ยนหลังเลือก) · เป้าของหินที่ไม่มีแล้ว
      can_export: ไม่มีแถวไหนแบ่งตันเกินยอดของแถว (แบ่งไม่ครบได้ ส่วนที่เหลือ = ค้าง stock)
    """
    names = {c.id: c.name for c in companies}
    allocs_by_key = {}
    for a in row_allocs:
        if a.company_id in names:
            allocs_by_key.setdefault(a.row_key, []).append(a)
    target_by = {(a.company_id, a.stone_type_name): Decimal(a.tons) for a in targets if a.company_id in names}
    chosen = {}
    credit_tons = {}   # (บริษัท, เครดิต) -> ตัน : ปุ่มออกไฟล์แยกตามเครดิต
    team_payers = {}   # ทีม -> นามที่รับแถวของทีมนี้ : ทีมที่อยู่หลายนามโดนหักค่าน้ำมันเต็มทุกไฟล์
    groups = []
    stone_totals = {}
    over_rows = 0
    product_count = 0
    for index, item in enumerate(team_rows):
        allocs = allocs_by_key.get(item['key'], [])
        whole = next((a for a in allocs if a.tons is None), None)
        if whole is not None:
            mode = str(whole.company_id)
            taken = {whole.company_id: item['tons']}
        elif allocs:
            mode = EXPORT_DOC_PAYER_SPLIT
            taken = {a.company_id: Decimal(a.tons) for a in allocs}
        else:
            mode = ''
            taken = {}
        assigned = sum(taken.values(), Decimal('0'))
        left = item['tons'] - assigned
        is_over = left <= -EXPORT_DOC_PAYER_TON
        over_rows += is_over
        for cid, tons in taken.items():
            if tons >= EXPORT_DOC_PAYER_TON:
                team_payers.setdefault(item['team'], set()).add(cid)
            chosen[(cid, item['stone'])] = chosen.get((cid, item['stone']), Decimal('0')) + tons
            credit_tons[(cid, item.get('credit'))] = credit_tons.get((cid, item.get('credit')), Decimal('0')) + tons
        # index = ลำดับช่องกรอกของแถว (row-<index> / mode-<index> / split-<บริษัท>-<index>)
        row = dict(item, index=index, mode=mode, assigned=assigned, stock=max(left, Decimal('0')),
                   over=-left if is_over else Decimal('0'), is_over=is_over,
                   splits=[{'company_id': c.id, 'company_name': c.name,
                            'tons': taken.get(c.id) if mode == EXPORT_DOC_PAYER_SPLIT else None}
                           for c in companies])

        route_id = (item['origin'], item['destination'])
        if not groups or groups[-1]['id'] != route_id:
            groups.append({'id': route_id, 'label': item['route_label'], 'products': []})
        products = groups[-1]['products']
        product_id = (item['stone'], item['weight_carried'])
        if not products or products[-1]['id'] != product_id:
            product_count += 1
            products.append({'id': product_id, 'index': product_count, 'label': item['product_label'],
                             'stone': item['stone'],
                             'trips': 0, 'tons': Decimal('0'), 'stock': Decimal('0'), 'rows': []})
        product = products[-1]
        product['trips'] += item['trips']
        product['tons'] += item['tons']
        product['stock'] += row['stock']
        product['rows'].append(row)

        s = stone_totals.setdefault(item['stone'], {'trips': 0, 'tons': Decimal('0')})
        s['trips'] += item['trips']
        s['tons'] += item['tons']

    stones = []
    target_errors = 0
    problems_by_company = {}
    for stone in sorted(stone_totals):
        cells = []
        label = stone or EXPORT_DOC_PAYER_NO_STONE
        for c in companies:
            target = target_by.get((c.id, stone))
            got = chosen.get((c.id, stone), Decimal('0'))
            status = _exportDocumentPayerTargetStatus(target, got)
            if status in ('no_target', 'over'):
                target_errors += 1
            if status in ('no_target', 'over', 'short'):
                problems_by_company.setdefault(c.id, []).append(label)
            cells.append({'company_id': c.id, 'company_name': c.name, 'target': target, 'chosen': got,
                          'status': status, 'gap': abs(got - target) if target is not None else got})
        chosen_total = sum((x['chosen'] for x in cells), Decimal('0'))
        target_total = sum((x['target'] for x in cells if x['target']), Decimal('0'))
        stones.append({'stone': stone, 'label': label,
                       'trips': stone_totals[stone]['trips'], 'tons': stone_totals[stone]['tons'],
                       'cells': cells, 'chosen': chosen_total, 'target': target_total,
                       # เป้ารวมทุกนามมากกว่าหินในกองกลาง : แบ่งให้ครบเป้าทุกนามไม่ได้
                       'target_over_pool': target_total - stone_totals[stone]['tons'] >= EXPORT_DOC_PAYER_TON,
                       'stock': stone_totals[stone]['tons'] - chosen_total})

    company_rows = []
    for c in companies:
        tons = sum((t for (cid, _stone), t in chosen.items() if cid == c.id), Decimal('0'))
        target = sum((t for (cid, _stone), t in target_by.items() if cid == c.id), Decimal('0'))
        problems = problems_by_company.get(c.id, [])
        company_rows.append({'id': c.id, 'code': c.code, 'name': c.name, 'tons': tons, 'target': target,
                             'selected': any(cid == c.id for (cid, _stone) in chosen)
                             or any(cid == c.id for (cid, _stone) in target_by),
                             # ออกไฟล์ได้เมื่อทุกหินที่มีเป้า แบ่งครบเป้าพอดี
                             'complete': bool(target) and not problems,
                             'problems': problems,
                             # ไฟล์แยกตามเครดิตของทีม (เครดิตน้อยก่อน ไม่ระบุท้ายสุด) นอกจากไฟล์รวม
                             'credit_groups': [
                                 {'credit': credit, 'label': _exportDocumentCreditLabel(credit),
                                  'param': _exportDocumentCreditParam(credit), 'tons': t}
                                 for (cid, credit), t in sorted(
                                     credit_tons.items(), key=lambda kv: _exportDocumentCreditSort(kv[0][1]))
                                 if cid == c.id]})

    # ไฟล์รวมทุกนาม : ขึ้นเมื่อมีตั้งแต่ 2 นาม (นามเดียวก็คือไฟล์ของนามนั้น) · กดได้เมื่อทุกนามครบเป้า
    payers = [c for c in company_rows if c['selected']]
    payer_ids = {c['id'] for c in payers}
    all_credit = {}
    for (cid, credit), t in credit_tons.items():
        if cid in payer_ids:
            all_credit[credit] = all_credit.get(credit, Decimal('0')) + t
    all_payers = {
        'show': len(payers) >= 2,
        'complete': bool(payers) and all(c['complete'] for c in payers),
        'tons': sum((c['tons'] for c in payers), Decimal('0')),
        'target': sum((c['target'] for c in payers), Decimal('0')),
        'names': [c['name'] for c in payers],
        'credit_groups': [{'credit': credit, 'label': _exportDocumentCreditLabel(credit),
                           'param': _exportDocumentCreditParam(credit), 'tons': t}
                          for credit, t in sorted(all_credit.items(),
                                                  key=lambda kv: _exportDocumentCreditSort(kv[0]))],
    }

    keys = {item['key'] for item in team_rows}
    orphans = []
    for a in sorted(row_allocs, key=lambda a: (a.origin, a.destination, a.stone_type_name, a.team, a.company_id)):
        if a.row_key not in keys and a.company_id in names:
            orphans.append({'company': names[a.company_id], 'tons': a.tons,
                            'label': '%s %s %s' % (_mineSummaryRouteLabel(a.origin or '-', a.destination or '-'),
                                                   a.stone_type_name or EXPORT_DOC_PAYER_NO_STONE, a.team)})
    for (cid, stone), tons in sorted(target_by.items(), key=lambda kv: (kv[0][1], kv[0][0])):
        if stone not in stone_totals:
            orphans.append({'company': names[cid], 'tons': tons,
                            'label': 'เป้า %s' % (stone or EXPORT_DOC_PAYER_NO_STONE)})
    return {
        'groups': groups,
        'stones': stones,
        'companies': company_rows,
        'all_payers': all_payers,
        'all_payers_param': EXPORT_DOC_PAYER_ALL,
        # ไฟล์ของนามหักน้ำมันทั้งเดือนของทีม (ชีต oil) : ทีมที่อยู่หลายนามจะโดนหักซ้ำ ถ้าไม่แก้ในไฟล์
        'multi_payer_teams': [{'team': team, 'names': [names[cid] for cid in sorted(ids, key=lambda i: names[i])]}
                              for team, ids in sorted(team_payers.items()) if len(ids) > 1],
        'orphans': orphans,
        'over_rows': over_rows,
        'target_errors': target_errors,
        'row_count': len(team_rows),
        # ตัวเลือกของแถบกรองข้อ ③
        'filter_credits': [{'param': _exportDocumentCreditParam(c), 'label': _exportDocumentCreditLabel(c)}
                           for c in sorted({item.get('credit') for item in team_rows},
                                           key=_exportDocumentCreditSort)],
        'filter_routes': [g['label'] for g in groups],
        'filter_stones': sorted({item['stone'] for item in team_rows}),
        # แบ่งเกินตันของแถวไม่ได้ (จ่ายค่าขนส่งให้ตันที่ไม่ได้วิ่งจริง) · เกินเป้า / ไม่มีเป้าไม่ได้
        # นามที่ยังไม่ครบเป้าดูที่ companies[].complete
        'can_export': bool(team_rows) and not over_rows and not target_errors,
    }


def _exportDocumentPayerTargetStatus(target, chosen):
    """สถานะของนาม × ชนิดหิน : None (ไม่มีเป้า ไม่ได้เลือก) / no_target (เลือกแถวแต่ไม่ได้ตั้งเป้า)
    over (เกินเป้า) / short (ยังไม่ครบเป้า) / ok (ครบเป้าพอดี)"""
    if target is None:
        return 'no_target' if chosen >= EXPORT_DOC_PAYER_TON else None
    if chosen - target >= EXPORT_DOC_PAYER_TON:
        return 'over'
    if target - chosen >= EXPORT_DOC_PAYER_TON:
        return 'short'
    return 'ok'


def _exportDocumentPayerShares(team_rows, row_allocs, company_ids):
    """คีย์แถวทีมที่นามเหล่านี้รับ -> สัดส่วน (None = ทั้งแถว · Decimal = ตันที่รับรวม ÷ ตันของแถว)
    company_ids หลายนาม = ไฟล์รวมทุกนาม : แถวที่แบ่งให้หลายนามรวมตันของทุกนามเข้าด้วยกัน"""
    tons_by_key = {item['key']: item['tons'] for item in team_rows}
    whole = set()
    taken = {}
    for a in row_allocs:
        if a.company_id not in company_ids or a.row_key not in tons_by_key:
            continue
        if a.tons is None:
            whole.add(a.row_key)
        elif a.tons > 0 and tons_by_key[a.row_key] > 0:
            taken[a.row_key] = taken.get(a.row_key, Decimal('0')) + Decimal(a.tons)
    shares = {key: None for key in whole}
    for key, tons in taken.items():
        if key in whole:
            continue
        share = tons / tons_by_key[key]
        # กรอกเท่ายอดของแถวพอดี = ทั้งแถว (ไม่ต้องมีสัดส่วนในไฟล์)
        shares[key] = None if share >= 1 else share
    return shares


def _exportDocumentPayerParseTons(raw):
    """ช่องกรอกตัน คืน (ตัน หรือ None ถ้าว่าง / 0, ข้อความ error หรือ None)"""
    raw = (raw or '').replace(',', '').strip()
    if not raw:
        return None, None
    try:
        tons = Decimal(raw).quantize(EXPORT_DOC_PAYER_TON)
    except (InvalidOperation, ValueError):
        return None, '"%s" ไม่ใช่ตัวเลข' % raw
    if tons < 0:
        return None, 'ติดลบ (%s)' % raw
    return (tons if tons > 0 else None), None


def _exportDocumentPayerSave(request, month_start, companies, team_rows):
    """บันทึกเป้าตัน (target-<id บริษัท>-<ลำดับหิน> คู่กับ stone-<ลำดับ>) และนามของแถวทีม
    (row-<ลำดับ> = คีย์แถว · mode-<ลำดับ> = '' / id บริษัท / split · split-<id บริษัท>-<ลำดับ> = ตัน)
    เขียนทับของเดือนนั้นทั้งชุด · ช่องว่าง / 0 = ไม่มี · ช่องของบริษัทที่ไม่ได้เลือก (ไม่ได้ส่งมา) ก็เช่นกัน
    ติดลบ / ไม่ใช่ตัวเลข / แบ่งรวมเกินยอดของแถว = แจ้ง error แล้วไม่บันทึกอะไรเลย คืน True ถ้าบันทึกแล้ว
    """
    company_ids = [c.id for c in companies]
    rows_by_key = {item['key']: item for item in team_rows}
    errors = []

    targets = {}
    for i in range(EXPORT_DOC_PAYER_MAX_STONES):
        stone_field = 'stone-%d' % i
        if stone_field not in request.POST:
            break
        stone = request.POST[stone_field]
        for cid in company_ids:
            tons, error = _exportDocumentPayerParseTons(request.POST.get('target-%d-%d' % (cid, i)))
            if error:
                errors.append('เป้า %s : %s' % (stone or EXPORT_DOC_PAYER_NO_STONE, error))
            elif tons:
                targets[(cid, stone)] = tons

    wanted = {}
    for i in range(EXPORT_DOC_PAYER_MAX_ROWS):
        row_field = 'row-%d' % i
        if row_field not in request.POST:
            break
        item = rows_by_key.get(request.POST[row_field])
        if item is None:
            continue   # แถวที่หายไประหว่างเปิดหน้า (ข้อมูลชั่งเปลี่ยน) : ไม่มีอะไรให้บันทึก
        label = '%s %s %s' % (item['route_label'], item['product_label'], item['team'])
        mode = request.POST.get('mode-%d' % i) or ''
        if mode == EXPORT_DOC_PAYER_SPLIT:
            total = Decimal('0')
            for cid in company_ids:
                tons, error = _exportDocumentPayerParseTons(request.POST.get('split-%d-%d' % (cid, i)))
                if error:
                    errors.append('%s : %s' % (label, error))
                elif tons:
                    wanted[(item['key'], cid)] = tons
                    total += tons
            if total - item['tons'] >= EXPORT_DOC_PAYER_TON:
                errors.append('%s : แบ่งรวม %s ตัน เกินยอดของแถว %s ตัน' % (label, total, item['tons']))
        elif mode:
            # id ติดลบ = นามที่ใส่ตายตัว (EXPORT_DOC_EXTRA_PAYERS) จึงใช้ isdigit() ไม่ได้
            try:
                cid = int(mode)
            except ValueError:
                cid = None
            if cid not in company_ids:
                errors.append('%s : ไม่พบนามที่เลือก' % label)
            else:
                wanted[(item['key'], cid)] = None
    # เป้าคุมการแบ่ง : หินที่เลือกให้นามต้องมีเป้าของนามนั้น และรวมแล้วไม่เกินเป้า (ยังไม่ครบบันทึกได้ ทำต่อทีหลัง)
    names = {c.id: c.name for c in companies}
    chosen = {}
    for (key, cid), tons in wanted.items():
        item = rows_by_key[key]
        chosen[(cid, item['stone'])] = chosen.get((cid, item['stone']), Decimal('0')) + (
            item['tons'] if tons is None else tons)
    for (cid, stone), got in sorted(chosen.items(), key=lambda kv: (kv[0][1], kv[0][0])):
        status = _exportDocumentPayerTargetStatus(targets.get((cid, stone)), got)
        label = '%s %s' % (names[cid], stone or EXPORT_DOC_PAYER_NO_STONE)
        if status == 'no_target':
            errors.append('%s : ยังไม่ได้ตั้งเป้า (เลือกแถวไว้ %s ตัน)' % (label, got))
        elif status == 'over':
            errors.append('%s : เลือก %s ตัน เกินเป้า %s ตัน' % (label, got, targets[(cid, stone)]))
    if errors:
        messages.error(request, 'ยังไม่ได้บันทึก : ' + ' · '.join(errors))
        return False

    with transaction.atomic():
        existing = {(a.company_id, a.stone_type_name): a
                    for a in ExportDocumentPayerAllocation.objects.select_for_update().filter(month=month_start)}
        for (cid, stone), tons in targets.items():
            row = existing.get((cid, stone))
            if row is None:
                ExportDocumentPayerAllocation.objects.create(month=month_start, company_id=cid,
                                                             stone_type_name=stone, tons=tons,
                                                             updated_by=request.user)
            elif row.tons != tons:
                row.tons = tons
                row.updated_by = request.user
                row.save()
        # ลบเฉพาะแถวของเดือนนี้ ทีละ pk
        stale = [row.pk for key, row in existing.items() if key not in targets]
        if stale:
            ExportDocumentPayerAllocation.objects.filter(month=month_start, pk__in=stale).delete()

        existing = {(a.row_key, a.company_id): a
                    for a in ExportDocumentPayerRowAllocation.objects.select_for_update().filter(month=month_start)}
        for (key, cid), tons in wanted.items():
            row = existing.get((key, cid))
            if row is None:
                item = rows_by_key[key]
                ExportDocumentPayerRowAllocation.objects.create(
                    month=month_start, row_key=key, origin=item['origin'], destination=item['destination'],
                    stone_type_name=item['stone'], weight_carried=item['weight_carried'], team=item['team'],
                    company_id=cid, tons=tons, updated_by=request.user)
            elif row.tons != tons:
                row.tons = tons
                row.updated_by = request.user
                row.save()
        stale = [row.pk for key, row in existing.items() if key not in wanted]
        if stale:
            ExportDocumentPayerRowAllocation.objects.filter(month=month_start, pk__in=stale).delete()
    messages.success(request, 'บันทึกการแบ่งนามของเดือนนี้แล้ว')
    return True


def _exportDocumentPayerLoad(selected_month):
    month_start = _exportDocumentMonthStart(selected_month)
    return (list(ExportDocumentPayerAllocation.objects.filter(month=month_start)),
            list(ExportDocumentPayerRowAllocation.objects.filter(month=month_start)))


def _exportDocumentPayerSavedSummary(plan, companies):
    """สรุปที่บันทึกไว้ : ต้นทาง -> ปลายทาง -> หิน -> นามที่รับ (ตันจ่ายค่าบรรทุก) + ส่วนที่ยังไม่มีนาม
    เส้นที่ยังไม่ได้แบ่งเลยไม่อยู่ในตาราง นับรวมไว้ที่ left_routes / left_tons · plan = _exportDocumentPayerPlan"""
    names = {c.id: c.name for c in companies}
    origins = OrderedDict()
    left_routes, left_tons, total = 0, Decimal('0'), Decimal('0')
    for group in plan['groups']:
        stones = OrderedDict()
        for product in group['products']:
            payers = stones.setdefault(product['stone'], {})
            for row in product['rows']:
                if row['mode'] == EXPORT_DOC_PAYER_SPLIT:
                    taken = [(s['company_id'], s['tons']) for s in row['splits'] if s['tons']]
                else:
                    taken = [(int(row['mode']), row['tons'])] if row['mode'] else []
                for payer, tons in taken + ([(None, row['stock'])] if row['stock'] >= EXPORT_DOC_PAYER_TON else []):
                    payers[payer] = payers.get(payer, Decimal('0')) + tons
        given = sum((t for p in stones.values() for k, t in p.items() if k is not None), Decimal('0'))
        if not any(k is not None for p in stones.values() for k in p):
            left_routes += 1
            left_tons += sum((t for p in stones.values() for t in p.values()), Decimal('0'))
            continue
        total += given
        origin, destination = group['id']
        items = [{'label': stone or EXPORT_DOC_PAYER_NO_STONE,
                  'payers': [{'name': names.get(k), 'tons': payers[k]}
                             for k in sorted(payers, key=lambda k: (k is None, names.get(k) or ''))]}
                 for stone, payers in stones.items() if payers]
        origins.setdefault(origin, []).append({'destination': destination, 'stones': items, 'tons': given,
                                               'span': sum(len(x['payers']) for x in items)})
    return {'origins': [{'name': name, 'routes': routes, 'span': sum(r['span'] for r in routes)}
                        for name, routes in origins.items()],
            'tons': total, 'left_routes': left_routes, 'left_tons': left_tons}


@login_required(login_url='login')
def viewExportDocumentPayer(request):
    """หน้าแบ่งนามแบบเดิม (/exportDocument/payer/old/ · หน้าหลักคือแบบการ์ด viewExportDocumentPayerGroup)

    บัญชีแบ่งนามที่จ่าย (issue #137) : เป้าตันต่อชนิดหิน + เลือกนามให้แถวทีมแบบใบปะหน้า + ปุ่มออกไฟล์ทีละนาม"""
    try:
        active = request.session['company_code']
    except KeyError:
        return redirect('logout')
    if not _userHasCompanyTab(request.user, active):
        return _plainText('แท็บบริษัทที่เปิดอยู่ไม่ได้อยู่ในสิทธิ์ของผู้ใช้นี้', status=403)

    month_param = request.POST.get('month') or request.GET.get('month') or ''
    # หน้าแบบเดิมไม่มีช่องเลือกแหล่ง : อ่านด้วยแหล่งที่บันทึกไว้ ยอดถึงตรงกับไฟล์ของนาม
    rows, filters, month_list, source = _exportDocumentPayerSavedScope(request, month_param)
    selected_month = filters['selected_month']
    companies = _exportDocumentPayerCompanies()
    team_rows = _exportDocumentPayerTeamRows(rows) if rows is not None else []

    if request.method == 'POST' and rows is not None:
        month_start = _exportDocumentMonthStart(selected_month)
        _exportDocumentPayerSave(request, month_start, companies, team_rows)
        # เดือนใน URL สร้างจากวันที่ที่แปลงแล้ว ไม่ต่อข้อความที่ผู้ใช้ส่งมาตรง ๆ
        return redirect('%s?month=%s' % (reverse('viewExportDocumentPayerOld'), month_start.strftime('%Y-%m')))

    plan = None
    if rows is not None:
        targets, row_allocs = _exportDocumentPayerLoad(selected_month)
        _exportDocumentPayerOriginCompanies(team_rows)
        plan = _exportDocumentPayerPlan(team_rows, targets, row_allocs, companies)

    context = {
        'export_document_page': 'active',
        active: 'active',
        'month_list': month_list,
        'selected_month': selected_month,
        'tab_sees_all': filters['tab_sees_all'],
        'plan': plan,
        'split_mode': EXPORT_DOC_PAYER_SPLIT,
        'source_note': _exportDocumentSourceNote(filters),
        'payer_source_label': EXPORT_DOC_SOURCE_LABELS[source],
        'trip_count': len(rows) if rows is not None else 0,
    }
    return render(request, 'exportDocument/payerExportDocument.html', context)


# ---------- แบ่งนามแบบการ์ด (หน้าหลัก /exportDocument/payer/) ----------
# Flow : ผู้ใช้กด + เพิ่มการ์ดเอง · การ์ด 1 ใบ = เลือกต้นทาง 1 ต้นทาง แล้วระบบโชว์ทุกปลายทาง ทุกหิน ทุกทีมของต้นทางนั้น
# ผู้ใช้ติ๊กทีมที่จะเอามาคิด แล้วกรอกนาม (ตามตัน / ที่เหลือ / ทั้งหมด) · ระบบแจกทีมเครดิตน้อยก่อน ให้นามตามลำดับบรรทัด
# นาม "ที่เหลือ" ได้ท้ายสุด · แถวที่คร่อมโควตาตัดแบ่ง 2 นาม
# ต้นทางเดียวกันเพิ่มได้หลายการ์ด (เช่น แยกตามท่า) แต่ทีมหนึ่งอยู่ได้การ์ดเดียว · ทีมที่ไม่อยู่การ์ดไหน = ค้าง
# ผลบันทึกลงตารางแบ่งนามชุดเดิม (เป้า + นามของแถวทีม) จึงออกไฟล์ทีละนาม / แยกเครดิต จากหน้าแบ่งนามเดิมได้ทันที
EXPORT_DOC_PAYER_SOURCE_CELL = 'H3'   # ช่องว่างแถวหัวฟอร์มของชีตบันทึกรายเที่ยว (ถัดจากนามที่จ่าย F3)
EXPORT_DOC_GROUP_LINES = 8   # บรรทัดนามสูงสุดต่อการ์ด (หน้าเว็บโชว์เท่าที่ใช้ + ปุ่มเพิ่ม/ลบ)
EXPORT_DOC_GROUP_MAX_CARDS = 60
EXPORT_DOC_GROUP_KIND_TONS = 'tons'
EXPORT_DOC_GROUP_KIND_ALL = 'all'
EXPORT_DOC_GROUP_KIND_REST = 'rest'
EXPORT_DOC_GROUP_KINDS = (
    (EXPORT_DOC_GROUP_KIND_TONS, 'ตามตัน'),
    (EXPORT_DOC_GROUP_KIND_ALL, 'ทั้งหมด'),
    (EXPORT_DOC_GROUP_KIND_REST, 'ที่เหลือ'),
)
# ตันที่แสดงและใช้แบ่งนาม : ตัวแรก = ค่าเริ่มต้น (นน.จ่ายค่าบรรทุก = ค่าที่น้อยกว่าของแต่ละเที่ยว ตรงกับไฟล์ Excel)
EXPORT_DOC_GROUP_BASES = (
    ('pay', 'นน.น้อยสุด (ต้นทาง/ปลายทาง)'),
    ('origin', 'นน.ต้นทาง'),
    ('dest', 'นน.ปลายทาง'),
)
EXPORT_DOC_GROUP_BASIS_FIELD = {'origin': 'origin_weight', 'dest': 'dest_weight', 'pay': 'pay_weight'}


def _exportDocumentPayerNewWeights():
    return {basis: Decimal('0') for basis in EXPORT_DOC_GROUP_BASIS_FIELD}


def _exportDocumentPayerAddWeights(target, weights):
    for basis, tons in weights.items():
        target[basis] += tons


def _exportDocumentPayerOrigins(rows, team_rows, basis):
    """ต้นทาง -> ปลายทาง -> สินค้า หิน(ช่วงน้ำหนัก) -> ทีม แบบชีตสรุปหน้าเหมือง · 1 ทีม = 1 แถวทีมจริง
    ตันตาม basis (ต้นทาง / ปลายทาง / จ่ายค่าบรรทุก) · ทีมในสินค้าเรียงเครดิตน้อยก่อน
    weights = น้ำหนักรวมครบทั้ง 3 แบบ ไว้โชว์ในตารางการ์ด (ตันที่ใช้แบ่งนาม = weights[basis])
    ทีมมี index ลำดับในต้นทาง ใช้เป็นชื่อช่องติ๊ก use-<การ์ด>-<index> · o['teams'] = ทีมทั้งหมดของต้นทาง"""
    row_weights = {}
    for r in rows:
        key = _exportDocumentPayerRowKey(_exportDocumentPayerRowFields(r))
        weights = row_weights.setdefault(key, _exportDocumentPayerNewWeights())
        for name, field in EXPORT_DOC_GROUP_BASIS_FIELD.items():
            if r.get(field) is not None:
                weights[name] += Decimal(str(r[field]))
    origins = OrderedDict()
    for item in sorted(team_rows, key=lambda i: (i['origin'], i['destination'], i['stone'], i['weight_carried'])):
        o = origins.get(item['origin'])
        if o is None:
            o = origins[item['origin']] = {'name': item['origin'], 'tons': Decimal('0'), 'trips': 0,
                                           'routes': OrderedDict(), 'teams': []}
        route = o['routes'].get(item['destination'])
        if route is None:
            route = o['routes'][item['destination']] = {
                'destination': item['destination'], 'label': item['route_label'],
                'tons': Decimal('0'), 'trips': 0, 'weights': _exportDocumentPayerNewWeights(),
                'products': OrderedDict()}
        pkey = (item['stone'], item['weight_carried'])
        product = route['products'].get(pkey)
        if product is None:
            product = route['products'][pkey] = {
                'stone': item['stone'], 'label': item['product_label'] or EXPORT_DOC_PAYER_NO_STONE,
                'tons': Decimal('0'), 'trips': 0, 'weights': _exportDocumentPayerNewWeights(), 'teams': []}
        weights = row_weights.get(item['key']) or _exportDocumentPayerNewWeights()
        row = dict(item, basis_tons=weights[basis])
        team = {'team': item['team'], 'credit': item['credit'], 'credit_label': item['credit_label'],
                'tons': row['basis_tons'], 'trips': row['trips'], 'weights': weights, 'rows': [row]}
        product['teams'].append(team)
        for target in (product, route, o):
            target['tons'] += row['basis_tons']
            target['trips'] += row['trips']
        for target in (product, route):
            _exportDocumentPayerAddWeights(target['weights'], weights)
    for o in origins.values():
        o['routes'] = list(o['routes'].values())
        index = 0
        for route in o['routes']:
            route['products'] = list(route['products'].values())
            for product in route['products']:
                product['teams'].sort(key=lambda t: (_exportDocumentCreditSort(t['credit']), t['team']))
                for team in product['teams']:
                    team['index'] = index
                    team['destination'] = route['destination']
                    team['stone'] = product['stone']
                    team['product_label'] = product['label']
                    o['teams'].append(team)
                    index += 1
    return origins


def _exportDocumentPayerSlot(destination, stone):
    """ช่องเส้นทาง × หิน ของบรรทัดนาม ในการ์ดที่เห็นหลายเส้นทาง · การ์ดเส้นเดียวใช้ชื่อหินเฉย ๆ"""
    return '%s||%s' % (destination, stone)


def _exportDocumentPayerSlotMatch(slots, destination, stone):
    """ทีมของเส้น / หินนี้อยู่ในช่องที่บรรทัดนามเลือกไหม (ชื่อหินเฉย ๆ = หินนั้นทุกเส้น)"""
    return stone in slots or _exportDocumentPayerSlot(destination, stone) in slots


def _exportDocumentPayerLineSlots(card, names):
    """ช่องที่ติ๊กของแต่ละบรรทัดไว้โชว์ (line['slots'] / ['slots_json']) · names {ช่องในการ์ดนี้: หิน}
    บรรทัดที่เก็บเป็นชื่อหินเฉย ๆ (บันทึกก่อนเลือกเส้นทางได้) แตกเป็นรายเส้นตามทีมที่ติ๊ก"""
    got = {}   # (บรรทัด, ช่อง) -> ตันของทีมที่ติ๊ก / แบ่งไว้
    for route in card['routes']:
        for product in route['products']:
            for team in product['teams']:
                parts = dict(team['splits'])
                if team['pin'] is not None:
                    parts[team['pin']] = team['tons'] - sum(parts.values(), Decimal('0'))
                for i, tons in parts.items():
                    got[(i, product['slot'])] = got.get((i, product['slot']), Decimal('0')) + tons
    for i, line in enumerate(card['lines']):
        slots, tons = [], {}
        for key in line['stones']:
            value = line['stone_tons'].get(key)
            mine = [key] if key in names else [s for s, stone in names.items() if stone == key]
            if len(mine) > 1 and value != EXPORT_DOC_GROUP_KIND_REST:
                mine = [s for s in mine if got.get((i, s))] or mine
            for s in mine:
                slots.append(s)
                if value and (len(mine) == 1 or value == EXPORT_DOC_GROUP_KIND_REST):
                    tons[s] = value
                elif value and got.get((i, s)):
                    tons[s] = str(got[(i, s)])
        line['slots'] = slots
        line['slots_json'] = json.dumps(tons, ensure_ascii=False)


def _exportDocumentPayerLineOverlap(a, b):
    """หินของ 2 บรรทัดทับกันไหม · ว่าง = ทุกหิน (ทับทุกบรรทัด)"""
    return not a['stones'] or not b['stones'] or bool(set(a['stones']) & set(b['stones']))


def _exportDocumentPayerLineSameStones(a, b):
    """หินชนกันตรง ๆ : ทั้งคู่ไม่เลือกหิน หรือเลือกหินซ้ำกัน
    (บรรทัดไม่เลือกหินคู่กับบรรทัดเลือกหิน ไม่นับ : บรรทัดเลือกหินแจกก่อน อีกบรรทัดได้ส่วนที่เหลือ)"""
    if not a['stones'] and not b['stones']:
        return True
    return bool(set(a['stones']) & set(b['stones']))


def _exportDocumentPayerGroupLines(post, index, company_ids):
    """ช่องกรอกนามของการ์ดที่ index : payer-<n>-<i> / stone-<n>-<i> (ติ๊กได้หลายหิน · ไม่ติ๊ก = ทุกหิน)
    / kind-<n>-<i> / tons-<n>-<i>
    คืน (lines [{'payer', 'stones', 'kind', 'tons', 'raw_payer', 'raw_tons'}] ครบทุกช่องไว้แสดงกลับ, errors)
    บรรทัดที่หินทับกัน : นามซ้ำไม่ได้ · "ทั้งหมด" อยู่คู่บรรทัดอื่นไม่ได้ · "ที่เหลือ" ได้บรรทัดเดียว"""
    lines, errors = [], []
    getlist = getattr(post, 'getlist', None)
    for i in range(EXPORT_DOC_GROUP_LINES):
        raw_payer = (post.get('payer-%d-%d' % (index, i)) or '').strip()
        name = 'stone-%d-%d' % (index, i)
        stones = [s for s in (getlist(name) if getlist else []) if s]
        kind = post.get('kind-%d-%d' % (index, i)) or EXPORT_DOC_GROUP_KIND_TONS
        raw_tons = post.get('tons-%d-%d' % (index, i)) or ''
        # ตันรายหินที่กรอกในบรรทัด (JSON {หิน: ตัน | 'rest' = รับที่เหลือ}) : ไว้แสดงกลับ/บันทึกเท่านั้น
        # ตันที่ใช้แบ่งจริงคือทีมที่ติ๊ก (pin) + ช่องตันรวมของบรรทัด
        try:
            stone_tons = json.loads(post.get('stons-%d-%d' % (index, i)) or '{}')
        except ValueError:
            stone_tons = {}
        if not isinstance(stone_tons, dict):
            stone_tons = {}
        stone_tons = {str(k): str(v) for k, v in stone_tons.items() if k in stones and str(v).strip()}
        line = {'payer': None, 'stones': stones, 'kind': kind, 'tons': None,
                'raw_payer': raw_payer, 'raw_tons': raw_tons, 'stone_tons': stone_tons,
                'stone_tons_json': json.dumps(stone_tons, ensure_ascii=False)}
        lines.append(line)
        if not raw_payer:
            continue
        try:
            payer = int(raw_payer)
        except ValueError:
            payer = None
        if payer not in company_ids:
            errors.append('ไม่พบนามที่เลือก')
            continue
        line['payer'] = payer
        if kind == EXPORT_DOC_GROUP_KIND_TONS:
            tons, error = _exportDocumentPayerParseTons(raw_tons)
            if error:
                errors.append('ตัน %s' % error)
            elif not tons:
                errors.append('ยังไม่ได้กรอกตัน หรือกด "ที่เหลือ"')
            line['tons'] = tons
        elif kind not in (EXPORT_DOC_GROUP_KIND_ALL, EXPORT_DOC_GROUP_KIND_REST):
            errors.append('ไม่รู้จักแบบที่เลือก')
    used = [(i, l) for i, l in enumerate(lines, 1) if l['payer'] is not None]
    for x, (i, a) in enumerate(used):
        for j, b in used[x + 1:]:
            if a['payer'] == b['payer']:
                if _exportDocumentPayerLineOverlap(a, b):
                    errors.append('บรรทัด %d กับ %d เป็นนามเดียวกันและหินทับกัน' % (i, j))
            elif any(ln['kind'] == EXPORT_DOC_GROUP_KIND_ALL and (not ln['stones'] or _exportDocumentPayerLineSameStones(a, b))
                     for ln in (a, b)):
                errors.append('บรรทัด %d กับ %d : "ทั้งหมด" ใช้ได้กับนามเดียวของหินนั้น' % (i, j))
            elif a['kind'] == b['kind'] == EXPORT_DOC_GROUP_KIND_REST and _exportDocumentPayerLineSameStones(a, b):
                errors.append('บรรทัด %d กับ %d : "ที่เหลือ" ของหินเดียวกันใส่ได้นามเดียว' % (i, j))
    return lines, errors


def _exportDocumentPayerGroupSplits(raw):
    """ทีมที่แบ่งหลายนาม (splits-<การ์ด>) : JSON {index ทีม: {บรรทัด: ตัน}} · ค่าที่อ่านไม่ออก / 0 ตัดทิ้ง"""
    try:
        data = json.loads(raw or '{}')
    except ValueError:
        return {}
    out = {}
    for team, parts in (data.items() if isinstance(data, dict) else ()):
        for line, value in (parts.items() if isinstance(parts, dict) else ()):
            tons, error = _exportDocumentPayerParseTons(str(value))
            try:
                team_index, line_index = int(team), int(line)
            except ValueError:
                continue
            if tons and not error and tons.is_finite() and 0 <= line_index < EXPORT_DOC_GROUP_LINES:
                out.setdefault(team_index, {})[line_index] = tons
    return out


def _exportDocumentPayerGroupAllocate(group, lines, pins=None, splits=None):
    """แจกแถวทีม (เรียงเครดิตน้อยก่อนแล้ว) ให้นาม · บรรทัดที่เลือกหิน แจกเฉพาะแถวของหินที่เลือก
    ลำดับ : ตามตัน (ระบุหิน) -> ตามตัน (ทุกหิน) -> ทั้งหมด / ที่เหลือ (ระบุหิน) -> ทั้งหมด / ที่เหลือ (ทุกหิน)
    แต่ละกลุ่มตามลำดับบรรทัดที่กรอก · แถวที่คร่อมโควตาถูกตัดแบ่ง
    pins {id(row): ลำดับบรรทัด} = ทีมที่ผู้ใช้ระบุนามเอง : ได้ทั้งแถวก่อนใคร และนับเข้าตันของบรรทัดนั้น
    splits {id(row): {ลำดับบรรทัด: ตัน}} = ทีมที่แบ่งหลายนาม : แต่ละนามได้ตันที่กรอกพอดี ส่วนที่เหลือของทีมไปที่ pin
    (ไม่มี pin = แจกต่อตามลำดับปกติ แต่ไม่ย้อนให้นามที่กรอกตันไว้แล้ว)
    คืน (pieces [(row, payer, ตันตาม basis)], ตันที่ไม่มีใครรับ, ตันที่กรอกเกินยอดที่เอามาคิด)"""
    rows = group['rows']
    used = [l for l in lines if l['payer'] is not None]
    fixed = [l for l in used if l['kind'] == EXPORT_DOC_GROUP_KIND_TONS]
    open_ = [l for l in used if l['kind'] != EXPORT_DOC_GROUP_KIND_TONS]
    order = ([l for l in fixed if l.get('stones')] + [l for l in fixed if not l.get('stones')]
             + [l for l in open_ if l.get('stones')] + [l for l in open_ if not l.get('stones')])
    left = [r['basis_tons'] for r in rows]
    done = [False] * len(rows)
    pieces = []
    short = Decimal('0')
    pinned_tons = {}
    for i, r in enumerate(rows):
        row_splits = (splits or {}).get(id(r)) or {}
        for k, tons in sorted(row_splits.items()):
            pieces.append((r, lines[k]['payer'], tons))
            pinned_tons[k] = pinned_tons.get(k, Decimal('0')) + tons
            left[i] -= tons
        if row_splits and left[i] < EXPORT_DOC_PAYER_TON:
            left[i] = Decimal('0')
            done[i] = True
            continue
        k = (pins or {}).get(id(r))
        if k is None or lines[k]['payer'] is None:
            continue
        pieces.append((r, lines[k]['payer'], max(left[i], Decimal('0'))))
        pinned_tons[k] = pinned_tons.get(k, Decimal('0')) + max(left[i], Decimal('0'))
        left[i] = Decimal('0')
        done[i] = True
    for line in order:
        stones = set(line.get('stones') or ())
        need = None
        k = next(x for x, l in enumerate(lines) if l is line)
        if line['kind'] == EXPORT_DOC_GROUP_KIND_TONS:
            need = max(line['tons'] - pinned_tons.get(k, Decimal('0')), Decimal('0'))
        for i, r in enumerate(rows):
            if need is not None and need < EXPORT_DOC_PAYER_TON:
                break
            if done[i] or (stones and not _exportDocumentPayerSlotMatch(stones, r.get('destination'), r.get('stone'))) \
                    or k in ((splits or {}).get(id(r)) or {}):
                continue
            if left[i] <= 0:
                # แถวที่ไม่มีน้ำหนักฝั่งนี้เลย : ให้ทั้งแถวกับนามที่กำลังแจกอยู่
                pieces.append((r, line['payer'], Decimal('0')))
                done[i] = True
                continue
            take = left[i] if need is None else min(left[i], need)
            pieces.append((r, line['payer'], take))
            left[i] -= take
            if need is not None:
                need -= take
            if left[i] < EXPORT_DOC_PAYER_TON:
                done[i] = True
        if need is not None and need >= EXPORT_DOC_PAYER_TON:
            short += need
    unassigned = sum((left[i] for i in range(len(rows)) if not done[i]), Decimal('0'))
    return pieces, unassigned, short


def _exportDocumentPayerCardPieces(pieces, names, allocations, summary):
    """pieces ของการ์ด -> นามของแถวทีม (allocations : คีย์แถว -> [(นาม, ตันจ่ายค่าบรรทุก | None ทั้งแถว)])
    + สรุปนาม × เครดิต · คืนรายการไว้โชว์ในตารางผลของการ์ด"""
    by_row = OrderedDict()
    for row, payer, take in pieces:
        by_row.setdefault(row['key'], (row, []))[1].append((payer, take))
    shown = []
    for key, (row, parts) in by_row.items():
        given = sum((t for _p, t in parts), Decimal('0'))
        whole = len(parts) == 1 and (row['basis_tons'] <= 0 or row['basis_tons'] - given < EXPORT_DOC_PAYER_TON)
        full = row['basis_tons'] - given < EXPORT_DOC_PAYER_TON
        alloc = []
        for n, (payer, take) in enumerate(parts, 1):
            if whole:
                pay, share = None, Decimal('1')
            else:
                share = (take / row['basis_tons']) if row['basis_tons'] > 0 else Decimal('0')
                pay = (row['tons'] * share).quantize(EXPORT_DOC_PAYER_TON)
                if full and n == len(parts):
                    # แบ่งครบทั้งแถว : นามสุดท้ายรับเศษปัด ไม่งั้นรวมเกินแถว 0.001 แล้วออกไฟล์ไม่ได้
                    pay = row['tons'] - sum((x for _p, x in alloc), Decimal('0'))
            alloc.append((payer, pay))
            s = summary.setdefault((payer, row.get('credit')),
                                   {'tons': Decimal('0'), 'pay': Decimal('0'), 'trips': Decimal('0')})
            s['tons'] += row['basis_tons'] if whole else take
            s['pay'] += row['tons'] if pay is None else pay
            s['trips'] += row['trips'] * share
        allocations[key] = alloc
        shown.append({'row': row, 'whole': whole,
                      'parts': [{'name': names[p], 'tons': t} for p, t in parts]})
    return shown


def _exportDocumentPayerScopeTeams(origins, origin, dest, stone):
    """ทีมของต้นทางที่อยู่ในขอบเขตการ์ด : ปลายทางว่าง = ทุกเส้น · หินว่าง = ทุกหิน"""
    if not origin or origin not in origins:
        return []
    return [t for t in origins[origin]['teams']
            if (not dest or t['destination'] == dest) and (not stone or t['stone'] == stone)]


def _exportDocumentPayerScopeStones(origins, origin, dest):
    """หินที่มีในต้นทาง (เส้นนั้น ถ้าระบุปลายทาง) ตามลำดับที่เจอ ไว้ให้เลือกกรองหินของการ์ด"""
    stones = []
    for t in _exportDocumentPayerScopeTeams(origins, origin, dest, ''):
        if t['stone'] not in stones:
            stones.append(t['stone'])
    return sorted(stones)


def _exportDocumentPayerReadScope(post, n, origins, company_ids, origin, dest, stone):
    """นาม + ทีมที่ติ๊ก / แบ่ง ของการ์ดที่ n ในฟอร์ม เฉพาะขอบเขต (ต้นทาง, ปลายทาง, หิน) ที่ระบุ"""
    lines, line_errors = _exportDocumentPayerGroupLines(post, n, company_ids)
    ticked = set()
    pins = {}
    for team in _exportDocumentPayerScopeTeams(origins, origin, dest, stone):
        ticked.add(team['index'])
        try:
            pin = int(post.get('pin-%d-%d' % (n, team['index'])) or '')
        except ValueError:
            continue
        if 0 <= pin < EXPORT_DOC_GROUP_LINES:
            pins[team['index']] = pin
    splits = {t: v for t, v in _exportDocumentPayerGroupSplits(post.get('splits-%d' % n)).items() if t in ticked}
    return {'lines': lines, 'line_errors': line_errors, 'ticked': ticked, 'pins': pins, 'splits': splits}


def _exportDocumentPayerCardData(card, origins):
    """การ์ด 1 ใบ -> dict ที่เก็บได้ (ตัดบรรทัดนามว่าง · ทีมเก็บเป็นชื่อ) รูปแบบเดียวกับ ExportDocumentPayerCardSet"""
    new_index, lines = {}, []
    for i, line in enumerate(card['lines']):
        if line['raw_payer']:
            new_index[i] = len(lines)
            lines.append({'payer': line['raw_payer'], 'kind': line['kind'], 'tons': line['raw_tons'],
                          'stones': list(line['stones']), 'stone_tons': dict(line.get('stone_tons') or {})})
    pins, splits = [], []
    for t in _exportDocumentPayerScopeTeams(origins, card['origin'], card['dest'], card['stone']):
        name = [t['destination'], t['product_label'], t['team']]
        parts = card['splits'].get(t['index']) or {}
        pin = card['pins'].get(t['index'])
        if pin in new_index and pin not in parts:
            pins.append(name + [new_index[pin]])
        splits += [name + [new_index[k], str(tons)] for k, tons in sorted(parts.items()) if k in new_index]
    return {'origin': card['origin'], 'dest': card['dest'], 'stone': card['stone'],
            'lines': lines, 'pins': pins, 'splits': splits}


def _exportDocumentPayerRowOrder(r):
    """ลำดับแจกแถวทีมให้นาม : เครดิตน้อยก่อน"""
    return (_exportDocumentCreditSort(r['credit']), r['destination'], r['stone'], r['team'], r['weight_carried'])


def _exportDocumentPayerCardPicks(view, origins, scope):
    """นามที่กรอกในตัวกรองนี้ -> ทีมไหนเป็นของนามไหน {(ต้นทาง, index ทีม): {นาม: ตัน | None = ทั้งทีม}}"""
    lines = [dict(l, tons=l['tons'] or Decimal('0')) for l in view['lines']]
    rows, team_of, pins, splits = [], {}, {}, {}
    for t in _exportDocumentPayerScopeTeams(origins, *scope):
        row = t['rows'][0]
        rows.append(row)
        team_of[id(row)] = t['index']
        parts = {k: v for k, v in (view['splits'].get(t['index']) or {}).items() if lines[k]['payer'] is not None}
        pin = view['pins'].get(t['index'])
        if parts:
            splits[id(row)] = parts
        if pin is not None and pin not in parts:
            pins[id(row)] = pin
    rows.sort(key=_exportDocumentPayerRowOrder)
    picks = OrderedDict()
    basis = {}
    for row, payer, take in _exportDocumentPayerGroupAllocate({'rows': rows}, lines, pins, splits)[0]:
        key = (scope[0], team_of[id(row)])
        basis[key] = row['basis_tons']
        parts = picks.setdefault(key, OrderedDict())
        parts[payer] = parts.get(payer, Decimal('0')) + take
    for key, parts in picks.items():
        if len(parts) == 1 and abs(basis[key] - sum(parts.values())) < EXPORT_DOC_PAYER_TON:
            picks[key] = {payer: None for payer in parts}
    return picks


def _exportDocumentPayerPicksCard(picks, origins, scope, companies):
    """ทีมที่เลือกนามไว้แล้ว เฉพาะที่อยู่ในตัวกรอง scope -> ข้อมูลการ์ด (บรรทัดนาม + ติ๊ก + ตันรายหิน) ให้แก้ต่อได้
    คืน (ข้อมูลการ์ด, ทีมนอกตัวกรอง) · นามเกินจำนวนบรรทัดที่มี ทีมของนามนั้นค้างอยู่ในส่วนหลัง"""
    teams = {(scope[0], t['index']): t for t in _exportDocumentPayerScopeTeams(origins, *scope)}
    payers = [c.id for c in companies if any(c.id in parts for key, parts in picks.items() if key in teams)]
    payers = payers[:EXPORT_DOC_GROUP_LINES]
    stone_tons = [OrderedDict() for _p in payers]
    pins, splits, rest = [], [], OrderedDict()
    for key, parts in picks.items():
        if key not in teams or not set(parts) <= set(payers):
            rest[key] = parts
            continue
        t = teams[key]
        name = [t['destination'], t['product_label'], t['team']]
        for payer, tons in parts.items():
            line = payers.index(payer)
            if tons is None:
                pins.append(name + [line])
            else:
                splits.append(name + [line, str(tons)])
            got = stone_tons[line]
            slot = t['stone'] if scope[1] else _exportDocumentPayerSlot(t['destination'], t['stone'])
            got[slot] = got.get(slot, Decimal('0')) + (t['tons'] if tons is None else tons)
    lines = []
    for payer, got in zip(payers, stone_tons):
        by_stone = '' not in got   # ทีมที่ไม่มีชื่อหิน เลือกเป็นรายหินไม่ได้ บรรทัดนั้นจึงเป็น "ทุกหิน"
        lines.append({'payer': str(payer), 'kind': EXPORT_DOC_GROUP_KIND_TONS,
                      'tons': str(sum(got.values(), Decimal('0')).quantize(EXPORT_DOC_PAYER_TON)),
                      'stones': list(got) if by_stone else [],
                      'stone_tons': {k: str(v.quantize(EXPORT_DOC_PAYER_TON)) for k, v in got.items()} if by_stone else {}})
    return {'origin': scope[0], 'dest': scope[1], 'stone': scope[2], 'lines': lines, 'pins': pins, 'splits': splits}, rest


def _exportDocumentPayerPicksDump(picks, origins):
    """picks -> [[ต้นทาง, ปลายทาง, สินค้า, ทีม, {นาม: ตัน | null}]] (เก็บเป็นชื่อ ข้อมูลเดือนเปลี่ยนแล้วไม่เพี้ยน)"""
    out = []
    for (origin, index), parts in picks.items():
        t = origins[origin]['teams'][index]
        out.append([origin, t['destination'], t['product_label'], t['team'],
                    {str(p): None if tons is None else str(tons) for p, tons in parts.items()}])
    return out


def _exportDocumentPayerPicksLoad(raw, origins, company_ids):
    """picks-<n> ในฟอร์ม (JSON) -> picks · ทีมที่ไม่มีแล้ว / รูปแบบเพี้ยน = ตัดทิ้ง"""
    try:
        data = json.loads(raw or '[]')
    except ValueError:
        return OrderedDict()
    index = {(name, t['destination'], t['product_label'], t['team']): t['index']
             for name, o in origins.items() for t in o['teams']}
    picks = OrderedDict()
    for item in data if isinstance(data, list) else []:
        if not (isinstance(item, list) and len(item) == 5 and all(isinstance(x, str) for x in item[:4])
                and isinstance(item[4], dict) and tuple(item[:4]) in index):
            continue
        parts = OrderedDict()
        for payer, value in item[4].items():
            tons, error = (None, None) if value is None else _exportDocumentPayerParseTons(str(value))
            try:
                payer = int(payer)
            except ValueError:
                continue
            if payer in company_ids and not error and (value is None or tons):
                parts[payer] = tons
        if parts:
            picks[(item[0], index[tuple(item[:4])])] = parts
    return picks


def _exportDocumentPayerCards(post, origins, companies, action):
    """อ่านการ์ดทั้งหมดจากฟอร์ม (cards = จำนวน · card-<n>-origin · card-<n>-dest · card-<n>-prev(dest)
    · pin-<n>-<ทีม> · ช่องนาม)
    การ์ด = 1 เส้นทาง (ต้นทาง -> ปลายทาง) : แต่ละเส้นแบ่งนามของตัวเอง · ปลายทางว่าง = ทุกเส้นทางของต้นทางนั้น
    1 เส้นทางใช้ได้การ์ดเดียว (การ์ดทุกเส้นทางกินทุกเส้นของต้นทางนั้น) · pin = ติ๊กทีมให้นามบรรทัดนั้นรับทั้งทีม
    splits-<n> = ทีมที่แบ่งหลายนาม (ดู _exportDocumentPayerGroupSplits) : pin ของทีมนั้น = รับส่วนที่เหลือของทีม
    action : add = เพิ่มการ์ดเปล่าท้ายสุด · addroute-<ต้นทาง>-<เส้น> = เพิ่มการ์ดของเส้นนั้น (ลำดับใน origins)
    (ต้นทางนั้นมีการ์ดแล้ว = เปลี่ยนตัวกรองของการ์ดนั้นไปเส้นนี้ ไม่เพิ่มการ์ด)
    · remove-<n> = ลบการ์ด n · อื่น ๆ = คำนวณ
    ปลายทาง/หินของการ์ดเป็นแค่ตัวกรอง : นามที่เลือกเป็นของทีม เปลี่ยนตัวกรองแล้วเห็นเฉพาะทีมในตัวกรองนั้น
    กลับมา "ทุกเส้นทาง" เห็นครบ · ทีมนอกตัวกรองเก็บใน picks-<n> ยังนับตอนคำนวณ / บันทึก
    การ์ดถูกเรียงเลขใหม่ทุกครั้งที่ส่งฟอร์ม
    คืน plan {'cards', 'errors', 'allocations', 'payers', 'overview'} · ไม่เขียน db"""
    names = {c.id: c.name for c in companies}
    company_ids = set(names)
    try:
        count = max(0, min(int(post.get('cards') or 0), EXPORT_DOC_GROUP_MAX_CARDS))
    except ValueError:
        count = 0
    remove = None
    if action and action.startswith('remove-'):
        try:
            remove = int(action[len('remove-'):])
        except ValueError:
            remove = None
    new_card = None
    if action == 'add':
        new_card = ('', '', '')
    elif action and action.startswith('addroute-'):
        # addroute-<ต้นทาง>-<เส้น>[-<หิน>] : ลำดับใน origins / routes ของต้นทาง / หินของเส้น
        try:
            parts = [int(x) for x in action[len('addroute-'):].split('-')]
            o = list(origins.values())[parts[0]]
            route = o['routes'][parts[1]]
            new_card = (o['name'], route['destination'],
                        _exportDocumentPayerScopeStones(origins, o['name'], route['destination'])[parts[2]]
                        if len(parts) > 2 else '')
        except (ValueError, IndexError):
            new_card = None
    cards = []
    for n in range(count):
        if n == remove:
            continue
        origin = post.get('card-%d-origin' % n) or ''
        if origin not in origins:
            origin = ''
        dests = [r['destination'] for r in origins[origin]['routes']] if origin else []
        dest = post.get('card-%d-dest' % n) or ''
        prev = post.get('card-%d-prev' % n) or ''
        if dest not in dests:
            dest = ''
        if origin and origin != prev and len(dests) == 1:
            dest = dests[0]   # ต้นทางที่มีเส้นเดียว เลือกเส้นให้เลย
        stones = _exportDocumentPayerScopeStones(origins, origin, dest)
        stone = post.get('card-%d-stone' % n) or ''
        if stone not in stones:
            stone = ''
        if origin and new_card and new_card[0] == origin:   # ต้นทางนี้มีการ์ดแล้ว : เปิดเส้นนั้นในการ์ดเดิม
            _o, dest, stone = new_card
            stones = _exportDocumentPayerScopeStones(origins, origin, dest)
            new_card = None
        scope = (origin, dest, stone)
        before = (prev, post.get('card-%d-prevdest' % n) or '', post.get('card-%d-prevstone' % n) or '')
        picks = _exportDocumentPayerPicksLoad(post.get('picks-%d' % n), origins, company_ids)
        source, at = post, n
        if scope != before:
            if prev in origins:
                view = _exportDocumentPayerReadScope(post, n, origins, company_ids, *before)
                picks.update(_exportDocumentPayerCardPicks(view, origins, before))
            data, picks = _exportDocumentPayerPicksCard(picks, origins, scope, companies)
            source, at = _exportDocumentPayerCardSetPost({'cards': [data]}, origins), 0
        cards.append(dict(_exportDocumentPayerReadScope(source, at, origins, company_ids, *scope),
                          origin=origin, dest=dest, dests=dests, stone=stone, stone_options=stones, picks=picks))
    if new_card and len(cards) < EXPORT_DOC_GROUP_MAX_CARDS:
        origin, dest, stone = new_card
        cards.append({'origin': origin, 'dest': dest,
                      'dests': [r['destination'] for r in origins[origin]['routes']] if origin else [],
                      'stone': stone, 'stone_options': _exportDocumentPayerScopeStones(origins, origin, dest),
                      'lines': _exportDocumentPayerGroupLines({}, 0, company_ids)[0], 'line_errors': [],
                      'ticked': {t['index'] for t in _exportDocumentPayerScopeTeams(origins, origin, dest, stone)},
                      'pins': {}, 'splits': {}, 'picks': OrderedDict()})

    # ทีมนอกตัวกรองที่เลือกนามไว้แล้ว : เป็นของการ์ดแรกที่เลือก
    picked = {}
    for number, card in enumerate(cards, 1):
        card['number'] = number
        card['picks'] = OrderedDict((k, v) for k, v in card['picks'].items() if k not in picked)
        picked.update({k: card for k in card['picks']})
        card['data'] = dict(_exportDocumentPayerCardData(card, origins),
                            picks=_exportDocumentPayerPicksDump(card['picks'], origins))
        card['picks_json'] = json.dumps(card['data']['picks'], ensure_ascii=False)
        here = [origins[o]['teams'][i] for o, i in card['picks'] if o == card['origin']]
        card['picked_dests'] = {t['destination'] for t in here}
        card['picked_stones'] = {t['stone'] for t in here if card['dest'] in ('', t['destination'])}

    # เส้นทาง × หิน หนึ่ง ๆ อยู่ได้การ์ดเดียว : การ์ดที่ทับของการ์ดก่อนหน้า (เส้นเดียวกัน / หินเดียวกัน
    # / การ์ดทุกเส้นทาง / ทุกหิน ที่คลุมกัน) ไม่เอาทีมมาคิด
    owner = {}
    first_card = {}
    errors = []
    for card in cards:
        number = card['number']
        card['cover'] = {(t['destination'], t['stone'])
                         for t in _exportDocumentPayerScopeTeams(origins, card['origin'], card['dest'], card['stone'])}
        hits = [first_card[(card['origin'],) + k] for k in card['cover'] if (card['origin'],) + k in first_card]
        card['dup_of'] = min(hits) if hits else None
        if card['dup_of']:
            card['ticked'] = set()
            card['pins'] = {}
            card['splits'] = {}
        else:
            for k in card['cover']:
                first_card[(card['origin'],) + k] = number
        for index in card['ticked']:
            owner.setdefault((card['origin'], index), []).append(number)

    allocations, summary = {}, {}
    for card in cards:
        card['index'] = card['number'] - 1
        card['errors'] = list(card['line_errors'])
        card['splits_json'] = json.dumps({t: {k: str(v) for k, v in parts.items()}
                                          for t, parts in card['splits'].items()})
        card['routes'] = []
        card['used_tons'] = Decimal('0')
        card['used_trips'] = 0
        card['used_weights'] = _exportDocumentPayerNewWeights()
        card['scope_trips'] = 0   # ทุกทีมในตัวกรองนี้ รวมทีมที่การ์ดอื่นรับไปแล้ว (แถวรวมท้ายตาราง)
        card['scope_weights'] = _exportDocumentPayerNewWeights()
        card['elsewhere'] = []
        card['pieces'] = []
        card['unassigned'] = card['short'] = Decimal('0')
        card['slot_groups'] = []
        if not card['origin']:
            continue
        rows = []
        row_pins = {}
        row_splits = {}
        pinned_tons = {}
        slot_stone = OrderedDict()   # ช่องให้เลือกในบรรทัดนาม -> หิน (การ์ดเส้นเดียว ช่อง = หิน · หลายเส้น = เส้น × หิน)
        for route in origins[card['origin']]['routes']:
            if card['dest'] and route['destination'] != card['dest']:
                continue
            if card['stone'] and not any(p['stone'] == card['stone'] for p in route['products']):
                continue
            products = []
            slot_total = {}          # ช่องของเส้นนี้ -> ตันทั้งหมดที่การ์ดนี้แบ่งได้
            for product in route['products']:
                if card['stone'] and product['stone'] != card['stone']:
                    continue
                slot = product['stone'] if card['dest'] else _exportDocumentPayerSlot(route['destination'], product['stone'])
                slot_stone[slot] = product['stone']
                slot_total.setdefault(slot, Decimal('0'))
                teams, elsewhere = [], []
                for team in product['teams']:
                    team_id = (card['origin'], team['index'])
                    card['scope_trips'] += team['trips']
                    _exportDocumentPayerAddWeights(card['scope_weights'], team['weights'])
                    if team_id in picked:
                        parts = picked[team_id]['picks'][team_id]
                        elsewhere.append(dict(team, card=picked[team_id]['number'],
                                              parts=[{'name': names[p], 'tons': team['tons'] if tons is None else tons}
                                                     for p, tons in parts.items()]))
                        continue
                    slot_total[slot] += team['tons']
                    cards_of_team = owner.get((card['origin'], team['index']), [])
                    checked = team['index'] in card['ticked']
                    pin = card['pins'].get(team['index']) if checked else None
                    parts = card['splits'].get(team['index']) or {}
                    if pin in parts:
                        pin = None   # นามที่กรอกตันไว้ได้เท่าที่กรอก ไม่รับส่วนที่เหลือของทีมเดียวกัน
                    for k in sorted(set(parts) | ({pin} if pin is not None else set())):
                        line = card['lines'][k]
                        if line['payer'] is None:
                            card['errors'].append('ทีม %s (%s) เลือกบรรทัด %d แต่บรรทัดนั้นยังไม่ได้เลือกนาม'
                                                  % (team['team'], product['label'], k + 1))
                        elif line['stones'] and not _exportDocumentPayerSlotMatch(line['stones'], route['destination'],
                                                                                  product['stone']):
                            card['errors'].append('ทีม %s (%s) ไม่อยู่ในหินของบรรทัด %d'
                                                  % (team['team'], product['label'], k + 1))
                    split_sum = sum(parts.values(), Decimal('0'))
                    if split_sum - team['tons'] >= EXPORT_DOC_PAYER_TON:
                        card['errors'].append('ทีม %s (%s) แบ่งให้นามรวม %s ตัน เกินที่วิ่ง %s ตัน'
                                              % (team['team'], product['label'], '{:,.3f}'.format(split_sum),
                                                 '{:,.3f}'.format(team['tons'])))
                    for k, tons in parts.items():
                        pinned_tons[k] = pinned_tons.get(k, Decimal('0')) + tons
                    if pin is not None:
                        pinned_tons[pin] = pinned_tons.get(pin, Decimal('0')) + team['tons'] - split_sum
                    for r in team['rows']:   # 1 ทีม = 1 แถว
                        if pin is not None:
                            row_pins[id(r)] = pin
                        if parts:
                            row_splits[id(r)] = parts
                    teams.append(dict(team, checked=checked, pin=pin, splits=parts,
                                      other_cards=[c for c in cards_of_team if c != card['number']]))
                    if checked:
                        rows += team['rows']
                        card['used_tons'] += team['tons']
                        card['used_trips'] += team['trips']
                        _exportDocumentPayerAddWeights(card['used_weights'], team['weights'])
                        if len(cards_of_team) > 1:
                            card['errors'].append('ทีม %s (%s · %s) ถูกติ๊กซ้ำในการ์ด %s'
                                                  % (team['team'], route['destination'], product['label'],
                                                     ', '.join(str(c) for c in cards_of_team)))
                card['elsewhere'] += elsewhere
                products.append(dict(product, slot=slot, teams=teams, elsewhere=elsewhere, all_checked=all(t['checked'] for t in teams)))
            card['routes'].append(dict(route, products=products,
                                       all_checked=all(p['all_checked'] for p in products)))
            card['slot_groups'].append({
                'destination': route['destination'] or '-', 'total': sum(slot_total.values(), Decimal('0')),
                'slots': [{'name': s, 'label': slot_stone[s] or EXPORT_DOC_PAYER_NO_STONE, 'total': t}
                          for s, t in sorted(slot_total.items())]})
        _exportDocumentPayerLineSlots(card, slot_stone)
        for line in card['lines']:
            for stone in line['stones']:
                if line['payer'] is not None and stone not in slot_stone and stone not in slot_stone.values():
                    card['errors'].append('เส้นทางนี้ไม่มีหิน %s' % stone.replace('||', ' · '))
        for pin, tons in sorted(pinned_tons.items()):
            line = card['lines'][pin]
            if line['payer'] is not None and line['kind'] == EXPORT_DOC_GROUP_KIND_TONS and line['tons'] \
                    and tons - line['tons'] >= EXPORT_DOC_PAYER_TON:
                card['errors'].append('บรรทัด %d : ทีมที่ระบุนามไว้รวม %s ตัน เกินที่กรอก %s ตัน'
                                      % (pin + 1, '{:,.3f}'.format(tons), '{:,.3f}'.format(line['tons'])))
        has_payer = any(l['payer'] is not None for l in card['lines'])
        if card['dup_of']:
            card['errors'] = ['เส้นทาง/หินนี้อยู่การ์ด %d แล้ว · 1 เส้นทาง×หินใช้ได้การ์ดเดียว (เพิ่มนามในการ์ด %d แทน)'
                              % (card['dup_of'], card['dup_of'])]
        elif has_payer and not rows and not card['elsewhere']:
            card['errors'].append('เส้นทางนี้ไม่มีเที่ยวให้แบ่ง')
        where = card['origin'] + (' → ' + (card['dest'] or '-') if card['dest'] else '') \
            + (' · ' + (card['stone'] or EXPORT_DOC_PAYER_NO_STONE) if card['stone'] else '')
        errors += ['การ์ด %d (%s) : %s' % (card['number'], where, e) for e in card['errors']]
        if card['errors'] or not has_payer:
            card['unassigned'] = card['used_tons']
            continue
        rows.sort(key=_exportDocumentPayerRowOrder)
        pieces, card['unassigned'], card['short'] = _exportDocumentPayerGroupAllocate({'rows': rows}, card['lines'],
                                                                                            row_pins, row_splits)
        card['pieces'] = _exportDocumentPayerCardPieces(pieces, names, allocations, summary)

    for card in cards:
        pieces = []
        for (origin, index), parts in card['picks'].items():
            team = origins[origin]['teams'][index]
            row = team['rows'][0]
            given = [(row, payer, row['basis_tons'] if tons is None else tons) for payer, tons in parts.items()]
            total = sum((take for _r, _p, take in given), Decimal('0'))
            if total - row['basis_tons'] >= EXPORT_DOC_PAYER_TON:
                errors.append('การ์ด %d (%s → %s) : ทีม %s (%s) แบ่งให้นามรวม %s ตัน เกินที่วิ่ง %s ตัน'
                              % (card['number'], origin, team['destination'], team['team'], team['product_label'],
                                 '{:,.3f}'.format(total), '{:,.3f}'.format(row['basis_tons'])))
                continue
            pieces += given
        card['picked_pieces'] = _exportDocumentPayerCardPieces(pieces, names, allocations, summary)

    # ภาพรวมรายเส้นทาง : ยอดที่แบ่งนามแล้ว กับที่ยังไม่มีนามรับ · เส้นนี้อยู่การ์ดไหน
    assigned = {}
    covered = {}   # (ต้นทาง, ปลายทาง, หิน) -> เลขการ์ด
    for card in cards:
        if not card['dup_of']:
            for d, st in card['cover']:
                covered[(card['origin'], d, st)] = card['number']
    for card in cards:
        for piece in card['picked_pieces']:
            covered.setdefault((piece['row']['origin'], piece['row']['destination'], piece['row']['stone']), card['number'])
        for piece in card['pieces'] + card['picked_pieces']:
            key = (piece['row']['origin'], piece['row']['destination'])
            given = piece['row']['basis_tons'] if piece['whole'] else sum((x['tons'] for x in piece['parts']), Decimal('0'))
            assigned[key] = assigned.get(key, Decimal('0')) + given
    overview = []
    for oi, o in enumerate(origins.values()):
        routes = []
        for ri, route in enumerate(o['routes']):
            stones = []
            for product in route['products']:
                if product['stone'] not in stones:
                    stones.append(product['stone'])
            in_cards = assigned.get((o['name'], route['destination']), Decimal('0'))
            options = _exportDocumentPayerScopeStones(origins, o['name'], route['destination'])
            stone_items = [{'label': st or EXPORT_DOC_PAYER_NO_STONE,
                            'card': covered.get((o['name'], route['destination'], st)),
                            'add': 'addroute-%d-%d-%d' % (oi, ri, options.index(st))} for st in stones]
            route_cards = sorted({x['card'] for x in stone_items if x['card']})
            routes.append({'destination': route['destination'] or '-', 'add': 'addroute-%d-%d' % (oi, ri),
                           'stones': [s or EXPORT_DOC_PAYER_NO_STONE for s in stones], 'stone_items': stone_items,
                           'trips': route['trips'], 'tons': route['tons'], 'in_cards': in_cards,
                           'left': route['tons'] - in_cards, 'cards': route_cards,
                           'card': route_cards[0] if route_cards else None})
        in_cards = sum((r['in_cards'] for r in routes), Decimal('0'))
        overview.append({'name': o['name'], 'card': next((c['number'] for c in cards if c['origin'] == o['name']), None),
                         'tons': o['tons'], 'trips': o['trips'], 'in_cards': in_cards,
                         'left': o['tons'] - in_cards, 'routes': routes})

    payer_rows = []
    for payer in sorted({p for p, _c in summary}, key=lambda p: names[p]):
        credits = [{'label': _exportDocumentCreditLabel(c), 'tons': v['tons'], 'pay': v['pay'],
                    'trips': v['trips'].quantize(Decimal('1'))}
                   for (p, c), v in sorted(summary.items(), key=lambda kv: _exportDocumentCreditSort(kv[0][1]))
                   if p == payer]
        payer_rows.append({'id': payer, 'name': names[payer], 'credits': credits,
                           'tons': sum((x['tons'] for x in credits), Decimal('0')),
                           'pay': sum((x['pay'] for x in credits), Decimal('0'))})
    return {'cards': cards, 'errors': errors, 'allocations': allocations, 'payers': payer_rows,
            'overview': overview, 'can_add': any(not o['card'] for o in overview)}


def _exportDocumentPayerGroupSave(request, month_start, team_rows, allocations):
    """เขียนทับการแบ่งนามของเดือนนั้นทั้งชุด (เป้าต่อชนิดหิน + นามของแถวทีม) ให้หน้าแบ่งนามเดิมออกไฟล์ได้
    เป้าของนาม × หิน = ตันจ่ายค่าบรรทุกที่ได้จริง หน้าเดิมจึงขึ้นว่าครบเป้าพอดี"""
    rows_by_key = {item['key']: item for item in team_rows}
    targets = {}
    for key, alloc in allocations.items():
        item = rows_by_key[key]
        for payer, pay in alloc:
            k = (payer, item['stone'])
            targets[k] = targets.get(k, Decimal('0')) + (item['tons'] if pay is None else pay)
    with transaction.atomic():
        # ลบเฉพาะของเดือนนี้ ทีละ pk
        old = list(ExportDocumentPayerRowAllocation.objects.filter(month=month_start).values_list('pk', flat=True))
        ExportDocumentPayerRowAllocation.objects.filter(month=month_start, pk__in=old).delete()
        old = list(ExportDocumentPayerAllocation.objects.filter(month=month_start).values_list('pk', flat=True))
        ExportDocumentPayerAllocation.objects.filter(month=month_start, pk__in=old).delete()
        for (payer, stone), tons in targets.items():
            if tons > 0:
                ExportDocumentPayerAllocation.objects.create(month=month_start, company_id=payer, stone_type_name=stone,
                                                             tons=tons.quantize(EXPORT_DOC_PAYER_TON),
                                                             updated_by=request.user)
        for key, alloc in allocations.items():
            item = rows_by_key[key]
            for payer, pay in alloc:
                ExportDocumentPayerRowAllocation.objects.create(
                    month=month_start, row_key=key, origin=item['origin'], destination=item['destination'],
                    stone_type_name=item['stone'], weight_carried=item['weight_carried'], team=item['team'],
                    company_id=payer, tons=pay, updated_by=request.user)


def _exportDocumentPayerCardSetData(plan, basis, source=EXPORT_DOC_SOURCE_DEDUP):
    """การ์ดในฟอร์ม -> data ที่เก็บใน ExportDocumentPayerCardSet (picks = ทีมนอกตัวกรองที่เลือกนามไว้แล้ว)
    source = แหล่งใบชั่งตอนบันทึก : ไฟล์ของนาม / หน้าแบบเดิม อ่านเที่ยวด้วยแหล่งนี้ ตันถึงตรงกับที่แบ่งไว้"""
    cards = []
    for card in plan['cards']:
        data = card['data']
        if not data['origin'] and data['picks']:   # เลือกต้นทางว่างทับไว้ : ทีมที่เลือกนามแล้วต้องไม่หาย
            data = dict(data, origin=data['picks'][0][0])
        if data['origin'] and not card.get('dup_of'):
            cards.append(data)
    return {'basis': basis, 'source': source, 'cards': cards}


def _exportDocumentPayerCardSetRebase(data, old_origins, origins):
    """การ์ดที่บันทึกไว้ตอนนับตันอีกแบบ (เช่น นน.ต้นทาง) -> ตันตามแบบที่กำลังดู
    ทีมที่ติ๊ก / แบ่งไว้คงเดิม ตันของบรรทัดนามเดินตามยอดทีมใหม่ · ส่วนที่กรอกเกินทีมที่ติ๊กคงไว้เท่าเดิม"""
    def number(value):
        tons, error = _exportDocumentPayerParseTons(str(value or ''))
        return tons if tons and not error else Decimal('0')

    cards = []
    for card in (data or {}).get('cards') or []:
        if card.get('origin') not in origins or card['origin'] not in old_origins:
            cards.append(card)
            continue
        old, new = ({(t['destination'], t['product_label'], t['team']): t for t in o[card['origin']]['teams']}
                    for o in (old_origins, origins))
        before, after = {}, {}   # (บรรทัด, ปลายทาง, หิน) -> ตันจากทีมที่ติ๊ก / แบ่งไว้
        used = {}                # ทีม -> [ตันที่แบ่งแล้ว แบบเดิม, แบบใหม่]
        splits = []
        parts = [x for x in card.get('splits') or [] if len(x) == 5 and tuple(x[:3]) in new]
        for n, part in enumerate(parts):
            key, line, tons = tuple(part[:3]), part[3], number(part[4])
            done = used.setdefault(key, [Decimal('0'), Decimal('0')])
            left = new[key]['tons'] - done[1]
            last = not any(tuple(x[:3]) == key for x in parts[n + 1:])
            full = old[key]['tons'] - done[0] - tons < EXPORT_DOC_PAYER_TON
            value = max(left if last and full else min(tons, left), Decimal('0'))   # เดิมแบ่งครบทีม ก็ครบทีมเหมือนเดิม
            done[0] += tons
            done[1] += value
            k = (line, key[0], new[key]['stone'])
            before[k] = before.get(k, Decimal('0')) + tons
            after[k] = after.get(k, Decimal('0')) + value
            if value > 0:
                splits.append(list(part[:4]) + [str(value)])
        for pin in card.get('pins') or []:
            key = tuple(pin[:3])
            if len(pin) != 4 or key not in new:
                continue
            done = used.get(key, (Decimal('0'), Decimal('0')))
            k = (pin[3], key[0], new[key]['stone'])
            before[k] = before.get(k, Decimal('0')) + old[key]['tons'] - done[0]
            after[k] = after.get(k, Decimal('0')) + new[key]['tons'] - done[1]

        def moved(value, keys):
            got = sum((before[k] for k in keys), Decimal('0'))
            if not got:
                return value
            tons = sum((after[k] for k in keys), Decimal('0')) + max(number(value) - got, Decimal('0'))
            return str(tons.quantize(EXPORT_DOC_PAYER_TON))

        lines = []
        for i, line in enumerate(card.get('lines') or []):
            line = dict(line)
            if line.get('tons'):
                line['tons'] = moved(line['tons'], [k for k in before if k[0] == i])
            line['stone_tons'] = {stone: value if value == EXPORT_DOC_GROUP_KIND_REST
                                  else moved(value, [k for k in before if k[0] == i and _exportDocumentPayerSlotMatch([stone], *k[1:])])
                                  for stone, value in (line.get('stone_tons') or {}).items()}
            lines.append(line)
        picks = []
        for item in card.get('picks') or []:
            found = [next((t for t in o.get(item[0], {}).get('teams', ())
                           if [t['destination'], t['product_label'], t['team']] == item[1:4]), None)
                     for o in (old_origins, origins)]
            if None in found:
                continue
            parts = {}
            left = [t['tons'] for t in found]
            for n, (payer, value) in enumerate(item[4].items(), 1):
                if value is not None:
                    full = n == len(item[4]) and left[0] - number(value) < EXPORT_DOC_PAYER_TON
                    tons = max(left[1] if full else min(number(value), left[1]), Decimal('0'))
                    left = [left[0] - number(value), left[1] - tons]
                    value = str(tons)
                parts[payer] = value
            picks.append(list(item[:4]) + [parts])
        cards.append(dict(card, lines=lines, splits=splits, picks=picks))
    return dict(data or {}, cards=cards)


def _exportDocumentPayerCardSetPost(data, origins):
    """data ที่บันทึกไว้ -> ฟอร์มการ์ด (QueryDict) ให้ _exportDocumentPayerCards อ่านเหมือนผู้ใช้กดส่งมา"""
    post = QueryDict(mutable=True)
    cards = [c for c in (data or {}).get('cards') or [] if c.get('origin') in origins]
    post['cards'] = str(len(cards))
    for n, card in enumerate(cards):
        post['card-%d-origin' % n] = card['origin']
        post['card-%d-prev' % n] = card['origin']
        post['card-%d-dest' % n] = card.get('dest') or ''
        post['card-%d-prevdest' % n] = card.get('dest') or ''
        post['card-%d-stone' % n] = card.get('stone') or ''
        post['card-%d-prevstone' % n] = card.get('stone') or ''
        for i, line in enumerate((card.get('lines') or [])[:EXPORT_DOC_GROUP_LINES]):
            post['payer-%d-%d' % (n, i)] = str(line.get('payer') or '')
            post['kind-%d-%d' % (n, i)] = line.get('kind') or EXPORT_DOC_GROUP_KIND_TONS
            post['tons-%d-%d' % (n, i)] = line.get('tons') or ''
            post.setlist('stone-%d-%d' % (n, i), list(line.get('stones') or []))
            post['stons-%d-%d' % (n, i)] = json.dumps(line.get('stone_tons') or {}, ensure_ascii=False)
        teams = {(t['rows'][0]['destination'], t['product_label'], t['team']): t['index']
                 for t in origins[card['origin']]['teams'] if t['rows']}
        for pin in card.get('pins') or []:
            if len(pin) != 4:
                continue
            index = teams.get((pin[0], pin[1], pin[2]))
            if index is not None:
                post['pin-%d-%d' % (n, index)] = str(pin[3])
        splits = {}
        for part in card.get('splits') or []:
            index = teams.get(tuple(part[:3])) if len(part) == 5 else None
            if index is not None:
                splits.setdefault(index, {})[part[3]] = part[4]
        post['splits-%d' % n] = json.dumps(splits)
        post['picks-%d' % n] = json.dumps(card.get('picks') or [], ensure_ascii=False)
    return post


@login_required(login_url='login')
def viewExportDocumentPayerGroup(request):
    """หน้าแบ่งนามที่จ่าย : แบ่งนามแบบการ์ด · กด + เพิ่มการ์ด เลือกต้นทาง ติ๊กทีม แล้วกรอกนาม (ตามตัน / ทั้งหมด / ที่เหลือ)"""
    try:
        active = request.session['company_code']
    except KeyError:
        return redirect('logout')
    if not _userHasCompanyTab(request.user, active):
        return _plainText('แท็บบริษัทที่เปิดอยู่ไม่ได้อยู่ในสิทธิ์ของผู้ใช้นี้', status=403)

    data = request.POST if request.method == 'POST' else request.GET
    # แหล่งใบชั่ง : ไม่ได้เลือกมา (เปิดหน้าครั้งแรก / ลิงก์เก่า) = แหล่งที่บันทึกไว้ของเดือน ไม่เคยบันทึก = แบบเดิม
    if data.get('source') in EXPORT_DOC_SOURCE_OPTIONS:
        source = data['source']
        rows, filters, month_list = _exportDocumentPayerScope(request, data.get('month') or '', source)
    else:
        rows, filters, month_list, source = _exportDocumentPayerSavedScope(request, data.get('month') or '')
    selected_month = filters['selected_month']
    card_set = _exportDocumentPayerCardSetOf(selected_month)
    saved_source = _exportDocumentPayerSavedSource(card_set)
    # เปิดหน้าเฉย ๆ (GET) : โหลดการ์ดที่บันทึกไว้ของเดือนนี้กลับมา
    saved = card_set if request.method != 'POST' else None
    basis = data.get('basis') or EXPORT_DOC_GROUP_BASES[0][0]
    if basis not in EXPORT_DOC_GROUP_BASIS_FIELD:
        basis = EXPORT_DOC_GROUP_BASES[0][0]
    companies = _exportDocumentPayerCompanies()
    plan = export_plan = None
    if rows is not None:
        team_rows = _exportDocumentPayerTeamRows(rows)
        origins = _exportDocumentPayerOrigins(rows, team_rows, basis)
        if request.method == 'POST':
            post = request.POST
        elif saved:
            saved_data = saved.data or {}
            saved_basis = saved_data.get('basis')
            if saved_basis not in EXPORT_DOC_GROUP_BASIS_FIELD:
                saved_basis = basis
            if saved_source != source:
                # เปิดดูด้วยแหล่งอื่น : ยอดทีมเปลี่ยน ปรับตันในการ์ดจากยอดตอนบันทึก (แหล่งเดิม) ไปยอดของแหล่งนี้
                old_rows = _exportDocumentPayerScope(request, selected_month, saved_source)[0]
                saved_data = _exportDocumentPayerCardSetRebase(
                    saved_data, _exportDocumentPayerOrigins(old_rows, _exportDocumentPayerTeamRows(old_rows),
                                                            saved_basis), origins)
            elif saved_basis != basis:
                saved_data = _exportDocumentPayerCardSetRebase(
                    saved_data, _exportDocumentPayerOrigins(rows, team_rows, saved_basis), origins)
            post = _exportDocumentPayerCardSetPost(saved_data, origins)
        else:
            post = {}
        action = post.get('action') or ''
        plan = _exportDocumentPayerCards(post, origins, companies, action)
        if action == 'save':
            if plan['errors']:
                messages.error(request, 'ยังไม่ได้บันทึก : ' + ' · '.join(plan['errors']))
            elif not plan['allocations']:
                messages.error(request, 'ยังไม่ได้แบ่งการ์ดไหนเลย')
            else:
                month_start = _exportDocumentMonthStart(selected_month)
                with transaction.atomic():
                    _exportDocumentPayerGroupSave(request, month_start, team_rows, plan['allocations'])
                    ExportDocumentPayerCardSet.objects.update_or_create(
                        month=month_start, defaults={'data': _exportDocumentPayerCardSetData(plan, basis, source),
                                                     'updated_by': request.user})
                saved_source = source
                # ไม่ redirect : การ์ดที่กรอกไว้อยู่ในฟอร์ม ถ้าเปลี่ยนหน้าจะหายหมด
                messages.success(request, 'บันทึกการแบ่งนามของเดือน %s (แหล่ง%s) แล้ว ออกไฟล์ได้ที่ ④ ด้านล่าง'
                                 % (selected_month, EXPORT_DOC_SOURCE_LABELS[source]))
        # ④ ปุ่มออกไฟล์ : อ่านจากที่บันทึกไว้ใน db (ชุดเดียวกับหน้าแบ่งนามที่จ่าย) ไม่ใช่จากที่กรอกค้างในการ์ด
        # ไฟล์ออกด้วยแหล่งที่บันทึกไว้ ตารางสรุปตรงนี้จึงต้องใช้แหล่งเดียวกัน ไม่ใช่แหล่งที่กำลังดูอยู่
        export_team_rows = team_rows
        if saved_source != source:
            export_team_rows = _exportDocumentPayerTeamRows(
                _exportDocumentPayerScope(request, selected_month, saved_source)[0])
        targets, row_allocs = _exportDocumentPayerLoad(selected_month)
        _exportDocumentPayerOriginCompanies(export_team_rows)
        export_plan = _exportDocumentPayerPlan(export_team_rows, targets, row_allocs, companies)
        export_plan['summary'] = _exportDocumentPayerSavedSummary(export_plan, companies)

    context = {
        'export_document_page': 'active',
        active: 'active',
        'month_list': month_list,
        'selected_month': selected_month,
        'tab_sees_all': filters['tab_sees_all'],
        'plan': plan,
        'export_plan': export_plan,
        'companies': companies,
        'basis': basis,
        'bases': EXPORT_DOC_GROUP_BASES,
        'kinds': EXPORT_DOC_GROUP_KINDS,
        'line_range': range(EXPORT_DOC_GROUP_LINES),
        'saved_cards': saved,
        # แหล่งใบชั่ง : ที่กำลังดู / ที่บันทึกไว้ (ไม่เคยบันทึกจากหน้าการ์ด = '' ไม่ต้องเตือนตอนบันทึก)
        'source': source,
        'sources': [(value, EXPORT_DOC_SOURCE_LABELS[value]) for value in EXPORT_DOC_SOURCE_OPTIONS],
        'source_label': EXPORT_DOC_SOURCE_LABELS[source],
        'saved_source': saved_source if card_set else '',
        'saved_source_label': EXPORT_DOC_SOURCE_LABELS[saved_source],
    }
    return render(request, 'exportDocument/payerGroupExportDocument.html', context)


@login_required(login_url='login')
def exportExcelPayerDocument(request):
    """ไฟล์บัญชี (ปะหน้า / สรุปจ่ายรถร่วม) ของนามที่จ่ายหนึ่งนาม ตามแถวทีมที่บัญชีเลือกให้นามนี้

    เที่ยว = ทุกเที่ยวของแถวทีมที่นามนี้รับ น้ำหนักจริง · แถวที่แบ่งหลายนามเขียนสัดส่วนลงคอลัมน์ AD
    แบ่งไม่ครบก็ออกได้ (ส่วนที่เหลือ = ค้าง stock) แต่ถ้ามีแถวที่แบ่งเกินยอดจริง ไม่ให้ออก
    """
    try:
        active = request.session['company_code']
    except KeyError:
        return redirect('logout')
    if not _userHasCompanyTab(request.user, active):
        return _plainText('แท็บบริษัทที่เปิดอยู่ไม่ได้อยู่ในสิทธิ์ของผู้ใช้นี้', status=403)

    _exportProgressSweep()
    _exportProgressSet(request, 2, 'กำลังอ่านการแบ่งนาม')
    # แหล่งใบชั่ง = แหล่งที่ใช้ตอนบันทึกการแบ่งนาม (แถวทีม + ตันที่แบ่งไว้คิดจากเที่ยวชุดนั้น)
    rows, filters, _months, source = _exportDocumentPayerSavedScope(request, request.GET.get('month') or '')
    if rows is None:
        return _plainText('ต้องออกไฟล์ของนามจากแท็บร้อยเกาะ / ทั้งหมด (แท็บที่เห็นเที่ยวทุกต้นทาง)')
    selected_month = filters['selected_month']
    companies = _exportDocumentPayerCompanies()
    company_param = request.GET.get('company') or ''
    all_payers = company_param == EXPORT_DOC_PAYER_ALL
    company = next((c for c in companies if str(c.id) == company_param), None)
    if company is None and not all_payers:
        return _plainText('ไม่พบนามที่จ่ายที่เลือก')

    team_rows = _exportDocumentPayerTeamRows(rows)
    targets, row_allocs = _exportDocumentPayerLoad(selected_month)
    plan = _exportDocumentPayerPlan(team_rows, targets, row_allocs, companies)
    if not plan['can_export']:
        return _plainText('มีแถวทีมที่แบ่งตันเกินยอดจริง หรือนามที่เลือกเกินเป้า / ยังไม่ได้ตั้งเป้า '
                            'กรุณากลับไปแก้ที่หน้าแบ่งนามที่จ่ายก่อนออกไฟล์')
    if all_payers:
        # รวมทุกนาม : ทุกนามที่ตั้งเป้า / เลือกแถวไว้ต้องครบเป้า ไม่งั้นยอดรวมไม่ใช่ยอดที่จะจ่ายจริง
        payers = [c for c in plan['companies'] if c['selected']]
        if not payers:
            return _plainText('เดือนนี้ยังไม่มีนามไหนได้รับแถวทีม')
        short = ['%s (%s)' % (c['name'], ', '.join(c['problems']) or 'ยังไม่ได้ตั้งเป้า')
                 for c in payers if not c['complete']]
        if short:
            return _plainText('ออกไฟล์รวมทุกนามไม่ได้ ยังมีนามที่แบ่งไม่ครบเป้า : %s' % ' · '.join(short))
        payer_ids = {c['id'] for c in payers}
        payer_name = EXPORT_DOC_PAYER_ALL_LABEL
    else:
        payer = next(c for c in plan['companies'] if c['id'] == company.id)
        if not payer['complete']:
            return _plainText('นาม %s ยังแบ่งไม่ครบเป้า (%s) กรุณาเลือกแถวทีมให้ครบเป้าก่อนออกไฟล์'
                                % (company.name, ', '.join(payer['problems']) or 'ยังไม่ได้ตั้งเป้า'))
        payer_ids = {company.id}
        payer_name = company.name
    # credit = ไฟล์เฉพาะทีมเครดิตนั้น (none = ไม่ระบุ / ตัวเลข = วัน) · ไม่ส่ง = รวมทุกเครดิต
    credit_param = request.GET.get('credit') or ''
    if credit_param and credit_param != 'none' and not credit_param.isdigit():
        return _plainText('เครดิตที่เลือกไม่ถูกต้อง')
    shares = _exportDocumentPayerShares(team_rows, row_allocs, payer_ids)
    picked = []
    for r in rows:
        if credit_param and _exportDocumentCreditParam(r.get('credit')) != credit_param:
            continue
        key = _exportDocumentPayerRowKey(_exportDocumentPayerRowFields(r))
        if key in shares:
            r['payer_share'] = shares[key]
            picked.append(r)
    rows = picked
    credit_part = ''
    if credit_param:
        credit_part = '_%s' % _exportDocumentCreditLabel(None if credit_param == 'none' else int(credit_param))
    if not rows:
        return _plainText('นาม %s ยังไม่ได้รับแถวทีมไหนในเดือนนี้%s'
                            % (payer_name, (' (%s)' % credit_part[1:]) if credit_part else ''))
    if len(rows) > EXPORT_DOC_MAX_TRIPS:
        return _plainText('มี %s เที่ยว เกินที่ไฟล์ template รองรับ (%s เที่ยว)'
                            % (len(rows), EXPORT_DOC_MAX_TRIPS))

    # ชุดราคาของไฟล์ = เฉพาะเที่ยวของนามนี้ (ช่วงน้ำหนักที่แบกเติมไว้แล้วตอนดึง ได้ค่าเดิม)
    _exportProgressSet(request, 32, 'กำลังคิดอัตราค่าขนส่ง')
    rate_rows, weight_carried_by_key, rate_stats = _exportDocumentRatePlan(rows, selected_month)
    _exportDocumentAssignWeightCarried(rows, weight_carried_by_key)
    fuel_lines, fuel_stats = _exportDocumentFuelRefills(selected_month)
    _exportDocumentAssignMonthlyFuelPrice(rows, rate_rows, fuel_lines)

    workbook = _exportDocumentAccountingWorkbook(request, rows, rate_rows, rate_stats,
                                                 fuel_lines, fuel_stats, selected_month)
    # หัวเอกสารทุกชีต (ปะหน้า / สรุปจ่าย) ดึงชื่อนามจากช่องนี้
    workbook['บันทึกรายเที่ยว']['F3'] = payer_name
    # แหล่งใบชั่งเขียนไว้หัวชีต (แบบเดิมไม่เขียน ไฟล์หน้าตาเหมือนเดิม) เปิดไฟล์ทีหลังจะได้รู้ว่าเที่ยวมาจากแหล่งไหน
    source_note = _exportDocumentSourceNote(filters)
    if source_note:
        workbook['บันทึกรายเที่ยว'][EXPORT_DOC_PAYER_SOURCE_CELL] = 'แหล่งใบชั่ง: %s' % source_note
    # หักค่าน้ำมัน : ปล่อยสูตรของ template ไว้ สรุปจ่ายรถร่วม!AJ = SUMIF(oil!B, ชื่อทีม, oil!AE "รวมทั้งสิ้น")
    # แล้วไปขึ้นที่คอลัมน์ "หักค่าใช้จ่าย" · ชีต oil มีเฉพาะทีมที่มีเที่ยวในไฟล์นี้ ยอดของทีม = น้ำมันทั้งเดือน
    # ทีมที่แบ่งให้หลายนามจึงโดนหักเต็มในทุกไฟล์ที่มีทีมนั้น หน้าเว็บเตือนไว้ (plan['multi_payer_teams'])

    _exportProgressSet(request, 77, 'กำลังบันทึกไฟล์')
    content = xlsx_template.save_with_template_extensions(workbook, xlsx_template.TRIP_REPORT_TEMPLATE)
    _exportProgressSet(request, 100, 'ไฟล์พร้อมแล้ว กำลังส่งให้เบราว์เซอร์', done=True)
    response = HttpResponse(
        content, content_type='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet')
    filename = 'trip_report_%s_%s_นาม%s%s%s.xlsx' % (active, selected_month, payer_name,
                                                    credit_part.replace(' ', ''),
                                                    _exportDocumentSourceFilePart(filters))
    response['Content-Disposition'] = 'attachment; filename*=UTF-8\'\'%s' % quote(filename)
    return _exportDocumentMarkDownloadDone(request, response)


#ดึงรายละเอียดของ base ในแท็ป Setting เป็นไฟล์ excel (ทุกแถว ไม่กรองตามบริษัท)
#slug -> (model, ชื่อที่ใช้ตั้งชื่อ sheet/ไฟล์)
BASE_SETTING_EXPORTS = OrderedDict([
    ('jobType',         (BaseJobType,        'ข้อมูลประเภทงานของลูกค้า')),
    ('customer',        (BaseCustomer,       'ข้อมูลลูกค้า')),
    ('site',            (BaseSite,           'ข้อมูลปลายทาง')),
    ('customerSite',    (BaseCustomerSite,   'ข้อมูลลูกค้าและปลายทาง')),
    ('mill',            (BaseMill,           'ข้อมูลต้นทาง')),
    ('stoneType',       (BaseStoneType,      'ข้อมูลชนิดหิน')),
    ('carTeam',         (BaseCarTeam,        'ข้อมูลทีม')),
    ('car',             (BaseCar,            'ข้อมูลรถร่วมและทีม')),
    ('scoop',           (BaseScoop,          'ข้อมูลผู้ตัก')),
    ('driver',          (BaseDriver,         'ข้อมูลผู้ขับ')),
    ('carRegistration', (BaseCarRegistration,'ข้อมูลทะเบียนรถ')),
])

#คอลัมน์รหัสที่ต้องแทรกไว้หน้าคอลัมน์ FK (FK แสดงเป็นชื่อจาก __str__ อย่างเดียว ทำให้ไม่เห็นรหัส)
#slug -> {ชื่อ FK field: หัวคอลัมน์รหัส}
BASE_SETTING_EXPORT_CODE_COLUMNS = {
    'customerSite': OrderedDict([
        ('customer', 'รหัสลูกค้า'),
        ('site',     'รหัสปลายทาง'),
    ]),
}

#ชื่อ sheet ของ excel ห้ามเกิน 31 ตัวอักษร และห้ามมีอักขระเหล่านี้
BASE_SETTING_EXPORT_INVALID_SHEET_CHARS = '[]:*?/\\'


def _baseSettingExportSheetTitle(label):
    title = label
    for ch in BASE_SETTING_EXPORT_INVALID_SHEET_CHARS:
        title = title.replace(ch, ' ')
    return title[:31]


def _baseSettingExportFields(model):
    #เอาเฉพาะ field ที่เก็บค่าจริงในตาราง (ข้าม reverse relation / m2m)
    #FK จะใช้ field ตรง ๆ แล้วแปลงเป็น str() ตอนอ่านค่า เพื่อให้ได้ชื่อที่คนอ่านรู้เรื่อง
    return [f for f in model._meta.get_fields()
            if getattr(f, 'concrete', False) and not f.many_to_many]


def _baseSettingExportValue(obj, field):
    value = getattr(obj, field.name, None)
    if value is None:
        return None

    if field.is_relation:
        #คอลัมน์บริษัทให้แสดงเป็น 'code - name' (__str__ ของ BaseCompany คืนแค่ code)
        if isinstance(value, BaseCompany):
            return ' - '.join([p for p in (value.code, value.name) if p])
        return str(value)

    if isinstance(field, models.BooleanField):
        return 'ใช่' if value else 'ไม่ใช่'

    if isinstance(value, Decimal):
        return float(value)

    if isinstance(value, datetime):
        #openpyxl เขียน datetime ที่มี timezone ไม่ได้ ต้องแปลงเป็นเวลาท้องถิ่นแบบ naive ก่อน
        if django_timezone.is_aware(value):
            value = django_timezone.localtime(value)
        return value.replace(tzinfo=None)

    return value


@login_required(login_url='login')
def exportExcelBaseSetting(request, base):
    try:
        request.session['company_code']
    except:
        return redirect('logout')

    if base not in BASE_SETTING_EXPORTS:
        raise Http404('ไม่พบ base ที่ต้องการดึงข้อมูล')

    model, label = BASE_SETTING_EXPORTS[base]
    fields = _baseSettingExportFields(model)
    relation_names = [f.name for f in fields if f.is_relation]

    #ดึงทุกแถว ไม่กรองตามบริษัท
    data = model.objects.all()
    if relation_names:
        data = data.select_related(*relation_names)

    workbook = openpyxl.Workbook(write_only=True)
    worksheet = workbook.create_sheet(_baseSettingExportSheetTitle(label))

    head_font = Font(bold=True, color='FFFFFF')
    head_fill = PatternFill(start_color='4F4F4F', end_color='4F4F4F', fill_type='solid')
    head_align = Alignment(horizontal='center', vertical='center')

    #write_only ต้องตั้ง freeze_panes ก่อน append แถวแรก ไม่งั้นค่าจะไม่ถูกเขียนลงไฟล์
    worksheet.freeze_panes = 'A2'

    #แต่ละคอลัมน์ = (หัวคอลัมน์, ฟังก์ชันอ่านค่าจาก obj)
    #คอลัมน์รหัสอ่านจาก attname ของ FK (เช่น customer_id) ตรง ๆ ไม่ต้อง query เพิ่ม
    code_columns = BASE_SETTING_EXPORT_CODE_COLUMNS.get(base, {})
    columns = []
    for field in fields:
        if field.name in code_columns:
            columns.append((code_columns[field.name],
                            lambda obj, f=field: getattr(obj, f.attname, None)))
        title = str(field.verbose_name) if getattr(field, 'verbose_name', None) else field.name
        columns.append((title, lambda obj, f=field: _baseSettingExportValue(obj, f)))

    header_row = []
    widths = []
    for title, _ in columns:
        cell = WriteOnlyCell(worksheet, value=title)
        cell.font = head_font
        cell.fill = head_fill
        cell.alignment = head_align
        header_row.append(cell)
        widths.append(len(title))
    worksheet.append(header_row)

    for obj in data.iterator(chunk_size=2000):
        out_row = []
        for col, (_, get_value) in enumerate(columns):
            value = get_value(obj)
            if isinstance(value, datetime):
                cell = WriteOnlyCell(worksheet, value=value)
                cell.number_format = 'dd/mm/yyyy hh:mm'
                out_row.append(cell)
            else:
                out_row.append(value)

            length = len(str(value)) if value is not None else 0
            if length > widths[col]:
                widths[col] = length

        worksheet.append(out_row)

    for col, width in enumerate(widths, start=1):
        worksheet.column_dimensions[get_column_letter(col)].width = min(max(width + 2, 10), 40)

    file_name = '%s_%s.xlsx' % (label, datetime.now().strftime('%Y%m%d_%H%M%S'))
    response = HttpResponse(content_type='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet')
    response['Content-Disposition'] = 'attachment; filename*=UTF-8\'\'%s' % quote(file_name)
    workbook.save(response)
    return response
