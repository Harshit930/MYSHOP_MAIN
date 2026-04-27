"""Populate the DB with demo categories, brands and products for quick previews."""
from decimal import Decimal

from django.core.management.base import BaseCommand

from shop.models import Brand, Category, Product, Slider


CATEGORIES = ["Electronics", "Fashion", "Grocery", "Home", "Beauty", "Sports"]
BRANDS = ["Apple", "Samsung", "Nike", "Adidas", "Sony", "Dell"]

PRODUCTS = [
    ("Wireless Noise-Cancelling Headphones", "Electronics", "Sony", "12999.00", 15, True),
    ("Smartphone Pro Max 256GB", "Electronics", "Apple", "129900.00", 8, True),
    ("4K Ultra HD Smart TV 55\"", "Electronics", "Samsung", "59999.00", 0, True),
    ("Mechanical Gaming Keyboard", "Electronics", "Dell", "5499.00", 20, False),
    ("Air Max Running Shoes", "Fashion", "Nike", "8999.00", 25, True),
    ("Classic Cotton T-Shirt", "Fashion", "Adidas", "1499.00", 10, False),
    ("Slim Fit Denim Jeans", "Fashion", "Adidas", "2499.00", 0, False),
    ("Premium Leather Backpack", "Fashion", "Nike", "3999.00", 12, True),
    ("Organic Almonds 500g", "Grocery", "Apple", "699.00", 35, False),
    ("Cold-Pressed Olive Oil 1L", "Grocery", "Sony", "899.00", 0, False),
    ("Aromatic Basmati Rice 5kg", "Grocery", "Samsung", "549.00", 18, False),
    ("Smart Espresso Machine", "Home", "Dell", "24999.00", 5, True),
]


class Command(BaseCommand):
    help = "Seed demo data for the storefront."

    def handle(self, *args, **opts):
        for name in CATEGORIES:
            Category.objects.get_or_create(name=name)
        for name in BRANDS:
            Brand.objects.get_or_create(name=name)

        for name, cat, brand, price, discount, featured in PRODUCTS:
            Product.objects.get_or_create(
                name=name,
                defaults={
                    "description": f"High-quality {name.lower()} curated for the modern shopper.",
                    "price": Decimal(price),
                    "discount_percent": discount,
                    "stock": 25 if not name.endswith("0") else 0,
                    "category": Category.objects.get(name=cat),
                    "brand": Brand.objects.get(name=brand),
                    "is_active": True,
                    "is_featured": featured,
                    # leave image blank — UI will show a graceful placeholder
                },
            )

        for i, title in enumerate(
            [
                ("Mega Sale — Up to 60% off", "Refresh your wardrobe and your home"),
                ("New tech, new you", "The latest electronics from top brands"),
                ("Daily essentials, delivered", "Grocery you can count on"),
            ]
        ):
            Slider.objects.get_or_create(
                title=title[0],
                defaults={"subtitle": title[1], "sort_order": i, "image": ""},
            )

        self.stdout.write(self.style.SUCCESS("Demo data ready."))
