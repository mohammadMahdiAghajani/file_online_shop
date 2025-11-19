from django.db import models
from django.contrib.auth import get_user_model
from files.models import File

User = get_user_model()


class Order(models.Model):
    """مدل سفارش"""
    ORDER_STATUS_CHOICES = [
        ('pending', 'در انتظار پرداخت'),
        ('completed', 'تکمیل شده'),
        ('cancelled', 'لغو شده'),
    ]

    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='orders', verbose_name='کاربر')
    total_amount = models.DecimalField(max_digits=10, decimal_places=2, verbose_name='مبلغ کل')
    status = models.CharField(max_length=10, choices=ORDER_STATUS_CHOICES, default='pending', verbose_name='وضعیت')
    created_at = models.DateTimeField(auto_now_add=True, verbose_name='تاریخ ایجاد')
    updated_at = models.DateTimeField(auto_now=True, verbose_name='آخرین بروزرسانی')

    class Meta:
        verbose_name = 'سفارش'
        verbose_name_plural = 'سفارش‌ها'
        ordering = ['-created_at']

    def __str__(self):
        return f'سفارش {self.id} - {self.user.username}'


class OrderItem(models.Model):
    """مدل آیتم‌های سفارش"""
    order = models.ForeignKey(Order, on_delete=models.CASCADE, related_name='items', verbose_name='سفارش')
    file = models.ForeignKey(File, on_delete=models.CASCADE, related_name='order_items', verbose_name='فایل')
    price = models.DecimalField(max_digits=10, decimal_places=2, verbose_name='قیمت')
    created_at = models.DateTimeField(auto_now_add=True, verbose_name='تاریخ ایجاد')

    class Meta:
        verbose_name = 'آیتم سفارش'
        verbose_name_plural = 'آیتم‌های سفارش'
        unique_together = ['order', 'file']

    def __str__(self):
        return f'{self.order} - {self.file.title}'


class Purchase(models.Model):
    """مدل خریدهای کاربر (بعد از تایید پرداخت)"""
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='purchases', verbose_name='کاربر')
    file = models.ForeignKey(File, on_delete=models.CASCADE, related_name='purchases', verbose_name='فایل')
    order = models.ForeignKey(Order, on_delete=models.CASCADE, related_name='purchases', verbose_name='سفارش')
    download_key = models.CharField(max_length=64, unique=True, verbose_name='کلید دانلود')
    purchased_at = models.DateTimeField(auto_now_add=True, verbose_name='تاریخ خرید')

    class Meta:
        verbose_name = 'خرید'
        verbose_name_plural = 'خریدها'
        unique_together = ['user', 'file']
        ordering = ['-purchased_at']

    def __str__(self):
        return f'{self.user.username} - {self.file.title}'

