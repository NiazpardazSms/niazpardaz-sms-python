"""
مثال استفاده پایه از کتابخانه NiazpardazSms
"""
from niazpardaz_sms import NiazpardazSmsClient, SendResultCode, NiazpardazApiException

# کلید API خود را اینجا قرار دهید
API_KEY = "YOUR_API_KEY"

def main():
    # ساخت کلاینت
    client = NiazpardazSmsClient(API_KEY)
    
    try:
        # ارسال پیامک تکی
        print("ارسال پیامک تکی...")
        result = client.send(
            from_number="10001234",
            to_number="09123456789",
            message="سلام! این یک پیامک تست است."
        )
        
        if result.result_code == SendResultCode.SEND_WAS_SUCCESSFUL:
            print(f"✅ پیامک با موفقیت ارسال شد. شناسه: {result.batch_sms_id}")
        else:
            print(f"❌ خطا در ارسال: {result.result_code.name}")
        
        # دریافت اعتبار
        print("\nدریافت اعتبار...")
        credit = client.get_credit()
        print(f"💰 اعتبار شما: {credit.credit}")
        
        # دریافت شماره‌های فرستنده
        print("\nدریافت شماره‌های فرستنده...")
        senders = client.get_sender_numbers()
        print("📱 شماره‌های فرستنده:")
        for sender in senders.senders:
            print(f"  - {sender}")
        
        # بررسی محتوای پیامک
        print("\nبررسی محتوای پیامک...")
        check = client.check_sms_content("متن تست برای بررسی")
        print(f"✓ محتوا معتبر است: {check.is_valid}")
        
    except NiazpardazApiException as e:
        print(f"❌ خطای API: {e.message}")
        if e.error_code:
            print(f"   کد خطا: {e.error_code}")
    except Exception as e:
        print(f"❌ خطای غیرمنتظره: {e}")


if __name__ == "__main__":
    main()
