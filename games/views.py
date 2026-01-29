from django.shortcuts import render, redirect
from django.contrib.auth import authenticate, login
from django.contrib.auth.forms import AuthenticationForm
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.http import JsonResponse
from .models import Game, Order, OrderItem
import json

from django.shortcuts import get_object_or_404

def home(request):
    games = Game.objects.all()
    return render(request, 'home.html', {'games': games})

def game_detail(request, slug):
    game = get_object_or_404(Game, slug=slug)
    other_games = Game.objects.exclude(id=game.id)[:3]
    return render(request, 'game_detail.html', {'game': game, 'other_games': other_games})

def add_to_cart(request, game_id):
    if request.method == "POST":
        quantity = int(request.POST.get('quantity', 1))
        cart = request.session.get('cart', {})
        
        game_id_str = str(game_id)
        if game_id_str in cart:
            cart[game_id_str] += quantity
        else:
            cart[game_id_str] = quantity
            
        request.session['cart'] = cart
        
        # AJAX support: if requested via JS, return JSON
        if request.headers.get('x-requested-with') == 'XMLHttpRequest' or request.POST.get('ajax') == 'true':
            total_qty = sum(cart.values())
            return JsonResponse({
                'status': 'success', 
                'total_qty': total_qty,
                'message': 'تم إضافة اللعبة بنجاح'
            })
            
        return redirect('cart_view')
    return redirect('home')

def cart_view(request):
    cart = request.session.get('cart', {})
    cart_items = []
    subtotal = 0
    
    for game_id, quantity in cart.items():
        try:
            game = Game.objects.get(id=int(game_id))
            price = 7 # Base price per game
            item_total = price * quantity
            subtotal += item_total
            cart_items.append({
                'game': game,
                'quantity': quantity,
                'total': item_total,
                'price': price
            })
        except Game.DoesNotExist:
            continue
    
    return render(request, 'cart.html', {
        'cart_items': cart_items,
        'subtotal': subtotal
    })

def update_cart(request):
    if request.method == "POST":
        data = json.loads(request.body)
        game_id = str(data.get('game_id'))
        quantity = int(data.get('quantity', 1))
        
        cart = request.session.get('cart', {})
        if quantity > 0:
            cart[game_id] = quantity
        else:
            cart.pop(game_id, None)
            
        request.session['cart'] = cart
        return JsonResponse({'status': 'success'})
    return JsonResponse({'status': 'error'}, status=400)

def remove_from_cart(request, game_id):
    cart = request.session.get('cart', {})
    game_id_str = str(game_id)
    if game_id_str in cart:
        del cart[game_id_str]
        request.session['cart'] = cart
    return redirect('cart_view')

def login_view(request):
    if request.method == "POST":
        form = AuthenticationForm(request, data=request.POST)
        if form.is_valid():
            user = form.get_user()
            if user.is_staff:
                login(request, user)
                return redirect('dashboard')
            else:
                messages.error(request, "عذراً، هذا الحساب ليس لديه صلاحيات المسؤول.")
    else:
        form = AuthenticationForm()
    
    return render(request, 'login.html', {'form': form})

@login_required
def dashboard(request):
    game_count = Game.objects.count()
    orders = Order.objects.all()
    order_count = orders.count()
    pending_orders = orders.filter(status='pending').count()
    
    return render(request, "dashboard.html", {
        'game_count': game_count,
        'orders': orders,
        'order_count': order_count,
        'pending_orders': pending_orders,
        'status_choices': Order.STATUS_CHOICES,
    })

def create_order(request):
    if request.method == "POST":
        try:
            data = json.loads(request.body)
            city = data.get('city')
            
            # Amman: Free, Others: 2 JD
            delivery_fee = 0 if city == 'amman' else 2
            
            cart = request.session.get('cart', {})
            if not cart:
                return JsonResponse({'status': 'error', 'message': 'Cart is empty'}, status=400)
            
            # Calculate total item cost
            total_item_cost = 0
            cart_data = [] # To avoid multiple DB hits for the same game
            for game_id, quantity in cart.items():
                game = Game.objects.get(id=int(game_id))
                price = 7.00
                total_item_cost += price * quantity
                cart_data.append({'game': game, 'quantity': quantity, 'price': price})
            
            # Create a single order for the entire cart
            order = Order.objects.create(
                customer_name=data.get('name'),
                phone_number=data.get('phone'),
                city=city,
                address_details=data.get('address'),
                total_price=total_item_cost + delivery_fee,
                delivery_fee=delivery_fee
            )
            
            # Create order items
            for item in cart_data:
                OrderItem.objects.create(
                    order=order,
                    game=item['game'],
                    quantity=item['quantity'],
                    price_at_order=item['price']
                )
            
            request.session['cart'] = {}
            return JsonResponse({'status': 'success', 'order_id': order.id})
        except Exception as e:
            return JsonResponse({'status': 'error', 'message': str(e)}, status=400)
    return JsonResponse({'status': 'error', 'message': 'Invalid request'}, status=405)

@login_required
def update_order_status(request, order_id):
    if request.method == "POST":
        order = Order.objects.get(id=order_id)
        data = json.loads(request.body)
        order.status = data.get('status')
        order.save()
        return JsonResponse({'status': 'success'})
    return JsonResponse({'status': 'error'}, status=405)

