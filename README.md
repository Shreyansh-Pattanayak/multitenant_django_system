# Multi-Tenant Enterprise Resource Platform (DRF)

A multi-tenant backend API built with **Django REST Framework** and **SimpleJWT**, enforcing strict organization-level data isolation via custom HTTP header middleware (`X-Tenant-ID`) and Role-Based Access Control (RBAC).

---

## Architecture & Request Lifecycle

Every incoming API request passes through a custom `TenantMiddleware` that resolves the active tenant context before hitting DRF ViewSets, guaranteeing that database queries are scoped exclusively to the requesting organization.

```mermaid
flowchart LR
    Client["Client\n(JWT + X-Tenant-ID)"] --> Auth["JWT Authentication\n(SimpleJWT)"]
    Auth --> MW["TenantMiddleware\n(Resolves request.tenant)"]
    MW --> Perm["RBAC Permissions\n(Admin / Manager / Member)"]
    Perm --> VS["ResourceViewSet\n(Queryset filtered by tenant)"]
    VS --> DB[("Database\n(Tenant-Scoped Models)")]
```

### Core Engineering Highlights

* **Shared-Database Multi-Tenancy:** Custom `TenantMiddleware` intercepts incoming requests, resolves the target organization via the `X-Tenant-ID` HTTP header (with fallback to `request.user.tenant`), and rejects invalid or inactive tenant UUIDs with `400 Bad Request`.
* **Strict Queryset Isolation:** `ResourceViewSet` overrides `get_queryset()` and `perform_create()` so tenants can never read, modify, or leak another organization's assets.
* **Stateless JWT Security:** Token-based authentication powered by `djangorestframework-simplejwt` with session authentication disabled for strict API statelessness.
* **Role-Based Access Control (RBAC):** Custom `User` model supporting `ADMIN`, `MANAGER`, and `MEMBER` roles enforced via custom DRF permission classes (`IsAdminOrManager`).
* **Query Optimization:** Composite database indexing on `(tenant, status)` and `select_related('tenant', 'created_by')` to eliminate $N+1$ query overhead.

---

## Project Structure

```text
multitenant_django_system/
├── config/                  # Django project settings, root URLs, and ASGI/WSGI configs
├── tenants/                 # Organization (Tenant) models, TenantMiddleware, and ViewSets
├── users/                   # Custom User model with RBAC roles and custom permissions
├── resources/               # Tenant-isolated Resource models, serializers, and ViewSets
├── Dockerfile               # Container definition for the Django application
├── docker-compose.yml       # Multi-container orchestration setup
├── requirements.txt         # Python dependencies
└── manage.py
```

---

## Quick Start

### Option A: Run with Docker (Recommended)

1. Ensure **Docker Desktop** is running.
2. Build and start the container:
   ```bash
   docker compose up --build
   ```
3. The API will be available at `http://localhost:8000/api/`.

### Option B: Run Locally

1. Create and activate a virtual environment:
   ```bash
   python -m venv venv
   # Windows:
   venv\Scripts\activate
   # macOS / Linux:
   source venv/bin/activate
   ```
2. Install dependencies and apply database migrations:
   ```bash
   pip install -r requirements.txt
   python manage.py migrate
   ```
3. Create an administrative superuser:
   ```bash
   python manage.py createsuperuser
   ```
4. Start the development server:
   ```bash
   python manage.py runserver
   ```

---

## API Reference

| Method | Endpoint | Auth | Required Header | Description |
| :--- | :--- | :--- | :--- | :--- |
| `POST` | `/api/token/` | Public | — | Obtain JWT `access` and `refresh` tokens |
| `POST` | `/api/token/refresh/` | Public | — | Refresh an expired `access` token |
| `GET` / `POST` | `/api/tenants/` | JWT (`Admin` / `Manager`) | — | List or create organizations (Tenants) |
| `GET` / `POST` | `/api/resources/` | JWT | `X-Tenant-ID: <uuid>` | List or create resources scoped to the active tenant |
| `GET` / `PATCH` / `DELETE` | `/api/resources/<id>/` | JWT | `X-Tenant-ID: <uuid>` | Retrieve, update, or delete a tenant-scoped resource |

---

## Testing Multi-Tenant Isolation

1. **Authenticate (`POST /api/token/`):**
   ```json
   {
     "email": "admin@example.com",
     "password": "yourpassword"
   }
   ```
2. **Create Two Tenants (`POST /api/tenants/` with `Authorization: Bearer <token>`):**
   * Create **Acme Engineering** (`{"name": "Acme Engineering", "slug": "acme-eng"}`) and copy its returned `id`.
   * Create **Beta Corp** (`{"name": "Beta Corp", "slug": "beta-corp"}`) and copy its returned `id`.
3. **Create a Resource under Acme Engineering (`POST /api/resources/`):**
   * Set header `X-Tenant-ID: <acme-uuid>`.
   * Body: `{"title": "AWS Production Cluster", "description": "Primary cluster", "status": "AVAILABLE"}`.
4. **Verify Isolation (`GET /api/resources/`):**
   * Query with `X-Tenant-ID: <beta-uuid>` — returns `200 OK` with `[]` (strictly isolated).
   * Query with `X-Tenant-ID: <acme-uuid>` — returns `200 OK` containing `"AWS Production Cluster"`.