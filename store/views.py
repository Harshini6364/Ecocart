from django.shortcuts import render, redirect
from .models import Product, Order, OrderItem

def product_list(request):
    products = Product.objects.all()
    return render(request, 'store/product_list.html', {'products': products})


def add_to_cart(request, id):
    cart = request.session.get('cart', {})

    if str(id) in cart:
        cart[str(id)] += 1
    else:
        cart[str(id)] = 1

    request.session['cart'] = cart
    return redirect('product_list')

def cart(request):
    cart = request.session.get('cart', {})
    items = []
    total = 0

    for product_id, quantity in cart.items():
        product = Product.objects.get(id=product_id)
        subtotal = product.price * quantity
        total += subtotal

        items.append({
            'product': product,
            'quantity': quantity,
            'subtotal': subtotal
        })

    return render(request, 'store/cart.html', {
        'items': items,
        'total': total
    })

def checkout(request):
    if request.method == "POST":
        name = request.POST['name']
        email = request.POST['email']
        address = request.POST['address']

        cart = request.session.get('cart', {})
        total = 0

        order = Order.objects.create(
            name=name,
            email=email,
            address=address,
            total_price=0
        )

        for id, qty in cart.items():
            product = Product.objects.get(id=id)
            total += product.price * qty
            OrderItem.objects.create(
                order=order,
                product=product,
                quantity=qty
            )

        order.total_price = total
        order.save()

        request.session['cart'] = {}
        return render(request, 'store/success.html')

    return render(request, 'store/checkout.html')
