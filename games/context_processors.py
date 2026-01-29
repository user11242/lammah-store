def cart_count(request):
    cart = request.session.get('cart', {})
    total_qty = sum(cart.values()) if cart else 0
    return {'cart_total_qty': total_qty}
