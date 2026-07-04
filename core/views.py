import json
from django.http import JsonResponse
from django.db.models import Q
from .analysis import get_sales_dataframe, segment_customers, sales_summary, top_products, revenue_trend
from .ml import train_model
import pandas as pd
import io
from groq import Groq
from django.conf import settings
from django.db.models.functions import TruncMonth
from django.shortcuts import render
from django.db.models import Sum, Count
from django.db.models.functions import TruncDate, TruncMonth
from .models import Sales, Customer, Product
import datetime
from django.contrib.admin.views.decorators import staff_member_required
from django.utils import timezone
from datetime import timedelta
from xhtml2pdf import pisa
from django.template.loader import get_template
from django.contrib import messages
from django.http import HttpResponse
from django.db.models import QuerySet
from django.shortcuts import render, redirect, get_object_or_404
from .models import Product, Customer, Sales
from django.core.paginator import Paginator
import numpy as np
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.decorators import login_required
from django.db.models import Sum
from django.db.models.functions import TruncDate

def export_ml_data():
    df = get_sales_dataframe()

    if df.empty:
        return None

    df.to_csv("sales_data.csv", index=False)
    return "Exported"
@staff_member_required
def admin_only_view(request):
   
    return render(request, 'core/admin_secret.html')

def reports_view(request):
    return render(request, 'core/reports.html')

def export_excel(request):
    df = get_sales_dataframe()
    response = HttpResponse(content_type='application/vnd.ms-excel')
    response['Content-Disposition'] = 'attachment; filename="sales_report.xlsx"'
    df.to_excel(response, index=False)
    return response
# @login_required
# def dashboard_view(request):
#     if request.user.is_superuser:
#         return render(request, 'core/admin_dashboard.html')
#     else:
#         return render(request, 'core/staff_dashboard.html')
        
def daily_report(request):
    today = timezone.now().date()
    
    sales = Sales.objects.filter(date__year=today.year, 
                                date__month=today.month, 
                                date__day=today.day)
    
    
    return render(request, 'core/reports.html', {
        'sales': sales, 
        'title': 'Daily Report'
    })
def monthly_report(request):
    now = timezone.now()
    sales = Sales.objects.filter(date__year=now.year, date__month=now.month)
    return render(request, 'core/reports.html', {'sales': sales, 'title': 'Monthly Report'})

def yearly_report(request):
    now = timezone.now()
    sales = Sales.objects.filter(date__year=now.year)
    return render(request, 'core/reports.html', {'sales': sales, 'title': 'Yearly Report'})

def export_pdf(request):
    from django.template.loader import get_template
    from xhtml2pdf import pisa
    import io
    
    template = get_template('core/report_template.html')
    context = {'sales': Sales.objects.all()} # அனைத்து விற்பனை தரவு
    html = template.render(context)
    
    result = io.BytesIO()
    pdf = pisa.pisaDocument(io.BytesIO(html.encode("UTF-8")), result)
    
    if not pdf.err:
        response = HttpResponse(result.getvalue(), content_type='application/pdf')
        response['Content-Disposition'] = 'attachment; filename="sales_report.pdf"'
        return response
    return HttpResponse("PDF generation error!")
@login_required
def ml_view(request):
    ml_results = train_model() or {}
    
    # AI Features Logic
    context = {
        "model_accuracy": round(float(ml_results.get("model_accuracy", 0)), 2),
        "total_records": ml_results.get("total_records", 0),
        "message": ml_results.get("message", "Model Trained Successfully!"),
        
        # Phase 3 AI Features (உங்கள் தேவைகளுக்காக)
        "demand_prediction": {"product": "Laptop", "stock": 25, "expected": 40},
        "low_stock": {"product": "Mouse", "current": 5, "status": "⚠ Restock Required"},
        "best_seller": {"product": "Laptop", "sales": 520, "revenue": 1560000},
        "worst_seller": {"product": "Keyboard", "sales": 25}
    }
    return render(request, "core/ml.html", context)

def add_sale(request):
    if request.method == "POST":
        # Form-ல் இருந்து தரவை எடுக்கும் முறை
        product_id = request.POST.get("product")
        customer_id = request.POST.get("customer")
        quantity = int(request.POST.get("quantity"))
        
        product = Product.objects.get(id=product_id)
        customer = Customer.objects.get(id=customer_id)
        
        # புதிய சேல் பதிவை உருவாக்குதல்
        Sales.objects.create(
            product=product,
            customer=customer,
            quantity=quantity,
            total_price=product.price * quantity
        )
        messages.success(request, "Sale Added Successfully!")
        return redirect('sales')
    
    # GET கோரிக்கைக்காக
    products = Product.objects.all()
    customers = Customer.objects.all()
    return render(request, "core/add_sale.html", {"products": products, "customers": customers})
# def ml_dashboard(request):
#     result = train_model()
#     return JsonResponse(result)
@login_required
def dashboard(request):
    # Stats Data
    total_sales = Sales.objects.aggregate(total=Sum('total_price'))['total'] or 0
    total_orders = Sales.objects.count()
    total_customers = Customer.objects.count()
    total_products = Product.objects.count()
    top_products = Sales.objects.values('product__name').annotate(total_qty=Sum('quantity')).order_by('-total_qty')[:5]
    
    
    monthly_data = Sales.objects.annotate(month=TruncMonth('date')).values('month').annotate(m_total=Sum('total_price')).order_by('month')
    
    
    
    # Chart Data: Category Sales
    cat_sales = Sales.objects.values('product__category').annotate(total=Sum('total_price'))

    context = {
        "labels": [p['product__name'] for p in top_products],
        "values": [int(p['total_qty'] or 0) for p in top_products],
        "month_labels": [m['month'].strftime('%b-%Y') for m in monthly_data],
        "month_values": [float(m['m_total'] or 0) for m in monthly_data],
        "total_sales": total_sales,
        "total_orders": total_orders,
        "total_customers": total_customers,
        "total_products": total_products,
        "labels": [p['product__name'] for p in top_products],
        "values": [p['total_qty'] for p in top_products],
        "pie_labels": [c['product__category'] or 'None' for c in cat_sales],
    "pie_values": [float(c['total'] or 0) for c in cat_sales],
        "latest_orders": Sales.objects.all().order_by('-date')[:5]
    }
    return render(request, "dashboard.html", context)
def products(request):
    query = request.GET.get("q")
    category = request.GET.get("category")

    products = Product.objects.all()

    if query:
        products = products.filter(name__icontains=query)

    if category:
        products = products.filter(category__icontains=category)

    
    paginator = Paginator(products, 5)  # 5 per page

    page_number = request.GET.get("page")
    page_obj = paginator.get_page(page_number)

    context = {
        "products": page_obj
    }

    return render(request, "core/products.html", context)
def add_product(request):
    if request.method == "POST":
        name = request.POST.get("name")
        category = request.POST.get("category")
        price = request.POST.get("price")
        stock = request.POST.get("stock")

        Product.objects.create(
            name=name,
            category=category,
            price=price,
            stock=stock
        )

        return redirect("products")

    return render(request, "core/add_product.html")

def edit_product(request, id):
    product = get_object_or_404(Product, id=id)

    if request.method == "POST":
        product.name = request.POST.get("name")
        product.category = request.POST.get("category")
        product.price = request.POST.get("price")
        product.stock = request.POST.get("stock")
        product.save()

        return redirect("products")

    return render(request, "core/edit_product.html", {"product": product})

def delete_product(request, id):
    product = get_object_or_404(Product, id=id)
    product.delete()
    return redirect("products")

def customers(request):
    query = request.GET.get("q")
    
    customers = Customer.objects.all().order_by('name')

    # பெயர் அல்லது லொகேஷன் மூலம் தேடுதல்
    if query:
        customers = customers.filter(name__icontains=query) | customers.filter(location__icontains=query)

    # 10 வாடிக்கையாளர்கள் ஒரு பக்கத்திற்கு
    paginator = Paginator(customers, 10)
    page_number = request.GET.get("page")
    page_obj = paginator.get_page(page_number)

    return render(request, "core/customers.html", {"customers": page_obj})
def add_customer(request):
    if request.method == 'POST':
        name = request.POST.get('name')
        age = request.POST.get('age')
        location = request.POST.get('location')
        Customer.objects.create(name=name, age=age, location=location)
        return redirect('customers')
    return render(request, "core/add_customer.html")
def edit_customer(request, pk):
    customer = get_object_or_404(Customer, pk=pk)
    if request.method == 'POST':
        customer.name = request.POST.get('name')
        customer.age = request.POST.get('age')
        customer.location = request.POST.get('location')
        customer.save()
        return redirect('customers')
    return render(request, 'core/edit_customer.html', {'customer': customer})

def delete_customer(request, pk):
    customer = get_object_or_404(Customer, pk=pk)
    if request.method == 'POST':
        customer.delete()
        return redirect('customers')
    return render(request, 'core/delete_customer.html', {'customer': customer})
def sales(request):
    query = request.GET.get("q")
    date_filter = request.GET.get("date")
    sales = Sales.objects.all().order_by('-date')
    
    if query:
        sales = sales.filter(product__name__icontains=query) | sales.filter(customer__name__icontains=query)
    
    if date_filter:
        sales = sales.filter(date__date=date_filter) # தேதியை வடிகட்டுகிறது
        
    return render(request, "core/sales.html", {"sales": sales})

    return render(request, "core/sales.html", {"sales": page_obj})
def add_sale(request):
    if request.method == 'POST':
        # Dropdown-ல் இருந்து வரும் IDs
        product_id = request.POST.get('product')
        customer_id = request.POST.get('customer')
        quantity = request.POST.get('quantity')
        total_price = request.POST.get('total_price')
        
        product = Product.objects.get(id=product_id)
        customer = Customer.objects.get(id=customer_id)
        
        Sales.objects.create(product=product, customer=customer, quantity=quantity, total_price=total_price)
        return redirect('sales')
        
    products = Product.objects.all()
    customers = Customer.objects.all()
    return render(request, 'core/add_sale.html', {'products': products, 'customers': customers})

def edit_sale(request, pk):
    sale = get_object_or_404(Sales, pk=pk)
    if request.method == 'POST':
        sale.product_id = request.POST.get('product')
        sale.customer_id = request.POST.get('customer')
        sale.quantity = request.POST.get('quantity')
        sale.total_price = request.POST.get('total_price')
        sale.save()
        return redirect('sales')
    
    context = {
        'sale': sale,
        'products': Product.objects.all(),
        'customers': Customer.objects.all()
    }
    return render(request, 'core/edit_sale.html', context)
def delete_sale(request, pk):
    sale = get_object_or_404(Sales, pk=pk)
    if request.method == 'POST':
        sale.delete()
        return redirect('sales')
    return render(request, 'core/delete_sale.html', {'sale': sale})
def login_view(request):
    if request.method == 'POST':
        u = request.POST.get('username')
        p = request.POST.get('password')
        user = authenticate(request, username=u, password=p)
        if user is not None:
            login(request, user)
            return redirect('dashboard')
        else:
            return render(request, 'core/login.html', {'error': 'Invalid Credentials!'})
    return render(request, 'core/login.html')

client = Groq(api_key=settings.GROQ_API_KEY)

def ai_chat_view(request):
    user_query = request.GET.get('message', '')
    
    if not user_query:
        return JsonResponse({'error': 'No message provided'}, status=400)
    
    try:
        # இங்கு மாடல் பெயரை 'llama-3.1-8b-instant' என்று மாற்றியுள்ளேன்
        chat_completion = client.chat.completions.create(
            messages=[
                {"role": "system", "content": "You are a Retail AI Assistant for an inventory system."},
                {"role": "user", "content": user_query},
            ],
            model="llama-3.1-8b-instant", 
        )
        response = chat_completion.choices[0].message.content
        return JsonResponse({'reply': response})
        
    except Exception as e:
        # ஏதேனும் பிழை ஏற்பட்டால் அதை Json வடிவத்தில் அனுப்பும்
        return JsonResponse({'error': str(e)}, status=500)

def logout_view(request):
    logout(request)
    return redirect('login')