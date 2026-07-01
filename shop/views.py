from django.shortcuts import render, get_object_or_404, redirect
from django.contrib.auth import login, logout, authenticate
from django.contrib.auth.forms import UserCreationForm, AuthenticationForm
from .forms import SimpleSignUpForm
from django.contrib.auth.decorators import login_required
from django.views.decorators.http import require_POST
from django.contrib import messages
from .models import Category, Product, Order, OrderItem
from .cart import Cart

def product_list(request, category_slug=None):
    category = None
    categories = Category.objects.all()
    products = Product.objects.all()
    bestsellers = products.filter(slug__in=['ruby-gold-geode-resin-clock', 'bespoke-tulle-crate-gift-hamper', 'classic-red-roses-bouquet'])
    resin_clocks = products.filter(category__slug='resin-clock')
    gift_hampers = products.filter(category__slug='gift-hampers')
    if category_slug:
        category = get_object_or_404(Category, slug=category_slug)
        products = products.filter(category=category)
    return render(request, 'shop/product_list.html', {
        'category': category,
        'categories': categories,
        'products': products,
        'bestsellers': bestsellers,
        'resin_clocks': resin_clocks,
        'gift_hampers': gift_hampers
    })

def product_detail(request, slug):
    product = get_object_or_404(Product, slug=slug)
    return render(request, 'shop/product_detail.html', {'product': product})

@require_POST
def cart_add(request, product_id):
    cart = Cart(request)
    product = get_object_or_404(Product, id=product_id)
    quantity = int(request.POST.get('quantity', 1))
    override = request.POST.get('override', 'False') == 'True'
    cart.add(product=product, quantity=quantity, override_quantity=override)
    messages.success(request, f"Added {product.name} to your cart.")
    
    # Check if user clicked Buy Now
    if request.POST.get('buy_now') == 'True':
        return redirect('checkout')
    return redirect('cart_detail')

@require_POST
def cart_remove(request, product_id):
    cart = Cart(request)
    product = get_object_or_404(Product, id=product_id)
    cart.remove(product)
    messages.info(request, f"Removed {product.name} from your cart.")
    return redirect('cart_detail')

def cart_detail(request):
    cart = Cart(request)
    return render(request, 'shop/cart.html', {'cart': cart})

@login_required
def checkout(request):
    cart = Cart(request)
    if len(cart) == 0:
        return redirect('product_list')
        
    if request.method == 'POST':
        first_name = request.POST.get('first_name')
        last_name = request.POST.get('last_name')
        email = request.POST.get('email')
        address = request.POST.get('address')
        city = request.POST.get('city')
        zip_code = request.POST.get('zip_code')
        payment_method = request.POST.get('payment_method', 'Credit Card')
        
        # Simple server-side validation
        if not all([first_name, last_name, email, address, city, zip_code]):
            messages.error(request, "Please fill in all shipping details.")
            return render(request, 'shop/checkout.html', {'cart': cart})
            
        # Create the order
        order = Order.objects.create(
            user=request.user,
            first_name=first_name,
            last_name=last_name,
            email=email,
            address=address,
            city=city,
            zip_code=zip_code,
            total_price=cart.get_total_price(),
            payment_method=payment_method,
            is_paid=(payment_method != 'Cash on Delivery') # Logical paid status
        )
        
        # Create the order items
        for item in cart:
            OrderItem.objects.create(
                order=order,
                product=item['product'],
                price=item['price'],
                quantity=item['quantity']
            )
            
        cart.clear()
        messages.success(request, "Thank you! Your order has been placed successfully.")
        return redirect('order_success', order_id=order.id)
        
    return render(request, 'shop/checkout.html', {'cart': cart})

@login_required
def order_success(request, order_id):
    order = get_object_or_404(Order, id=order_id, user=request.user)
    return render(request, 'shop/order_success.html', {'order': order})

def signup_view(request):
    if request.user.is_authenticated:
        return redirect('product_list')
    if request.method == 'POST':
        form = SimpleSignUpForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)
            messages.success(request, "Registration successful. Welcome to Craftify!")
            next_url = request.GET.get('next', 'product_list')
            return redirect(next_url)
        else:
            messages.error(request, "Registration failed. Please correct the errors below.")
    else:
        form = SimpleSignUpForm()
    return render(request, 'shop/signup.html', {'form': form})

def login_view(request):
    if request.user.is_authenticated:
        return redirect('product_list')
    if request.method == 'POST':
        form = AuthenticationForm(request, data=request.POST)
        if form.is_valid():
            username = form.cleaned_data.get('username')
            password = form.cleaned_data.get('password')
            user = authenticate(username=username, password=password)
            if user is not None:
                login(request, user)
                messages.success(request, f"Welcome back, {username}!")
                next_url = request.GET.get('next', 'product_list')
                return redirect(next_url)
        else:
            messages.error(request, "Invalid username or password.")
    else:
        form = AuthenticationForm()
    return render(request, 'shop/login.html', {'form': form})

def logout_view(request):
    logout(request)
    messages.info(request, "You have been logged out.")
    return redirect('product_list')

