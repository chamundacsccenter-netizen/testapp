from fastapi import FastAPI, APIRouter, HTTPException, Header
from dotenv import load_dotenv
from starlette.middleware.cors import CORSMiddleware
from motor.motor_asyncio import AsyncIOMotorClient
import os
import logging
from pathlib import Path
from pydantic import BaseModel, Field, EmailStr
from typing import List, Optional
from datetime import datetime, timedelta
from passlib.context import CryptContext
from jose import JWTError, jwt
from bson import ObjectId

ROOT_DIR = Path(__file__).parent
load_dotenv(ROOT_DIR / '.env')

# MongoDB connection
mongo_url = os.environ['MONGO_URL']
client = AsyncIOMotorClient(mongo_url)
db = client[os.environ['DB_NAME']]

# Password hashing
pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")

# JWT settings
SECRET_KEY = "your-secret-key-change-in-production"
ALGORITHM = "HS256"
ACCESS_TOKEN_EXPIRE_DAYS = 30

# Create the main app
app = FastAPI()
api_router = APIRouter(prefix="/api")

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Helper function to convert ObjectId to string
def str_id(obj):
    if obj and '_id' in obj:
        obj['_id'] = str(obj['_id'])
    return obj

# ============ MODELS ============

class UserRegister(BaseModel):
    name: str
    email: EmailStr
    password: str
    role: str  # "creator" or "buyer"

class UserLogin(BaseModel):
    email: EmailStr
    password: str

class ContentCreate(BaseModel):
    title: str
    description: str
    category: str  # "course", "community", "premium", "exclusive"
    thumbnail: str  # base64 image
    telegramGroupLink: str
    memberCount: int
    price: float

class ContentUpdate(BaseModel):
    title: Optional[str] = None
    description: Optional[str] = None
    category: Optional[str] = None
    thumbnail: Optional[str] = None
    telegramGroupLink: Optional[str] = None
    memberCount: Optional[int] = None
    price: Optional[float] = None

class PurchaseRequest(BaseModel):
    contentId: str

# ============ AUTH HELPERS ============

def verify_password(plain_password, hashed_password):
    return pwd_context.verify(plain_password, hashed_password)

def get_password_hash(password):
    return pwd_context.hash(password)

def create_access_token(data: dict):
    to_encode = data.copy()
    expire = datetime.utcnow() + timedelta(days=ACCESS_TOKEN_EXPIRE_DAYS)
    to_encode.update({"exp": expire})
    encoded_jwt = jwt.encode(to_encode, SECRET_KEY, algorithm=ALGORITHM)
    return encoded_jwt

async def get_current_user(authorization: str = Header(None)):
    if not authorization:
        raise HTTPException(status_code=401, detail="Not authenticated")
    
    try:
        token = authorization.replace("Bearer ", "")
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        user_id: str = payload.get("sub")
        if user_id is None:
            raise HTTPException(status_code=401, detail="Invalid token")
    except JWTError:
        raise HTTPException(status_code=401, detail="Invalid token")
    
    user = await db.users.find_one({"_id": ObjectId(user_id)})
    if user is None:
        raise HTTPException(status_code=401, detail="User not found")
    
    return str_id(user)

# ============ AUTH ROUTES ============

@api_router.post("/auth/register")
async def register(user: UserRegister):
    # Check if user exists
    existing_user = await db.users.find_one({"email": user.email})
    if existing_user:
        raise HTTPException(status_code=400, detail="Email already registered")
    
    # Create user
    user_dict = {
        "name": user.name,
        "email": user.email,
        "password": get_password_hash(user.password),
        "role": user.role,
        "profileImage": "",
        "createdAt": datetime.utcnow(),
        "earnings": 0.0
    }
    
    result = await db.users.insert_one(user_dict)
    user_dict["_id"] = str(result.inserted_id)
    
    # Create token
    access_token = create_access_token(data={"sub": str(result.inserted_id)})
    
    return {
        "token": access_token,
        "user": {
            "_id": user_dict["_id"],
            "name": user_dict["name"],
            "email": user_dict["email"],
            "role": user_dict["role"]
        }
    }

@api_router.post("/auth/login")
async def login(credentials: UserLogin):
    # Find user
    user = await db.users.find_one({"email": credentials.email})
    if not user:
        raise HTTPException(status_code=401, detail="Invalid email or password")
    
    # Verify password
    if not verify_password(credentials.password, user["password"]):
        raise HTTPException(status_code=401, detail="Invalid email or password")
    
    # Create token
    access_token = create_access_token(data={"sub": str(user["_id"])})
    
    return {
        "token": access_token,
        "user": {
            "_id": str(user["_id"]),
            "name": user["name"],
            "email": user["email"],
            "role": user["role"]
        }
    }

@api_router.get("/auth/profile")
async def get_profile(authorization: str = Header(None)):
    user = await get_current_user(authorization)
    return {
        "_id": user["_id"],
        "name": user["name"],
        "email": user["email"],
        "role": user["role"],
        "earnings": user.get("earnings", 0.0)
    }

# ============ CONTENT ROUTES ============

@api_router.post("/content/create")
async def create_content(content: ContentCreate, authorization: str = Header(None)):
    user = await get_current_user(authorization)
    
    if user["role"] != "creator":
        raise HTTPException(status_code=403, detail="Only creators can upload content")
    
    content_dict = {
        "creatorId": user["_id"],
        "creatorName": user["name"],
        "title": content.title,
        "description": content.description,
        "category": content.category,
        "thumbnail": content.thumbnail,
        "telegramGroupLink": content.telegramGroupLink,
        "memberCount": content.memberCount,
        "price": content.price,
        "createdAt": datetime.utcnow(),
        "sales": 0,
        "rating": 0.0
    }
    
    result = await db.content.insert_one(content_dict)
    content_dict["_id"] = str(result.inserted_id)
    
    return str_id(content_dict)

@api_router.get("/content/my-content")
async def get_my_content(authorization: str = Header(None)):
    user = await get_current_user(authorization)
    
    if user["role"] != "creator":
        raise HTTPException(status_code=403, detail="Only creators can access this")
    
    contents = await db.content.find({"creatorId": user["_id"]}).to_list(1000)
    return [str_id(content) for content in contents]

@api_router.get("/content/all")
async def get_all_content():
    contents = await db.content.find().to_list(1000)
    return [str_id(content) for content in contents]

@api_router.get("/content/{content_id}")
async def get_content_detail(content_id: str):
    try:
        content = await db.content.find_one({"_id": ObjectId(content_id)})
        if not content:
            raise HTTPException(status_code=404, detail="Content not found")
        return str_id(content)
    except Exception as e:
        raise HTTPException(status_code=400, detail="Invalid content ID")

@api_router.put("/content/{content_id}")
async def update_content(content_id: str, content: ContentUpdate, authorization: str = Header(None)):
    user = await get_current_user(authorization)
    
    try:
        existing_content = await db.content.find_one({"_id": ObjectId(content_id)})
        if not existing_content:
            raise HTTPException(status_code=404, detail="Content not found")
        
        if existing_content["creatorId"] != user["_id"]:
            raise HTTPException(status_code=403, detail="Not authorized")
        
        update_data = {k: v for k, v in content.dict().items() if v is not None}
        
        if update_data:
            await db.content.update_one(
                {"_id": ObjectId(content_id)},
                {"$set": update_data}
            )
        
        updated_content = await db.content.find_one({"_id": ObjectId(content_id)})
        return str_id(updated_content)
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))

@api_router.delete("/content/{content_id}")
async def delete_content(content_id: str, authorization: str = Header(None)):
    user = await get_current_user(authorization)
    
    try:
        content = await db.content.find_one({"_id": ObjectId(content_id)})
        if not content:
            raise HTTPException(status_code=404, detail="Content not found")
        
        if content["creatorId"] != user["_id"]:
            raise HTTPException(status_code=403, detail="Not authorized")
        
        await db.content.delete_one({"_id": ObjectId(content_id)})
        return {"message": "Content deleted successfully"}
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))

@api_router.get("/content/search/{query}")
async def search_content(query: str):
    contents = await db.content.find({
        "$or": [
            {"title": {"$regex": query, "$options": "i"}},
            {"description": {"$regex": query, "$options": "i"}},
            {"category": {"$regex": query, "$options": "i"}}
        ]
    }).to_list(1000)
    return [str_id(content) for content in contents]

@api_router.get("/content/category/{category}")
async def get_by_category(category: str):
    contents = await db.content.find({"category": category}).to_list(1000)
    return [str_id(content) for content in contents]

# ============ PURCHASE ROUTES ============

@api_router.post("/purchase/buy")
async def buy_content(purchase: PurchaseRequest, authorization: str = Header(None)):
    user = await get_current_user(authorization)
    
    try:
        # Check if content exists
        content = await db.content.find_one({"_id": ObjectId(purchase.contentId)})
        if not content:
            raise HTTPException(status_code=404, detail="Content not found")
        
        # Check if already purchased
        existing_purchase = await db.purchases.find_one({
            "buyerId": user["_id"],
            "contentId": purchase.contentId
        })
        
        if existing_purchase:
            raise HTTPException(status_code=400, detail="Already purchased")
        
        # Create purchase (mock payment - always success)
        purchase_dict = {
            "buyerId": user["_id"],
            "contentId": purchase.contentId,
            "price": content["price"],
            "paymentStatus": "success",
            "purchaseDate": datetime.utcnow(),
            "transactionId": f"MOCK_{datetime.utcnow().timestamp()}"
        }
        
        result = await db.purchases.insert_one(purchase_dict)
        
        # Update content sales count
        await db.content.update_one(
            {"_id": ObjectId(purchase.contentId)},
            {"$inc": {"sales": 1}}
        )
        
        # Update creator earnings
        await db.users.update_one(
            {"_id": ObjectId(content["creatorId"])},
            {"$inc": {"earnings": content["price"]}}
        )
        
        purchase_dict["_id"] = str(result.inserted_id)
        return str_id(purchase_dict)
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))

@api_router.get("/purchase/my-purchases")
async def get_my_purchases(authorization: str = Header(None)):
    user = await get_current_user(authorization)
    
    purchases = await db.purchases.find({"buyerId": user["_id"]}).to_list(1000)
    
    # Get content details for each purchase
    result = []
    for purchase in purchases:
        try:
            content = await db.content.find_one({"_id": ObjectId(purchase["contentId"])})
            if content:
                result.append({
                    "purchase": str_id(purchase),
                    "content": str_id(content)
                })
        except:
            continue
    
    return result

@api_router.get("/purchase/check/{content_id}")
async def check_purchase(content_id: str, authorization: str = Header(None)):
    user = await get_current_user(authorization)
    
    purchase = await db.purchases.find_one({
        "buyerId": user["_id"],
        "contentId": content_id
    })
    
    return {"purchased": purchase is not None}

# ============ EARNINGS ============

@api_router.get("/earnings")
async def get_earnings(authorization: str = Header(None)):
    user = await get_current_user(authorization)
    
    if user["role"] != "creator":
        raise HTTPException(status_code=403, detail="Only creators can access earnings")
    
    # Get total sales count
    contents = await db.content.find({"creatorId": user["_id"]}).to_list(1000)
    total_sales = sum(content.get("sales", 0) for content in contents)
    
    return {
        "totalEarnings": user.get("earnings", 0.0),
        "totalSales": total_sales,
        "totalContent": len(contents)
    }

# Include router
app.include_router(api_router)

app.add_middleware(
    CORSMiddleware,
    allow_credentials=True,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.on_event("shutdown")
async def shutdown_db_client():
    client.close()
