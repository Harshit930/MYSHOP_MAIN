from django.contrib.auth import views as auth_views
from django.urls import path

from . import views

urlpatterns = [
    # Storefront
    path("", views.home, name="home"),
    path("products/", views.product_list, name="product_list"),
    path("products/<slug:slug>/", views.product_detail, name="product_detail"),
    path("category/<slug:slug>/", views.category_detail, name="category_detail"),
    path("brand/<slug:slug>/", views.brand_detail, name="brand_detail"),
    path("search/", views.search, name="search"),
    path("about/", views.about, name="about"),
    path("contact/", views.contact, name="contact"),

    # Cart
    path("cart/", views.cart_detail, name="cart_detail"),
    path("cart/add/<int:product_id>/", views.cart_add, name="cart_add"),
    path("cart/update/<int:product_id>/", views.cart_update, name="cart_update"),
    path("cart/remove/<int:product_id>/", views.cart_remove, name="cart_remove"),

    # Checkout & orders
    path("checkout/", views.checkout, name="checkout"),
    path("orders/", views.my_orders, name="my_orders"),
    path("orders/<int:order_id>/", views.order_detail, name="order_detail"),

    # Auth
    path("accounts/signup/", views.signup, name="signup"),
    path(
        "accounts/login/",
        auth_views.LoginView.as_view(template_name="registration/login.html"),
        name="login",
    ),
    path("accounts/logout/", auth_views.LogoutView.as_view(), name="logout"),
    path(
        "accounts/password-reset/",
        auth_views.PasswordResetView.as_view(template_name="registration/password_reset_form.html"),
        name="password_reset",
    ),
    path(
        "accounts/password-reset/done/",
        auth_views.PasswordResetDoneView.as_view(template_name="registration/password_reset_done.html"),
        name="password_reset_done",
    ),
    path(
        "accounts/reset/<uidb64>/<token>/",
        auth_views.PasswordResetConfirmView.as_view(template_name="registration/password_reset_confirm.html"),
        name="password_reset_confirm",
    ),
    path(
        "accounts/reset/done/",
        auth_views.PasswordResetCompleteView.as_view(template_name="registration/password_reset_complete.html"),
        name="password_reset_complete",
    ),

    # Staff dashboard
    path("dashboard/", views.dashboard, name="dashboard"),
    path("dashboard/products/", views.dash_products, name="dash_products"),
    path("dashboard/products/new/", views.dash_product_new, name="dash_product_new"),
    path("dashboard/products/<int:pk>/edit/", views.dash_product_edit, name="dash_product_edit"),
    path("dashboard/products/<int:pk>/delete/", views.dash_product_delete, name="dash_product_delete"),

    path("dashboard/categories/", views.dash_categories, name="dash_categories"),
    path("dashboard/categories/new/", views.dash_category_new, name="dash_category_new"),
    path("dashboard/categories/<int:pk>/edit/", views.dash_category_edit, name="dash_category_edit"),
    path("dashboard/categories/<int:pk>/delete/", views.dash_category_delete, name="dash_category_delete"),

    path("dashboard/brands/", views.dash_brands, name="dash_brands"),
    path("dashboard/brands/new/", views.dash_brand_new, name="dash_brand_new"),
    path("dashboard/brands/<int:pk>/edit/", views.dash_brand_edit, name="dash_brand_edit"),
    path("dashboard/brands/<int:pk>/delete/", views.dash_brand_delete, name="dash_brand_delete"),

    path("dashboard/sliders/", views.dash_sliders, name="dash_sliders"),
    path("dashboard/sliders/new/", views.dash_slider_new, name="dash_slider_new"),
    path("dashboard/sliders/<int:pk>/edit/", views.dash_slider_edit, name="dash_slider_edit"),
    path("dashboard/sliders/<int:pk>/delete/", views.dash_slider_delete, name="dash_slider_delete"),

    path("dashboard/orders/", views.dash_orders, name="dash_orders"),
    path("dashboard/orders/<int:pk>/status/", views.dash_order_status, name="dash_order_status"),

    path("dashboard/contacts/", views.dash_contacts, name="dash_contacts"),
    path("dashboard/contacts/<int:pk>/delete/", views.dash_contact_delete, name="dash_contact_delete"),

    path("dashboard/users/", views.dash_users, name="dash_users"),
]
