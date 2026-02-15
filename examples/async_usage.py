"""
مثال استفاده async از کتابخانه NiazpardazSms
برای استفاده با فریم‌ورک‌های async مثل FastAPI، aiohttp و غیره

نیاز به نصب: pip install niazpardazSms[async]
"""
import asyncio
from niazpardaz_sms import AsyncNiazpardazSmsClient, SendResultCode, NiazpardazApiException

# کلید API خود را اینجا قرار دهید
API_KEY = "YOUR_API_KEY"


async def main():
    # استفاده با context manager (توصیه شده)
    async with AsyncNiazpardazSmsClient(API_KEY) as client:
        try:
            # ارسال پیامک تکی
            print("ارسال پیامک تکی...")
            result = await client.send(
                from_number="10001234",
                to_number="09123456789",
                message="سلام! این یک پیامک تست async است."
            )
            
            if result.result_code == SendResultCode.SEND_WAS_SUCCESSFUL:
                print(f"✅ پیامک با موفقیت ارسال شد. شناسه: {result.batch_sms_id}")
            else:
                print(f"❌ خطا در ارسال: {result.result_code.name}")
            
            # ارسال گروهی
            print("\nارسال پیامک گروهی...")
            bulk_result = await client.send_bulk(
                from_number="10001234",
                to_numbers=["09123456789", "09198765432"],
                message="پیام گروهی تست"
            )
            print(f"شناسه ارسال گروهی: {bulk_result.batch_sms_id}")
            
            # دریافت اعتبار
            print("\nدریافت اعتبار...")
            credit = await client.get_credit()
            print(f"💰 اعتبار شما: {credit.credit}")
            
            # دریافت شماره‌های فرستنده
            print("\nدریافت شماره‌های فرستنده...")
            senders = await client.get_sender_numbers()
            print("📱 شماره‌های فرستنده:")
            for sender in senders.senders:
                print(f"  - {sender}")
            
            # ارسال همزمان چند درخواست
            print("\nارسال همزمان چند درخواست...")
            tasks = [
                client.get_credit(),
                client.get_sender_numbers(),
                client.get_inbox_count()
            ]
            results = await asyncio.gather(*tasks)
            print(f"اعتبار: {results[0].credit}")
            print(f"تعداد شماره‌ها: {len(results[1].senders)}")
            print(f"تعداد پیامک‌های دریافتی: {results[2].inbox_count}")
            
        except NiazpardazApiException as e:
            print(f"❌ خطای API: {e.message}")
            if e.error_code:
                print(f"   کد خطا: {e.error_code}")
        except Exception as e:
            print(f"❌ خطای غیرمنتظره: {e}")


async def example_with_httpx():
    """مثال استفاده با httpx به جای aiohttp"""
    async with AsyncNiazpardazSmsClient(API_KEY, use_httpx=True) as client:
        result = await client.send(
            from_number="10001234",
            to_number="09123456789",
            message="ارسال با httpx"
        )
        print(f"نتیجه: {result.result_code.name}")


if __name__ == "__main__":
    asyncio.run(main())
