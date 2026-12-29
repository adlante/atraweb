from django.contrib import admin
from django.utils.html import format_html
from django.utils.safestring import mark_safe
from django.utils import timezone
from .models import (
    HeroSection,
    PillarCard,
    BentoProductionSection,
    OfflineFirstSection,
    ShowcaseProject,
    AIModelShowcase,
    FAQItem,
    Newsletter,
    Ticket,
    SecurityTrapLog,
    SupportRoom,
    SupportMessage,
)


@admin.register(HeroSection)
class HeroSectionAdmin(admin.ModelAdmin):
    list_display = ('title_p1', 'highlight_text', 'use_default_static_video', 'show_console_window', 'is_active', 'updated_at')
    fieldsets = (
        ('تنظیمات سئو و متاتگ‌های صفحه اصلی (SEO)', {
            'fields': ('meta_title', 'meta_description', 'meta_keywords')
        }),
        ('بخش معرفی، تیترها و دکمه‌های فراخوان', {
            'fields': (
                'badge_text',
                'title_p1',
                'highlight_text',
                'description',
                ('primary_btn_text', 'secondary_btn_text'),
            )
        }),
        ('ویدیوی پس‌زمینه هیرو', {
            'fields': (
                'use_default_static_video',
                'background_video',
                'show_console_window',
            )
        }),
        ('آمارهای سه‌گانه', {
            'fields': (
                ('stat_1_number', 'stat_1_label'),
                ('stat_2_number', 'stat_2_label'),
                ('stat_3_number', 'stat_3_label'),
            )
        }),
        ('کنسول هوش مصنوعی و کارت شناور', {
            'fields': (
                'console_filename',
                'console_prompt_label',
                'console_prompt_text',
                ('vector_store_value', 'llm_model_value'),
                ('floating_card_title', 'floating_card_subtitle'),
            )
        }),
        ('وضعیت انتشار', {
            'fields': ('is_active',)
        }),
    )

    def has_add_permission(self, request):
        return not HeroSection.objects.exists()


@admin.register(PillarCard)
class PillarCardAdmin(admin.ModelAdmin):
    list_display = ('title', 'order', 'is_active')
    list_editable = ('order', 'is_active')
    search_fields = ('title', 'description')


@admin.register(BentoProductionSection)
class BentoProductionSectionAdmin(admin.ModelAdmin):
    list_display = ('title_regular', 'title_gradient', 'is_active', 'updated_at')
    fieldsets = (
        ('هدر و تیتر اصلی', {
            'fields': ('badge_text', 'title_regular', 'title_gradient', 'subtitle')
        }),
        ('کارت ۱: معماری RAG', {
            'fields': ('rag_badge', 'rag_title', 'rag_desc', 'rag_image', 'rag_image_alt')
        }),
        ('کارت ۲: فاین‌تیونینگ و LoRA', {
            'fields': ('finetune_badge', 'finetune_title', 'finetune_desc', 'finetune_image', 'finetune_image_alt')
        }),
        ('کارت ۳: کارت جامع Full-Stack & Flutter', {
            'fields': (
                'fullstack_badge',
                'fullstack_title',
                'fullstack_desc',
                'fullstack_image',
                'fullstack_image_alt',
                'fullstack_feature_1',
                'fullstack_feature_2',
            )
        }),
        ('وضعیت انتشار', {
            'fields': ('is_active',)
        }),
    )

    def has_add_permission(self, request):
        return not BentoProductionSection.objects.exists()


@admin.register(OfflineFirstSection)
class OfflineFirstSectionAdmin(admin.ModelAdmin):
    list_display = ('title_regular', 'title_highlight', 'is_active', 'updated_at')
    fieldsets = (
        ('عنوان و توضیحات اصلی', {
            'fields': ('title_regular', 'title_highlight', 'description')
        }),
        ('ویژگی‌های چهارگانه', {
            'fields': (
                ('feature_1_icon', 'feature_1_text'),
                ('feature_2_icon', 'feature_2_text'),
                ('feature_3_icon', 'feature_3_text'),
                ('feature_4_icon', 'feature_4_text'),
            )
        }),
        ('تصویر داشبورد، سئو و یادداشت پایانی', {
            'fields': ('image', 'image_alt', 'footer_note')
        }),
        ('وضعیت انتشار', {
            'fields': ('is_active',)
        }),
    )

    def has_add_permission(self, request):
        return not OfflineFirstSection.objects.exists()


@admin.register(ShowcaseProject)
class ShowcaseProjectAdmin(admin.ModelAdmin):
    list_display = ('order', 'title', 'badge', 'tech_stack', 'is_active')
    list_editable = ('order', 'is_active')
    list_display_links = ('title',)
    fieldsets = (
        ('اطلاعات اصلی پروژه', {
            'fields': ('order', 'badge', 'title', 'excerpt', 'tech_stack', 'project_url')
        }),
        ('تصویر کاور و سئو', {
            'fields': ('image', 'image_alt')
        }),
        ('وضعیت انتشار', {
            'fields': ('is_active',)
        }),
    )


@admin.register(AIModelShowcase)
class AIModelShowcaseAdmin(admin.ModelAdmin):
    list_display = ('title', 'subtitle_en', 'is_featured', 'order', 'is_active')
    list_editable = ('order', 'is_active', 'is_featured')
    search_fields = ('title', 'subtitle_en', 'stack_tag', 'description')


@admin.register(FAQItem)
class FAQItemAdmin(admin.ModelAdmin):
    list_display = ('question', 'is_highlight', 'order', 'is_active')
    list_editable = ('order', 'is_highlight', 'is_active')
    search_fields = ('question', 'answer')


@admin.register(Newsletter)
class NewsletterAdmin(admin.ModelAdmin):
    list_display = ('email', 'created_at')
    search_fields = ('email',)


@admin.register(Ticket)
class TicketAdmin(admin.ModelAdmin):
    list_display = ('name', 'phone', 'is_checked', 'created_at')
    list_filter = ('is_checked', 'created_at')
    search_fields = ('name', 'phone', 'message')
    list_editable = ('is_checked',)


@admin.register(SecurityTrapLog)
class SecurityTrapLogAdmin(admin.ModelAdmin):
    list_display = ('ip_address', 'path_attempted', 'timestamp')
    readonly_fields = ('ip_address', 'user_agent', 'path_attempted', 'timestamp')
    search_fields = ('ip_address', 'user_agent')
    list_filter = ('timestamp',)

    def has_add_permission(self, request):
        return False


# ================= مدیریت چت آنلاین پشتیبانی در پنل ادمین =================

class SupportMessageInline(admin.TabularInline):
    """نمایش تمام پیام‌های چت و کادر ارسال پاسخ ادمین در همان صفحه پنل ادمین"""
    model = SupportMessage
    extra = 1
    fields = ('sender_badge', 'text', 'is_read', 'formatted_time')
    readonly_fields = ('sender_badge', 'formatted_time')
    can_delete = True

    def sender_badge(self, obj):
        if not obj.pk:
            return mark_safe('<span style="color:#047857; font-weight:bold;">✍️ پاسخ جدید شما (ادمین)</span>')
        if obj.is_admin:
            return mark_safe(
                '<span style="background:#0b192c; color:#fff; padding:3px 10px; border-radius:8px; font-size:12px;">پشتیبان آترا</span>'
            )
        return mark_safe(
            '<span style="background:#e2e8f0; color:#0f172a; padding:3px 10px; border-radius:8px; font-size:12px;">کاربر</span>'
        )

    sender_badge.short_description = "فرستنده"

    def formatted_time(self, obj):
        if not obj.pk:
            return "هم‌اکنون"
        return timezone.localtime(obj.created_at).strftime('%Y-%m-%d %H:%M')

    formatted_time.short_description = "زمان ارسال"


@admin.register(SupportRoom)
class SupportRoomAdmin(admin.ModelAdmin):
    list_display = ('user_phone', 'unread_status', 'last_message_preview', 'updated_at', 'is_active')
    list_filter = ('is_active', 'updated_at')
    search_fields = ('user__phone', 'user__username', 'messages__text')
    readonly_fields = ('user', 'created_at', 'updated_at')
    inlines = [SupportMessageInline]

    def user_phone(self, obj):
        return getattr(obj.user, 'phone', obj.user.username)

    user_phone.short_description = "شماره موبایل / کاربر"

    def unread_status(self, obj):
        count = obj.messages.filter(is_admin=False, is_read=False).count()
        if count > 0:
            return format_html(
                '<span style="background:#ef4444; color:#fff; padding:3px 10px; border-radius:999px; font-weight:bold; font-size:12px;">{} پیام جدید</span>',
                count
            )
        return mark_safe('<span style="color:#10b981; font-size:12px;">✓ پاسخ داده‌شده</span>')

    unread_status.short_description = "وضعیت پیام"

    def last_message_preview(self, obj):
        last_msg = obj.messages.last()
        if last_msg:
            prefix = "شما: " if last_msg.is_admin else "کاربر: "
            return f"{prefix}{last_msg.text[:55]}"
        return "بدون پیام"

    last_message_preview.short_description = "آخرین پیام"

    def change_view(self, request, object_id, form_url='', extra_context=None):
        """به محض اینکه ادمین گفتگو را باز کرد، پیام‌های کاربر خوانده‌شده شوند"""
        room = self.get_object(request, object_id)
        if room:
            room.messages.filter(is_admin=False, is_read=False).update(is_read=True)
        return super().change_view(request, object_id, form_url, extra_context)

    def save_formset(self, request, form, formset, change):
        """هر پیامی که ادمین از پنل ادمین بنویسد خودکار به عنوان پیام پشتیبان ذخیره شود"""
        instances = formset.save(commit=False)
        for obj in formset.deleted_objects:
            obj.delete()
        for instance in instances:
            if not instance.pk:
                instance.is_admin = True
                instance.sender = request.user
                instance.is_read = False
            instance.save()
        formset.save_m2m()

        form.instance.updated_at = timezone.now()
        form.instance.save(update_fields=['updated_at'])
