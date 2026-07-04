from django.urls import path
from . import views

urlpatterns = [

    # Dashboard
    path("", views.dashboard, name="dashboard"),
    path("dashboard/", views.dashboard, name="dashboard"),

    # Products
    path("products/", views.products, name="products"),
    path("products/add/", views.add_product, name="add_product"),
    path("products/edit/<int:id>/", views.edit_product, name="edit_product"),
    path("products/delete/<int:id>/", views.delete_product, name="delete_product"),

    # Customers
    path("customers/", views.customers, name="customers"),
    path("customers/add/", views.add_customer, name="add_customer"),
    path("customers/edit/<int:pk>/", views.edit_customer, name="edit_customer"),
    path("customers/delete/<int:pk>/", views.delete_customer, name="delete_customer"),

    # Sales
    path("sales/", views.sales, name="sales"),
    path("sales/add/", views.add_sale, name="add_sale"),
    path("sales/edit/<int:pk>/", views.edit_sale, name="edit_sale"),
    path("sales/delete/<int:pk>/", views.delete_sale, name="delete_sale"),

    # Reports
    path("reports/", views.reports_view, name="reports"),
    path("reports/daily/", views.daily_report, name="daily_report"),
    path("reports/monthly/", views.monthly_report, name="monthly_report"),
    path("reports/yearly/", views.yearly_report, name="yearly_report"),

    # Export
    path("export/pdf/", views.export_pdf, name="export_pdf"),
    path("export/excel/", views.export_excel, name="export_excel"),

    # Machine Learning
    path("ml/", views.ml_view, name="ml"),
    path('ai-chat/', views.ai_chat_view, name='ai_chat'),
]