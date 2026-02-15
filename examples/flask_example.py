"""
مثال استفاده با Flask

نیاز به نصب:
    pip install flask
    pip install niazpardazSms

اجرا:
    python flask_example.py
"""
from flask import Flask, request, jsonify
from niazpardaz_sms import NiazpardazSmsClient, SendResultCode, NiazpardazApiException

# کلید API خود را اینجا قرار دهید
API_KEY = "YOUR_API_KEY"

app = Flask(__name__)

# ساخت کلاینت (یک بار در شروع برنامه)
client = NiazpardazSmsClient(API_KEY)


@app.route("/sms/send", methods=["POST"])
def send_sms():
    """ارسال پیامک تکی"""
    try:
        data = request.json
        
        if not data:
            return jsonify({"error": "داده‌ای ارسال نشده"}), 400
        
        to_number = data.get("to_number")
        message = data.get("message")
        is_flash = data.get("is_flash", False)
        
        if not to_number or not message:
            return jsonify({"error": "شماره گیرنده و متن پیامک الزامی است"}), 400
        
        result = client.send(
            from_number="10001234",  # شماره فرستنده خود را قرار دهید
            to_number=to_number,
            message=message,
            is_flash=is_flash
        )
        
        return jsonify({
            "success": result.result_code == SendResultCode.SEND_WAS_SUCCESSFUL,
            "batch_sms_id": result.batch_sms_id,
            "result_code": result.result_code.name
        })
        
    except NiazpardazApiException as e:
        return jsonify({"error": str(e)}), 400
    except Exception as e:
        return jsonify({"error": f"خطای غیرمنتظره: {str(e)}"}), 500


@app.route("/sms/send-bulk", methods=["POST"])
def send_bulk_sms():
    """ارسال پیامک گروهی"""
    try:
        data = request.json
        
        if not data:
            return jsonify({"error": "داده‌ای ارسال نشده"}), 400
        
        to_numbers = data.get("to_numbers", [])
        message = data.get("message")
        is_flash = data.get("is_flash", False)
        
        if not to_numbers or not message:
            return jsonify({"error": "لیست گیرندگان و متن پیامک الزامی است"}), 400
        
        result = client.send_bulk(
            from_number="10001234",
            to_numbers=to_numbers,
            message=message,
            is_flash=is_flash
        )
        
        return jsonify({
            "success": result.result_code == SendResultCode.SEND_WAS_SUCCESSFUL,
            "batch_sms_id": result.batch_sms_id,
            "result_code": result.result_code.name
        })
        
    except NiazpardazApiException as e:
        return jsonify({"error": str(e)}), 400
    except Exception as e:
        return jsonify({"error": f"خطای غیرمنتظره: {str(e)}"}), 500


@app.route("/sms/send-like-to-like", methods=["POST"])
def send_like_to_like():
    """ارسال پیامک LikeToLike"""
    try:
        data = request.json
        
        if not data:
            return jsonify({"error": "داده‌ای ارسال نشده"}), 400
        
        to_numbers = data.get("to_numbers", [])
        messages = data.get("messages", [])
        is_flash = data.get("is_flash", False)
        
        if not to_numbers or not messages:
            return jsonify({"error": "لیست گیرندگان و پیام‌ها الزامی است"}), 400
        
        if len(to_numbers) != len(messages):
            return jsonify({"error": "تعداد شماره‌ها و پیام‌ها باید برابر باشد"}), 400
        
        result = client.send_like_to_like(
            from_number="10001234",
            to_numbers=to_numbers,
            messages=messages,
            is_flash=is_flash
        )
        
        return jsonify({
            "success": result.result_code == SendResultCode.SEND_WAS_SUCCESSFUL,
            "sms_id": result.sms_id,
            "result_code": result.result_code.name
        })
        
    except NiazpardazApiException as e:
        return jsonify({"error": str(e)}), 400
    except Exception as e:
        return jsonify({"error": f"خطای غیرمنتظره: {str(e)}"}), 500


@app.route("/account/credit", methods=["GET"])
def get_credit():
    """دریافت اعتبار حساب"""
    try:
        result = client.get_credit()
        return jsonify({
            "credit": result.credit,
            "result_code": result.result_code.name
        })
    except NiazpardazApiException as e:
        return jsonify({"error": str(e)}), 400


@app.route("/account/sender-numbers", methods=["GET"])
def get_sender_numbers():
    """دریافت شماره‌های فرستنده"""
    try:
        result = client.get_sender_numbers()
        return jsonify({
            "senders": result.senders,
            "result_code": result.result_code.name
        })
    except NiazpardazApiException as e:
        return jsonify({"error": str(e)}), 400


@app.route("/sms/delivery/<int:batch_sms_id>", methods=["GET"])
def get_delivery(batch_sms_id):
    """گزارش تحویل پیامک"""
    try:
        page = request.args.get("page", 1, type=int)
        size = request.args.get("size", 100, type=int)
        
        result = client.get_batch_delivery(
            batch_sms_id=batch_sms_id,
            page_index=page,
            page_size=size
        )
        
        return jsonify({
            "result_code": result.result_code.name,
            "numbers": result.numbers,
            "delivery_status": [s.name for s in result.delivery_status]
        })
    except NiazpardazApiException as e:
        return jsonify({"error": str(e)}), 400


@app.route("/blacklist/check/<number>", methods=["GET"])
def check_blacklist(number):
    """بررسی شماره در لیست سیاه"""
    try:
        result = client.number_is_in_telecom_blacklist(number)
        return jsonify({
            "number": number,
            "is_blacklisted": result.is_black
        })
    except NiazpardazApiException as e:
        return jsonify({"error": str(e)}), 400


@app.route("/sms/check-content", methods=["POST"])
def check_content():
    """بررسی محتوای پیامک"""
    try:
        data = request.json
        message = data.get("message", "")
        
        if not message:
            return jsonify({"error": "متن پیامک الزامی است"}), 400
        
        result = client.check_sms_content(message)
        return jsonify({
            "message": message,
            "is_valid": result.is_valid
        })
    except NiazpardazApiException as e:
        return jsonify({"error": str(e)}), 400


@app.route("/inbox/count", methods=["GET"])
def get_inbox_count():
    """دریافت تعداد پیامک‌های دریافتی"""
    try:
        is_read = request.args.get("is_read", "false").lower() == "true"
        result = client.get_inbox_count(is_read=is_read)
        return jsonify({
            "inbox_count": result.inbox_count,
            "result_code": result.result_code.name
        })
    except NiazpardazApiException as e:
        return jsonify({"error": str(e)}), 400


if __name__ == "__main__":
    app.run(debug=True, port=5000)
