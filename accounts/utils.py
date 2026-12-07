import random
import requests
import logging
import traceback
from django.conf import settings

logger = logging.getLogger(__name__)


def generate_otp_code() -> str:
    """
    تولید کد ۵ رقمی تصادفی برای احراز هویت
    """
    return str(random.randint(10000, 99999))


def send_otp_sms(mobile_number: str, otp_code: str) -> bool:
    """
    ارسال پیامک تایید با استفاده از سرویس Lookup کاوه‌نگار (الگوی otptemplate)
    """
    if getattr(settings, 'DEBUG', False):
        print(f"[DEBUG OTP] Phone: {mobile_number} | Code: {otp_code}")

    try:
        api_key = getattr(settings, 'KAVENEGAR_API_KEY', None)
        if not api_key:
            logger.error("KAVENEGAR_API_KEY not found in Django settings!")
            print("[SMS ERROR] KAVENEGAR_API_KEY not found in settings!")
            return False

        url = f"https://api.kavenegar.com/v1/{api_key}/verify/lookup.json"

        params = {
            'receptor': mobile_number,
            'template': 'otptemplate',
            'token': otp_code,
            'type': 'sms',
        }

        response = requests.post(url, data=params, timeout=10)

        if response.status_code != 200:
            logger.error(f"Kavenegar API error: {response.status_code} - {response.text}")
            print(f"[KAVENEGAR ERROR] {response.status_code} - {response.text}")
            return False

        logger.info(f"OTP ({otp_code}) sent successfully to {mobile_number}")
        return True

    except requests.exceptions.Timeout:
        logger.error(f"Timeout connecting to Kavenegar for {mobile_number}")
        print(f"[SMS TIMEOUT] Connection timed out for {mobile_number}")
        return False

    except requests.exceptions.RequestException as e:
        logger.error(f"Network error connecting to Kavenegar: {e}")
        print(f"[SMS NETWORK ERROR] {e}")
        return False

    except Exception as e:
        logger.critical(f"Unknown SMS system error: {e}\n{traceback.format_exc()}")
        print(f"[SMS UNKNOWN ERROR] {e}")
        return False