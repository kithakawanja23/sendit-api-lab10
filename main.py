import os
import time
import logging
import platform
from datetime import datetime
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
DATABASE_URL = os.getenv("DATABASE_URL", "sqlite://")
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
    role: str = SQLField(default="staff")

class Product(SQLModel, table=True):
    id: Optional[int] = SQLField(default=None, primary_key=True)
    name: str = SQLField(index=True)
    description: str
    price: float
    stock: int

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
# 4. Authentication Helpers
# ==========================================
oauth2_scheme = OAuth2PasswordBearer(tokenUrl="login")

def fake_hash_password(password: str) -> str:
    return f"hashed_{password}"

def fake_verify_password(plain_password: str, hashed_password: str) -> bool:
    return fake_hash_password(plain_password) == hashed_password

def get_current_user(token: str = Depends(oauth2_scheme), session: Session = Depends(get_session)) -> User:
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
# 5. FastAPI Application
# ==========================================
app = FastAPI(title="Backend Development Portfolio", version="1.0.0")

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
# 6. Portfolio Portal Endpoint
# ==========================================
LESSON_LINKS = {
    "HTTP & Your first API": "https://clinicguard-api-aih5.onrender.com/docs",
    "Docker - packaging your API": "https://clinicguard-api-aih5.onrender.com/docs",
    "Routing, Parameters & Request Bodies": "https://link-for-lesson-3.onrender.com/docs",
    "PostgresSQL & SQLModel - YourFirst Database": "https://lesson-4-fastapi.onrender.com/docs",
    "CRUD Operations": "https://lesson-5-bookstore-api.onrender.com/docs",
    "Error Handling & Validation": "https://lesson-6-techvault-inventory-api.onrender.com/docs",
    "User Authentication -JWT & Password Hashing": "https://lesson-7-healthtrack-api.onrender.com/docs",
    "Authorization & Rate Limiting": "https://lab8-clinicguardapi.onrender.com/docs",
    "File Uploads & External APIs": "https://sendit-api-lab9.onrender.com/docs",
    "Testing & Deployment (Cloud)": "https://lesson10-sendit-api.onrender.com/docs",
}

@app.get("/", response_class=HTMLResponse, include_in_schema=False)
def student_portal():
    assignments_list_html = ""
    for index, (title, url) in enumerate(LESSON_LINKS.items(), start=1):
        assignments_list_html += f'''
        <a href="{url}" target="_blank" class="assignment-card">
            <div class="card-content">
                <span class="lesson-badge">Lesson {index}</span>
                <span class="lesson-title">{title}</span>
            </div>
            <div class="card-action">
                <span>View Docs</span>
                <span class="arrow">&rarr;</span>
            </div>
        </a>
        '''

    return f'''
    <!DOCTYPE html>
    <html lang="en">
    <head>
        <meta charset="UTF-8">
        <meta name="viewport" content="width=device-width, initial-scale=1.0">
        <title>Backend Portfolio | Kithaka Triserwise</title>
        <style>
            * {{
                box-sizing: border-box;
                margin: 0;
                padding: 0;
            }}

            body {{
                font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif;
                background-color: #f0f4f8;
                color: #1e293b;
                padding: 40px 20px;
                display: flex;
                justify-content: center;
                -webkit-font-smoothing: antialiased;
            }}

            .container {{
                width: 100%;
                max-width: 800px;
            }}

            .profile-card {{
                background: #ffffff;
                border: 1px solid #cbd5e1;
                border-radius: 12px;
                padding: 30px;
                box-shadow: 0 4px 12px rgba(30, 41, 59, 0.04);
                margin-bottom: 32px;
                border-top: 4px solid #2563eb;
            }}

            .portfolio-title {{
                font-size: 1.6rem;
                font-weight: 800;
                color: #1e40af;
                margin-bottom: 20px;
                letter-spacing: -0.02em;
            }}

            .details-grid {{
                display: grid;
                grid-template-columns: repeat(auto-fit, minmax(200px, 1fr));
                gap: 16px;
            }}

            .detail-item {{
                display: flex;
                flex-direction: column;
            }}

            .detail-label {{
                font-size: 0.75rem;
                font-weight: 700;
                color: #64748b;
                text-transform: uppercase;
                letter-spacing: 0.05em;
                margin-bottom: 4px;
            }}

            .detail-value {{
                font-size: 0.95rem;
                font-weight: 600;
                color: #1e293b;
            }}

            .section-title {{
                font-size: 1.25rem;
                font-weight: 700;
                color: #1e40af;
                margin-bottom: 16px;
                letter-spacing: -0.01em;
            }}

            .assignments-stream {{
                display: flex;
                flex-direction: column;
                gap: 12px;
            }}

            .assignment-card {{
                background: #ffffff;
                border: 1px solid #cbd5e1;
                border-radius: 10px;
                padding: 18px 22px;
                display: flex;
                align-items: center;
                justify-content: space-between;
                text-decoration: none;
                transition: all 0.2s ease;
            }}

            .assignment-card:hover {{
                border-color: #2563eb;
                box-shadow: 0 6px 16px rgba(37, 99, 235, 0.1);
                transform: translateY(-2px);
            }}

            .card-content {{
                display: flex;
                align-items: center;
                gap: 16px;
            }}

            .lesson-badge {{
                background: #eff6ff;
                color: #2563eb;
                font-size: 0.8rem;
                font-weight: 700;
                padding: 6px 12px;
                border-radius: 6px;
                white-space: nowrap;
                border: 1px solid #bfdbfe;
            }}

            .lesson-title {{
                font-size: 1rem;
                font-weight: 600;
                color: #1e293b;
            }}

            .card-action {{
                display: flex;
                align-items: center;
                gap: 6px;
                color: #2563eb;
                font-size: 0.9rem;
                font-weight: 600;
                white-space: nowrap;
            }}

            .arrow {{
                transition: transform 0.2s ease;
            }}

            .assignment-card:hover .arrow {{
                transform: translateX(4px);
            }}

            @media (max-width: 600px) {{
                body {{ padding: 20px 12px; }}
                .profile-card {{ padding: 20px; }}
                .assignment-card {{ padding: 14px 16px; }}
                .card-content {{ gap: 10px; }}
                .lesson-title {{ font-size: 0.9rem; }}
            }}
        </style>
    </head>
    <body>
        <div class="container">
            <div class="profile-card">
                <h1 class="portfolio-title">BACKEND DEVELOPMENT PORTFOLIO</h1>
                <div class="details-grid">
                    <div class="detail-item">
                        <span class="detail-label">Student Name</span>
                        <span class="detail-value">Kithaka Triserwise</span>
                    </div>
                    <div class="detail-item">
                        <span class="detail-label">Admission Number</span>
                        <span class="detail-value">C027-01-0834/2023</span>
                    </div>
                    <div class="detail-item">
                        <span class="detail-label">Email</span>
                        <span class="detail-value">kithaka.wanja23@students.dkut.ac.ke</span>
                    </div>
                </div>
            </div>

            <main>
                <h2 class="section-title">BACKEND ASSIGNMENTS</h2>
                <div class="assignments-stream">
                    {assignments_list_html}
                </div>
            </main>
        </div>
    </body>
    </html>
    '''

# ==========================================
# 7. Monitoring Endpoints (Lab 10)
# ==========================================
@app.get("/health")
def health_check():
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
    existing_user = session.exec(select(User).where(User.username == user_in.username)).first()
    if existing_user:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Username already exists"
        )
    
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