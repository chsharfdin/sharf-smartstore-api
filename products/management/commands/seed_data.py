"""
Populates the database with sample data so the API has something to return
the first time the Flutter app connects.

Usage: python manage.py seed_data
"""
from decimal import Decimal
from django.core.management.base import BaseCommand
from django.contrib.auth.models import User
from django.utils import timezone
from datetime import timedelta

from products.models import Category, Brand, Product
from orders.models import Coupon


class Command(BaseCommand):
    help = 'Populates the database with sample categories, brands, products, and a coupon.'

    def handle(self, *args, **options):
        self.stdout.write('Seeding Sharf-SmartStore API with sample data...')

        if not User.objects.filter(is_superuser=True).exists():
            User.objects.create_superuser(username='admin', email='admin@sharfsmartstore.com', password='Admin@12345')
            self.stdout.write(self.style.SUCCESS('Created superuser -> username: admin / password: Admin@12345'))

        categories_data = ['Electronics', 'Fashion', 'Home & Kitchen', 'Books', 'Sports & Outdoors', 'Beauty & Health']
        categories = {}
        for name in categories_data:
            cat, _ = Category.objects.get_or_create(name=name, defaults={'description': f'Shop the best {name.lower()} products.'})
            categories[name] = cat

        brands_data = ['Generic', 'Nova', 'Zenith', 'UrbanCraft', 'Peak']
        brands = {}
        for name in brands_data:
            brand, _ = Brand.objects.get_or_create(name=name)
            brands[name] = brand

        products_data = [
            ('Wireless Bluetooth Headphones', 'Electronics', 'Nova', Decimal('89.99'), Decimal('69.99'), 25, True),
            ('Smartphone 128GB', 'Electronics', 'Zenith', Decimal('599.00'), None, 15, True),
            ('4K Smart LED TV 43"', 'Electronics', 'Nova', Decimal('349.00'), Decimal('299.00'), 8, False),
            ("Men's Casual Denim Jacket", 'Fashion', 'UrbanCraft', Decimal('59.99'), None, 30, True),
            ("Women's Running Shoes", 'Fashion', 'Peak', Decimal('74.99'), Decimal('54.99'), 20, True),
            ('Leather Wallet', 'Fashion', 'UrbanCraft', Decimal('24.99'), None, 50, False),
            ('Non-Stick Cookware Set', 'Home & Kitchen', 'Generic', Decimal('129.99'), Decimal('99.99'), 12, True),
            ('Electric Kettle 1.7L', 'Home & Kitchen', 'Nova', Decimal('29.99'), None, 40, False),
            ('The Art of Programming', 'Books', 'Generic', Decimal('34.99'), None, 60, False),
            ('Mystery Novel Bundle', 'Books', 'Generic', Decimal('19.99'), Decimal('14.99'), 45, False),
            ('Yoga Mat Premium', 'Sports & Outdoors', 'Peak', Decimal('27.99'), None, 35, True),
            ('Adjustable Dumbbell Set', 'Sports & Outdoors', 'Peak', Decimal('149.99'), Decimal('119.99'), 10, True),
            ('Organic Face Serum', 'Beauty & Health', 'Zenith', Decimal('22.99'), None, 55, False),
            ('Electric Toothbrush', 'Beauty & Health', 'Nova', Decimal('39.99'), Decimal('29.99'), 22, False),
        ]

        created_count = 0
        for name, cat_name, brand_name, price, discount_price, stock, featured in products_data:
            if not Product.objects.filter(name=name).exists():
                Product.objects.create(
                    name=name, category=categories[cat_name], brand=brands[brand_name],
                    description=f'{name} - a high quality product from our {cat_name} collection.',
                    short_description=f'Premium {name.lower()} at an unbeatable price.',
                    price=price, discount_price=discount_price, stock=stock,
                    is_active=True, is_featured=featured,
                )
                created_count += 1

        self.stdout.write(self.style.SUCCESS(f'Created {created_count} sample products.'))

        if not Coupon.objects.filter(code='WELCOME10').exists():
            Coupon.objects.create(
                code='WELCOME10', discount_type='percent', discount_value=Decimal('10.00'),
                minimum_order_amount=Decimal('20.00'), valid_from=timezone.now(),
                valid_to=timezone.now() + timedelta(days=365), usage_limit=1000, is_active=True,
            )
            self.stdout.write(self.style.SUCCESS('Created coupon code: WELCOME10 (10% off, min order $20)'))

        self.stdout.write(self.style.SUCCESS('Seeding complete! Start the server and call the API from Flutter.'))
