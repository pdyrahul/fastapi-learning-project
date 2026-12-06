# 📚 Daily FastAPI Practice Guide

## How to Use This Guide

Follow each day's exercise sequentially. Complete the tasks, test your code, then push to GitHub.

---

## 📅 Day 1: FastAPI Fundamentals

### Objective: Build a basic FastAPI application

### Tasks:

1. **Create main.py** with:
   ```python
   from fastapi import FastAPI
   
   app = FastAPI(
       title="My Learning API",
       version="0.1.0"
   )
   ```

2. **Add endpoints:**
   - `@app.get("/")` - returns `{"message": "Hello"}`
   - `@app.get("/health")` - returns `{"status": "ok"}`

3. **Run and test:**
   ```bash
   python -m uvicorn main:app --reload
   ```
   Visit: http://127.0.0.1:8000/docs

4. **Commit:** `git commit -m "Day 1: FastAPI Fundamentals - basic endpoints"`

---

## 📅 Day 2: Environment Configuration

### Objective: Manage settings with .env files

### Tasks:

1. **Create .env file:**
   ```
   PROJECT_NAME="My API"
   ENVIRONMENT=development
   DEBUG=True
   ```

2. **Create config.py** that loads from .env:
   - Use pydantic-settings BaseSettings
   - Add project_name, environment, debug fields
   - Print config on import

3. **Update main.py** to use config:
   ```python
   from app.core.config import settings
   app.title = settings.project_name
   ```

4. **Commit:** `git commit -m "Day 2: Environment Configuration"`

---

## 📅 Day 3: Database Setup

### Objective: Connect FastAPI with SQLAlchemy

### Tasks:

1. **Create database.py** with:
   - Async engine creation
   - SessionLocal session maker
   - get_db() dependency generator
   - Base declarative base

2. **Test connection:**
   ```python
   from app.core.database import engine
   # Verify engine creates without error
   ```

3. **Commit:** `git commit -m "Day 3: Database Setup"`

---

## 📅 Day 4: Pydantic Schemas

### Objective: Request validation and response models

### Tasks:

1. **Create schemas/user.py** with:
   - UserCreate: email (required), name (required), password (required)
   - UserResponse: id, email, name, created_at (ORM mode)
   - UserUpdate: optional name, optional email

2. **Add validation:**
   - min_length, max_length constraints
   - Field descriptions for docs
   - Example values

3. **Test validation:**
   ```python
   from fastapi.testclient import TestClient
   client = TestClient(app)
   # Test with invalid data should fail
   ```

4. **Commit:** `git commit -m "Day 4: Pydantic Schemas"`

---

## 📅 Day 5: API Routers

### Objective: Organize endpoints with routers

### Tasks:

1. **Create app/api/v1/router.py** with:
   - APIRouter with tag=["users"]
   - @router.get("/") - list users (skip for now, just define)
   - @router.post("/") - create user (skip, just define)

2. **Register router in main.py:**
   ```python
   from app.api.v1.router import router as v1_router
   app.include_router(v1_router, prefix="/api/v1")
   ```

3. **Verify routes work:**
   ```bash
   # Should see /api/v1 prefix in docs
   ```

4. **Commit:** `git commit -m "Day 5: API Routers"`

---

## 📅 Day 6: Middleware

### Objective: Add request processing pipeline

### Tasks:

1. **Create middleware/logging.py** with:
   - LoggingMiddleware class
   - Log request method and path
   - Log response status code
   - Add X-Request-ID header

2. **Add to main.py:**
   ```python
   from app.middleware.logging import LoggingMiddleware
   app.add_middleware(LoggingMiddleware)
   ```

3. **Test middleware:**
   - Make requests and check headers
   - Verify logs appear in console

4. **Commit:** `git commit -m "Day 6: Middleware"`

---

## 📅 Day 7: Models

### Objective: Define SQLAlchemy models

### Tasks:

1. **Create app/models/user.py** with:
   - User SQLAlchemy model
   - Columns: id, email (unique), name, is_active, created_at
   - Relationships if needed
   - __tablename__ = "users"

2. **Import in database.py:**
   - Ensure all models are registered

3. **Test table creation:**
   ```python
   from app.core.database import init_db
   # Creates tables based on models
   ```

4. **Commit:** `git commit -m "Day 7: Models"`

---

## 📅 Day 8: Authentication

### Objective: JWT token authentication

### Tasks:

1. **Add password hashing:**
   - Use passlib.bcrypt for hash generation
   - Create get_password_hash() function
   - Create verify_password() function

2. **Create token endpoint:**
   - POST /auth/token with username/password
   - Return access_token JWT
   - Use jose.jwt for encoding/decoding

3. **Add auth dependency:**
   - get_current_user dependency
   - Verify token in header
   - Return user or 401 error

4. **Commit:** `git commit -m "Day 8: Authentication"`

---

## 📅 Day 9: Advanced Features

### Objective: File uploads and background tasks

### Tasks:

1. **Add file upload endpoint:**
   ```python
   @app.post("/upload/")
   async def upload(file: UploadFile = File(...))
   ```

2. **Add background task:**
   ```python
   from fastapi import BackgroundTasks
   def send_email(email: str):
       pass
   @app.post("/send/")
   async def send(background: BackgroundTasks):
       background.add(send_email, email="test@example.com")
   ```

3. **Test both features**

4. **Commit:** `git commit -m "Day 9: Advanced Features"`

---

## 📅 Day 10: Production Deployment

### Objective: Deploy FastAPI application

### Tasks:

1. **Create Dockerfile:**
   ```dockerfile
   FROM python:3.12-slim
   WORKDIR /app
   COPY . .
   RUN pip install -r requirements.txt
   EXPOSE 8000
   CMD ["uvicorn", "main:app", "--host", "0.0.0.0", "--port", "8000"]
   ```

2. **Add health checks:**
   - /health endpoint
   - /health/db endpoint

3. **Write simple test:**
   ```python
   from fastapi.testclient import TestClient
   def test_root():
       client = TestClient(app)
       response = client.get("/")
       assert response.status_code == 200
   ```

4. **Commit:** `git commit -m "Day 10: Production Deployment"`

---

## 🔄 Daily Push Workflow

### Step-by-Step:

```bash
# 1. Make code changes
# 2. Test locally
python -m uvicorn main:app --reload

# 3. Stage changes
git add .

# 4. Commit with descriptive message
git commit -m "Day X: [Feature Description]"

# 5. Push to GitHub
git push origin main

# 6. Verify on GitHub website
```

### Commit Message Examples:

```
Day 1: FastAPI Fundamentals
- Created main.py with FastAPI app
- Added two endpoints: / and /health
- Verified server runs and docs accessible

Day 4: Pydantic Schemas
- Created schemas/user.py with UserCreate/UserResponse
- Added validation constraints (min_length, max_length)
- Tested validation with TestClient

Day 8: Authentication
- Added bcrypt password hashing
- Implemented JWT token creation with jose
- Created /auth/token endpoint
- Added get_current_user dependency
```

---

## 💡 Tips for Success

1. **Code daily** - even 30 minutes is better than cramming
2. **Test frequently** - don't wait until the end of the module
3. **Read error messages** - they're your best teacher
4. **Use the guides** - follow the daily tasks in order
5. **Ask questions** - if stuck, note what you tried
6. **Commit often** - saves progress and enables tracking
7. **Review previous days** - reinforces learning
8. **Build on what works** - don't refactor too early

---

## 📊 Progress Tracking

After each push, check your GitHub repo to see:
- ✅ Commit history showing daily progress
- ✅ Added files and modifications
- ✅ Branch structure (if using feature branches)
- ✅ GitHub Actions (if set up for testing)

**Your goal:** 10 commits = 10 days of learning = Production-ready FastAPI foundation!