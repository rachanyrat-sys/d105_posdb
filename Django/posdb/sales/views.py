from django.shortcuts import render, get_object_or_404, redirect
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from .models import Product, Order, OrderItem
from .forms import OrderItemForm

# --- ផ្នែកគ្រប់គ្រងផលិតផល ---

def product_list(request):
    """បង្ហាញផលិតផល active ទាំងអស់"""
    products = Product.objects.filter(is_active=True)
    return render(request, 'sales/product_list.html', {'products': products})

def product_detail(request, pk):
    """បង្ហាញព័ត៌មានលម្អិតផលិតផល"""
    product = get_object_or_404(Product, pk=pk)
    return render(request, 'sales/product_detail.html', {'product': product})

# --- ផ្នែកគ្រប់គ្រងការបញ្ជាទិញ (Orders) ---

def order_list(request):
    """បង្ហាញការបញ្ជាទិញទាំងអស់"""
    orders = Order.objects.all().order_by('-created_at')
    return render(request, 'sales/order_list.html', {'orders': orders})

@login_required
def my_orders(request):
    """បង្ហាញតែវិក្កយបត្ររបស់ Cashier ដែលកំពុង Login"""
    orders = Order.objects.filter(cashier=request.user).order_by('-created_at')
    return render(request, 'sales/order_list.html', {'orders': orders})

@login_required
def create_order(request):
    """បង្កើត Order ថ្មី រួចទៅកាន់ទំព័របន្ថែមទំនិញ"""
    order = Order.objects.create(
        cashier=request.user,
        status='open',
    )
    return redirect('add_item', pk=order.pk)

@login_required
def add_item(request, pk):
    """បន្ថែមទំនិញចូលក្នុង Order និងកាត់ស្តុក"""
    order = get_object_or_404(Order, pk=pk)

    # ការពារមិនឱ្យកែប្រែ បើ Status មិនមែន 'open'
    if order.status != 'open':
        messages.error(request, "វិក្កយបត្រនេះត្រូវបានបិទ ឬលុបចោលហើយ មិនអាចបន្ថែមទំនិញបានទេ។")
        return redirect('order_list')

    if request.method == 'POST':
        # ប៊ូតុង "Mark as Paid"
        if 'mark_paid' in request.POST:
            order.status = 'paid'
            order.save()
            messages.success(request, f"វិក្កយបត្រ #{order.pk} បានទូទាត់រួចរាល់!")
            return redirect('order_list')

        # ការបន្ថែម Item ថ្មី
        item_form = OrderItemForm(request.POST)
        if item_form.is_valid():
            item = item_form.save(commit=False)
            product = item.product
            
            # ពិនិត្យស្តុក
            if product.stock >= item.quantity:
                item.order = order
                item.unit_price = product.price
                item.save()

                # កាត់ស្តុក
                product.stock -= item.quantity
                product.save()
                
                messages.success(request, f"បានបន្ថែម {product.name} ជោគជ័យ!")
                return redirect('add_item', pk=order.pk)
            else:
                messages.error(request, f"ស្តុកមិនគ្រាន់! {product.name} សល់ត្រឹម {product.stock}។")
    else:
        item_form = OrderItemForm()

    return render(request, 'sales/add_item.html', {
        'order': order,
        'item_form': item_form,
        'items': order.items.select_related('product'),
    })

@login_required
def cancel_order(request, pk):
    """លុបចោលការបញ្ជាទិញ (Cancel) និងបូកស្តុកត្រឡប់ទៅវិញ"""
    order = get_object_or_404(Order, pk=pk)
    
    if order.status == 'open':
        # 💡 ចំណុចបន្ថែម៖ ទាញយកទំនិញទាំងអស់ក្នុង Order នេះដើម្បីបូកចូលស្តុកវិញ
        order_items = order.items.all()
        for item in order_items:
            product = item.product
            product.stock += item.quantity  # បូកចំនួនទំនិញចូលស្តុកវិញ
            product.save()

        # ផ្លាស់ប្តូរស្ថានភាពវិក្កយបត្រ
        order.status = 'cancelled'
        order.save()
        messages.success(request, f"វិក្កយបត្រ #{order.pk} ត្រូវបានលុបចោល និងបានបូកទំនិញចូលស្តុកវិញរួចរាល់។")
    else:
        messages.error(request, "មិនអាចលុបចោលវិក្កយបត្រដែលបានបង់ប្រាក់ ឬលុបចោលរួចហើយនោះទេ។")
        
    return redirect('order_list')