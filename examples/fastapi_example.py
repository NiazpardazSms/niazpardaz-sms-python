"""
مثال استفاده با FastAPI

نیاز به نصب:
    pip install fastapi uvicorn
    pip install niazpardazSms[async]

اجرا:
    uvicorn fastapi_example:app --reload
"""
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from typing import List, Optional
from niazpardaz_sms import (
    AsyncNiazpardazSmsClient, 
    SendResultCode, 
    NiazpardazApiException
)

# کلید API خود را اینجا قرار دهید
API_KEY = "YOUR_API_KEY"

app = FastAPI(
    title="NiazpardazSms API",
    description="نمونه API برای ارسال پیامک با نیازپرداز",
    version="1.0.0"
)


# مدل‌های درخواست
class SendSmsRequest(BaseModel):
    to_number: str
    message: str
    is_flash: bool = False


class SendBulkSmsRequest(BaseModel):
    to_numbers: List[str]
    message: str
    is_flash: bool = False


class SendLikeToLikeRequest(BaseModel):
    to_numbers: List[str]
    messages: List[str]
    is_flash: bool = False


# مدل‌های پاسخ
class SendSmsResponse(BaseModel):
    success: bool
    batch_sms_id: Optional[int] = None
    error: Optional[str] = None


class CreditResponse(BaseModel):
    credit: float


class SenderNumbersResponse(BaseModel):
    senders: List[str]


# Endpoints
@app.post("/sms/send", response_model=SendSmsResponse)
async def send_sms(request: SendSmsRequest):
    """ارسال پیامک تکی"""
    async with AsyncNiazpardazSmsClient(API_KEY) as client:
        try:
            result = await client.send(
                from_number="10001234",  # شماره فرستنده خود را قرار دهید
                to_number=request.to_number,
                message=request.message,
                is_flash=request.is_flash
            )
            
            return SendSmsResponse(
                success=result.result_code == SendResultCode.SEND_WAS_SUCCESSFUL,
                batch_sms_id=result.batch_sms_id,
                error=None if result.result_code == SendResultCode.SEND_WAS_SUCCESSFUL 
                      else result.result_code.name
            )
        except NiazpardazApiException as e:
            raise HTTPException(status_code=400, detail=str(e))


@app.post("/sms/send-bulk", response_model=SendSmsResponse)
async def send_bulk_sms(request: SendBulkSmsRequest):
    """ارسال پیامک گروهی"""
    async with AsyncNiazpardazSmsClient(API_KEY) as client:
        try:
            result = await client.send_bulk(
                from_number="10001234",
                to_numbers=request.to_numbers,
                message=request.message,
                is_flash=request.is_flash
            )
            
            return SendSmsResponse(
                success=result.result_code == SendResultCode.SEND_WAS_SUCCESSFUL,
                batch_sms_id=result.batch_sms_id,
                error=None if result.result_code == SendResultCode.SEND_WAS_SUCCESSFUL 
                      else result.result_code.name
            )
        except NiazpardazApiException as e:
            raise HTTPException(status_code=400, detail=str(e))


@app.post("/sms/send-like-to-like")
async def send_like_to_like(request: SendLikeToLikeRequest):
    """ارسال پیامک LikeToLike"""
    if len(request.to_numbers) != len(request.messages):
        raise HTTPException(
            status_code=400, 
            detail="تعداد شماره‌ها و پیام‌ها باید برابر باشد"
        )
    
    async with AsyncNiazpardazSmsClient(API_KEY) as client:
        try:
            result = await client.send_like_to_like(
                from_number="10001234",
                to_numbers=request.to_numbers,
                messages=request.messages,
                is_flash=request.is_flash
            )
            
            return {
                "success": result.result_code == SendResultCode.SEND_WAS_SUCCESSFUL,
                "sms_id": result.sms_id,
                "error": None if result.result_code == SendResultCode.SEND_WAS_SUCCESSFUL 
                        else result.result_code.name
            }
        except NiazpardazApiException as e:
            raise HTTPException(status_code=400, detail=str(e))


@app.get("/account/credit", response_model=CreditResponse)
async def get_credit():
    """دریافت اعتبار حساب"""
    async with AsyncNiazpardazSmsClient(API_KEY) as client:
        try:
            result = await client.get_credit()
            return CreditResponse(credit=result.credit)
        except NiazpardazApiException as e:
            raise HTTPException(status_code=400, detail=str(e))


@app.get("/account/sender-numbers", response_model=SenderNumbersResponse)
async def get_sender_numbers():
    """دریافت شماره‌های فرستنده"""
    async with AsyncNiazpardazSmsClient(API_KEY) as client:
        try:
            result = await client.get_sender_numbers()
            return SenderNumbersResponse(senders=result.senders)
        except NiazpardazApiException as e:
            raise HTTPException(status_code=400, detail=str(e))


@app.get("/sms/delivery/{batch_sms_id}")
async def get_delivery(batch_sms_id: int, page: int = 1, size: int = 100):
    """گزارش تحویل پیامک"""
    async with AsyncNiazpardazSmsClient(API_KEY) as client:
        try:
            result = await client.get_batch_delivery(
                batch_sms_id=batch_sms_id,
                page_index=page,
                page_size=size
            )
            
            return {
                "result_code": result.result_code.name,
                "numbers": result.numbers,
                "delivery_status": [s.name for s in result.delivery_status]
            }
        except NiazpardazApiException as e:
            raise HTTPException(status_code=400, detail=str(e))


@app.get("/blacklist/check/{number}")
async def check_blacklist(number: str):
    """بررسی شماره در لیست سیاه"""
    async with AsyncNiazpardazSmsClient(API_KEY) as client:
        try:
            result = await client.number_is_in_telecom_blacklist(number)
            return {
                "number": number,
                "is_blacklisted": result.is_black
            }
        except NiazpardazApiException as e:
            raise HTTPException(status_code=400, detail=str(e))


@app.post("/sms/check-content")
async def check_content(message: str):
    """بررسی محتوای پیامک"""
    async with AsyncNiazpardazSmsClient(API_KEY) as client:
        try:
            result = await client.check_sms_content(message)
            return {
                "message": message,
                "is_valid": result.is_valid
            }
        except NiazpardazApiException as e:
            raise HTTPException(status_code=400, detail=str(e))


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
