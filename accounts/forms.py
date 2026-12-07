import re
from django import forms
from django.core.validators import RegexValidator, MinLengthValidator
from .models import Profile


class PhoneAuthForm(forms.Form):
    phone = forms.CharField(
        max_length=11,
        label="شماره موبایل",
        widget=forms.TextInput(attrs={
            'placeholder': '09123456789',
            'class': 'form-control',
            'id': 'phone-input',
            'dir': 'ltr',
            'inputmode': 'tel',
            'autocomplete': 'tel',
            'autofocus': 'autofocus',
        })
    )

    def clean_phone(self):
        phone = self.cleaned_data.get('phone', '').strip()
        persian_digits = '۰۱۲۳۴۵۶۷۸۹'
        arabic_digits = '٠١٢٣٤٥٦٧٨٩'
        for i in range(10):
            phone = phone.replace(persian_digits[i], str(i)).replace(arabic_digits[i], str(i))

        if not re.match(r'^09\d{9}$', phone):
            raise forms.ValidationError("شماره موبایل باید ۱۱ رقم باشد و با 09 شروع شود.")
        return phone


class CheckoutProfileForm(forms.ModelForm):
    province = forms.CharField(
        min_length=3, max_length=50,
        validators=[RegexValidator(r'^[\u0600-\u06FF\s]+$', message="استان باید فقط شامل حروف فارسی باشد.")],
        label="استان"
    )
    city = forms.CharField(
        min_length=3, max_length=50,
        validators=[RegexValidator(r'^[\u0600-\u06FF\s]+$', message="شهر باید فقط شامل حروف فارسی باشد.")],
        label="شهر"
    )

    class Meta:
        model = Profile
        fields = ['first_name', 'last_name', 'national_code', 'address', 'postal_code']

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['first_name'].validators.extend([
            MinLengthValidator(3, message="نام باید حداقل ۳ حرف باشد."),
            RegexValidator(r'^[\u0600-\u06FF\s]+$', message="نام باید فقط شامل حروف فارسی باشد.")
        ])

        self.fields['last_name'].validators.extend([
            MinLengthValidator(3, message="نام خانوادگی باید حداقل ۳ حرف باشد."),
            RegexValidator(r'^[\u0600-\u06FF\s]+$', message="نام خانوادگی باید فقط شامل حروف فارسی باشد.")
        ])

        self.fields['address'].validators.extend([
            MinLengthValidator(10, message="آدرس باید حداقل ۱۰ حرف باشد."),
            RegexValidator(r'^[\u0600-\u06FF\s]+$', message="آدرس باید فقط شامل حروف فارسی باشد.")
        ])

    def clean_national_code(self):
        national_code = self.cleaned_data.get('national_code')
        if not national_code.isdigit() or len(national_code) != 10:
            raise forms.ValidationError("کد ملی باید دقیقاً ۱۰ رقم عدد باشد.")
        return national_code

    def clean_postal_code(self):
        postal_code = self.cleaned_data.get('postal_code')
        if not postal_code.isdigit() or len(postal_code) != 10:
            raise forms.ValidationError("کد پستی باید دقیقاً ۱۰ رقم عدد باشد.")
        return postal_code