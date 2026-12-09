import json
import datetime
from django.shortcuts import render, redirect, get_object_or_404
from django.http import JsonResponse
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.contrib.admin.views.decorators import staff_member_required
from django.views.decorators.http import require_POST
from django.utils import timezone
from django.core.cache import cache

from .models import (
    HeroSection,
    PillarCard,
    BentoProductionSection,
    OfflineFirstSection,
    ShowcaseProject,
    AIModelShowcase,
    FAQItem,
    SecurityTrapLog,
    SupportRoom,
    SupportMessage,
)
from .forms import NewsletterForm


def _get_client_ip(request):
    ip = (
        request.META.get('HTTP_CF_CONNECTING_IP') or
        request.META.get('HTTP_X_REAL_IP') or
        request.META.get('HTTP_X_FORWARDED_FOR') or
        request.META.get('REMOTE_ADDR')
    )
    if ip and ',' in ip:
        ip = ip.split(',')[0].strip()
    return ip or '127.0.0.1'


def _sanitize_chat_text(raw_text, max_length=2000):
    if not isinstance(raw_text, str):
        return ""
    # حذف کاراکترهای کنترلی خطرناک (به‌جز خط جدید و تب)
    cleaned = "".join(ch for ch in raw_text if ch in ("\n", "\t") or ord(ch) >= 32)
    return cleaned.strip()


# ------------------ Home & Core Views ------------------

def home(request):
    hero = HeroSection.objects.filter(is_active=True).first()
    pillars = PillarCard.objects.filter(is_active=True).order_by('order')
    bento = BentoProductionSection.objects.filter(is_active=True).first()
    offline_section = OfflineFirstSection.objects.filter(is_active=True).first()
    showcase_projects = ShowcaseProject.objects.filter(is_active=True).order_by('order')[:6]
    ai_models = AIModelShowcase.objects.filter(is_active=True).order_by('order')
    faqs = FAQItem.objects.filter(is_active=True).order_by('order')

    context = {
        "hero": hero,
        "pillars": pillars,
        "bento": bento,
        "offline_section": offline_section,
        "showcase_projects": showcase_projects,
        "ai_models": ai_models,
        "faqs": faqs,
    }
    return render(request, "core/home.html", context)


def portfolio_view(request):
    """نمایش کارنامه مهندسی و ۵۰+ پروژه تخصصی آترا (شامل پروژه پرچمدار شیمکس)"""
    return render(request, "core/portfolio.html", {})


# ------------------ Online Support Chat Views ------------------

@login_required(login_url='accounts:login')
def submit_ticket_view(request):
    """صفحه چت آنلاین پشتیبانی برای کاربر (جایگزین فرم تیکت)"""
    room, created = SupportRoom.objects.get_or_create(user=request.user)

    if created or not room.messages.exists():
        SupportMessage.objects.create(
            room=room,
            is_admin=True,
            text="سلام 👋 به پشتیبانی آنلاین استودیو مهندسی آترا خوش آمدید. سوال یا جزئیات پروژه خود را بنویسید؛ کارشناسان ما همین‌جا پاسخگوی شما هستند.",
            is_read=True
        )
    else:
        room.messages.filter(is_admin=True, is_read=False).update(is_read=True)

    chat_messages = room.messages.all()
    return render(request, 'core/support_chat.html', {
        'room': room,
        'chat_messages': chat_messages,
    })


@login_required(login_url='accounts:login')
@require_POST
def support_send_message_api(request):
    """ارسال پیام جدید توسط کاربر در چت آنلاین (AJAX) با محدودیت نرخ و طول پیام"""
    # ۱. جلوگیری از ارسال بدنه‌های حجیم (Payload Bomb)
    if len(request.body) > 10000:
        return JsonResponse({'status': 'error', 'message': 'حجم درخواست بیش از حد مجاز است.'}, status=413)

    # ۲. محدودیت ضد اسپم (حداکثر ۱۰ پیام در دقیقه به ازای کاربر و IP)
    client_ip = _get_client_ip(request)
    user_rate_key = f"chat_rl_user_{request.user.id}"
    ip_rate_key = f"chat_rl_ip_{client_ip}"

    user_count = cache.get(user_rate_key, 0)
    ip_count = cache.get(ip_rate_key, 0)
    if user_count >= 10 or ip_count >= 20:
        return JsonResponse({
            'status': 'error',
            'message': 'تعداد پیام‌های ارسالی شما بیش از حد مجاز است. لطفاً یک دقیقه صبر کنید.'
        }, status=429)

    try:
        data = json.loads(request.body)
        if not isinstance(data, dict):
            return JsonResponse({'status': 'error', 'message': 'فرمت داده نامعتبر است.'}, status=400)
        raw_text = data.get('text', '')
    except Exception:
        raw_text = request.POST.get('text', '')

    text = _sanitize_chat_text(raw_text)

    if not text:
        return JsonResponse({'status': 'error', 'message': 'متن پیام نمی‌تواند خالی باشد.'}, status=400)

    if len(text) > 2000:
        return JsonResponse({'status': 'error', 'message': 'حداکثر طول هر پیام ۲۰۰۰ کاراکتر است.'}, status=400)

    room, _ = SupportRoom.objects.get_or_create(user=request.user)
    if not room.is_active:
        return JsonResponse({'status': 'error', 'message': 'این گفت‌وگو بسته شده است.'}, status=403)

    msg = SupportMessage.objects.create(
        room=room,
        sender=request.user,
        is_admin=False,
        text=text,
        is_read=False
    )
    room.updated_at = timezone.now()
    room.save(update_fields=['updated_at'])

    # ثبت شمارنده Rate Limit به مدت ۶۰ ثانیه
    cache.set(user_rate_key, user_count + 1, timeout=60)
    cache.set(ip_rate_key, ip_count + 1, timeout=60)

    return JsonResponse({
        'status': 'success',
        'message': {
            'id': msg.id,
            'text': msg.text,
            'is_admin': msg.is_admin,
            'time': timezone.localtime(msg.created_at).strftime('%H:%M'),
        }
    })


@login_required(login_url='accounts:login')
def support_fetch_messages_api(request):
    """دریافت پیام‌های جدید برای کاربر بدون رفرش صفحه"""
    try:
        last_id = max(0, int(request.GET.get('last_id', 0)))
    except (ValueError, TypeError):
        last_id = 0

    room, _ = SupportRoom.objects.get_or_create(user=request.user)

    new_msgs = room.messages.filter(id__gt=last_id)[:50]
    room.messages.filter(id__gt=last_id, is_admin=True, is_read=False).update(is_read=True)

    messages_data = [
        {
            'id': m.id,
            'text': m.text,
            'is_admin': m.is_admin,
            'time': timezone.localtime(m.created_at).strftime('%H:%M'),
        }
        for m in new_msgs
    ]
    return JsonResponse({'status': 'success', 'messages': messages_data})


# ------------------ Admin Support Panel Views ------------------

@staff_member_required(login_url='accounts:login')
def support_admin_panel_view(request):
    """داشبورد مدیریت و پاسخگویی آنلاین ادمین به کاربران"""
    rooms = SupportRoom.objects.select_related('user').all()
    room_list = []
    for r in rooms:
        last_msg = r.messages.last()
        unread_count = r.messages.filter(is_admin=False, is_read=False).count()
        room_list.append({
            'room': r,
            'last_msg': last_msg,
            'unread_count': unread_count,
        })

    active_room_id = request.GET.get('room_id')
    active_room = None
    active_messages = []

    if active_room_id:
        active_room = get_object_or_404(SupportRoom, id=active_room_id)
    elif room_list:
        active_room = room_list[0]['room']

    if active_room:
        active_room.messages.filter(is_admin=False, is_read=False).update(is_read=True)
        active_messages = active_room.messages.all()

    return render(request, 'core/support_admin.html', {
        'room_list': room_list,
        'active_room': active_room,
        'active_messages': active_messages,
    })


@staff_member_required(login_url='accounts:login')
@require_POST
def support_admin_reply_api(request):
    """ارسال پاسخ توسط ادمین در پنل پشتیبانی"""
    if len(request.body) > 20000:
        return JsonResponse({'status': 'error', 'message': 'حجم درخواست بیش از حد مجاز است.'}, status=413)

    try:
        data = json.loads(request.body)
        if not isinstance(data, dict):
            return JsonResponse({'status': 'error', 'message': 'فرمت داده نامعتبر است.'}, status=400)
        room_id = data.get('room_id')
        raw_text = data.get('text', '')
    except Exception:
        room_id = request.POST.get('room_id')
        raw_text = request.POST.get('text', '')

    text = _sanitize_chat_text(raw_text, max_length=5000)

    if not room_id or not text:
        return JsonResponse({'status': 'error', 'message': 'اطلاعات ناقص است.'}, status=400)

    if len(text) > 5000:
        return JsonResponse({'status': 'error', 'message': 'حداکثر طول پاسخ ۵۰۰۰ کاراکتر است.'}, status=400)

    room = get_object_or_404(SupportRoom, id=room_id)
    msg = SupportMessage.objects.create(
        room=room,
        sender=request.user,
        is_admin=True,
        text=text,
        is_read=False
    )
    room.updated_at = timezone.now()
    room.save(update_fields=['updated_at'])

    return JsonResponse({
        'status': 'success',
        'message': {
            'id': msg.id,
            'text': msg.text,
            'is_admin': True,
            'time': timezone.localtime(msg.created_at).strftime('%H:%M'),
        }
    })


@staff_member_required(login_url='accounts:login')
def support_admin_fetch_api(request, room_id):
    """دریافت پیام‌های جدید یک گفتگو برای ادمین"""
    room = get_object_or_404(SupportRoom, id=room_id)
    try:
        last_id = max(0, int(request.GET.get('last_id', 0)))
    except (ValueError, TypeError):
        last_id = 0

    new_msgs = room.messages.filter(id__gt=last_id)[:50]
    room.messages.filter(id__gt=last_id, is_admin=False, is_read=False).update(is_read=True)

    messages_data = [
        {
            'id': m.id,
            'text': m.text,
            'is_admin': m.is_admin,
            'time': timezone.localtime(m.created_at).strftime('%H:%M'),
        }
        for m in new_msgs
    ]
    return JsonResponse({'status': 'success', 'messages': messages_data})


# ------------------ Newsletter View ------------------

def subscribe_newsletter(request):
    """ثبت‌نام در خبرنامه تخصصی مهندسی و هوش مصنوعی"""
    if request.method == "POST":
        if len(request.body) > 5000:
            return JsonResponse({'status': 'error', 'message': 'حجم درخواست نامعتبر است.'}, status=413)
        try:
            data = json.loads(request.body)
            form = NewsletterForm(data)

            if form.is_valid():
                form.save()
                return JsonResponse({
                    'status': 'success',
                    'message': 'عضویت شما در خبرنامه تخصصی با موفقیت ثبت شد!'
                })
            else:
                error_message = list(form.errors.values())[0][0]
                return JsonResponse({
                    'status': 'error',
                    'message': error_message
                })

        except json.JSONDecodeError:
            return JsonResponse({'status': 'error', 'message': 'داده‌های ارسالی نامعتبر است.'})
        except Exception:
            return JsonResponse({'status': 'error', 'message': 'خطایی در سیستم رخ داد. لطفاً دوباره تلاش کنید.'})

    return JsonResponse({'status': 'error', 'message': 'فقط درخواست‌های POST مجاز هستند.'})


# ------------------ Backend & API Services Views ------------------

def backend_modular_view(request):
    """رندر صفحه معماری ماژولار Django & DRF"""
    return render(request, 'core/backend/modular_django.html', {})


def backend_postgresql_view(request):
    """رندر صفحه طراحی دیتابیس و PostgreSQL"""
    return render(request, 'core/backend/postgresql_database.html', {})


def backend_otp_view(request):
    """رندر صفحه احراز هویت پیامکی OTP و JWT"""
    return render(request, 'core/backend/otp_authentication.html', {})


def backend_celery_redis_view(request):
    """رندر صفحه مدیریت صف‌های سنگین Celery/Redis"""
    return render(request, 'core/backend/backend_celery_redis.html', {})


# ------------------ Flutter Services Views ------------------

def flutter_crossplatform_view(request):
    """رندر صفحه کراس‌پلتفرم iOS و Android با فلاتر"""
    return render(request, 'core/flluter/flutter_crossplatform.html', {})


def flutter_offline_first_view(request):
    """رندر صفحه معماری آفلاین‌محور در فلاتر (Offline-First)"""
    return render(request, 'core/flluter/flutter_offline_first.html', {})


def flutter_ai_streaming_view(request):
    """رندر صفحه استریم پاسخ‌های هوش مصنوعی (SSE & WebSockets)"""
    return render(request, 'core/flluter/flutter_ai_streaming.html', {})


def flutter_memory_optimization_view(request):
    """رندر صفحه بهینه‌سازی مصرف حافظه و رندرینگ ۶۰ فریم"""
    return render(request, 'core/flluter/flutter_memory_optimization.html', {})


# ------------------ AI & LLM Services Views ------------------

def ai_rag_system_view(request):
    """رندر صفحه پایگاه دانش سازمانی RAG"""
    return render(request, 'core/ai/ai_rag_system.html', {})


def ai_vector_databases_view(request):
    """رندر صفحه پایگاه‌های برداری Vector DBs (Qdrant & pgvector)"""
    return render(request, 'core/ai/ai_vector_databases.html', {})


def ai_finetuning_lora_view(request):
    """رندر صفحه فاین‌تیونینگ مدل‌های زبانی با متد LoRA"""
    return render(request, 'core/ai/ai_finetuning_lora.html', {})


def ai_generative_studio_view(request):
    """رندر صفحه استودیوهای تولید تصویر Generative AI"""
    return render(request, 'core/ai/ai_generative_studio.html')


# ------------------ Development Plans Views ------------------

def plan_backend_api_view(request):
    """رندر صفحه پلن توسعه اختصاصی بک‌اند و API"""
    return render(request, 'core/plans/plan_backend_api.html', {})


def plan_rag_service_view(request):
    """رندر صفحه پلن پیاده‌سازی پایگاه دانش RAG سازمانی"""
    return render(request, 'core/plans/plan_rag_service.html', {})


def plan_fullstack_ai_view(request):
    """رندر صفحه پلن توسعه محصول کامل (End-to-End Product)"""
    return render(request, 'core/plans/plan_fullstack_ai.html', {})


def plan_finetune_consulting_view(request):
    """رندر صفحه پلن سفارشی‌سازی و مشاوره Fine-Tuning"""
    return render(request, 'core/plans/plan_finetune_consulting.html', {})


# ------------------ DevOps & Deployment Services Views ------------------

def devops_linux_ubuntu_view(request):
    """رندر صفحه پیکربندی و امن‌سازی سرورهای لینوکس اوبونتو"""
    return render(request, 'core/solutions/devops_linux_ubuntu.html', {})


def devops_nginx_ssl_view(request):
    """رندر صفحه کانفیگ وب‌سرور Nginx و گواهی امنیتی SSL"""
    return render(request, 'core/solutions/devops_nginx_ssl.html', {})


def devops_docker_container_view(request):
    """رندر صفحه کانتینرسازی و استقرار با Docker"""
    return render(request, 'core/solutions/devops_docker_container.html', {})


def devops_store_publishing_view(request):
    """رندر صفحه انتشار در مارکت‌ها و استورها (گوگل‌پلی، کافه‌بازار، اپ‌استور)"""
    return render(request, 'core/solutions/devops_store_publishing.html', {})


# ------------------ Legal & Information Views ------------------
def article_docker_compose_view(request):
    """رندر مقاله آموزشی: داکر کامپوز (Docker Compose) چیست"""
    return render(request, 'core/article/docker_compose.html', {})

def terms_view(request):
    """رندر صفحه قوانین و مقررات همکاری مهندسی"""
    return render(request, 'core/terms.html', {})


def privacy_view(request):
    """رندر صفحه حفظ محرمانگی داده‌ها و قرارداد NDA"""
    return render(request, 'core/privacy.html', {})


def help_center_view(request):
    """رندر صفحه مرکز راهنمایی و پشتیبانی"""
    return render(request, 'core/help_center.html', {})


def blog_view(request):
    """رندر صفحه وبلاگ و مقالات تخصصی استودیو آترا"""
    return render(request, 'core/blog.html', {})


def fake_admin_trap(request):
    """تله امنیتی: استخراج دقیق آی‌پی و ثبت آن در دیتابیس"""
    ip = _get_client_ip(request)
    user_agent = request.META.get('HTTP_USER_AGENT', 'Unknown Agent')
    remote_port = request.META.get('REMOTE_PORT', '443')
    host = request.get_host()
    current_time = datetime.datetime.now().strftime('%Y-%m-%d %H:%M:%S UTC')

    try:
        SecurityTrapLog.objects.create(
            ip_address=ip,
            user_agent=user_agent,
            path_attempted=request.path
        )
    except Exception:
        pass

    context = {
        'client_ip': ip,
        'user_agent': user_agent,
        'remote_port': remote_port,
        'host': host,
        'timestamp': current_time,
    }
    return render(request, 'core/fake_admin.html', context, status=403)