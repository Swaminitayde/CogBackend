from fastapi import FastAPI,Depends, HTTPException
from app.database import engine,SessionLocal
from sqlalchemy.orm import Session
from app import models, schemas
from app.utils import hash_password,verify_password
from fastapi.middleware.cors import CORSMiddleware

app = FastAPI()
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # for testing
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

models.Base.metadata.create_all(bind=engine)



def get_db():
    db = SessionLocal()
    try:
        yield db

    finally:
        db.close()

@app.post("/register")
def register(user: schemas.UserCreate, db: Session = Depends(get_db)):
    try:
        print("👉 Incoming user:", user)

        hashed_pwd = hash_password(user.password)
        print("👉 Hashed password:", hashed_pwd)

        new_user = models.User(
            name=user.name,
            email=user.email,
            password=hashed_pwd
        )

        db.add(new_user)
        print("👉 User added to session")

        db.commit()
        print("👉 Commit successful")

        db.refresh(new_user)
        print("👉 Data after refresh:", new_user.id)
        print("✅ Inserted ID:", new_user.id)

        return {"message": "User registered successfully"}
    

    except Exception as e:
        print("❌ ERROR:", e)
        return {"error": str(e)}


@app.post("/login")
def login(user:schemas.UserLogin,db:Session=Depends(get_db)):
    db_user = db.query(models.User).filter(models.User.email == user.email).first()
    if not db_user:
        raise HTTPException(status_code=400, detail="User not found")
    if not verify_password(user.password, db_user.password):
        raise HTTPException(status_code=400, detail="Invalid password")

    # 4. Success
    return {
        "message": "Login successful",
        "name":db_user.name,
        "user_id": db_user.id,
        "email": db_user.email
    }