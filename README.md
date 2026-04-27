# MyShop — Modern Django E-commerce

An optimized, secure rewrite of the original `Myshop-main` Django project, with a fully redesigned modern e-commerce UI built on Tailwind CSS.

## What was fixed vs. the original

| Area | Original | Optimized |
| --- | --- | --- |
| Passwords | Stored in plaintext | Hashed via Django's `auth_user` (PBKDF2) |
| Authentication | Custom broken `signintable` (anyone could log in if any user had matching password) | Django's built-in `User`, `LoginView`, `LogoutView`, `PasswordResetView` |
| Models | 9 disconnected tables, no relations, prices/quantities as `CharField` | Proper relations (`Product` → `Category`/`Brand`, `Order` → `User`, `OrderItem` → `Order`/`Product`), `Decimal` prices, `PositiveIntegerField` stock |
| Cart | Did not exist | Session-based cart with add/update/remove |
| Checkout | Single-row insert with no link to user/products | Full order with line items, shipping address, total, status timeline |
| Admin panel | Custom hand-rolled CRUD pages duplicated for every model | Django Admin + a styled staff dashboard |
| Database | Hardcoded MySQL `root/1234` | SQLite by default (zero-config), env-overridable |
| Forms | Raw `request.POST['x']` (KeyError on any missing field) | Django `ModelForm` with validation |
| CSRF | Inconsistent | `{% csrf_token %}` on every form |
| Templates | 30+ unrelated HTML files, jQuery 1.x, broken layouts | Single base template, Tailwind CSS, responsive, modern e-commerce UX |
| Static/media | Mixed into apps | Centralized `static/` + `media/`, served via `MEDIA_URL` in dev |
| Secrets | `SECRET_KEY` checked in | Read from `.env` via `python-decouple`, safe default for dev |
| Code size | `views.py` 530 lines of duplicated CRUD | `views.py` ~290 lines using class-based views |

## Tech stack

- Python 3.10+ / Django 5
- SQLite (default) — switch to Postgres/MySQL via `DATABASE_URL` style env vars
- Tailwind CSS (CDN) for the storefront UI
- Pillow for image uploads

## Quick start

```bash
cd myshop_optimized
python -m venv .venv
source .venv/bin/activate          # Windows: .venv\Scripts\activate
pip install -r requirements.txt

python manage.py migrate
python manage.py createsuperuser   # for /admin and /dashboard
python manage.py seed_demo         # optional: load demo categories + products
python manage.py runserver
```

Then visit:

- `http://127.0.0.1:8000/` — storefront
- `http://127.0.0.1:8000/accounts/login/` — customer login
- `http://127.0.0.1:8000/dashboard/` — staff dashboard (requires `is_staff`)
- `http://127.0.0.1:8000/admin/` — Django admin

## Project structure

```
myshop_optimized/
├── manage.py
├── requirements.txt
├── myshop/                # Project settings
│   ├── settings.py
│   ├── urls.py
│   ├── asgi.py
│   └── wsgi.py
└── shop/                  # Single app, all features
    ├── models.py          # Category, Brand, Slider, Product, Order, OrderItem, Contact, Profile
    ├── forms.py           # ModelForms + signup/checkout/contact
    ├── views.py           # Storefront + auth + dashboard CRUD
    ├── urls.py
    ├── admin.py
    ├── cart.py            # Session-based cart helper
    ├── context_processors.py  # Inject categories + cart count into every template
    ├── management/commands/seed_demo.py
    └── templatetags/shop_extras.py
```

## Migrating data from the original project

The original used MySQL with these tables: `signup_table`, `loginpanal`, `logintbl`, `signin_table`, `image_table`, `slider_table`, `category_table`, `brand_table`, `contact_table`, `order`. A `dumpdata` from the old DB will not load directly because models changed (passwords are now hashed and orders link to users). Re-import data through the dashboard or the seed command.
