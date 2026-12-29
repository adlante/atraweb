from django.db import models


class HeroSection(models.Model):
    """مدیریت بخش هیرو و سئوی صفحه اصلی (استودیو آترا)"""
    # --- تنظیمات سئو صفحه اصلی ---
    meta_title = models.CharField(
        max_length=200,
        default="",
        verbose_name="عنوان سئو صفحه اصلی (Title)"
    )
    meta_description = models.TextField(
        default="",
        verbose_name="توضیحات متا صفحه اصلی (Meta Description)"
    )
    meta_keywords = models.TextField(
        blank=True,
        default="",
        verbose_name="کلمات کلیدی سئو (Meta Keywords)"
    )

    # --- محتوای هیرو ---
    badge_text = models.CharField(
        max_length=150,
        default="",
        verbose_name="متن نشانک (Badge)"
    )
    title_p1 = models.CharField(
        max_length=200,
        default="",
        verbose_name="تیتر اصلی (بخش اول)"
    )
    highlight_text = models.CharField(
        max_length=200,
        default="",
        verbose_name="متن هایلایت زمردی"
    )
    description = models.TextField(
        default="",
        verbose_name="شرح معرفی (Lead Text)"
    )

    # دکمه‌های فراخوان (CTA)
    primary_btn_text = models.CharField(
        max_length=100,
        default="",
        verbose_name="متن دکمه اول (اصلی)"
    )
    secondary_btn_text = models.CharField(
        max_length=100,
        default="",
        verbose_name="متن دکمه دوم (مشاوره)"
    )

    # آمارهای کلیدی (Stats Band)
    stat_1_number = models.CharField(max_length=50, default="", verbose_name="عدد شاخص ۱")
    stat_1_label = models.CharField(max_length=100, default="", verbose_name="عنوان شاخص ۱")

    stat_2_number = models.CharField(max_length=50, default="", verbose_name="عدد شاخص ۲")
    stat_2_label = models.CharField(max_length=100, default="", verbose_name="عنوان شاخص ۲")

    stat_3_number = models.CharField(max_length=50, default="", verbose_name="عدد شاخص ۳")
    stat_3_label = models.CharField(max_length=100, default="", verbose_name="عنوان شاخص ۳")

    # کنسول شبیه‌ساز مهندسی هوش مصنوعی (سمت چپ)
    console_filename = models.CharField(max_length=100, default="", verbose_name="نام فایل کنسول")
    console_prompt_label = models.CharField(max_length=100, default="", verbose_name="برچسب پرامپت")
    console_prompt_text = models.TextField(default="", verbose_name="متن پرامپت مهندسی")
    vector_store_value = models.CharField(max_length=100, default="", verbose_name="مقدار دیتابیس برداری")
    llm_model_value = models.CharField(max_length=100, default="", verbose_name="نسخه مدل فاین‌تیون‌شده")

    # کارت شناور فلاتر
    floating_card_title = models.CharField(max_length=100, default="", verbose_name="عنوان کارت شناور")
    floating_card_subtitle = models.CharField(max_length=100, default="", verbose_name="زیرعنوان کارت شناور")

    # --- تنظیمات ویدیوی پس‌زمینه هیرو ---
    background_video = models.FileField(
        upload_to='hero/videos/',
        blank=True,
        null=True,
        verbose_name="ویدیوی پس‌زمینه (MP4)",
        help_text="اگر خالی باشد، به‌صورت پیش‌فرض از static/video/atra_hero.mp4 استفاده می‌شود."
    )
    use_default_static_video = models.BooleanField(
        default=True,
        verbose_name="استفاده از ویدیوی پیش‌فرض (atra_hero.mp4)"
    )
    show_console_window = models.BooleanField(
        default=False,
        verbose_name="نمایش پنجره شبیه‌ساز (سمت چپ)",
        help_text="برای نمایش تمیز نوشته‌ها روی ویدیو، این تیک را بردارید."
    )

    is_active = models.BooleanField(default=True, verbose_name="فعال باشد؟")
    updated_at = models.DateTimeField(auto_now=True, verbose_name="تاریخ بروزرسانی")

    class Meta:
        verbose_name = "تنظیمات هیرو و سئو صفحه اصلی"
        verbose_name_plural = "تنظیمات هیرو و سئو صفحه اصلی"

    def __str__(self):
        return f"هیرو صفحه اصلی (آخرین ویرایش: {self.updated_at.strftime('%Y-%m-%d %H:%M')})"



class PillarCard(models.Model):
    """کارت‌های ۴ ستون اصلی فناوری در صفحه اصلی"""
    title = models.CharField(max_length=150, verbose_name="عنوان کارت")
    description = models.TextField(
        help_text="می‌توانید از تگ‌های HTML مانند <span class='tech-tag'>...</span> استفاده کنید.",
        verbose_name="متن توضیحات"
    )
    svg_icon = models.TextField(
        blank=True,
        null=True,
        help_text="کد خام SVG آیکون را اینجا قرار دهید.",
        verbose_name="کد SVG آیکون"
    )
    order = models.PositiveIntegerField(default=1, verbose_name="ترتیب نمایش")
    is_active = models.BooleanField(default=True, verbose_name="فعال باشد؟")

    class Meta:
        verbose_name = "کارت ستون فناوری"
        verbose_name_plural = "کارت‌های ستون فناوری"
        ordering = ['order']

    def __str__(self):
        return self.title


class BentoProductionSection(models.Model):
    """مدیریت بخش بنتو گرید استقرار هوش مصنوعی در پروداکشن"""
    badge_text = models.CharField(
        max_length=150,
        default="پایپ‌لاین هوش مصنوعی در محیط پروداکشن",
        verbose_name="متن بج هدر"
    )
    title_regular = models.CharField(
        max_length=150,
        default="استقرار هوش مصنوعی؛",
        verbose_name="متن ساده عنوان"
    )
    title_gradient = models.CharField(
        max_length=150,
        default="از نظریه تا زیرساخت عملیاتی",
        verbose_name="متن گرادینت عنوان"
    )
    subtitle = models.TextField(
        default="حل چالش‌های کلیدی سیستم‌های هوش مصنوعی: کاهش هزینه توکن، کمینه‌سازی تاخیر (Latency)، حذف خطای توهم و حفظ امنیت داده‌های شرکتی",
        verbose_name="توضیح زیر عنوان"
    )

    # کارت ۱: RAG
    rag_badge = models.CharField(max_length=100, default="بازیابی هوشمند و پایگاه دانش", verbose_name="بج کارت RAG")
    rag_title = models.CharField(max_length=150, default="معماری داده‌محور RAG", verbose_name="عنوان کارت RAG")
    rag_desc = models.TextField(
        default="تبدیل اسناد، پایگاه‌های داده و مکاتبات سازمانی به بردارهای معنایی، ذخیره در پایگاه‌های برداری (<span class=\"tech-tag-accent\">ChromaDB / Qdrant / pgvector</span>) و پیاده‌سازی متدهای <span class=\"tech-tag-accent\">Hybrid Search</span> و <span class=\"tech-tag-accent\">Re-ranking</span> برای پاسخ‌دهی کاملاً منطبق بر اسناد سازمانی.",
        verbose_name="متن کارت RAG"
    )
    rag_image = models.ImageField(
        upload_to="bento/",
        blank=True,
        null=True,
        verbose_name="آپلود تصویر کارت RAG"
    )
    rag_image_alt = models.CharField(
        max_length=250,
        default="معماری پایگاه دانش RAG و پایگاه داده برداری Qdrant و pgvector در آتراوب",
        verbose_name="متن جایگزین سئو تصویر RAG (Alt Text)"
    )

    # کارت ۲: Fine-Tuning
    finetune_badge = models.CharField(max_length=100, default="بومی‌سازی و سفارشی‌سازی وزن‌ها",
                                      verbose_name="بج کارت فاین‌تیونینگ")
    finetune_title = models.CharField(max_length=150, default="Fine-Tuning با LoRA و QLoRA",
                                      verbose_name="عنوان کارت فاین‌تیونینگ")
    finetune_desc = models.TextField(
        default="بازآموزی مدل‌های زبانی متن‌باز (<span class=\"tech-tag-accent\">Llama, Mistral, Qwen</span>) جهت تطبیق لحن، یادگیری ساختارهای دستوری اختصاصی و کاهش مصرف منابع سرور با تکنیک‌های مدرن کوانتیزه‌سازی (<span class=\"tech-tag-accent\">4-bit / 8-bit Quantization</span>).",
        verbose_name="متن کارت فاین‌تیونینگ"
    )
    finetune_image = models.ImageField(
        upload_to="bento/",
        blank=True,
        null=True,
        verbose_name="آپلود تصویر کارت فاین‌تیونینگ"
    )
    finetune_image_alt = models.CharField(
        max_length=250,
        default="تنظیم دقیق و فاین‌تیونینگ مدل‌های زبانی بزرگ LLM با متد LoRA و QLoRA",
        verbose_name="متن جایگزین سئو تصویر فاین‌تیونینگ (Alt Text)"
    )

    # کارت ۳: کارت بزرگ سرتاسری (End-to-End)
    fullstack_badge = models.CharField(max_length=100, default="یکپارچه‌سازی سرتاسری (End-to-End)",
                                       verbose_name="بج کارت فول‌استک")
    fullstack_title = models.CharField(max_length=150, default="بک‌اند جنگو، استریم داده و رابط کاربری فلاتر",
                                       verbose_name="عنوان کارت فول‌استک")
    fullstack_desc = models.TextField(
        default="تبدیل خروجی مدل‌های هوش مصنوعی به محصولی پایدار و آماده پروداکشن؛ طراحی وب‌سرویس‌های ناهمگام با جنگو، پیاده‌سازی مکانیزم استریم آنی توکن‌ها (<span class=\"tech-tag-accent\">Token Streaming</span> با <span class=\"tech-tag-accent\">SSE</span> و <span class=\"tech-tag-accent\">WebSockets</span>) و ساخت کلاینت‌های نیتیو در فلاتر همراه با کنترل سهمیه مصرف، احراز هویت پیامکی و مدیریت بهینه حافظه.",
        verbose_name="متن کارت فول‌استک"
    )
    fullstack_image = models.ImageField(
        upload_to="bento/",
        blank=True,
        null=True,
        verbose_name="آپلود تصویر کارت فول‌استک"
    )
    fullstack_image_alt = models.CharField(
        max_length=250,
        default="توسعه نرم‌افزار فول‌استک با بک‌اند Django و اپلیکیشن Flutter متصل به هوش مصنوعی",
        verbose_name="متن جایگزین سئو تصویر فول‌استک (Alt Text)"
    )
    fullstack_feature_1 = models.CharField(
        max_length=255,
        default="سیستم‌های تولید تصویر، عکاسی مجازی و فیس‌استودیو (<span class=\"tech-tag-accent\">Generative Pipelines</span>)",
        verbose_name="آیتم چک‌لیست ۱"
    )
    fullstack_feature_2 = models.CharField(
        max_length=255,
        default="پیکربندی سرورهای لینوکس، <span class=\"tech-tag-accent\">Nginx, Gunicorn, Docker</span> و مدیریت امن کلیدهای API",
        verbose_name="آیتم چک‌لیست ۲"
    )

    is_active = models.BooleanField(default=True, verbose_name="فعال باشد؟")
    updated_at = models.DateTimeField(auto_now=True, verbose_name="تاریخ بروزرسانی")

    class Meta:
        verbose_name = "بنتو گرید استقرار هوش مصنوعی"
        verbose_name_plural = "بنتو گرید استقرار هوش مصنوعی"

    def __str__(self):
        return f"بنتو گرید هوش مصنوعی (بروزرسانی: {self.updated_at.strftime('%Y-%m-%d')})"


class OfflineFirstSection(models.Model):
    """مدیریت بخش معماری Offline-First صفحه اصلی"""
    title_regular = models.CharField(
        max_length=150,
        default="معماری Offline-First،",
        verbose_name="بخش اول عنوان"
    )
    title_highlight = models.CharField(
        max_length=150,
        default="تداوم عملکرد اپلیکیشن بدون اینترنت",
        verbose_name="متن هایلایت عنوان"
    )
    description = models.TextField(
        default="یکی از بزرگ‌ترین چالش‌های اپلیکیشن‌های تجاری و سازمانی، ناپایداری یا قطعی اینترنت است. در <a href=\"/flutter-mobile-app/\" style=\"color: #047857; font-weight: 700; text-decoration: underline;\">توسعه اپلیکیشن موبایل با Flutter</a> از پایگاه داده‌های محلی (<span class=\"tech-tag-accent\">SQLite / Hive</span>) و صف همگام‌سازی استفاده می‌کنیم تا کاربر بدون اختلال داده‌ها را ثبت کند و سیستم در اولین اتصال، اطلاعات را به صورت هوشمند با سرور <span class=\"tech-tag-accent\">Django</span> سینک کند.",
        verbose_name="متن توضیحات"
    )

    # ویژگی‌های چهارگانه
    feature_1_icon = models.CharField(max_length=20, default="⚡", verbose_name="آیکون ویژگی ۱")
    feature_1_text = models.CharField(max_length=100, default="کش و پایگاه داده محلی (SQLite)",
                                      verbose_name="عنوان ویژگی ۱")

    feature_2_icon = models.CharField(max_length=20, default="🔄", verbose_name="آیکون ویژگی ۲")
    feature_2_text = models.CharField(max_length=100, default="سینک دوطرفه و حل خودکار تعارض",
                                      verbose_name="عنوان ویژگی ۲")

    feature_3_icon = models.CharField(max_length=20, default="🛡️", verbose_name="آیکون ویژگی ۳")
    feature_3_text = models.CharField(max_length=100, default="رمزنگاری داده‌ها در لایه کلاینت",
                                      verbose_name="عنوان ویژگی ۳")

    feature_4_icon = models.CharField(max_length=20, default="🚀", verbose_name="آیکون ویژگی ۴")
    feature_4_text = models.CharField(max_length=100, default="حذف خطای لودینگ و تایم‌اوت شبکه",
                                      verbose_name="عنوان ویژگی ۴")

    footer_note = models.CharField(
        max_length=255,
        default="ترکیب قدرت پردازش ابری بک‌اند Django با استقلال کامل کلاینت در اپلیکیشن‌های Flutter.",
        verbose_name="یادداشت پایانی"
    )
    image = models.ImageField(
        upload_to="offline_first/",
        blank=True,
        null=True,
        verbose_name="آپلود تصویر داشبورد Offline-First"
    )
    image_alt = models.CharField(
        max_length=250,
        default="معماری اپلیکیشن Offline-First در فلاتر و همگام‌سازی پایگاه داده محلی با سرور جنگو",
        verbose_name="متن جایگزین سئو تصویر (Alt Text)"
    )

    is_active = models.BooleanField(default=True, verbose_name="فعال باشد؟")
    updated_at = models.DateTimeField(auto_now=True, verbose_name="تاریخ بروزرسانی")

    class Meta:
        verbose_name = "تنظیمات بخش Offline-First"
        verbose_name_plural = "تنظیمات بخش Offline-First"

    def __str__(self):
        return f"بخش Offline-First (بروزرسانی: {self.updated_at.strftime('%Y-%m-%d')})"


class ShowcaseProject(models.Model):
    """مدیریت کارت‌های نمونه‌کار و محصولات پیاده‌سازی‌شده در صفحه اصلی"""
    badge = models.CharField(
        max_length=100,
        verbose_name="بج دسته‌بندی پروژه (مثلاً: GenAI & Flutter)"
    )
    title = models.CharField(
        max_length=150,
        verbose_name="عنوان سئوشده پروژه"
    )
    excerpt = models.TextField(
        verbose_name="توضیحات فنی و دستاوردهای پروژه"
    )
    tech_stack = models.CharField(
        max_length=200,
        verbose_name="استک فنی (تکنولوژی‌ها)"
    )
    project_url = models.CharField(
        max_length=255,
        default="/portfolio/",
        verbose_name="لینک صفحه جزئیات پروژه یا نمونه‌کارها"
    )
    image = models.ImageField(
        upload_to="projects/",
        blank=True,
        null=True,
        verbose_name="آپلود تصویر کاور پروژه"
    )
    image_alt = models.CharField(
        max_length=250,
        verbose_name="متن جایگزین سئو تصویر (Alt Text)"
    )
    order = models.PositiveIntegerField(
        default=1,
        verbose_name="ترتیب نمایش"
    )
    is_active = models.BooleanField(
        default=True,
        verbose_name="فعال باشد؟"
    )
    created_at = models.DateTimeField(
        auto_now_add=True,
        verbose_name="تاریخ ایجاد"
    )

    class Meta:
        ordering = ['order', '-created_at']
        verbose_name = "پروژه صفحه اصلی"
        verbose_name_plural = "پروژه‌های صفحه اصلی"

    def __str__(self):
        return f"{self.order}. {self.title}"


class AIModelShowcase(models.Model):
    """مدل‌های هوش مصنوعی عملیاتی در صفحه اصلی"""
    title = models.CharField(max_length=150, verbose_name="عنوان فارسی کارت")
    subtitle_en = models.CharField(max_length=150, verbose_name="عنوان انگلیسی (زیرعنوان)")
    stack_tag = models.CharField(max_length=100, verbose_name="تگ بالای کارت (تکنولوژی‌ها)")
    description = models.TextField(verbose_name="متن توضیحات")
    chips = models.CharField(
        max_length=300,
        help_text="تگ‌های کوچک را با کاما جدا کنید. مثال: Hybrid Search, Fine-Tuning با LoRA",
        verbose_name="چیپ‌ها و برچسب‌های فنی"
    )
    action_text = models.CharField(max_length=100, default="سفارش راه‌اندازی", verbose_name="متن دکمه")
    is_featured = models.BooleanField(
        default=False,
        verbose_name="کارت ویژه (دارای افکت درخشان و ریبون)؟"
    )
    featured_ribbon_text = models.CharField(
        max_length=80,
        blank=True,
        default="پرتقاضاترین راهکار",
        verbose_name="متن ریبون ویژه"
    )
    order = models.PositiveIntegerField(default=1, verbose_name="ترتیب نمایش")
    is_active = models.BooleanField(default=True, verbose_name="فعال باشد؟")

    class Meta:
        verbose_name = "کارت ویترین هوش مصنوعی"
        verbose_name_plural = "کارت‌های ویترین هوش مصنوعی"
        ordering = ['order']

    def __str__(self):
        return f"{self.title} ({self.subtitle_en})"

    def get_chips_list(self):
        """تبدیل رشته جدا شده با کاما به لیست"""
        if self.chips:
            return [chip.strip() for chip in self.chips.split(',') if chip.strip()]
        return []


class FAQItem(models.Model):
    """پرسش و پاسخ‌های فنی و معماری صفحه اصلی"""
    question = models.CharField(max_length=300, verbose_name="متن پرسش")
    answer = models.TextField(
        help_text="می‌توانید از تگ‌های <strong> یا لینک در متن پاسخ استفاده کنید.",
        verbose_name="متن پاسخ کامل"
    )
    is_highlight = models.BooleanField(
        default=False,
        verbose_name="هایلایت نئونی (استایل ویژه highlight-offline)؟"
    )
    order = models.PositiveIntegerField(default=1, verbose_name="ترتیب نمایش")
    is_active = models.BooleanField(default=True, verbose_name="فعال باشد؟")

    class Meta:
        verbose_name = "سوال متداول (FAQ)"
        verbose_name_plural = "سوالات متداول (FAQ)"
        ordering = ['order']

    def __str__(self):
        return self.question[:60]


from django.conf import settings


class Newsletter(models.Model):
    """مدل ذخیره ایمیل‌های عضویت در خبرنامه"""
    email = models.EmailField(unique=True, verbose_name="ایمیل")
    created_at = models.DateTimeField(auto_now_add=True, verbose_name="تاریخ عضویت")

    class Meta:
        verbose_name = "عضو خبرنامه"
        verbose_name_plural = "اعضای خبرنامه"
        ordering = ['-created_at']

    def __str__(self):
        return self.email


class Ticket(models.Model):
    """مدل ذخیره تیکت‌ها و بریف‌های پروژه‌ها"""
    DEPARTMENT_CHOICES = (
        ('general', 'مشاوره عمومی و همکاری'),
        ('backend', 'بک‌اند و معماری Django'),
        ('flutter', 'اپلیکیشن Flutter'),
        ('ai_rag', 'هوش مصنوعی و سیستم‌های RAG / LLM'),
        ('devops', 'سرور، لینوکس و استقرار'),
    )

    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        verbose_name="کاربر"
    )
    name = models.CharField(max_length=150, verbose_name="نام و نام خانوادگی")
    phone = models.CharField(max_length=20, verbose_name="شماره تماس")
    department = models.CharField(
        max_length=50,
        choices=DEPARTMENT_CHOICES,
        default='general',
        blank=True,
        null=True,
        verbose_name="دپارتمان / حوزه فنی"
    )
    subject = models.CharField(max_length=250, blank=True, null=True, verbose_name="موضوع")
    message = models.TextField(verbose_name="متن پیام / شرح پروژه")
    created_at = models.DateTimeField(auto_now_add=True, verbose_name="تاریخ ثبت")
    is_checked = models.BooleanField(default=False, verbose_name="بررسی شده؟")

    class Meta:
        verbose_name = "تیکت / بریف پروژه"
        verbose_name_plural = "تیکت‌ها و بریف‌ها"
        ordering = ['-created_at']

    def __str__(self):
        return f"{self.name} - {self.phone}"


class SecurityTrapLog(models.Model):
    """ثبت لاگ متجاوزانی که وارد تله /admin/ شده‌اند"""
    ip_address = models.GenericIPAddressField(verbose_name="آدرس آی‌پی")
    user_agent = models.TextField(blank=True, null=True, verbose_name="مشخصات دستگاه و مرورگر")
    path_attempted = models.CharField(max_length=255, default="/admin/", verbose_name="مسیر مورد نظر")
    timestamp = models.DateTimeField(auto_now_add=True, verbose_name="زمان وقوع نفوذ")

    class Meta:
        verbose_name = "لاگ تلاش نفوذ (Honeypot)"
        verbose_name_plural = "لاگ‌های تله امنیتی"
        ordering = ['-timestamp']

    def __str__(self):
        return f"نفوذ از آی‌پی {self.ip_address} در {self.timestamp.strftime('%Y-%m-%d %H:%M')}"


class SupportRoom(models.Model):
    """اتاق گفتگوی پشتیبانی آنلاین اختصاصی هر کاربر"""
    user = models.OneToOneField(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='support_room',
        verbose_name="کاربر"
    )
    created_at = models.DateTimeField(auto_now_add=True, verbose_name="تاریخ ایجاد")
    updated_at = models.DateTimeField(auto_now=True, verbose_name="آخرین پیام")
    is_active = models.BooleanField(default=True, verbose_name="گفتگو باز است؟")

    class Meta:
        verbose_name = "اتاق چت پشتیبانی"
        verbose_name_plural = "اتاق‌های چت پشتیبانی"
        ordering = ['-updated_at']

    def __str__(self):
        phone = getattr(self.user, 'phone', self.user.username)
        return f"چت پشتیبانی: {phone}"


class SupportMessage(models.Model):
    """پیام‌های ردوبدل‌شده در چت آنلاین"""
    room = models.ForeignKey(
        SupportRoom,
        on_delete=models.CASCADE,
        related_name='messages',
        verbose_name="اتاق گفتگو"
    )
    sender = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        verbose_name="فرستنده"
    )
    is_admin = models.BooleanField(default=False, verbose_name="ارسال توسط پشتیبان/ادمین؟")
    text = models.TextField(verbose_name="متن پیام")
    is_read = models.BooleanField(default=False, verbose_name="خوانده شده؟")
    created_at = models.DateTimeField(auto_now_add=True, verbose_name="زمان ارسال")

    class Meta:
        verbose_name = "پیام پشتیبانی"
        verbose_name_plural = "پیام‌های پشتیبانی"
        ordering = ['created_at']

    def __str__(self):
        role = "پشتیبان" if self.is_admin else "کاربر"
        return f"[{role}] {self.text[:40]}"
