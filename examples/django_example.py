"""
مثال استفاده با Django

نیاز به نصب:
    pip install django
    pip install niazpardazSms

این فایل شامل views و urls برای استفاده در پروژه Django است.
می‌توانید این کدها را در پروژه Django خود کپی کنید.

برای استفاده async:
    pip install niazpardazSms[async]
"""
import json
from django.http import JsonResponse
from django.views.decorators.http import require_POST, require_GET
from django.views.decorators.csrf import csrf_exempt
from niazpardaz_sms import NiazpardazSmsClient, SendResultCode, NiazpardazApiException

# کلید API خود را اینجا قرار دهید
# بهتر است از settings.py یا environment variable استفاده کنید
API_KEY = "YOUR_API_KEY"

# ساخت کلاینت (یک بار در شروع برنامه)
client = NiazpardazSmsClient(API_KEY)


# ============================================
# Views (Sync)
# ============================================

@csrf_exempt
@require_POST
def send_sms(request):
    """ارسال پیامک تکی"""
    try:
        data = json.loads(request.body)
        
        to_number = data.get("to_number")
        message = data.get("message")
        is_flash = data.get("is_flash", False)
        
        if not to_number or not message:
            return JsonResponse(
                {"error": "شماره گیرنده و متن پیامک الزامی است"}, 
                status=400
            )
        
        result = client.send(
            from_number="10001234",  # شماره فرستنده خود را قرار دهید
            to_number=to_number,
            message=message,
            is_flash=is_flash
        )
        
        return JsonResponse({
            "success": result.result_code == SendResultCode.SEND_WAS_SUCCESSFUL,
            "batch_sms_id": result.batch_sms_id,
            "result_code": result.result_code.name
        })
        
    except NiazpardazApiException as e:
        return JsonResponse({"error": str(e)}, status=400)
    except json.JSONDecodeError:
        return JsonResponse({"error": "داده JSON نامعتبر"}, status=400)
    except Exception as e:
        return JsonResponse({"error": f"خطای غیرمنتظره: {str(e)}"}, status=500)


@csrf_exempt
@require_POST
def send_bulk_sms(request):
    """ارسال پیامک گروهی"""
    try:
        data = json.loads(request.body)
        
        to_numbers = data.get("to_numbers", [])
        message = data.get("message")
        is_flash = data.get("is_flash", False)
        
        if not to_numbers or not message:
            return JsonResponse(
                {"error": "لیست گیرندگان و متن پیامک الزامی است"}, 
                status=400
            )
        
        result = client.send_bulk(
            from_number="10001234",
            to_numbers=to_numbers,
            message=message,
            is_flash=is_flash
        )
        
        return JsonResponse({
            "success": result.result_code == SendResultCode.SEND_WAS_SUCCESSFUL,
            "batch_sms_id": result.batch_sms_id,
            "result_code": result.result_code.name
        })
        
    except NiazpardazApiException as e:
        return JsonResponse({"error": str(e)}, status=400)
    except Exception as e:
        return JsonResponse({"error": f"خطای غیرمنتظره: {str(e)}"}, status=500)


@require_GET
def get_credit(request):
    """دریافت اعتبار حساب"""
    try:
        result = client.get_credit()
        return JsonResponse({
            "credit": result.credit,
            "result_code": result.result_code.name
        })
    except NiazpardazApiException as e:
        return JsonResponse({"error": str(e)}, status=400)


@require_GET
def get_sender_numbers(request):
    """دریافت شماره‌های فرستنده"""
    try:
        result = client.get_sender_numbers()
        return JsonResponse({
            "senders": result.senders,
            "result_code": result.result_code.name
        })
    except NiazpardazApiException as e:
        return JsonResponse({"error": str(e)}, status=400)


@require_GET
def get_delivery(request, batch_sms_id):
    """گزارش تحویل پیامک"""
    try:
        page = int(request.GET.get("page", 1))
        size = int(request.GET.get("size", 100))
        
        result = client.get_batch_delivery(
            batch_sms_id=batch_sms_id,
            page_index=page,
            page_size=size
        )
        
        return JsonResponse({
            "result_code": result.result_code.name,
            "numbers": result.numbers,
            "delivery_status": [s.name for s in result.delivery_status]
        })
    except NiazpardazApiException as e:
        return JsonResponse({"error": str(e)}, status=400)


@require_GET
def check_blacklist(request, number):
    """بررسی شماره در لیست سیاه"""
    try:
        result = client.number_is_in_telecom_blacklist(number)
        return JsonResponse({
            "number": number,
            "is_blacklisted": result.is_black
        })
    except NiazpardazApiException as e:
        return JsonResponse({"error": str(e)}, status=400)


# ============================================
# Async Views (Django 4.1+)
# ============================================

# برای استفاده از async views نیاز به Django 4.1+ و نصب aiohttp یا httpx دارید
# pip install niazpardazSms[async]

"""
from niazpardaz_sms import AsyncNiazpardazSmsClient

@csrf_exempt
async def send_sms_async(request):
    '''ارسال پیامک تکی (async)'''
    try:
        data = json.loads(request.body)
        
        to_number = data.get("to_number")
        message = data.get("message")
        is_flash = data.get("is_flash", False)
        
        if not to_number or not message:
            return JsonResponse(
                {"error": "شماره گیرنده و متن پیامک الزامی است"}, 
                status=400
            )
        
        async with AsyncNiazpardazSmsClient(API_KEY) as client:
            result = await client.send(
                from_number="10001234",
                to_number=to_number,
                message=message,
                is_flash=is_flash
            )
        
        return JsonResponse({
            "success": result.result_code == SendResultCode.SEND_WAS_SUCCESSFUL,
            "batch_sms_id": result.batch_sms_id,
            "result_code": result.result_code.name
        })
        
    except NiazpardazApiException as e:
        return JsonResponse({"error": str(e)}, status=400)
    except Exception as e:
        return JsonResponse({"error": f"خطای غیرمنتظره: {str(e)}"}, status=500)


async def get_credit_async(request):
    '''دریافت اعتبار حساب (async)'''
    try:
        async with AsyncNiazpardazSmsClient(API_KEY) as client:
            result = await client.get_credit()
        
        return JsonResponse({
            "credit": result.credit,
            "result_code": result.result_code.name
        })
    except NiazpardazApiException as e:
        return JsonResponse({"error": str(e)}, status=400)
"""


# ============================================
# URLs Configuration
# ============================================

"""
# urls.py

from django.urls import path
from . import views

urlpatterns = [
    # Sync endpoints
    path('sms/send/', views.send_sms, name='send_sms'),
    path('sms/send-bulk/', views.send_bulk_sms, name='send_bulk_sms'),
    path('account/credit/', views.get_credit, name='get_credit'),
    path('account/sender-numbers/', views.get_sender_numbers, name='get_sender_numbers'),
    path('sms/delivery/<int:batch_sms_id>/', views.get_delivery, name='get_delivery'),
    path('blacklist/check/<str:number>/', views.check_blacklist, name='check_blacklist'),
    
    # Async endpoints (Django 4.1+)
    # path('sms/send-async/', views.send_sms_async, name='send_sms_async'),
    # path('account/credit-async/', views.get_credit_async, name='get_credit_async'),
]
"""


# ============================================
# Settings Configuration
# ============================================

"""
# settings.py

# اضافه کردن کلید API به settings
NIAZPARDAZ_API_KEY = os.environ.get('NIAZPARDAZ_API_KEY', 'YOUR_API_KEY')
NIAZPARDAZ_SENDER_NUMBER = os.environ.get('NIAZPARDAZ_SENDER_NUMBER', '10001234')

# سپس در views.py:
from django.conf import settings
client = NiazpardazSmsClient(settings.NIAZPARDAZ_API_KEY)
"""


# ============================================
# Django Service Class (Recommended)
# ============================================

class SmsService:
    """
    سرویس پیامک برای استفاده در پروژه Django
    
    استفاده:
        from myapp.services import SmsService
        
        sms_service = SmsService()
        result = sms_service.send_sms("09123456789", "سلام!")
    """
    
    def __init__(self, api_key: str = None, sender_number: str = None):
        # می‌توانید از settings استفاده کنید
        # from django.conf import settings
        # self.api_key = api_key or settings.NIAZPARDAZ_API_KEY
        # self.sender_number = sender_number or settings.NIAZPARDAZ_SENDER_NUMBER
        
        self.api_key = api_key or API_KEY
        self.sender_number = sender_number or "10001234"
        self.client = NiazpardazSmsClient(self.api_key)
    
    def send_sms(self, to_number: str, message: str, is_flash: bool = False):
        """ارسال پیامک تکی"""
        return self.client.send(
            from_number=self.sender_number,
            to_number=to_number,
            message=message,
            is_flash=is_flash
        )
    
    def send_bulk_sms(self, to_numbers: list, message: str, is_flash: bool = False):
        """ارسال پیامک گروهی"""
        return self.client.send_bulk(
            from_number=self.sender_number,
            to_numbers=to_numbers,
            message=message,
            is_flash=is_flash
        )
    
    def get_credit(self):
        """دریافت اعتبار"""
        return self.client.get_credit()
    
    def get_sender_numbers(self):
        """دریافت شماره‌های فرستنده"""
        return self.client.get_sender_numbers()
    
    def check_blacklist(self, number: str):
        """بررسی لیست سیاه"""
        return self.client.number_is_in_telecom_blacklist(number)
