from django.contrib.auth import get_user_model
from django.core.validators import FileExtensionValidator
from django.db import models
from django.utils.text import slugify

User = get_user_model()

DEFAULT_CATEGORY_CHOICES = [
    ('article', 'مقاله'),
    ('note', 'جزوه'),
    ('code', 'کد (برنامه‌نویسی)'),
    ('dataset', 'دیتاست'),
    ('engineering', 'مهندسی'),
    ('humanities', 'علوم انسانی'),
    ('science', 'علوم تجربی'),
    ('art', 'هنری'),
    ('game', 'بازی'),
    ('medical', 'پزشکی'),
    ('history', 'تاریخی'),
    ('religion', 'مذهبی'),
]


class Category(models.Model):
    """مدل دسته‌بندی فایل‌ها"""
    name = models.CharField(max_length=100, unique=True, verbose_name='نام دسته')
    slug = models.SlugField(unique=True, verbose_name='نامک')
    description = models.TextField(blank=True, verbose_name='توضیحات')
    created_at = models.DateTimeField(auto_now_add=True, verbose_name='تاریخ ایجاد')

    class Meta:
        verbose_name = 'دسته‌بندی'
        verbose_name_plural = 'دسته‌بندی‌ها'
        ordering = ['name']

    def save(self, *args, **kwargs):
        if not self.slug:
            self.slug = slugify(self.name, allow_unicode=True)
        super().save(*args, **kwargs)

    def __str__(self):
        return self.name


class Tag(models.Model):
    """تگ‌های قابل استفاده برای فایل‌ها"""
    name = models.CharField(max_length=50, unique=True, verbose_name='نام')
    slug = models.SlugField(unique=True, verbose_name='نامک')
    created_at = models.DateTimeField(auto_now_add=True, verbose_name='تاریخ ایجاد')

    class Meta:
        verbose_name = 'تگ'
        verbose_name_plural = 'تگ‌ها'
        ordering = ['name']

    def save(self, *args, **kwargs):
        if not self.slug:
            self.slug = slugify(self.name, allow_unicode=True)
        super().save(*args, **kwargs)

    def __str__(self):
        return self.name


class File(models.Model):
    """مدل فایل برای فروش"""
    FILE_STATUS_CHOICES = [
        ('pending', 'در انتظار تایید'),
        ('approved', 'تایید شده'),
        ('rejected', 'رد شده'),
    ]

    title = models.CharField(max_length=200, verbose_name='عنوان')
    description = models.TextField(verbose_name='توضیحات')
    thumbnail = models.ImageField(
        upload_to='thumbnails/%Y/%m/%d/',
        blank=True,
        null=True,
        verbose_name='تصویر شاخص'
    )
    price = models.DecimalField(max_digits=10, decimal_places=2, verbose_name='قیمت')
    categories = models.ManyToManyField(Category, related_name='files', verbose_name='دسته‌بندی‌ها')
    seller = models.ForeignKey(User, on_delete=models.CASCADE, related_name='sold_files', verbose_name='فروشنده')
    status = models.CharField(max_length=10, choices=FILE_STATUS_CHOICES, default='pending', verbose_name='وضعیت')
    download_count = models.IntegerField(default=0, verbose_name='تعداد دانلود')
    tags = models.ManyToManyField(Tag, related_name='files', blank=True, verbose_name='تگ‌ها')
    created_at = models.DateTimeField(auto_now_add=True, verbose_name='تاریخ ایجاد')
    updated_at = models.DateTimeField(auto_now=True, verbose_name='آخرین بروزرسانی')

    class Meta:
        verbose_name = 'فایل'
        verbose_name_plural = 'فایل‌ها'
        ordering = ['-created_at']

    def __str__(self):
        return self.title


class FileImage(models.Model):
    """گالری تصاویر برای هر فایل"""
    file = models.ForeignKey(File, on_delete=models.CASCADE, related_name='images', verbose_name='فایل')
    image = models.ImageField(upload_to='file-images/%Y/%m/%d/', verbose_name='تصویر')
    alt_text = models.CharField(max_length=150, blank=True, verbose_name='متن جایگزین')
    created_at = models.DateTimeField(auto_now_add=True, verbose_name='تاریخ ایجاد')

    class Meta:
        verbose_name = 'تصویر محصول'
        verbose_name_plural = 'تصاویر محصول'
        ordering = ['created_at']

    def __str__(self):
        return f'{self.file.title} - تصویر'


class FileAttachment(models.Model):
    """فایل‌های ضمیمه‌ی هر محصول"""
    allowed_extensions = ['pdf', 'doc', 'docx', 'zip', 'rar', 'mp4', 'mp3']

    file = models.ForeignKey(File, on_delete=models.CASCADE, related_name='attachments', verbose_name='فایل')
    title = models.CharField(max_length=150, verbose_name='عنوان ضمیمه')
    asset = models.FileField(
        upload_to='file-attachments/%Y/%m/%d/',
        validators=[FileExtensionValidator(allowed_extensions=allowed_extensions)],
        verbose_name='فایل ضمیمه'
    )
    is_free = models.BooleanField(default=False, verbose_name='دسترسی رایگان')
    created_at = models.DateTimeField(auto_now_add=True, verbose_name='تاریخ ایجاد')

    class Meta:
        verbose_name = 'ضمیمه فایل'
        verbose_name_plural = 'ضمیمه‌های فایل'
        ordering = ['created_at']

    def __str__(self):
        return f'{self.file.title} - {self.title}'


class FileReview(models.Model):
    """مدل نظرات و امتیازات فایل‌ها"""
    file = models.ForeignKey(File, on_delete=models.CASCADE, related_name='reviews', verbose_name='فایل')
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='reviews', verbose_name='کاربر')
    rating = models.IntegerField(choices=[(i, i) for i in range(1, 6)], verbose_name='امتیاز')
    comment = models.TextField(blank=True, verbose_name='نظر')
    created_at = models.DateTimeField(auto_now_add=True, verbose_name='تاریخ ایجاد')

    class Meta:
        verbose_name = 'نظر'
        verbose_name_plural = 'نظرات'
        unique_together = ['file', 'user']
        ordering = ['-created_at']

    def __str__(self):
        return f'{self.user.username} - {self.file.title}'

