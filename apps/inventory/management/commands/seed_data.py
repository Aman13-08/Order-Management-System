from django.core.management.base import BaseCommand
from django.db import transaction

from apps.users.models import User
from apps.inventory.models import SKU
from apps.orders.models import Order, OrderLine


class Command(BaseCommand):
    help = "Reset and seed FCFS demo data"

    @transaction.atomic
    def handle(self, *args, **options):
        self.stdout.write(self.style.WARNING("Cleaning old data..."))

        # Delete Old Data
        OrderLine.objects.all().delete()
        Order.objects.all().delete()
        SKU.objects.all().delete()
        User.objects.filter(
            email__in=[
                "operator@example.com",
                "customer@example.com",
                "admin@example.com"
            ]
        ).delete()

        self.stdout.write(self.style.SUCCESS("Old data cleaned successfully ✅"))

        # =========================================
        # CREATE ADMIN (Removed username field)
        # =========================================
        admin_user = User.objects.create(
            email="admin@example.com",
            role="ADMIN",
            is_staff=True,
            is_superuser=True
        )
        admin_user.set_password("password123")
        admin_user.save()

        # =========================================
        # CREATE OPERATOR (Removed username field)
        # =========================================
        operator = User.objects.create(
            email="operator@example.com",
            role="OPERATOR"
        )
        operator.set_password("password123")
        operator.save()

        # =========================================
        # CREATE CUSTOMER (Removed username field)
        # =========================================
        customer = User.objects.create(
            email="customer@example.com",
            role="CUSTOMER"
        )
        customer.set_password("password123")
        customer.save()

        # =========================================
        # CREATE SKUS
        # =========================================
        sku1 = SKU.objects.create(
            code="IPHONE15",
            name="iPhone 15 Pro",
            available_quantity=10,
            reserved_quantity=0
        )

        sku2 = SKU.objects.create(
            code="CHARGER20W",
            name="Apple 20W Fast Charger",
            available_quantity=5,
            reserved_quantity=0
        )

        self.stdout.write(self.style.SUCCESS(f"Created ADMIN -> admin@example.com / password123"))
        self.stdout.write(self.style.SUCCESS(f"Created OPERATOR -> operator@example.com / password123"))
        self.stdout.write(self.style.SUCCESS(f"Created CUSTOMER -> customer@example.com / password123"))
        self.stdout.write(self.style.SUCCESS(f"Created SKU -> {sku1.code} (Qty: 10)"))
        self.stdout.write(self.style.SUCCESS(f"Created SKU -> {sku2.code} (Qty: 5)"))

        self.stdout.write(self.style.SUCCESS("\n🎉 Database reset + seeding completed successfully!"))