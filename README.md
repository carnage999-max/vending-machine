# GigGap Vending Machine API

A RESTful API built with Django REST Framework that simulates a vending machine.
The system supports two user roles — buyers and sellers — with distinct permissions and behavior.

## Overview

The API allows:

* Sellers to create, update, and delete products.
* Buyers to deposit coins, purchase products, and reset their balance.
* Secure JWT authentication for all endpoints (except registration and public product listing).
* Session control: only one active session per account, with `/logout/all` for global logout.
* Swagger UI documentation powered by `drf-spectacular`.

## Features

### Authentication

* JWT-based authentication via `djangorestframework-simplejwt`.
* Blacklisted token support to invalidate sessions.
* Duplicate login detection with clear feedback. If you hit `There is already an active session using your account`, blacklist the stale refresh token via:
  1. `POST /api/users/logout/all/` with your current Bearer token, or
  2. The same endpoint without a token but with `{"username": "...", "password": "..."}` in the body when your access token already expired.
  After either call succeeds you can immediately request new tokens.
* Endpoints:

  * `POST /api/users/token/`
  * `POST /api/users/token/refresh/`
  * `POST /api/users/logout/`
  * `POST /api/users/logout/all/` — accepts either a valid JWT or username/password payload to terminate every session.

### Users

* Single user model containing both authentication and profile data.
* Roles: `buyer` and `seller`.
* Endpoints:

  * `GET /api/users/` — authenticated user list (restricted to your own record unless staff).
  * `POST /api/users/` — open registration endpoint aligned with the challenge brief.
  * `GET /api/users/<id>/`, `PATCH /api/users/<id>/`, `DELETE /api/users/<id>/` — manage your own user resource.
  * `POST /api/users/register/` — open registration for new users.

### Products

* Sellers can create, update, and delete products they own.
* Anyone can list or view products.
* Product cost must be a multiple of 5 (in cents).
* Endpoints:

  * `GET /api/machine/products/`
  * `POST /api/machine/products/`
  * `PUT /api/machine/products/<id>/`
  * `DELETE /api/machine/products/<id>/`

### Buyer Operations

* Deposit only valid coins: 5, 10, 20, 50, 100.
* Purchase one product type at a time.
* Receive change in valid denominations.
* Reset deposit back to zero.
* Endpoints:

  * `POST /api/machine/deposit/`
  * `POST /api/machine/buy/`
  * `POST /api/machine/reset/`

## Technologies

* Python 3.10+
* Django 5.x
* Django REST Framework
* SimpleJWT (with blacklist)
* drf-spectacular (for Swagger / ReDoc)
* pytest, factory_boy, pytest-django (for testing)
* black (code formatting)

## Installation

1. Clone the repository:

   ```bash
   git clone https://github.com/<your-username>/vending-machine-api.git
   cd vending-machine-api
   ```

2. Create and activate a virtual environment:

   ```bash
   python -m venv venv
   source venv/bin/activate  # or venv\Scripts\activate on Windows
   ```

3. Install dependencies:

   ```bash
   pip install -r requirements.txt
   ```

4. Apply migrations:

   ```bash
   python manage.py migrate
   ```

5. Create a superuser (optional):

   ```bash
   python manage.py createsuperuser
   ```

6. Run the development server:

   ```bash
   python manage.py runserver
   ```

The API will be available at `http://127.0.0.1:8000/api/`

## API Documentation

Interactive documentation is available once the server is running:

* Swagger UI: [http://127.0.0.1:8000/api/docs/swagger/](http://127.0.0.1:8000/api/docs/swagger/)
* ReDoc: [http://127.0.0.1:8000/api/docs/redoc/](http://127.0.0.1:8000/api/docs/redoc/)
* Raw OpenAPI Schema: `/api/schema/`

Use the **Authorize** button to provide your JWT token for authenticated routes.

## Running Tests

All tests use `pytest` with `factory_boy` fixtures.

Run the full suite:

```bash
pytest
```

To check coverage:

```bash
pytest --cov
```

Tests include:

* Authentication and JWT flows
* Session blacklisting
* Buyer/seller permissions
* Product CRUD operations
* Deposit, buy, and reset endpoints
* Change calculation and edge cases

## Project Structure

```
vending_machine/
│
├── manage.py
├── pytest.ini
├── README.md
│
├── machine/
│   ├── admin.py
│   ├── apps.py
│   ├── models.py
│   ├── permissions.py
│   ├── serializers.py
│   ├── urls.py
│   ├── views.py
│   └── tests/
│       ├── test_deposit_buy.py
│       └── test_products.py
│
├── users/
│   ├── admin.py
│   ├── apps.py
│   ├── models.py
│   ├── permissions.py
│   ├── serializers.py
│   ├── urls.py
│   ├── views.py
│   └── tests/
│       ├── test_auth.py
│       └── test_roles.py
│
├── tests/
│   ├── conftest.py
│   └── factories.py
│
└── vending_machine/
    ├── asgi.py
    ├── settings.py
    ├── urls.py
    └── wsgi.py
```

## Design Decisions

1. **Single User Model:**
   Simplified schema with `role` field to distinguish between buyers and sellers.

2. **Transaction Model:**
   Records purchases and computes change atomically using `transaction.atomic()`.

3. **Permissions:**
   Custom DRF permission classes:

   * `IsBuyer`
   * `IsSeller`
   * `IsSellerOwnerOrReadOnly`

4. **Security:**

   * JWT tokens for authentication.
   * Token blacklisting for `/logout` and `/logout/all`.
   * Duplicate session detection.

5. **Edge Case Handling:**

   * Invalid coin denominations
   * Insufficient balance
   * Non-owner product edits
   * Out-of-stock purchases
   * Automatic deposit reset after purchase

## Example Flow

1. **Register a buyer**

   ```
   POST /api/users/register/
   {
       "username": "alice",
       "password": "pass1234",
       "role": "buyer"
   }
   ```

2. **Login**

   ```
   POST /api/users/token/
   {
       "username": "alice",
       "password": "pass1234"
   }
   ```

3. **Deposit coins**

   ```
   POST /api/machine/deposit/
   {
       "coin": 50
   }
   ```

4. **Buy a product**

   ```
   POST /api/machine/buy/
   {
       "product_id": 1,
       "quantity": 1
   }
   ```

5. **Response**

   ```json
   {
       "product": "Cola",
       "total_spent": 25,
       "change": [20, 5],
       "created_at": "2025-11-06T12:00:00Z"
   }
   ```

## License

This project is provided as part of a technical evaluation for the GigGap Coding Challenge.
Use for demonstration, learning, or portfolio purposes is permitted.
