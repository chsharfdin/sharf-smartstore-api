# Sharf-SmartStore API

A REST API backend for the **Sharf-SmartStore** e-commerce app, built with Django REST
Framework + JWT authentication. This is designed to be consumed by a **Flutter mobile app**
(or any other client) — there are no HTML pages here, only JSON endpoints.

## Tech Stack

- Django 5 + Django REST Framework
- JWT auth via `djangorestframework-simplejwt`
- SQLite (default, zero setup)
- CORS enabled for cross-origin calls from your Flutter app

## Setup

```bash
python -m venv venv
source venv/bin/activate          # Windows: venv\Scripts\activate
pip install -r requirements.txt
python manage.py makemigrations
python manage.py migrate
python manage.py seed_data        # creates admin/Admin@12345 + sample products + WELCOME10 coupon
python manage.py runserver 0.0.0.0:8000
```

Admin panel: `http://127.0.0.1:8000/admin/`

**Important for Flutter on a real device or emulator:** `127.0.0.1` on your computer is NOT
reachable from a phone or Android emulator.
- Android emulator → use `http://10.0.2.2:8000/`
- iOS simulator → `http://127.0.0.1:8000/` works
- Physical device → use your computer's LAN IP, e.g. `http://192.168.1.100:8000/`, and make
  sure your firewall allows the connection and you ran `runserver 0.0.0.0:8000`.

## Authentication Flow

1. `POST /api/auth/register/` to create an account.
2. `POST /api/auth/login/` with `username` + `password` → returns `access` and `refresh` JWT tokens.
3. Send `Authorization: Bearer <access_token>` on every subsequent request that needs auth.
4. When the access token expires (1 day), call `POST /api/auth/token/refresh/` with the `refresh` token to get a new `access` token.

## API Reference

### Auth (`/api/auth/`)
| Method | Endpoint | Auth | Body |
|---|---|---|---|
| POST | `/api/auth/register/` | No | `username, email, first_name, last_name, password, password2` |
| POST | `/api/auth/login/` | No | `username, password` → `{access, refresh, user}` |
| POST | `/api/auth/token/refresh/` | No | `refresh` → `{access}` |
| GET/PUT | `/api/auth/profile/` | Yes | profile fields |
| POST | `/api/auth/change-password/` | Yes | `old_password, new_password` |
| POST | `/api/auth/forgot-password/` | No | `email` |
| POST | `/api/auth/reset-password-confirm/` | No | `uid, token, new_password` |

### Products (`/api/`)
| Method | Endpoint | Auth | Notes |
|---|---|---|---|
| GET | `/api/categories/` | No | |
| GET | `/api/brands/` | No | |
| GET | `/api/products/` | No | `?search=`, `?category__slug=`, `?brand__slug=`, `?min_price=`, `?max_price=`, `?ordering=price/-price/-created_at`, `?page=` |
| GET | `/api/products/featured/` | No | |
| GET | `/api/products/<slug>/` | No | full detail incl. reviews, gallery |
| POST | `/api/products/<slug>/reviews/` | Yes | `rating, title, comment` |
| GET | `/api/wishlist/` | Yes | |
| POST | `/api/wishlist/` | Yes | `product_id` |
| DELETE | `/api/wishlist/<product_id>/` | Yes | |

### Cart (`/api/cart/`)
| Method | Endpoint | Auth | Body |
|---|---|---|---|
| GET | `/api/cart/` | Yes | |
| POST | `/api/cart/add/` | Yes | `product_id, quantity` |
| PUT | `/api/cart/update/<item_id>/` | Yes | `quantity` |
| DELETE | `/api/cart/remove/<item_id>/` | Yes | |
| DELETE | `/api/cart/clear/` | Yes | |

### Orders (`/api/orders/`)
| Method | Endpoint | Auth | Body |
|---|---|---|---|
| POST | `/api/orders/checkout/` | Yes | `full_name, email, phone, address, city, state, postal_code, country, payment_method (cod/card/wallet), notes, coupon_code` |
| GET | `/api/orders/` | Yes | order history |
| GET | `/api/orders/<order_number>/` | Yes | |
| GET | `/api/orders/<order_number>/track/` | Yes | |

### Payments (`/api/payments/`)
| Method | Endpoint | Auth | Body |
|---|---|---|---|
| POST | `/api/payments/process/<order_number>/` | Yes | card: `card_name, card_number, expiry, cvv` / wallet: no body |

> Payments are simulated — no real gateway or transactions are involved.

## Flutter Integration Example

Add to `pubspec.yaml`:
```yaml
dependencies:
  http: ^1.2.0
  shared_preferences: ^2.2.0   # for storing the JWT tokens on-device
```

**Login and store the token:**
```dart
import 'dart:convert';
import 'package:http/http.dart' as http;
import 'package:shared_preferences/shared_preferences.dart';

const String baseUrl = 'http://10.0.2.2:8000/api'; // Android emulator

Future<bool> login(String username, String password) async {
  final response = await http.post(
    Uri.parse('$baseUrl/auth/login/'),
    headers: {'Content-Type': 'application/json'},
    body: jsonEncode({'username': username, 'password': password}),
  );

  if (response.statusCode == 200) {
    final data = jsonDecode(response.body);
    final prefs = await SharedPreferences.getInstance();
    await prefs.setString('access_token', data['access']);
    await prefs.setString('refresh_token', data['refresh']);
    return true;
  }
  return false;
}
```

**Calling an authenticated endpoint:**
```dart
Future<List<dynamic>> fetchCart() async {
  final prefs = await SharedPreferences.getInstance();
  final token = prefs.getString('access_token');

  final response = await http.get(
    Uri.parse('$baseUrl/cart/'),
    headers: {'Authorization': 'Bearer $token'},
  );

  if (response.statusCode == 200) {
    final data = jsonDecode(response.body);
    return data['items'];
  }
  throw Exception('Failed to load cart');
}
```

**Fetching the product catalog (no auth needed):**
```dart
Future<List<dynamic>> fetchProducts({String? search}) async {
  final uri = Uri.parse('$baseUrl/products/').replace(
    queryParameters: search != null ? {'search': search} : null,
  );
  final response = await http.get(uri);
  final data = jsonDecode(response.body);
  return data['results']; // paginated: {count, next, previous, results}
}
```

## Notes

- `DEBUG = True` and a hardcoded `SECRET_KEY` are set for local development only —
  change both, set a real `ALLOWED_HOSTS`, and disable `CORS_ALLOW_ALL_ORIGINS` before
  deploying to production.
- Run the test suite with:
  ```bash
  python manage.py test
  ```
- Browsable API (handy while building the Flutter app) is available at any endpoint URL
  when opened in a regular browser — DRF renders an interactive HTML view of the same JSON API.
