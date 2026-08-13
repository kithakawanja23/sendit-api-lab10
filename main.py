import os
import time
import logging
import platform
from datetime import datetime, timedelta
from logging.handlers import RotatingFileHandler
from typing import List, Optional

import psutil
from fastapi import FastAPI, Depends, HTTPException, status, Request
from fastapi.responses import HTMLResponse
from fastapi.security import OAuth2PasswordBearer, OAuth2PasswordRequestForm
from pydantic import BaseModel, EmailStr, Field
from sqlmodel import Field as SQLField, SQLModel, Session, create_engine, select

# ==========================================
# 1. Monitoring & Logging Setup
# ==========================================
start_time = time.time()

LOG_FILE = os.getenv("LOG_FILE", "app.log")
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
    handlers=[
        RotatingFileHandler(LOG_FILE, maxBytes=10485760, backupCount=5),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger("sendit_api")

# ==========================================
# 2. Database Configuration
# ==========================================
DATABASE_URL = os.getenv("DATABASE_URL", "sqlite:///./sendit.db")
connect_args = {"check_same_thread": False} if "sqlite" in DATABASE_URL else {}
engine = create_engine(DATABASE_URL, connect_args=connect_args)

def get_session():
    with Session(engine) as session:
        yield session

# ==========================================
# 3. Database Models & Pydantic Schemas
# ==========================================
class User(SQLModel, table=True):
    id: Optional[int] = SQLField(default=None, primary_key=True)
    username: str = SQLField(index=True, unique=True)
    email: str = SQLField(unique=True)
    full_name: Optional[str] = None
    hashed_password: str
    role: str = SQLField(default="staff")  # roles: admin, manager, staff

class Product(SQLModel, table=True):
    id: Optional[int] = SQLField(default=None, primary_key=True)
    name: str = SQLField(index=True)
    description: str
    price: float
    stock: int

# Schemas
class UserCreate(BaseModel):
    username: str
    email: EmailStr
    password: str
    full_name: Optional[str] = None

class UserRead(BaseModel):
    id: int
    username: str
    email: EmailStr
    full_name: Optional[str] = None
    role: str

class ProductCreate(BaseModel):
    name: str = Field(..., min_length=1)
    description: str
    price: float = Field(..., gt=0)
    stock: int = Field(..., ge=0)

class ProductUpdate(BaseModel):
    name: Optional[str] = Field(None, min_length=1)
    description: Optional[str] = None
    price: Optional[float] = Field(None, gt=0)
    stock: Optional[int] = Field(None, ge=0)

# ==========================================
# 4. Authentication Helpers (Mock JWT Tokens)
# ==========================================
oauth2_scheme = OAuth2PasswordBearer(tokenUrl="login")

def fake_hash_password(password: str) -> str:
    return f"hashed_{password}"

def fake_verify_password(plain_password: str, hashed_password: str) -> bool:
    return fake_hash_password(plain_password) == hashed_password

def get_current_user(token: str = Depends(oauth2_scheme), session: Session = Depends(get_session)) -> User:
    # Decode simple token format: "token_for_<username>"
    if not token.startswith("token_for_"):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid authentication credentials",
            headers={"WWW-Authenticate": "Bearer"},
        )
    username = token.replace("token_for_", "")
    statement = select(User).where(User.username == username)
    user = session.exec(statement).first()
    if not user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="User not found",
            headers={"WWW-Authenticate": "Bearer"},
        )
    return user

# ==========================================
# 5. FastAPI Application & Middleware
# ==========================================
app = FastAPI(title="SendIt API — CloudDeploy Suite", version="1.0.0")

@app.on_event("startup")
def on_startup():
    SQLModel.metadata.create_all(engine)

@app.middleware("http")
async def log_requests(request: Request, call_next):
    req_start = time.time()
    response = await call_next(request)
    process_time = time.time() - req_start
    logger.info(
        f"{request.method} {request.url.path} - "
        f"Status: {response.status_code} - "
        f"Time: {process_time:.3f}s"
    )
    return response

# ==========================================
# 6. Coursework Submissions Directory (Portal)
# ==========================================
LESSON_SERVERS = {
    "Lesson 1": "https://your-lesson-1.onrender.com/docs",
    "Lesson 2": "https://your-lesson-2.onrender.com/docs",
    "Lesson 3": "https://your-lesson-3.onrender.com/docs",
    "Lesson 4": "https://your-lesson-4.onrender.com/docs",
    "Lesson 5": "https://your-lesson-5.onrender.com/docs",
    "Lesson 6": "https://your-lesson-6.onrender.com/docs",
    "Lesson 7": "https://your-lesson-7.onrender.com/docs",
    "Lesson 8": "https://your-lesson-8.onrender.com/docs",
    "Lesson 9": "https://your-lesson-9.onrender.com/docs",
    "Lesson 10": "https://your-lesson-10.onrender.com/docs",
    "Lesson 11": "/docs"  # Opens Swagger UI for this deployment
}

@app.get("/", response_class=HTMLResponse, include_in_schema=False)
def student_portal():
    links_html = ""
    for name, url in LESSON_SERVERS.items():
        links_html += f'''
        <div style="margin-bottom: 12px; padding: 14px; background: #ffffff; border: 1px solid #cbd5e1; border-radius: 8px; border-left: 4px solid #2563eb;">
            <strong style="font-size: 1.1em; color: #0f172a;">{name}</strong><br>
            <a href="{url}" target="_blank" style="color: #2563eb; text-decoration: none; font-weight: bold;">
                Open {name} API Docs &rarr;
            </a>
        </div>
        '''

    return f'''
    <!DOCTYPE html>
    <html>
    <head>
        <title>Coursework Submissions Directory</title>
    </head>
    <body style="font-family: sans-serif; max-width: 650px; margin: 40px auto; background-color: #f8fafc; padding: 20px;">
        <h2 style="color: #0f172a;">Coursework Submissions Directory</h2>
        <p style="color: #475569;">Click any lesson below to view its live Render deployment and interactive API documentation.</p>
        <hr style="margin-bottom: 20px; border: 0; border-top: 1px solid #e2e8f0;">
        {links_html}
    </body>
    </html>
    '''

# ==========================================
# 7. Monitoring Endpoints (Lab 10)
# ==========================================
@app.get("/health")
def health_check():
    """Health check endpoint for monitoring."""
    return {
        "status": "healthy",
        "timestamp": datetime.utcnow().isoformat(),
        "version": "1.0.0",
        "uptime": round(time.time() - start_time, 2),
        "system": {
            "platform": platform.platform(),
            "python": platform.python_version()
        }
    }

@app.get("/metrics")
def get_metrics():
    """Metrics endpoint for system resource monitoring."""
    return {
        "cpu_percent": psutil.cpu_percent(),
        "memory_percent": psutil.virtual_memory().percent,
        "disk_usage": psutil.disk_usage('/').percent
    }

# ==========================================
# 8. Authentication Endpoints
# ==========================================
@app.post("/register", response_model=UserRead, status_code=status.HTTP_201_CREATED)
def register(user_in: UserCreate, session: Session = Depends(get_session)):
    # Check duplicate username
    existing_user = session.exec(select(User).where(User.username == user_in.username)).first()
    if existing_user:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Username already exists"
        )
    
    # Create new user
    new_user = User(
        username=user_in.username,
        email=user_in.email,
        full_name=user_in.full_name,
        hashed_password=fake_hash_password(user_in.password),
        role="admin" if user_in.username == "admin" else "staff"
    )
    session.add(new_user)
    session.commit()
    session.refresh(new_user)
    return new_user

@app.post("/login")
def login(form_data: OAuth2PasswordRequestForm = Depends(), session: Session = Depends(get_session)):
    user = session.exec(select(User).where(User.username == form_data.username)).first()
    if not user or not fake_verify_password(form_data.password, user.hashed_password):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid username or password",
            headers={"WWW-Authenticate": "Bearer"},
        )
    
    return {
        "access_token": f"token_for_{user.username}",
        "token_type": "bearer"
    }

@app.get("/users")
def list_users(current_user: User = Depends(get_current_user), session: Session = Depends(get_session)):
    if current_user.role != "admin":
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Admin access required"
        )
    return session.exec(select(User)).all()

# ==========================================
# 9. Product CRUD Endpoints
# ==========================================
@app.post("/products", response_model=Product, status_code=status.HTTP_201_CREATED)
def create_product(
    product_in: ProductCreate,
    current_user: User = Depends(get_current_user),
    session: Session = Depends(get_session)
):
    product = Product(**product_in.dict())
    session.add(product)
    session.commit()
    session.refresh(product)
    return product

@app.get("/products", response_model=List[Product])
def list_products(
    current_user: User = Depends(get_current_user),
    session: Session = Depends(get_session)
):
    return session.exec(select(Product)).all()

@app.get("/products/{product_id}", response_model=Product)
def get_product(
    product_id: int,
    current_user: User = Depends(get_current_user),
    session: Session = Depends(get_session)
):
    product = session.get(Product, product_id)
    if not product:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Product not found")
    return product

@app.patch("/products/{product_id}", response_model=Product)
def update_product(
    product_id: int,
    product_in: ProductUpdate,
    current_user: User = Depends(get_current_user),
    session: Session = Depends(get_session)
):
    product = session.get(Product, product_id)
    if not product:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Product not found")
    
    update_data = product_in.dict(exclude_unset=True)
    for key, value in update_data.items():
        setattr(product, key, value)
        
    session.add(product)
    session.commit()
    session.refresh(product)
    return product

@app.delete("/products/{product_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_product(
    product_id: int,
    current_user: User = Depends(get_current_user),
    session: Session = Depends(get_session)
):
    product = session.get(Product, product_id)
    if not product:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Product not found")
    
    session.delete(product)
    session.commit()
    return None
