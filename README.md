# 📦 First-Come, First-Served (FCFS) Order Management System

A highly optimized **Inventory & Order Management Engine** built on a strict **FCFS (First-Come, First-Served)** allocation architecture. The system ensures that orders are processed according to their creation time while maintaining accurate inventory tracking through available and reserved stock mechanisms.

The application uses a custom **email-based authentication system** and supports both local development and a complete multi-container Docker environment with Nginx as a reverse proxy.

---

# 📂 1. Project Structure

The project is organized using a modular Django application architecture.

```text
Order-Management-System/
│
├── apps/
│   ├── allocation/
│   │   └── Core FCFS allocation engine, processing buffers, and FIFO matching logic
│   │
│   ├── inventory/
│   │   ├── SKU management
│   │   ├── Available and Reserved stock tracking
│   │   └── management/commands/
│   │       └── seed_data.py   # Database reset and mock data generation script
│   │
│   ├── orders/
│   │   └── Order creation, order lines, and shipment workflows
│   │
│   └── users/
│       └── Custom email-based user authentication model
│
├── config/
│   └── Django project configuration (settings, URLs, WSGI/ASGI)
│
├── frontend.html
│   └── Single-page client application built using Tailwind CSS
│
├── nginx.conf
│   └── Nginx reverse proxy configuration
│
├── docker-compose.yml
│   └── Multi-container Docker service configuration
│
└── requirements.txt
    └── Python dependencies
```

---

# ⚙️ 2. Core Configuration

## Custom User Authentication

The application replaces Django's default username-based authentication with a custom email-based user model.

```python
AUTH_USER_MODEL = "users.User"
```

This allows users to log in using their email address instead of a traditional username.

---

## CORS Configuration

Cross-Origin Resource Sharing (CORS) is enabled to allow seamless communication between the frontend and backend during development.

### Installed Applications

```python
INSTALLED_APPS = [
    ...
    "corsheaders",
]
```

### Middleware Configuration

```python
MIDDLEWARE = [
    "corsheaders.middleware.CorsMiddleware",
    "django.middleware.common.CommonMiddleware",
    ...
]
```

### Allow All Origins (Development)

```python
CORS_ALLOW_ALL_ORIGINS = True
```

---

# 🚀 3. FCFS Allocation Engine Workflow

The system follows a strict **FIFO (First-In, First-Out)** order allocation strategy.

## 1. Order Creation

When a customer places an order, the system records the `created_at` timestamp. This timestamp determines the order's priority in the allocation queue.

---

## 2. Reservation Buffer

Inventory is not immediately deducted when an order is placed.

Instead, the requested quantity is moved into a **Reserved Stock** buffer to prevent overselling while keeping the order pending for processing.

---

## 3. Allocation Execution

When an operator triggers the allocation process:

- Orders are sorted by their creation time.
- Older orders receive priority over newer orders.
- Inventory is allocated following the FCFS/FIFO principle.
- Available and reserved stock values are updated accordingly.

---

# 🗃️ 4. Database Seeding

For development and testing purposes, the project provides a custom Django management command to reset the database and generate mock data.

Run the following command:

```bash
python manage.py seed_data
```

The command creates the following users:

| Role | Email | Password |
|------|-------|----------|
| Customer | customer@example.com | password123 |
| Operator | operator@example.com | password123 |
| Admin | admin@example.com | password123 |

---

# 🐳 5. Containerized Production Environment

The project can be deployed using Docker Compose with separate containers for the backend and frontend.

---

## Nginx Reverse Proxy Configuration

Nginx acts as the entry point for the application.

It serves the frontend files and forwards backend requests such as `/api/` and `/admin/` to the Django service.

Example configuration:

```nginx
server {
    listen 80;
    server_name localhost;

    location / {
        root /usr/share/nginx/html;
        index frontend.html;
        try_files $uri $uri/ /frontend.html;
    }

    location /api/ {
        proxy_pass http://backend:8000;
        
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
    }
}
```

---

## Docker Compose Configuration

The multi-service Docker environment consists of:

- Django backend container
- Nginx frontend container

Example configuration:

```yaml
version: "3.8"

services:
  backend:
    build: .
    container_name: om_backend

    volumes:
      - .:/app

    ports:
      - "8000:8000"

    environment:
      - DEBUG=False

    restart: always


  frontend:
    image: nginx:alpine
    container_name: om_frontend

    volumes:
      - ./frontend.html:/usr/share/nginx/html/frontend.html:ro
      - ./nginx.conf:/etc/nginx/conf.d/default.conf:ro

    ports:
      - "80:80"

    depends_on:
      - backend

    restart: always
```

---

# 🖥️ 6. Local Development Setup

## Step 1: Install Dependencies

```bash
pip install -r requirements.txt
```

---

## Step 2: Apply Database Migrations

```bash
python manage.py migrate
```

---

## Step 3: Seed Development Data

```bash
python manage.py seed_data
```

---

## Step 4: Start Django Development Server

```bash
python manage.py runserver
```

The backend API will be available at:

```
http://127.0.0.1:8000/
```

---

# 🌐 Frontend Configuration

Update the API base URL inside `frontend.html`:

```javascript
const BASE_URL = "http://127.0.0.1:8000/api";
```

---

# 🐋 7. Docker Deployment

## Build and Start Containers

```bash
docker-compose up --build -d
```

---

## Apply Migrations Inside Docker

```bash
docker-compose exec backend python manage.py migrate
```

---

## Seed Mock Data Inside Docker

```bash
docker-compose exec backend python manage.py seed_data
```

---

## Access the Application

After the containers are running, open:

```
Frontend:
http://localhost/

Backend API:
http://localhost:8000/

Django Admin:
http://localhost:8000/admin/
```

---

# 🧠 System Highlights

- Strict FCFS (FIFO) order allocation mechanism
- Inventory reservation buffer to prevent overselling
- Custom email-based authentication system
- Role-based users (Customer, Operator, Admin)
- REST API architecture using Django REST Framework
- Docker-based containerized deployment
- Nginx reverse proxy for frontend/backend routing
- Automated database seeding for development and testing

---

# 📌 Technology Stack

| Layer | Technology |
|-------|------------|
| Backend | Django, Django REST Framework |
| Authentication | Custom Email User Model |
| Database | SQLite/PostgreSQL (configurable) |
| Frontend | HTML, JavaScript, Tailwind CSS |
| Containerization | Docker, Docker Compose |
| Reverse Proxy | Nginx |

---

## Author

Developed as a demonstration of a production-style FCFS inventory and order management system focusing on clean architecture, containerization, and reliable stock allocation workflows.