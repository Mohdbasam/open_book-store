from django.urls import path
from . import views

urlpatterns = [
    path('', views.home, name='home'),
    path('about/', views.about, name='about'),
    path('contact/', views.contact, name='contact'),

    path('login/', views.login_view, name='login'),
    path('register/', views.register_view, name='register'),
    path('logout/', views.logout_view, name='logout'),

    path('dashboard/', views.dashboard, name='dashboard'),
    path('books/', views.dashboard, name='books'),
    path('checkout/<int:book_id>/', views.checkout, name='checkout'),
    path('order-confirmation/<int:order_id>/', views.order_confirmation, name='orderconfirm'),
    path('my-orders/', views.my_orders, name='my_orders'),

    path('admin-dashboard/', views.admin_dashboard, name='admindb'),
    path('admin/books/', views.manage_books, name='manage_books'),
    path('admin/books/delete/<int:book_id>/', views.delete_book, name='delete_book'),
    path('admin/orders/', views.manage_orders, name='manage_orders'),
    path('admin/orders/update/<int:order_id>/', views.update_order_status, name='update_order_status'),
]