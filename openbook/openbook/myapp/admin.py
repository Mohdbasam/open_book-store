from django.contrib import admin
from .models import Book, Order, DeliveryAddress


@admin.register(Book)
class BookAdmin(admin.ModelAdmin):
    list_display = ['title', 'author', 'price', 'category', 'condition', 'available', 'created_at']
    list_filter = ['category', 'condition', 'available']
    search_fields = ['title', 'author', 'isbn']
    list_editable = ['available', 'price']
    readonly_fields = ['created_at']

    fieldsets = (
        ('Book Information', {
            'fields': ('title', 'author', 'isbn', 'description')
        }),
        ('Pricing & Category', {
            'fields': ('price', 'category', 'condition')
        }),
        ('Media', {
            'fields': ('image',)
        }),
        ('Availability', {
            'fields': ('available', 'created_at')
        }),
    )


@admin.register(Order)
class OrderAdmin(admin.ModelAdmin):
    list_display = ['id', 'user', 'book', 'status', 'order_date', 'tracking_id']
    list_filter = ['status', 'order_date']
    search_fields = ['user__username', 'book__title', 'tracking_id']
    list_editable = ['status']
    readonly_fields = ['order_date', 'tracking_id']

    fieldsets = (
        ('Order Information', {
            'fields': ('user', 'book', 'order_date')
        }),
        ('Status & Tracking', {
            'fields': ('status', 'tracking_id')
        }),
    )


@admin.register(DeliveryAddress)
class DeliveryAddressAdmin(admin.ModelAdmin):
    list_display = ['order', 'mobile_number', 'district', 'state', 'pincode']
    search_fields = ['order__id', 'mobile_number', 'district', 'pincode']
    readonly_fields = ['order']

    fieldsets = (
        ('Order', {
            'fields': ('order',)
        }),
        ('Address Details', {
            'fields': ('house_number', 'house_name', 'street', 'district', 'state', 'pincode')
        }),
        ('Contact', {
            'fields': ('mobile_number',)
        }),
    )