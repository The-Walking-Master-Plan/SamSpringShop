import random
import string
from django.contrib.auth.models import User
from django.contrib.auth import authenticate, login, update_session_auth_hash
from django.shortcuts import render, get_object_or_404, redirect
from django.contrib.auth.decorators import login_required
from .models import Product, Comment, Order, Profile
from django.core.mail import send_mail
from .form import RegistrationForm
from django.contrib import messages
from datetime import datetime, timedelta

def index(request):
    query = request.GET.get('q', '') 
    loai_bi_loc = request.GET.get('loai')
    sort_type = request.GET.get('sort')

    products = Product.objects.all()

    if loai_bi_loc:
        products = products.filter(category__ten_loai_pro=loai_bi_loc)

    if query:
        products = products.filter(ten_pro__icontains=query)

    if sort_type == 'asc':
        products = products.order_by('gia_tien')
    elif sort_type == 'desc':
        products = products.order_by('-gia_tien')
    else:
        products = products.order_by('-id')
    
    featured_products = Product.objects.all().order_by('-id')[:4]

    return render(request, 'store/index.html', {
        'products': products,
        'featured_products': featured_products
    })

def detail(request, pk):
    product = get_object_or_404(Product, id=pk)
    
    recently_viewed_ids = request.session.get('recently_viewed', [])
    if pk not in recently_viewed_ids:
        recently_viewed_ids.insert(0, pk)
        request.session['recently_viewed'] = recently_viewed_ids[:5]
        request.session.modified = True

    if request.method == 'POST':
        name = request.POST.get('name')
        content = request.POST.get('content')
        if name and content:
            Comment.objects.create(product=product, name=name, content=content)
            return redirect('detail', pk=pk)

    viewed_products = Product.objects.filter(id__in=recently_viewed_ids).exclude(id=pk)
    related_products = Product.objects.filter(category=product.category).exclude(id=pk)[:4]
    comments = product.comments.all().order_by('-created_at')

    return render(request, 'store/detail.html', {
        'product': product,
        'viewed_products': viewed_products,
        'related_products': related_products,
        'comments': comments,
    })

def add_to_cart(request, pk):
    cart = request.session.get('cart', {})
    pk_str = str(pk)
    if pk_str in cart:
        cart[pk_str] += 1
    else:
        cart[pk_str] = 1
    request.session['cart'] = cart
    return redirect('view_cart')

def view_cart(request):
    cart = request.session.get('cart', {})
    items = []
    total = 0
    for pk, quantity in cart.items():
        try:
            product = Product.objects.get(id=pk)
            subtotal = product.gia_tien * quantity
            total += subtotal
            items.append({
                'product': product, 
                'quantity': quantity, 
                'subtotal': subtotal
            })
        except Product.DoesNotExist:
            continue

    return render(request, 'store/cart.html', {
        'items': items, 
        'total': total,
        'is_empty': len(items) == 0
    })

def remove_from_cart(request, pk):
    cart = request.session.get('cart', {})
    pk_str = str(pk)
    if pk_str in cart:
        del cart[pk_str]
        request.session['cart'] = cart
        request.session.modified = True
    return redirect('view_cart')

def update_cart(request, pk, action):
    cart = request.session.get('cart', {})
    pk_str = str(pk)
    if pk_str in cart:
        if action == 'plus':
            cart[pk_str] += 1
        elif action == 'minus':
            cart[pk_str] -= 1
            if cart[pk_str] < 1:
                del cart[pk_str]
        request.session['cart'] = cart
        request.session.modified = True
    return redirect('view_cart')

def register(request):
    if request.method == 'POST':
        form = RegistrationForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)
            return redirect('index')
    else:
        form = RegistrationForm()
    return render(request, 'store/register.html', {'form': form})

@login_required
def profile_view(request):
    profile, created = Profile.objects.get_or_create(user=request.user)
    if request.method == 'POST':
        profile.phone = request.POST.get('phone')
        profile.address = request.POST.get('address')
        request.user.first_name = request.POST.get('full_name')
        request.user.save()
        profile.save()
        messages.success(request, "Thông tin hồ sơ của bạn đã được cập nhật!")
        return redirect('profile')
    return render(request, 'store/profile.html', {'profile': profile})

@login_required
def order_history(request):
    orders = Order.objects.filter(user=request.user).order_by('-created_at')
    return render(request, 'store/order_history.html', {'orders': orders})
    
def checkout(request):
    cart = request.session.get('cart', {})
    if not cart:
        return redirect('view_cart')

    total = 0
    cart_items = []
    
    for pk, quantity in cart.items():
        product = get_object_or_404(Product, id=pk)
        total += product.gia_tien * quantity
        cart_items.append({
            'product': product, 
            'quantity': quantity, 
            'price': product.gia_tien
        })
        
    if request.method == 'POST':
        new_order = Order.objects.create(
            user=request.user if request.user.is_authenticated else None,
            full_name=request.POST.get('full_name'),
            phone=request.POST.get('phone'),
            address=request.POST.get('address'),
            total_price=total
        )
        
        from .models import OrderItem 
        for item in cart_items:
            OrderItem.objects.create(
                order=new_order,
                product=item['product'],
                quantity=item['quantity'],
                price=item['price']
            )
            
        ngay_format = (datetime.now() + timedelta(days=7)).strftime("%d/%m/%Y")
        messages.success(request, f'Đặt hàng thành công! Dự kiến giao hàng vào ngày {ngay_format}.')
        request.session['cart'] = {} 
        return redirect('notifications')
    
    user_info = {}
    if request.user.is_authenticated:
        profile, created = Profile.objects.get_or_create(user=request.user)
        user_info = {
            'full_name': request.user.first_name if request.user.first_name else request.user.username,
            'phone': profile.phone,
            'address': profile.address
        }
    
    return render(request, 'store/checkout.html', {
        'user_info': user_info,
        'total': total
    })

def notifications(request):
    return render(request, 'store/notifications.html')

def login_view(request):
    if request.method == 'POST':
        u = request.POST.get('username')
        p = request.POST.get('password')
        user = authenticate(username=u, password=p)
        if user is not None:
            login(request, user)
            return redirect('index')
        else:
            messages.error(request, "Tên đăng nhập hoặc mật khẩu không chính xác!")
            return redirect('notifications') 
    return render(request, 'store/login.html')

def password_reset_request(request):
    if request.method == "POST":
        email = request.POST.get('email')
        associated_users = User.objects.filter(email=email)
        if associated_users.exists():
            for user in associated_users:
                new_password = ''.join(random.choices(string.ascii_letters + string.digits, k=8))
                user.set_password(new_password)
                user.save()
                send_mail(
                    'Mật khẩu mới từ Sam Spring Shop',
                    f'Chào bạn, mật khẩu mới của bạn là: {new_password}\nHãy đăng nhập và đổi lại ngay nhé!',
                    'samsamnguyenle@gmail.com',
                    [user.email],
                    fail_silently=False,
                )
            return render(request, "store/password_reset_done.html") 
        else:
            messages.error(request, "Email này không tồn tại trong hệ thống!")
            
    return render(request, "store/password_reset_done.html")

def change_password(request):
    if not request.user.is_authenticated:
        return redirect('login')

    if request.method == 'POST':
        old_p = request.POST.get('old_password')
        new_p = request.POST.get('new_password')
        conf_p = request.POST.get('confirm_password')
        if not request.user.check_password(old_p):
            messages.error(request, "Mật khẩu hiện tại không chính xác!")
            return redirect('notifications')
        if new_p != conf_p:
            messages.error(request, "Mật khẩu mới và xác nhận mật khẩu không khớp!")
            return redirect('notifications')
        request.user.set_password(new_p)
        request.user.save()
        update_session_auth_hash(request, request.user)
        messages.success(request, "Chúc mừng! Bạn đã đổi mật khẩu thành công.")
        return redirect('notifications')

    return render(request, 'store/change_password.html')

def profile(request):
    return profile_view(request)