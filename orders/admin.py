from django.contrib import admin
from .models import Order, OrderItem, Purchase


class OrderItemInline(admin.TabularInline):
    model = OrderItem
    extra = 0


@admin.register(Order)
class OrderAdmin(admin.ModelAdmin):
    list_display = ('id', 'user', 'total_amount', 'status', 'created_at')
    list_filter = ('status', 'created_at')
    search_fields = ('user__username', 'id')
    inlines = [OrderItemInline]
    readonly_fields = ('created_at', 'updated_at')


@admin.register(Purchase)
class PurchaseAdmin(admin.ModelAdmin):
    list_display = ('user', 'file', 'order', 'purchased_at')
    list_filter = ('purchased_at',)
    search_fields = ('user__username', 'file__title')
    readonly_fields = ('purchased_at',)

