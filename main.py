from fastapi import FastAPI, Depends, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy.orm import Session


from database import engine, SessionLocal
from models import Base, User
from schemas import SignupSchema, LoginSchema
from auth import hash_password, verify_password






# Create tables
Base.metadata.create_all(bind=engine)

app = FastAPI()

# Allow frontend HTML to call backend
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],   # for development
    allow_methods=["*"],
    allow_headers=["*"],
)

# Database dependency
def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

# ---------------- SIGNUP ----------------


@app.post("/api/signup")
def signup(data: SignupSchema, db: Session = Depends(get_db)):

    # 🔍 Check if email already exists
    existing_user = db.query(User).filter(
        User.email_address == data.email_address
    ).first()

    if existing_user:
        raise HTTPException(
            status_code=409,
            detail="Email address already registered"
        )

    # 🔍 Check if mobile already exists
    existing_mobile = db.query(User).filter(
        User.mobile_number == data.mobile_number
    ).first()

    if existing_mobile:
        raise HTTPException(
            status_code=409,
            detail="Mobile number already registered"
        )

    # ✅ Create user
    user = User(
        first_name=data.first_name,
        last_name=data.last_name,
        company_name=data.company_name,
        email_address=data.email_address,
        mobile_number=data.mobile_number,
        password_hash=hash_password(data.password_main)
    )

    db.add(user)
    db.commit()
    db.refresh(user)

    return {"message": "Signup successful"}



# ---------------- LOGIN ----------------
@app.post("/api/login")
def login(data: LoginSchema, db: Session = Depends(get_db)):
    user = db.query(User).filter(
        User.email_address == data.email_address
    ).first()

    # ❌ Email not found
    if not user:
        raise HTTPException(
            status_code=404,
            detail="Account with this email does not exist"
        )

    # ❌ Password incorrect
    if not verify_password(data.password_main, user.password_hash):
        raise HTTPException(
            status_code=401,
            detail="Incorrect password"
        )

    # ✅ Success
    return {
        "message": "Login successful",
        "user": {
            "id": user.id,
            "first_name": user.first_name,
            "email": user.email_address
        }
    }


# Health check
@app.get("/")
def root():
    return {"status": "Backend running"}



