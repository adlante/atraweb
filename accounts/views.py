import uuid
import logging
from django.contrib import messages
from django.shortcuts import redirect, render
from django.views import View
from django.contrib.auth import logout, get_user_model, login
from django.http import JsonResponse
from django.views.decorators.http import require_POST
from django.contrib.auth.decorators import login_required
from django.utils.http import url_has_allowed_host_and_scheme
from django.core.cache import cache

from .forms import PhoneAuthForm
from .models import PricingPlan
from .utils import generate_otp_code, send_otp_sms

User = get_user_model()
logger = logging.getLogger(__name__)


class RegisterView(View):
    """هدایت خودکار صفحه ثبت‌نام قدیمی به ورود یکپارچه با شماره موبایل"""

    def get(self, request, *args, **kwargs):
        next_url = request.GET.get('next')
        if next_url and url_has_allowed_host_and_scheme(url=next_url, allowed_hosts={request.get_host()}):
            return redirect(f"/accounts/login/?next={next_url}")
        return redirect('accounts:login')


def login_view(request):
    """ورود و ثبت‌نام یکپارچه فقط با شماره موبایل و ارسال کد OTP"""
    next_url = (
        request.POST.get('next') or
        request.POST.get('next_url') or
        request.GET.get('next') or
        request.GET.get('next_url')
    )

    if request.user.is_authenticated:
        if next_url and url_has_allowed_host_and_scheme(url=next_url, allowed_hosts={request.get_host()}):
            return redirect(next_url)
        return redirect('core:home')

    if request.method == 'POST':
        form = PhoneAuthForm(request.POST)

        if form.is_valid():
            phone = form.cleaned_data['phone']

            # محدودیت نرخ درخواست پیامک برای هر شماره (حداکثر ۳ پیامک در ۵ دقیقه)
            sms_rl_key = f"otp_sms_rl_{phone}"
            sms_attempts = cache.get(sms_rl_key, 0)
            if sms_attempts >= 3:
                messages.error(request, "تعداد درخواست‌های کد تایید بیش از حد مجاز است. لطفاً ۵ دقیقه صبر کنید.")
                return render(request, 'accounts/login.html', {'form': form, 'next_url': next_url})

            # ۱. بررسی وضعیت مسدودی کاربر در صورت وجود حساب قبلی
            existing_user = User.objects.filter(phone=phone).first()
            if existing_user and getattr(existing_user, 'is_blocked', False):
                messages.error(request, "حساب کاربری شما مسدود شده است. لطفاً با پشتیبانی تماس بگیرید.")
                return render(request, 'accounts/login.html', {'form': form, 'next_url': next_url})

            # ۲. تولید کد ۵ رقمی و ارسال پیامک با پترن کاوه‌نگار
            otp_code = generate_otp_code()
            sms_sent = send_otp_sms(phone, otp_code)

            if sms_sent:
                cache.set(sms_rl_key, sms_attempts + 1, timeout=300)
                masked_phone = f"{phone[:4]}***{phone[-4:]}"

                # ذخیره اطلاعات در سشن برای مرحله تایید کد
                request.session['auth_phone'] = phone
                request.session['otp_code'] = str(otp_code)
                request.session['otp_tries'] = 0
                request.session['masked_phone'] = masked_phone

                if next_url and url_has_allowed_host_and_scheme(url=next_url, allowed_hosts={request.get_host()}):
                    request.session['next_url'] = next_url
                else:
                    request.session.pop('next_url', None)

                return redirect('accounts:verify_otp')
            else:
                messages.error(request, "در ارسال پیامک تایید مشکلی رخ داد. لطفاً لحظاتی دیگر دوباره تلاش کنید.")
        else:
            messages.error(request, "لطفاً شماره موبایل معتبر وارد کنید.")
    else:
        if next_url and url_has_allowed_host_and_scheme(url=next_url, allowed_hosts={request.get_host()}):
            request.session['next_url'] = next_url
        form = PhoneAuthForm()

    return render(request, 'accounts/login.html', {
        'form': form,
        'next_url': next_url,
    })


def verify_otp_view(request):
    """تایید کد ۵ رقمی پیامکی و ساخت/ورود خودکار کاربر"""
    auth_phone = request.session.get('auth_phone')
    saved_otp = str(request.session.get('otp_code', ''))
    masked_phone = request.session.get('masked_phone')

    if not auth_phone or not saved_otp:
        messages.warning(request, "نشست شما منقضی شده است. لطفاً شماره موبایل خود را دوباره وارد کنید.")
        return redirect('accounts:login')

    if request.method == 'POST':
        # جلوگیری از حملات حدس زدن کد (حداکثر ۵ تلاش اشتباه)
        tries = request.session.get('otp_tries', 0) + 1
        request.session['otp_tries'] = tries
        if tries > 5:
            request.session.pop('auth_phone', None)
            request.session.pop('otp_code', None)
            request.session.pop('otp_tries', None)
            messages.error(request, "تعداد تلاش‌های ناموفق بیش از حد مجاز بود. لطفاً مجدداً کد دریافت کنید.")
            return redirect('accounts:login')

        entered_otp = request.POST.get('otp_code', '').strip()

        # تبدیل اعداد فارسی و عربی به انگلیسی برای جلوگیری از خطای کیبورد فارسی
        persian_digits = '۰۱۲۳۴۵۶۷۸۹'
        arabic_digits = '٠١٢٣٤٥٦٧٨٩'
        for i in range(10):
            entered_otp = entered_otp.replace(persian_digits[i], str(i)).replace(arabic_digits[i], str(i))

        if entered_otp == saved_otp:
            user = User.objects.filter(phone=auth_phone).first()

            if not user:
                while True:
                    generated_username = f"u{uuid.uuid4().hex[:9]}"
                    if not User.objects.filter(username=generated_username).exists():
                        break

                user = User.objects.create_user(
                    phone=auth_phone,
                    username=generated_username,
                    is_verified=True
                )
            else:
                if not getattr(user, 'is_verified', True):
                    user.is_verified = True
                    user.save(update_fields=['is_verified'])

            # ذخیره next_url قبل از login() چون Django هنگام login سشن را rotate می‌کند
            next_url = request.session.get('next_url')

            user.backend = 'django.contrib.auth.backends.ModelBackend'
            login(request, user)

            # پاکسازی اطلاعات موقت احراز هویت از سشن
            request.session.pop('auth_phone', None)
            request.session.pop('otp_code', None)
            request.session.pop('otp_tries', None)
            request.session.pop('masked_phone', None)
            request.session.pop('next_url', None)

            messages.success(request, "خوش آمدید! ورود با موفقیت انجام شد.")

            # هدایت امن به مسیر مقصد (next) یا صفحه اصلی
            if next_url and url_has_allowed_host_and_scheme(url=next_url, allowed_hosts={request.get_host()}):
                return redirect(next_url)
            return redirect('core:home')
        else:
            messages.error(request, "کد تایید وارد شده اشتباه است. لطفاً دوباره بررسی کنید.")

    return render(request, 'accounts/verify.html', {
        'masked_phone': masked_phone
    })


@require_POST
def resend_otp_view(request):
    """ویوی AJAX برای ارسال مجدد کد تایید ۵ رقمی"""
    auth_phone = request.session.get('auth_phone')

    if not auth_phone:
        return JsonResponse({
            'status': 'error',
            'message': 'نشست شما منقضی شده است. لطفاً شماره موبایل را دوباره وارد کنید.'
        }, status=400)

    sms_rl_key = f"otp_sms_rl_{auth_phone}"
    sms_attempts = cache.get(sms_rl_key, 0)
    if sms_attempts >= 3:
        return JsonResponse({
            'status': 'error',
            'message': 'تعداد درخواست‌های پیامک بیش از حد مجاز است. لطفاً ۵ دقیقه صبر کنید.'
        }, status=429)

    new_otp = generate_otp_code()
    sms_sent = send_otp_sms(auth_phone, new_otp)

    if sms_sent:
        cache.set(sms_rl_key, sms_attempts + 1, timeout=300)
        request.session['otp_code'] = str(new_otp)
        request.session['otp_tries'] = 0
        return JsonResponse({
            'status': 'success',
            'message': 'کد تایید جدید با موفقیت پیامک شد.'
        })
    else:
        return JsonResponse({
            'status': 'error',
            'message': 'خطا در ارسال مجدد پیامک. لطفاً لحظاتی دیگر تلاش کنید.'
        }, status=500)


class UserLogoutView(View):
    """خروج ایمن کاربر از حساب کاربری"""

    def get(self, request):
        if request.user.is_authenticated:
            logout(request)
            messages.success(request, "با موفقیت از حساب کاربری خود خارج شدید.")
        return redirect('core:home')


@login_required(login_url='accounts:login')
def profile_dashboard_view(request):
    plans = PricingPlan.objects.prefetch_related('features').all()
    return render(request, 'accounts/dashboard/profile.html', {
        'has_license': False,
        'plans': plans,
    })


@login_required(login_url='accounts:login')
def checkout_view(request, plan_id):
    return render(request, 'accounts/dashboard/checkout.html', {
        'plan_id': plan_id,
        'user_phone': getattr(request.user, 'phone', '')
    })