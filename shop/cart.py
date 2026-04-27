"""Session-based shopping cart.

Stored as: session[CART_SESSION_ID] = {product_id: {"qty": n}}
"""
from decimal import Decimal

from django.conf import settings

from .models import Product


class Cart:
    def __init__(self, request):
        self.session = request.session
        cart = self.session.get(settings.CART_SESSION_ID)
        if not cart:
            cart = self.session[settings.CART_SESSION_ID] = {}
        self.cart = cart

    def add(self, product: Product, quantity: int = 1, override: bool = False):
        pid = str(product.pk)
        item = self.cart.get(pid, {"qty": 0})
        item["qty"] = quantity if override else item["qty"] + quantity
        if item["qty"] < 1:
            self.cart.pop(pid, None)
        else:
            item["qty"] = min(item["qty"], max(product.stock, 1))
            self.cart[pid] = item
        self.save()

    def remove(self, product: Product):
        self.cart.pop(str(product.pk), None)
        self.save()

    def clear(self):
        self.session[settings.CART_SESSION_ID] = {}
        self.cart = self.session[settings.CART_SESSION_ID]
        self.save()

    def save(self):
        self.session.modified = True

    def __iter__(self):
        product_ids = [int(pid) for pid in self.cart.keys()]
        products = Product.objects.filter(pk__in=product_ids)
        for product in products:
            qty = self.cart[str(product.pk)]["qty"]
            yield {
                "product": product,
                "quantity": qty,
                "unit_price": product.final_price,
                "line_total": product.final_price * qty,
            }

    def __len__(self):
        return sum(item["qty"] for item in self.cart.values())

    @property
    def total(self) -> Decimal:
        return sum(
            (item["unit_price"] * item["quantity"] for item in self),
            Decimal("0.00"),
        )
