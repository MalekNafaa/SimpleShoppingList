from django.shortcuts import render, get_object_or_404, redirect
from django.views.generic import ListView, DetailView
from django.views.decorators.http import require_POST
from django.contrib import messages
from django.http import JsonResponse
from django.template.loader import render_to_string

from .models import Product, Category, CartItem


class ProductListView(ListView):
    model = Product
    template_name = 'shop/product_list.html'
    context_object_name = 'products'
    paginate_by = 12

    def get_queryset(self):
        queryset = Product.objects.filter(available=True)
        category_slug = self.kwargs.get('category_slug')
        if category_slug:
            category = get_object_or_404(Category, slug=category_slug)
            queryset = queryset.filter(category=category)
        return queryset

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['categories'] = Category.objects.all()
        context['current_category'] = self.kwargs.get('category_slug')
        
        # Add cart information to context
        if self.request.session.session_key:
            cart_items = CartItem.objects.filter(session_key=self.request.session.session_key)
            context['cart_items'] = cart_items
            context['total_price'] = sum(item.get_total_price() for item in cart_items)
        else:
            context['cart_items'] = []
            context['total_price'] = 0
            
        return context


class ProductDetailView(DetailView):
    model = Product
    template_name = 'shop/product_detail.html'
    context_object_name = 'product'
    slug_url_kwarg = 'product_slug'

    def get_queryset(self):
        return Product.objects.filter(available=True)
    
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        # Get the current product
        product = self.get_object()
        # Get related products (products from the same category, excluding the current product)
        related_products = Product.objects.filter(
            category=product.category,
            available=True
        ).exclude(id=product.id)[:4]  # Limit to 4 related products
        
        context['related_products'] = related_products
        context['categories'] = Category.objects.all()
        return context


def cart_view(request):
    if not request.session.session_key:
        request.session.create()
        cart_items = []
        total_price = 0
    else:
        cart_items = CartItem.objects.filter(session_key=request.session.session_key)
        total_price = sum(item.get_total_price() for item in cart_items)
    
    return render(request, 'shop/cart.html', {
        'cart_items': cart_items,
        'total_price': total_price,
    })


@require_POST
def add_to_cart(request, product_id):
    if not request.session.session_key:
        request.session.create()
    
    product = get_object_or_404(Product, id=product_id)
    cart_item, created = CartItem.objects.get_or_create(
        product=product,
        session_key=request.session.session_key,
        defaults={'quantity': 1}
    )
    
    if not created:
        cart_item.quantity += 1
        cart_item.save()
    
    # Handle AJAX requests
    if request.headers.get('X-Requested-With') == 'XMLHttpRequest':
        cart_items = CartItem.objects.filter(session_key=request.session.session_key)
        total_price = sum(item.get_total_price() for item in cart_items)
        cart_count = sum(item.quantity for item in cart_items)
        
        # Render the cart content HTML
        cart_html = render_to_string('shop/partials/cart_content.html', {
            'cart_items': cart_items,
            'total_price': total_price,
        }, request=request)
        
        return JsonResponse({
            'success': True,
            'message': f"{product.name} added to your cart.",
            'cart_html': cart_html,
            'cart_count': cart_count,
            'cart_total': float(total_price)
        })
    
    messages.success(request, f"{product.name} added to your cart.")
    return redirect('shop:cart')


@require_POST
def remove_from_cart(request, item_id):
    cart_item = get_object_or_404(CartItem, id=item_id, session_key=request.session.session_key)
    product_name = cart_item.product.name
    cart_item.delete()
    
    # Handle AJAX requests
    if request.headers.get('X-Requested-With') == 'XMLHttpRequest':
        cart_items = CartItem.objects.filter(session_key=request.session.session_key)
        total_price = sum(item.get_total_price() for item in cart_items)
        cart_count = sum(item.quantity for item in cart_items)
        
        # Render the cart content HTML
        cart_html = render_to_string('shop/partials/cart_content.html', {
            'cart_items': cart_items,
            'total_price': total_price,
        }, request=request)
        
        return JsonResponse({
            'success': True,
            'message': f"{product_name} removed from your cart.",
            'cart_html': cart_html,
            'cart_count': cart_count,
            'cart_total': float(total_price)
        })
    
    messages.success(request, f"{product_name} removed from your cart.")
    return redirect('shop:cart')


def update_cart_item(request, item_id):
    if request.method == 'POST' and request.headers.get('X-Requested-With') == 'XMLHttpRequest':
        try:
            cart_item = CartItem.objects.get(id=item_id, session_key=request.session.session_key)
            quantity = int(request.POST.get('quantity', 1))
            
            if quantity > 0:
                cart_item.quantity = quantity
                cart_item.save()
                
                cart_items = CartItem.objects.filter(session_key=request.session.session_key)
                total_price = sum(item.get_total_price() for item in cart_items)
                cart_count = sum(item.quantity for item in cart_items)
                
                # Render the cart content HTML
                cart_html = render_to_string('shop/partials/cart_content.html', {
                    'cart_items': cart_items,
                    'total_price': total_price,
                }, request=request)
                
                return JsonResponse({
                    'success': True,
                    'cart_html': cart_html,
                    'cart_count': cart_count,
                    'cart_total': float(total_price)
                })
            else:
                cart_item.delete()
                
                cart_items = CartItem.objects.filter(session_key=request.session.session_key)
                total_price = sum(item.get_total_price() for item in cart_items)
                cart_count = sum(item.quantity for item in cart_items)
                
                # Render the cart content HTML
                cart_html = render_to_string('shop/partials/cart_content.html', {
                    'cart_items': cart_items,
                    'total_price': total_price,
                }, request=request)
                
                return JsonResponse({
                    'success': True,
                    'cart_html': cart_html,
                    'cart_count': cart_count,
                    'cart_total': float(total_price)
                })
        except (CartItem.DoesNotExist, ValueError):
            return JsonResponse({'success': False, 'error': 'Invalid request'})
    
    return JsonResponse({'success': False, 'error': 'Invalid request'})
