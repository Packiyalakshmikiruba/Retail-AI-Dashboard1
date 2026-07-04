from django.core.management.base import BaseCommand
from random import choice, randint

from core.models import Product, Customer, Sales


class Command(BaseCommand):
    help = "Generate demo data"

    def handle(self, *args, **kwargs):

        # Delete old sales
        Sales.objects.all().delete()

        # Create Products
        if Product.objects.count() == 0:
            products = [
                ("Laptop", "Electronics", 50000, 20),
                ("Mouse", "Accessories", 800, 100),
                ("Keyboard", "Accessories", 1500, 80),
                ("Monitor", "Electronics", 12000, 25),
                ("Printer", "Office", 9000, 15),
            ]

            for p in products:
                Product.objects.create(
                    name=p[0],
                    category=p[1],
                    price=p[2],
                    stock=p[3],
                )

        # Create Customers
        if Customer.objects.count() == 0:
            names = [
                "Ravi",
                "Kumar",
                "Priya",
                "Arun",
                "Divya",
                "Suresh",
                "Meena",
                "Rahul",
                "Anitha",
                "Vijay",
            ]

            for name in names:
                Customer.objects.create(
                    name=name,
                    age=randint(20, 45),
                    location="Chennai",
                )

        products = list(Product.objects.all())
        customers = list(Customer.objects.all())

        # Create Sales
        for i in range(100):

            product = choice(products)
            customer = choice(customers)

            quantity = randint(1, 5)

            Sales.objects.create(
                product=product,
                customer=customer,
                quantity=quantity,
                total_price=quantity * product.price,
            )

        self.stdout.write(
            self.style.SUCCESS("Demo data inserted successfully.")
        )