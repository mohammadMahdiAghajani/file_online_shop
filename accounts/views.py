from django.conf import settings
from django.contrib import messages
from django.contrib.auth import login, logout
from django.contrib.auth.decorators import login_required
from django.shortcuts import redirect, render
from rest_framework_simplejwt.tokens import RefreshToken

from .forms import ProfileForm, UserLoginForm, UserRegistrationForm


def _set_jwt_cookies(response, user):
    """ذخیره توکن‌ها در کوکی‌های HttpOnly برای استفاده در API"""
    refresh = RefreshToken.for_user(user)
    access_token = refresh.access_token
    secure_cookie = not settings.DEBUG
    response.set_cookie(
        'access_token',
        str(access_token),
        max_age=int(settings.SIMPLE_JWT['ACCESS_TOKEN_LIFETIME'].total_seconds()),
        httponly=True,
        secure=secure_cookie,
        samesite='Lax',
        path='/',
    )
    response.set_cookie(
        'refresh_token',
        str(refresh),
        max_age=int(settings.SIMPLE_JWT['REFRESH_TOKEN_LIFETIME'].total_seconds()),
        httponly=True,
        secure=secure_cookie,
        samesite='Lax',
        path='/',
    )
    return response


def _clear_jwt_cookies(response):
    response.delete_cookie('access_token', path='/')
    response.delete_cookie('refresh_token', path='/')
    return response


def register_view(request):
    """نمایش فرم ثبت‌نام"""
    if request.method == 'POST':
        form = UserRegistrationForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)
            messages.success(request, 'ثبت‌نام با موفقیت انجام شد.')
            response = redirect('accounts:profile')
            return _set_jwt_cookies(response, user)
    else:
        form = UserRegistrationForm()
    return render(request, 'accounts/register.html', {'form': form})


def login_view(request):
    """نمایش فرم ورود"""
    if request.method == 'POST':
        form = UserLoginForm(request, data=request.POST)
        if form.is_valid():
            user = form.get_user()
            login(request, user)
            messages.success(request, 'با موفقیت وارد شدید.')
            response = redirect('accounts:profile')
            return _set_jwt_cookies(response, user)
    else:
        form = UserLoginForm()
    return render(request, 'accounts/login.html', {'form': form})


@login_required
def logout_view(request):
    """خروج از حساب کاربری"""
    logout(request)
    messages.success(request, 'با موفقیت خارج شدید.')
    response = redirect('files:home')
    return _clear_jwt_cookies(response)


@login_required
def profile_view(request):
    """نمایش پروفایل کاربر"""
    from files.models import File
    from orders.models import Order, Purchase
    
    # فرم ویرایش پروفایل
    if request.method == 'POST':
        profile_form = ProfileForm(request.POST, instance=request.user)
        if profile_form.is_valid():
            profile_form.save()
            messages.success(request, 'اطلاعات پروفایل با موفقیت بروزرسانی شد.')
            return redirect('accounts:profile')
        else:
            messages.error(request, 'لطفاً خطاهای فرم را بررسی کنید.')
    else:
        profile_form = ProfileForm(instance=request.user)

    # آمارهای کاربر
    files_count = File.objects.filter(seller=request.user).count()
    sales_count = Purchase.objects.filter(file__seller=request.user).count()
    purchases_count = Purchase.objects.filter(user=request.user).count()
    orders_count = Order.objects.filter(user=request.user, status='completed').count()
    
    context = {
        'files_count': files_count,
        'sales_count': sales_count,
        'purchases_count': purchases_count,
        'orders_count': orders_count,
        'profile_form': profile_form,
    }
    return render(request, 'accounts/profile.html', context)

