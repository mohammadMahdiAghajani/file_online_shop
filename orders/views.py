from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.db import transaction
from django.utils.crypto import get_random_string
from .models import Order, OrderItem, Purchase
from files.models import File


@login_required
def add_to_cart_view(request, file_id):
    """افزودن فایل به سبد خرید"""
    file_obj = get_object_or_404(File, pk=file_id, status='approved')
    
    # بررسی اینکه کاربر فایل را قبلاً خریده است
    if Purchase.objects.filter(user=request.user, file=file_obj).exists():
        messages.warning(request, 'شما قبلاً این فایل را خریداری کرده‌اید.')
        return redirect('files:file_detail', pk=file_id)
    
    # بررسی اینکه فایل متعلق به خود کاربر نباشد
    if file_obj.seller == request.user:
        messages.error(request, 'شما نمی‌توانید فایل خود را خریداری کنید.')
        return redirect('files:file_detail', pk=file_id)
    
    # ایجاد یا دریافت سفارش در انتظار پرداخت
    order, created = Order.objects.get_or_create(
        user=request.user,
        status='pending',
        defaults={'total_amount': 0}
    )
    
    # بررسی اینکه آیتم قبلاً در سبد خرید نیست
    if not OrderItem.objects.filter(order=order, file=file_obj).exists():
        OrderItem.objects.create(order=order, file=file_obj, price=file_obj.price)
        order.total_amount += file_obj.price
        order.save()
        messages.success(request, 'فایل به سبد خرید اضافه شد.')
    else:
        messages.info(request, 'این فایل قبلاً در سبد خرید شما وجود دارد.')
    
    return redirect('orders:cart')


@login_required
def cart_view(request):
    """نمایش سبد خرید"""
    try:
        order = Order.objects.get(user=request.user, status='pending')
        items = order.items.all()
    except Order.DoesNotExist:
        order = None
        items = []
    
    context = {
        'order': order,
        'items': items,
    }
    return render(request, 'orders/cart.html', context)


@login_required
def remove_from_cart_view(request, item_id):
    """حذف فایل از سبد خرید"""
    item = get_object_or_404(OrderItem, pk=item_id, order__user=request.user, order__status='pending')
    order = item.order
    order.total_amount -= item.price
    order.save()
    item.delete()
    
    messages.success(request, 'فایل از سبد خرید حذف شد.')
    return redirect('orders:cart')


@login_required
@transaction.atomic
def checkout_view(request):
    """تسویه حساب و خرید"""
    try:
        order = Order.objects.select_for_update().get(user=request.user, status='pending')
    except Order.DoesNotExist:
        messages.error(request, 'سبد خرید شما خالی است.')
        return redirect('orders:cart')
    
    items = order.items.all()
    if not items.exists():
        messages.error(request, 'سبد خرید شما خالی است.')
        return redirect('orders:cart')
    
    # بررسی موجودی کاربر
    if request.user.balance < order.total_amount:
        messages.error(request, 'موجودی شما کافی نیست. لطفاً حساب خود را شارژ کنید.')
        return redirect('orders:cart')
    
    # انجام تراکنش
    request.user.balance -= order.total_amount
    request.user.save()
    
    # پرداخت به فروشندگان
    for item in items:
        item.file.seller.balance += item.price
        item.file.seller.save()
        item.file.download_count += 1
        item.file.save()
        
        # ایجاد رکورد خرید
        download_key = get_random_string(64)
        Purchase.objects.create(
            user=request.user,
            file=item.file,
            order=order,
            download_key=download_key
        )
    
    # تغییر وضعیت سفارش
    order.status = 'completed'
    order.save()
    
    messages.success(request, 'خرید شما با موفقیت انجام شد.')
    return redirect('orders:my_orders')


@login_required
def my_orders_view(request):
    """لیست سفارش‌های کاربر"""
    orders = Order.objects.filter(user=request.user).exclude(status='pending')
    context = {'orders': orders}
    return render(request, 'orders/my_orders.html', context)


@login_required
def download_file_view(request, purchase_id):
    """دانلود فایل خریداری شده"""
    purchase = get_object_or_404(Purchase, pk=purchase_id, user=request.user)
    file_obj = purchase.file

    attachments = file_obj.attachments.all()

    context = {
        'purchase': purchase,
        'file': file_obj,
        'attachments': attachments,
    }
    return render(request, 'orders/download.html', context)

