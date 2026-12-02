# Deployment & Operations Guide - PRJ_131

## 1. Local Development (Without Docker)

### 1.1 Prerequisites
- Python 3.10+
- Node.js 18+ and npm
- (Optional) MySQL 8.0 server (Application automatically falls back to local SQLite if MySQL is not running)

### 1.2 Backend Setup
```bash
# 1. Navigate to backend directory
cd backend

# 2. Create virtual environment
python -m venv venv
# Activate on Windows:
venv\Scripts\activate
# Activate on Linux/macOS:
source venv/bin/activate

# 3. Install dependencies
pip install -r requirements.txt

# 4. Initialize Database & Seed Demonstration Data
flask init-db
flask seed-db

# 5. Train the Machine Learning Pipeline
flask train-ml

# 6. Run the Flask Development Server
python app.py
# Backend API will be available at: http://localhost:5000
```

### 1.3 Frontend Setup
```bash
# 1. Navigate to frontend directory
cd frontend

# 2. Install dependencies
npm install

# 3. Run Vite Development Server
npm run dev
# Frontend web interface will be available at: http://localhost:3000
```

---

## 2. Docker & Multi-Container Deployment

The project provides complete containerization orchestrating the React Frontend, Flask Backend, and MySQL 8.0 with automated database migrations, seeder execution, and health checks.

### 2.1 Single-Command Launch
```bash
docker compose up --build
```

### 2.2 Container Topology
- **`faculty_frontend_ui`**: Multi-stage Nginx container serving compiled React SPA on port `3000` (mapped to internal port `80`). Proxies `/api` requests to backend.
- **`faculty_backend_api`**: Python 3.11 slim container running Gunicorn WSGI server with 3 worker processes on port `5000`.
- **`faculty_mysql_db`**: Official MySQL 8.0 container on port `3306` with persistent named volume `mysql_data`.

### 2.3 Verification & Access
- Web Application: `http://localhost:3000`
- REST API Health Check: `http://localhost:5000/api/health`
- Stop Containers: `docker compose down`
- Clear Data & Volume: `docker compose down -v`

---

## 3. Production Security Checklist

1. **Change Default Secrets**:
   Ensure `SECRET_KEY` and `JWT_SECRET_KEY` are populated with high-entropy cryptographic strings (minimum 32 characters) generated via `python -c "import secrets; print(secrets.token_hex(32))"`.
2. **Database Isolation**:
   In cloud deployments (AWS ECS, Google Cloud Run, Azure App Services), restrict MySQL port `3306` access strictly to the backend security group / VPC subnet.
3. **HTTPS & Reverse Proxy**:
   Deploy an SSL termination proxy (e.g. AWS ALB, Cloudflare, or Nginx with Let's Encrypt) to terminate HTTPS and forward requests with `X-Forwarded-Proto: https`.
4. **File Storage**:
   The default backend stores certificate uploads in `backend/uploads/`. For multi-instance elastic cloud deployments, configure an S3/GCS bucket adapter for object persistence.
