from fastapi import APIRouter, HTTPException, Depends
from app.database import user_collection
from app.schemas import UserCreate, UserLogin
from app.auth import hash_password, verify_password, create_token, decode_token
from fastapi.security import OAuth2PasswordBearer

router = APIRouter(prefix="/users", tags=["Users"])
oauth2_scheme = OAuth2PasswordBearer(tokenUrl="users/login")

@router.post("/register")
async def register(user: UserCreate):
    if await user_collection.find_one({"email": user.email}):
        raise HTTPException(400, "Email already exists")

    new_user = {
        "username": user.username,
        "email": user.email,
        "password": hash_password(user.password)
    }

    await user_collection.insert_one(new_user)
    return {"msg": "User registered successfully"}

@router.post("/login")
async def login(user: UserLogin):
    db_user = await user_collection.find_one({"email": user.email})
    if not db_user or not verify_password(user.password, db_user["password"]):
        raise HTTPException(401, "Invalid credentials")

    token = create_token({"user_id": str(db_user["_id"])})
    return {"access_token": token}

# middleware
async def get_current_user(token: str = Depends(oauth2_scheme)):
    payload = decode_token(token)
    user = await user_collection.find_one({"_id": payload["user_id"]})
    return user

@router.get("/me")
async def current_user(user=Depends(get_current_user)):
    return {
        "username": user["username"],
        "email": user["email"]
    }
