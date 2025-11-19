from django import forms
from django.contrib.auth.forms import UserCreationForm, AuthenticationForm
from .models import User


class UserRegistrationForm(UserCreationForm):
    """فرم ثبت‌نام کاربر"""
    email = forms.EmailField(
        required=True, 
        label='ایمیل',
        widget=forms.EmailInput(attrs={
            'class': 'form-control',
            'placeholder': 'آدرس ایمیل خود را وارد کنید',
            'style': 'padding-right: 40px;'
        })
    )
    phone = forms.CharField(
        max_length=11, 
        required=False, 
        label='شماره تماس',
        widget=forms.TextInput(attrs={
            'class': 'form-control',
            'placeholder': '09xxxxxxxxx',
            'style': 'padding-right: 40px;'
        })
    )

    class Meta:
        model = User
        fields = ('username', 'email', 'phone', 'password1', 'password2')

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['username'].label = 'نام کاربری'
        self.fields['username'].widget.attrs.update({
            'class': 'form-control',
            'placeholder': 'نام کاربری مورد نظر',
            'style': 'padding-right: 40px;'
        })
        self.fields['password1'].label = 'رمز عبور'
        self.fields['password1'].widget.attrs.update({
            'class': 'form-control',
            'placeholder': 'رمز عبور خود را وارد کنید',
            'style': 'padding-right: 40px;'
        })
        self.fields['password2'].label = 'تکرار رمز عبور'
        self.fields['password2'].widget.attrs.update({
            'class': 'form-control',
            'placeholder': 'رمز عبور را تکرار کنید',
            'style': 'padding-right: 40px;'
        })


class UserLoginForm(AuthenticationForm):
    """فرم ورود کاربر"""
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['username'].label = 'نام کاربری'
        self.fields['username'].widget.attrs.update({
            'class': 'form-control',
            'placeholder': 'نام کاربری',
            'style': 'padding-right: 40px;'
        })
        self.fields['password'].label = 'رمز عبور'
        self.fields['password'].widget.attrs.update({
            'class': 'form-control',
            'placeholder': 'رمز عبور',
            'style': 'padding-right: 40px;'
        })


class ProfileForm(forms.ModelForm):
    """فرم ویرایش پروفایل کاربر"""

    class Meta:
        model = User
        fields = ('first_name', 'last_name', 'username', 'email', 'phone')
        widgets = {
            'first_name': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'نام'
            }),
            'last_name': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'نام خانوادگی'
            }),
            'username': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'نام کاربری'
            }),
            'email': forms.EmailInput(attrs={
                'class': 'form-control',
                'placeholder': 'ایمیل'
            }),
            'phone': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': '09xxxxxxxxx'
            }),
        }

    def clean_email(self):
        email = self.cleaned_data['email']
        qs = User.objects.exclude(pk=self.instance.pk)
        if qs.filter(email__iexact=email).exists():
            raise forms.ValidationError('این ایمیل قبلاً ثبت شده است.')
        return email
