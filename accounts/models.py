from django.contrib.auth.models import AbstractUser
from django.db import models


class User(AbstractUser):
    """مدل کاربر سفارشی"""
    email = models.EmailField(unique=True, verbose_name='ایمیل')
    phone = models.CharField(max_length=11, blank=True, null=True, verbose_name='شماره تماس')
    balance = models.DecimalField(max_digits=10, decimal_places=2, default=0, verbose_name='موجودی')
    created_at = models.DateTimeField(auto_now_add=True, verbose_name='تاریخ عضویت')
    updated_at = models.DateTimeField(auto_now=True, verbose_name='آخرین بروزرسانی')

    class Meta:
        verbose_name = 'کاربر'
        verbose_name_plural = 'کاربران'
        ordering = ['-created_at']

    def __str__(self):
        return self.username

