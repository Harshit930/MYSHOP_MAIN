"""Views for MyShop — storefront, cart, checkout, auth and dashboard."""
from django.contrib import messages
from django.contrib.auth import get_user_model, login
from django.contrib.auth.decorators import login_required, user_passes_test
from django.db.models import Q
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.http import require_POST

from .cart import Cart
from .forms import (
    BrandForm,
    CategoryForm,
    CheckoutForm,
    ContactForm,
    ProductForm,
    SignupForm,
    SliderForm,
)
from .models import Brand, Category, Contact, Order, OrderItem, Product, Slider

User = get_user_model()


def staff_required(view):
    return user_passes_test(lambda u: u.is_active and u.is_staff)(view)


# ---------- Storefront ----------
def home(request):
    return render(
        request,
        "shop/home.html",
        {
            "sliders": Slider.objects.filter(is_active=True),
            "categories": Category.objects.all()[:8],
            "brands": Brand.objects.all()[:12],
            "featured": Product.objects.filter(is_active=True, is_featured=True)[:8],
            "latest": Product.objects.filter(is_active=True)[:8],
        },
    )


def product_list(request):
    products = Product.objects.filter(is_active=True).select_related("category", "brand")
    return render(
        request,
        "shop/product_list.html",
        {"products": products, "title": "All products"},
    )


def product_detail(request, slug):
    product = get_object_or_404(Product, slug=slug, is_active=True)
    related = (
        Product.objects.filter(is_active=True, category=product.category)
        .exclude(pk=product.pk)[:4]
    )
    return render(request, "shop/product_detail.html", {"product": product, "related": related})


def category_detail(request, slug):
    category = get_object_or_404(Category, slug=slug)
    products = category.products.filter(is_active=True)
    return render(
        request,
        "shop/product_list.html",
        {"products": products, "title": category.name, "category": category},
    )


def brand_detail(request, slug):
    brand = get_object_or_404(Brand, slug=slug)
    products = brand.products.filter(is_active=True)
    return render(
        request,
        "shop/product_list.html",
        {"products": products, "title": brand.name, "brand": brand},
    )


def search(request):
    q = (request.GET.get("q") or "").strip()
    products = (
        Product.objects.filter(is_active=True)
        .filter(Q(name__icontains=q) | Q(description__icontains=q))
        if q
        else Product.objects.none()
    )
    return render(
        request,
        "shop/product_list.html",
        {"products": products, "title": f"Search: {q}" if q else "Search", "query": q},
    )


def about(request):
    return render(request, "shop/about.html")


def contact(request):
    if request.method == "POST":
        form = ContactForm(request.POST)
        if form.is_valid():
            form.save()
            messages.success(request, "Thanks — we'll get back to you shortly.")
            return redirect("contact")
    else:
        form = ContactForm()
    return render(request, "shop/contact.html", {"form": form})


# ---------- Cart ----------
def cart_detail(request):
    cart = Cart(request)
    return render(request, "shop/cart.html", {"cart": cart})


@require_POST
def cart_add(request, product_id):
    product = get_object_or_404(Product, pk=product_id, is_active=True)
    qty = int(request.POST.get("quantity", 1) or 1)
    Cart(request).add(product, quantity=qty)
    messages.success(request, f"Added “{product.name}” to your cart.")
    return redirect(request.POST.get("next") or "cart_detail")


@require_POST
def cart_update(request, product_id):
    product = get_object_or_404(Product, pk=product_id)
    qty = int(request.POST.get("quantity", 1) or 1)
    Cart(request).add(product, quantity=qty, override=True)
    return redirect("cart_detail")


@require_POST
def cart_remove(request, product_id):
    product = get_object_or_404(Product, pk=product_id)
    Cart(request).remove(product)
    return redirect("cart_detail")


# ---------- Checkout & orders ----------
@login_required
def checkout(request):
    cart = Cart(request)
    if len(cart) == 0:
        messages.info(request, "Your cart is empty.")
        return redirect("product_list")

    initial = {"full_name": request.user.get_full_name() or request.user.username,
               "email": request.user.email}
    if request.method == "POST":
        form = CheckoutForm(request.POST)
        if form.is_valid():
            order = form.save(commit=False)
            order.user = request.user
            order.save()
            for item in cart:
                OrderItem.objects.create(
                    order=order,
                    product=item["product"],
                    name_snapshot=item["product"].name,
                    unit_price=item["unit_price"],
                    quantity=item["quantity"],
                )
            order.recalc_total()
            cart.clear()
            messages.success(request, f"Order #{order.pk} placed successfully.")
            return redirect("order_detail", order_id=order.pk)
    else:
        form = CheckoutForm(initial=initial)
    return render(request, "shop/checkout.html", {"form": form, "cart": cart})


@login_required
def my_orders(request):
    orders = request.user.orders.all().prefetch_related("items")
    return render(request, "shop/my_orders.html", {"orders": orders})


@login_required
def order_detail(request, order_id):
    order = get_object_or_404(Order, pk=order_id, user=request.user)
    return render(request, "shop/order_detail.html", {"order": order})


# ---------- Auth ----------
def signup(request):
    if request.method == "POST":
        form = SignupForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)
            messages.success(request, "Welcome to MyShop!")
            return redirect("home")
    else:
        form = SignupForm()
    return render(request, "registration/signup.html", {"form": form})


# ---------- Staff dashboard ----------
@staff_required
def dashboard(request):
    return render(
        request,
        "dashboard/dashboard.html",
        {
            "stats": {
                "products": Product.objects.count(),
                "orders": Order.objects.count(),
                "pending": Order.objects.filter(status=Order.PENDING).count(),
                "users": User.objects.count(),
            },
            "recent_orders": Order.objects.all()[:8],
        },
    )


# Generic CRUD helpers — keep view code small.
def _crud_list(request, qs, template, ctx_name="objects"):
    return render(request, template, {ctx_name: qs})


def _crud_form(request, instance, form_cls, template, redirect_to, label):
    if request.method == "POST":
        form = form_cls(request.POST, request.FILES, instance=instance)
        if form.is_valid():
            form.save()
            messages.success(request, f"{label} saved.")
            return redirect(redirect_to)
    else:
        form = form_cls(instance=instance)
    return render(request, template, {"form": form, "instance": instance, "label": label})


def _crud_delete(request, instance, redirect_to, label):
    if request.method == "POST":
        instance.delete()
        messages.success(request, f"{label} deleted.")
    return redirect(redirect_to)


# Products
@staff_required
def dash_products(request):
    return _crud_list(request, Product.objects.all(), "dashboard/product_list.html", "products")


@staff_required
def dash_product_new(request):
    return _crud_form(request, None, ProductForm, "dashboard/product_form.html", "dash_products", "Product")


@staff_required
def dash_product_edit(request, pk):
    return _crud_form(request, get_object_or_404(Product, pk=pk), ProductForm, "dashboard/product_form.html", "dash_products", "Product")


@staff_required
def dash_product_delete(request, pk):
    return _crud_delete(request, get_object_or_404(Product, pk=pk), "dash_products", "Product")


# Categories
@staff_required
def dash_categories(request):
    return _crud_list(request, Category.objects.all(), "dashboard/category_list.html", "categories")


@staff_required
def dash_category_new(request):
    return _crud_form(request, None, CategoryForm, "dashboard/category_form.html", "dash_categories", "Category")


@staff_required
def dash_category_edit(request, pk):
    return _crud_form(request, get_object_or_404(Category, pk=pk), CategoryForm, "dashboard/category_form.html", "dash_categories", "Category")


@staff_required
def dash_category_delete(request, pk):
    return _crud_delete(request, get_object_or_404(Category, pk=pk), "dash_categories", "Category")


# Brands
@staff_required
def dash_brands(request):
    return _crud_list(request, Brand.objects.all(), "dashboard/brand_list.html", "brands")


@staff_required
def dash_brand_new(request):
    return _crud_form(request, None, BrandForm, "dashboard/brand_form.html", "dash_brands", "Brand")


@staff_required
def dash_brand_edit(request, pk):
    return _crud_form(request, get_object_or_404(Brand, pk=pk), BrandForm, "dashboard/brand_form.html", "dash_brands", "Brand")


@staff_required
def dash_brand_delete(request, pk):
    return _crud_delete(request, get_object_or_404(Brand, pk=pk), "dash_brands", "Brand")


# Sliders
@staff_required
def dash_sliders(request):
    return _crud_list(request, Slider.objects.all(), "dashboard/slider_list.html", "sliders")


@staff_required
def dash_slider_new(request):
    return _crud_form(request, None, SliderForm, "dashboard/slider_form.html", "dash_sliders", "Slider")


@staff_required
def dash_slider_edit(request, pk):
    return _crud_form(request, get_object_or_404(Slider, pk=pk), SliderForm, "dashboard/slider_form.html", "dash_sliders", "Slider")


@staff_required
def dash_slider_delete(request, pk):
    return _crud_delete(request, get_object_or_404(Slider, pk=pk), "dash_sliders", "Slider")


# Orders
@staff_required
def dash_orders(request):
    return _crud_list(request, Order.objects.all().prefetch_related("items"), "dashboard/order_list.html", "orders")


@staff_required
@require_POST
def dash_order_status(request, pk):
    order = get_object_or_404(Order, pk=pk)
    new_status = request.POST.get("status")
    if new_status in dict(Order.STATUS_CHOICES):
        order.status = new_status
        order.save(update_fields=["status"])
        messages.success(request, f"Order #{order.pk} status updated.")
    return redirect("dash_orders")


# Contacts
@staff_required
def dash_contacts(request):
    return _crud_list(request, Contact.objects.all(), "dashboard/contact_list.html", "contacts")


@staff_required
def dash_contact_delete(request, pk):
    return _crud_delete(request, get_object_or_404(Contact, pk=pk), "dash_contacts", "Message")


# Users
@staff_required
def dash_users(request):
    return _crud_list(request, User.objects.all().order_by("-date_joined"), "dashboard/user_list.html", "users")
