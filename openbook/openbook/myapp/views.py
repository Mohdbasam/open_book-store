from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import login, authenticate, logout
from django.contrib.auth.decorators import login_required, user_passes_test
from django.contrib.auth.models import User
from django.contrib import messages
from django.db.models import Q, Sum
from .models import Book, Order
from .forms import UserRegistrationForm, BookForm, DeliveryAddressForm


def home(request):
    return render(request, 'home.html')


def about(request):
    return render(request, 'about.html')


def contact(request):
    return render(request, 'contact.html')


def register_view(request):
    if request.user.is_authenticated:
        return redirect('dashboard')
    if request.method == 'POST':
        form = UserRegistrationForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)
            return redirect('dashboard')
    else:
        form = UserRegistrationForm()
    return render(request, 'register.html', {'form': form})


def login_view(request):
    if request.user.is_authenticated:
        return redirect('dashboard')
    if request.method == 'POST':
        username = request.POST.get('username')
        password = request.POST.get('password')
        user = authenticate(request, username=username, password=password)
        if user is not None:
            login(request, user)
            if user.is_staff:
                return redirect('admindb')
            return redirect('dashboard')
        else:
            messages.error(request, 'Invalid username or password.')
    return render(request, 'login.html')


def logout_view(request):
    logout(request)
    return redirect('home')


@login_required
def dashboard(request):
    books = Book.objects.filter(quantity__gt=0)

    search_query = request.GET.get('search', '')
    selected_category = request.GET.get('category', '')
    selected_condition = request.GET.get('condition', '')
    selected_sort = request.GET.get('sort', 'newest')

    if search_query:
        books = books.filter(
            Q(title__icontains=search_query) |
            Q(author__icontains=search_query) |
            Q(isbn__icontains=search_query)
        )

    if selected_category:
        books = books.filter(category=selected_category)

    if selected_condition:
        books = books.filter(condition=selected_condition)

    if selected_sort == 'price-low':
        books = books.order_by('price')
    elif selected_sort == 'price-high':
        books = books.order_by('-price')
    else:
        books = books.order_by('-id')

    context = {
        'books': books,
        'search_query': search_query,
        'selected_category': selected_category,
        'selected_condition': selected_condition,
        'selected_sort': selected_sort,
    }
    return render(request, 'dashboard.html', context)


@login_required
def checkout(request, book_id):
    book = get_object_or_404(Book, id=book_id)

    if book.quantity <= 0:
        messages.error(request, 'This book is out of stock.')
        return redirect('dashboard')

    if request.method == 'POST':
        form = DeliveryAddressForm(request.POST)
        if form.is_valid():
            order = Order.objects.create(user=request.user, book=book)
            delivery_address = form.save(commit=False)
            delivery_address.order = order
            delivery_address.save()

            book.quantity -= 1
            if book.quantity <= 0:
                book.available = False
            book.save()

            return redirect('orderconfirm', order_id=order.id)
    else:
        form = DeliveryAddressForm()
    return render(request, 'delivery.html', {'book': book, 'form': form})


@login_required
def order_confirmation(request, order_id):
    order = get_object_or_404(Order, id=order_id, user=request.user)
    return render(request, 'orderconfirm.html', {'order': order})


@login_required
def my_orders(request):
    orders = Order.objects.filter(user=request.user).select_related('book').order_by('-order_date')
    return render(request, 'myorder.html', {'orders': orders})


def is_admin(user):
    return user.is_staff


@login_required
@user_passes_test(is_admin)
def admin_dashboard(request):
    context = {
        'order_count': Order.objects.count(),
        'book_count': Book.objects.count(),
        'user_count': User.objects.count(),
        'total_revenue': Order.objects.exclude(status='Cancelled').aggregate(total=Sum('book__price'))['total'] or 0
    }
    return render(request, 'admindb.html', context)


@login_required
@user_passes_test(is_admin)
def manage_books(request):
    if request.method == 'POST':
        form = BookForm(request.POST, request.FILES)
        if form.is_valid():
            form.save()
            messages.success(request, 'Book added successfully!')
            return redirect('manage_books')
    else:
        form = BookForm()
    books = Book.objects.all().order_by('-id')
    return render(request, 'manage_books.html', {'form': form, 'books': books})


@login_required
@user_passes_test(is_admin)
def delete_book(request, book_id):
    if request.method == 'POST':
        book = get_object_or_404(Book, id=book_id)
        book.delete()
        messages.success(request, 'Book deleted successfully!')
    return redirect('manage_books')


@login_required
@user_passes_test(is_admin)
def manage_orders(request):
    orders = Order.objects.select_related('user', 'book').all().order_by('-order_date')
    context = {
        'orders': orders,
        'status_choices': Order.STATUS_CHOICES
    }
    return render(request, 'manage_orderd.html', context)


@login_required
@user_passes_test(is_admin)
def update_order_status(request, order_id):
    if request.method == 'POST':
        order = get_object_or_404(Order, id=order_id)
        new_status = request.POST.get('status')
        if new_status in dict(Order.STATUS_CHOICES):
            order.status = new_status
            order.save()
            messages.success(request, f'Order status updated to {new_status}')
    return redirect('manage_orders')