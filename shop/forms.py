from django import forms
from django.contrib.auth import get_user_model
from django.contrib.auth.forms import UserCreationForm

from .models import Brand, Category, Contact, Order, Product, Slider

User = get_user_model()


# ---------- Auth ----------
class SignupForm(UserCreationForm):
    email = forms.EmailField(required=True)

    class Meta:
        model = User
        fields = ("username", "email", "password1", "password2")

    def save(self, commit=True):
        user = super().save(commit=False)
        user.email = self.cleaned_data["email"]
        if commit:
            user.save()
        return user


# ---------- Storefront ----------
class ContactForm(forms.ModelForm):
    class Meta:
        model = Contact
        fields = ("first_name", "last_name", "email", "country", "subject", "message")
        widgets = {"message": forms.Textarea(attrs={"rows": 4})}


class CheckoutForm(forms.ModelForm):
    class Meta:
        model = Order
        fields = (
            "full_name",
            "email",
            "phone",
            "address",
            "city",
            "postal_code",
            "country",
        )


# ---------- Dashboard CRUD ----------
class ProductForm(forms.ModelForm):
    class Meta:
        model = Product
        fields = (
            "name",
            "description",
            "image",
            "price",
            "discount_percent",
            "stock",
            "category",
            "brand",
            "is_active",
            "is_featured",
        )


class CategoryForm(forms.ModelForm):
    class Meta:
        model = Category
        fields = ("name", "image")


class BrandForm(forms.ModelForm):
    class Meta:
        model = Brand
        fields = ("name", "image")


class SliderForm(forms.ModelForm):
    class Meta:
        model = Slider
        fields = ("title", "subtitle", "image", "link", "is_active", "sort_order")
