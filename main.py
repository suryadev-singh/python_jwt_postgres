import traceback
from fastapi import FastAPI, Depends, HTTPException
from pydantic import BaseModel, EmailStr, Field
from sqlalchemy import text
from sqlalchemy.orm import Session
from sqlalchemy.exc import IntegrityError, SQLAlchemyError

from database import get_session
from auth import (hash_password,verify_password,create_access_token,verify_token)
from mmp_service import fetch_all_mmp_data

app = FastAPI(title="JWT PostgreSQL Authentication")

from logger import get_logger
logger = get_logger(__name__)
# -----------------------------
# Request Models
# -----------------------------

class RegisterRequest(BaseModel):
    email: EmailStr
    password: str = Field(min_length=8, max_length=128)


class LoginRequest(BaseModel):
    email: EmailStr
    password: str


# -----------------------------
# Health Check
# -----------------------------

@app.get("/")
def home():
    return {"message": "JWT Authentication API is running"}


# -----------------------------
# 1. Register User
# -----------------------------

@app.post("/register")
def register_user(request: RegisterRequest, db: Session = Depends(get_session)):
    logger.info("Registration API called")
    logger.info("Email received: %s", request.email)
    
    hashed = hash_password(request.password)
    
    logger.info("Password hashing successful")
    logger.info("Executing database INSERT")

        # Keep your existing INSERT query here

    try:
        result = db.execute(
            text("""
                INSERT INTO users (
                    email,
                    password_hash,
                    role,
                    is_active
                )
                VALUES (
                    :email,
                    :password_hash,
                    'user',
                    TRUE
                )
                RETURNING id, email, role
            """),
            {
                "email": request.email,
                "password_hash": hashed
            }
        )

        user = result.mappings().one()

        db.commit()

        return {
            "message": "User registered successfully",
            "user": dict(user)
        }
   
    except IntegrityError:
        db.rollback()
        logger.exception("Registration failed")
        raise HTTPException(
            status_code=409,
            detail="Email already registered"
        )

    except SQLAlchemyError:
        db.rollback()
        logger.exception("Database error during registration")

        raise HTTPException(
            status_code=500,
            detail="Database error during registration"
        )


# -----------------------------
# 2. Login User
# -----------------------------

@app.post("/login")
def login_user(
      request: LoginRequest,
      db: Session = Depends(get_session)
  ):

    result = db.execute(
        text("""
            SELECT
                id,
                email,
                password_hash,
                role,
                is_active
            FROM users
            WHERE email = :email
        """),
        {"email": request.email}
    )

    user = result.mappings().first()

    if not user or not verify_password(
        request.password,
        user["password_hash"]
    ):
        raise HTTPException(
            status_code=401,
            detail="Invalid email or password"
        )

    if not user["is_active"]:
        raise HTTPException(
            status_code=403,
            detail="Account disabled"
        )

    # Generate JWT token
    token = create_access_token(
        user["id"],
        user["role"]
    )

    return {
        "access_token": token,
        "token_type": "bearer"
    }


# -----------------------------
# 3. Protected Products API
# -----------------------------
@app.get("/products")
def get_products(
    user_id: int = Depends(verify_token),
    db: Session = Depends(get_session)
):

    # Verify user exists and is active
    result = db.execute(
        text("""
            SELECT id, email, role
            FROM users
            WHERE id = :user_id
              AND is_active = TRUE
        """),
        {"user_id": user_id}
    )

    user = result.mappings().first()

    if not user:
        raise HTTPException(
            status_code=401,
            detail="User not found or account disabled"
        )

    # Fetch products
    result = db.execute(
        text("""
            SELECT id, name, price
            FROM products
            ORDER BY id
        """)
    )

    products = [
        dict(row)
        for row in result.mappings().all()
    ]

    return {
        "message": "Authentication successful",
        "logged_in_user": user["email"],
        "products": products
    }
    
@app.get("/mmp")
async def get_mmp_data():
    result = await fetch_all_mmp_data()
    return result