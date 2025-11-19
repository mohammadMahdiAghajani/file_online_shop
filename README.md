# فروشگاه اینترنتی فایل

یک سیستم خرید و فروش فایل‌ها با استفاده از Django و معماری MVC.

## ساختار پروژه

### اپلیکیشن‌ها:
- **accounts**: مدیریت کاربران و احراز هویت
- **files**: مدیریت فایل‌ها و دسته‌بندی‌ها
- **orders**: مدیریت سفارش‌ها و سبد خرید

### مدل‌های اصلی:
- **User**: کاربر سفارشی با موجودی حساب
- **File**: فایل‌های قابل فروش
- **Category**: دسته‌بندی فایل‌ها
- **Order**: سفارش‌ها
- **Purchase**: خریدهای انجام شده
- **FileReview**: نظرات و امتیازات

## نصب و راه‌اندازی

1. ایجاد محیط مجازی:
```bash
python -m venv venv
source venv/bin/activate  # در Windows: venv\Scripts\activate
```

2. نصب وابستگی‌ها:
```bash
pip install -r requirements.txt
```

3. پیکربندی محیط (فایل `.env` در ریشه پروژه):
```
SECRET_KEY=django-insecure-change-me
DEBUG=True
ALLOWED_HOSTS=127.0.0.1,localhost

# تنظیمات MySQL
MYSQL_DATABASE=file_shop
MYSQL_USER=root
MYSQL_PASSWORD=your_password
MYSQL_HOST=127.0.0.1
MYSQL_PORT=3306
```

4. اجرای migrations (Code-First):
```bash
python manage.py makemigrations
python manage.py migrate
```

5. ایجاد کاربر ادمین:
```bash
python manage.py createsuperuser
```

6. اجرای سرور:
```bash
python manage.py runserver
```

## ویژگی‌ها

- ثبت‌نام و ورود کاربران
- آپلود و مدیریت فایل‌ها
- دسته‌بندی فایل‌ها
- سبد خرید
- سیستم خرید با موجودی داخلی
- نظرات و امتیازات
- پنل ادمین Django
- احراز هویت مبتنی بر JWT برای API و کوکی‌های HttpOnly
- پروفایل کاربری با امکان مشاهده و ویرایش اطلاعات
- فونت اختصاصی Pinar برای تجربه کاربری فارسی بهتر

## API

تمامی مسیرهای API با JWT محافظت می‌شوند و از طریق `api/accounts/` در دسترس هستند:

- `POST /api/accounts/auth/register/` ثبت‌نام و دریافت توکن‌ها
- `POST /api/accounts/auth/login/` ورود و دریافت توکن + اطلاعات کاربر
- `POST /api/accounts/auth/refresh/` تجدید توکن دسترسی
- `GET/PUT /api/accounts/profile/` مشاهده و ویرایش اطلاعات کاربر

## نکات مهم

- فایل‌ها در پوشه `media/files/` ذخیره می‌شوند
- تصاویر شاخص در `media/thumbnails/` ذخیره می‌شوند
- برای تولید SECRET_KEY مناسب در production، از `django.core.management.utils.get_random_secret_key()` استفاده کنید

