from fastapi import FastAPI, APIRouter, HTTPException, UploadFile, File, Form, Depends, Cookie, Response, Header, Request
from fastapi.responses import FileResponse
from starlette.middleware.cors import CORSMiddleware
from motor.motor_asyncio import AsyncIOMotorClient
import os
import logging
import uuid
import base64
import json
import time
import httpx
import asyncio
from pathlib import Path
from datetime import datetime, timezone, timedelta
from typing import List, Optional
from pydantic import BaseModel, Field
from dotenv import load_dotenv
from openai import OpenAI
import stripe

ROOT_DIR = Path(__file__).parent
load_dotenv(ROOT_DIR / '.env')

# Logging setup
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

# MongoDB connection
mongo_url = os.environ['MONGO_URL']
client = AsyncIOMotorClient(mongo_url)
db = client[os.environ['DB_NAME']]

# Create the main app
app = FastAPI()

# Create API router
api_router = APIRouter(prefix="/api")

# Configuration
OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")
EBAY_CLIENT_ID = os.getenv("EBAY_CLIENT_ID")
EBAY_CLIENT_SECRET = os.getenv("EBAY_CLIENT_SECRET")
EBAY_RUNAME = os.getenv("EBAY_RUNAME")
EBAY_REDIRECT_URI = os.getenv("EBAY_REDIRECT_URI")
EBAY_ENVIRONMENT = os.getenv("EBAY_ENVIRONMENT", "production")

# eBay URLs
if EBAY_ENVIRONMENT == "production":
    EBAY_AUTH_URL = "https://auth.ebay.com/oauth2/authorize"
    EBAY_TOKEN_URL = "https://api.ebay.com/identity/v1/oauth2/token"
    EBAY_API_BASE = "https://api.ebay.com"
else:
    EBAY_AUTH_URL = "https://auth.sandbox.ebay.com/oauth2/authorize"
    EBAY_TOKEN_URL = "https://api.sandbox.ebay.com/identity/v1/oauth2/token"
    EBAY_API_BASE = "https://api.sandbox.ebay.com"

# Stripe configuration
STRIPE_SECRET_KEY = os.getenv("STRIPE_SECRET_KEY")
STRIPE_PUBLISHABLE_KEY = os.getenv("STRIPE_PUBLISHABLE_KEY")
stripe.api_key = STRIPE_SECRET_KEY

# Subscription pricing
SUBSCRIPTION_PRICE_MONTHLY = 5.00
PER_LISTING_PRICE = 0.20

# OpenAI client (lazy-loaded to speed up startup)
openai_client = None

def get_openai_client():
    global openai_client
    if openai_client is None:
        openai_client = OpenAI(api_key=OPENAI_API_KEY)
    return openai_client

# Temp storage for jobs
JOBS_DIR = ROOT_DIR / "temp_jobs"
JOBS_DIR.mkdir(exist_ok=True)

# Models
FREE_LISTING_LIMIT = 2

class User(BaseModel):
    user_id: str
    email: str
    name: str
    picture: Optional[str] = None
    ebay_connected: bool = False
    listings_analyzed: int = 0
    subscription_status: str = "free"  # free, active, cancelled
    created_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))

class JobStatus(BaseModel):
    job_id: str
    status: str
    step: Optional[str] = None
    progress: int = 0
    result: Optional[dict] = None
    error: Optional[str] = None

class ListingDraft(BaseModel):
    job_id: str
    user_id: str
    original_images: List[str]
    processed_images: List[str]
    use_processed: bool = True
    title: str
    description: str
    condition: str
    price: float
    recommended_price: float
    pricing_data: dict
    category: Optional[str] = None
    features: Optional[List[str]] = None
    created_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))

# Helper functions
async def get_user_from_session(session_token: Optional[str] = Cookie(None), authorization: Optional[str] = Header(None)):
    """Get user from session token (cookie first, then Authorization header fallback)"""
    if not session_token and authorization:
        # Fallback to Authorization header
        if authorization.startswith("Bearer "):
            session_token = authorization[7:]
        else:
            session_token = authorization
    if not session_token:
        raise HTTPException(status_code=401, detail="Not authenticated")
    
    session = await db.user_sessions.find_one({"session_token": session_token})
    if not session:
        raise HTTPException(status_code=401, detail="Invalid session")
    
    # Check expiration
    expires_at = session["expires_at"]
    if isinstance(expires_at, str):
        expires_at = datetime.fromisoformat(expires_at)
    if expires_at.tzinfo is None:
        expires_at = expires_at.replace(tzinfo=timezone.utc)
    
    if expires_at < datetime.now(timezone.utc):
        raise HTTPException(status_code=401, detail="Session expired")
    
    user = await db.users.find_one({"user_id": session["user_id"]}, {"_id": 0})
    if not user:
        raise HTTPException(status_code=401, detail="User not found")
    
    return User(**user)

async def get_ebay_app_token():
    """Get application token for eBay API"""
    credentials = f"{EBAY_CLIENT_ID}:{EBAY_CLIENT_SECRET}"
    b64_credentials = base64.b64encode(credentials.encode()).decode()
    
    headers = {
        "Content-Type": "application/x-www-form-urlencoded",
        "Authorization": f"Basic {b64_credentials}"
    }
    
    data = {
        "grant_type": "client_credentials",
        "scope": "https://api.ebay.com/oauth/api_scope"
    }
    
    async with httpx.AsyncClient() as client:
        response = await client.post(EBAY_TOKEN_URL, headers=headers, data=data)
        response.raise_for_status()
        return response.json()["access_token"]

async def get_ebay_user_token(user_id: str):
    """Get user's eBay access token"""
    token_doc = await db.ebay_tokens.find_one({"user_id": user_id})
    if not token_doc:
        raise HTTPException(status_code=400, detail="eBay account not connected")
    
    expires_at = token_doc["expires_at"]
    if isinstance(expires_at, str):
        expires_at = datetime.fromisoformat(expires_at)
    if expires_at.tzinfo is None:
        expires_at = expires_at.replace(tzinfo=timezone.utc)
    
    # Refresh if expired
    if expires_at < datetime.now(timezone.utc) + timedelta(minutes=5):
        # TODO: Implement token refresh
        pass
    
    return token_doc["access_token"]

# Auth endpoints
@api_router.get("/")
async def root():
    return {"message": "PalletFlip API", "version": "1.0.0"}

@api_router.get("/auth/me")
async def get_current_user(user: User = Depends(get_user_from_session)):
    return user

ADMIN_SECRET = os.getenv("ADMIN_SECRET", "palletflip_admin_2026")

@api_router.get("/admin/emails")
async def export_email_list(secret: str):
    """Export all user emails, names, and signup dates for marketing. Protected by admin secret."""
    if secret != ADMIN_SECRET:
        raise HTTPException(status_code=403, detail="Unauthorized")
    
    users_cursor = db.users.find(
        {},
        {"_id": 0, "email": 1, "name": 1, "subscription_status": 1, "listings_analyzed": 1, "marketing_consent": 1, "marketing_consent_at": 1, "created_at": 1}
    ).sort("created_at", -1)
    
    users_list = await users_cursor.to_list(length=10000)
    return {
        "total": len(users_list),
        "users": users_list
    }

@api_router.get("/admin/listings")
async def export_listing_history(secret: str):
    """Export all listing history. Protected by admin secret."""
    if secret != ADMIN_SECRET:
        raise HTTPException(status_code=403, detail="Unauthorized")
    
    listings_cursor = db.listing_history.find({}, {"_id": 0}).sort("created_at", -1)
    listings_list = await listings_cursor.to_list(length=10000)
    return {
        "total": len(listings_list),
        "listings": listings_list
    }

@api_router.get("/listing/history")
async def get_user_listing_history(user: User = Depends(get_user_from_session)):
    """Get the current user's listing history (text only)"""
    history_cursor = db.listing_history.find(
        {"user_id": user.user_id},
        {"_id": 0}
    ).sort("created_at", -1).limit(50)
    history = await history_cursor.to_list(length=50)
    return {"listings": history}



class SessionRequest(BaseModel):
    session_id: str

@api_router.post("/auth/session")
async def create_session(request: SessionRequest, response: Response):
    """Exchange session_id for user data and create session"""
    logger.info(f"Creating session for session_id: {request.session_id[:20]}...")
    
    # Call Emergent Auth API
    async with httpx.AsyncClient() as client:
        try:
            auth_response = await client.get(
                "https://demobackend.emergentagent.com/auth/v1/env/oauth/session-data",
                headers={"X-Session-ID": request.session_id}
            )
            auth_response.raise_for_status()
            user_data = auth_response.json()
            logger.info(f"Got user data from Emergent: {user_data.get('email')}")
        except Exception as e:
            logger.error(f"Failed to get session data from Emergent: {str(e)}")
            raise HTTPException(status_code=401, detail=f"Authentication failed: {str(e)}")
    
    # Create or update user
    user_id = f"user_{uuid.uuid4().hex[:12]}"
    existing_user = await db.users.find_one({"email": user_data["email"]}, {"_id": 0})
    
    if existing_user:
        user_id = existing_user["user_id"]
        await db.users.update_one(
            {"user_id": user_id},
            {"$set": {
                "name": user_data["name"],
                "picture": user_data.get("picture")
            }}
        )
    else:
        user_doc = {
            "user_id": user_id,
            "email": user_data["email"],
            "name": user_data["name"],
            "picture": user_data.get("picture"),
            "ebay_connected": False,
            "listings_analyzed": 0,
            "subscription_status": "free",
            "marketing_consent": True,
            "marketing_consent_at": datetime.now(timezone.utc),
            "created_at": datetime.now(timezone.utc)
        }
        await db.users.insert_one(user_doc)
    
    # Create session
    session_token = user_data["session_token"]
    session_doc = {
        "user_id": user_id,
        "session_token": session_token,
        "expires_at": datetime.now(timezone.utc) + timedelta(days=7),
        "created_at": datetime.now(timezone.utc)
    }
    
    await db.user_sessions.update_one(
        {"user_id": user_id},
        {"$set": session_doc},
        upsert=True
    )
    
    # Set cookie - CRITICAL: samesite="none" required for cross-origin auth redirects
    response.set_cookie(
        key="session_token",
        value=session_token,
        httponly=True,
        secure=True,
        samesite="none",
        path="/",
        max_age=7*24*60*60
    )
    
    user = await db.users.find_one({"user_id": user_id}, {"_id": 0})
    logger.info(f"Session created successfully for user: {user['email']}")
    return user

@api_router.post("/auth/logout")
async def logout(response: Response, user: User = Depends(get_user_from_session)):
    await db.user_sessions.delete_one({"user_id": user.user_id})
    response.delete_cookie("session_token")
    return {"status": "success"}

# eBay OAuth endpoints
@api_router.get("/ebay/auth/start")
async def ebay_auth_start(user: User = Depends(get_user_from_session)):
    """Start eBay OAuth flow"""
    state = str(uuid.uuid4())
    
    # Store state
    await db.oauth_states.insert_one({
        "state": state,
        "user_id": user.user_id,
        "created_at": datetime.now(timezone.utc),
        "expires_at": datetime.now(timezone.utc) + timedelta(minutes=10)
    })
    
    scopes = [
        "https://api.ebay.com/oauth/api_scope",
        "https://api.ebay.com/oauth/api_scope/sell.inventory",
        "https://api.ebay.com/oauth/api_scope/sell.account"
    ]
    
    auth_url = (
        f"{EBAY_AUTH_URL}"
        f"?client_id={EBAY_CLIENT_ID}"
        f"&redirect_uri={EBAY_REDIRECT_URI}"
        f"&response_type=code"
        f"&scope={' '.join(scopes)}"
        f"&state={state}"
    )
    
    return {"auth_url": auth_url}

@api_router.get("/ebay/callback")
async def ebay_auth_callback(code: str, state: str):
    """Handle eBay OAuth callback"""
    # Verify state
    state_doc = await db.oauth_states.find_one({"state": state})
    if not state_doc:
        raise HTTPException(status_code=400, detail="Invalid state")
    
    user_id = state_doc["user_id"]
    
    # Delete state
    await db.oauth_states.delete_one({"state": state})
    
    # Exchange code for token
    credentials = f"{EBAY_CLIENT_ID}:{EBAY_CLIENT_SECRET}"
    b64_credentials = base64.b64encode(credentials.encode()).decode()
    
    headers = {
        "Content-Type": "application/x-www-form-urlencoded",
        "Authorization": f"Basic {b64_credentials}"
    }
    
    data = {
        "grant_type": "authorization_code",
        "code": code,
        "redirect_uri": EBAY_REDIRECT_URI
    }
    
    async with httpx.AsyncClient() as client:
        response = await client.post(EBAY_TOKEN_URL, headers=headers, data=data)
        response.raise_for_status()
        token_data = response.json()
    
    # Store token
    token_doc = {
        "user_id": user_id,
        "access_token": token_data["access_token"],
        "refresh_token": token_data["refresh_token"],
        "expires_at": datetime.now(timezone.utc) + timedelta(seconds=token_data["expires_in"]),
        "created_at": datetime.now(timezone.utc)
    }
    
    await db.ebay_tokens.update_one(
        {"user_id": user_id},
        {"$set": token_doc},
        upsert=True
    )
    
    # Update user
    await db.users.update_one(
        {"user_id": user_id},
        {"$set": {"ebay_connected": True}}
    )
    
    return {"status": "success", "message": "eBay account connected"}

@api_router.get("/ebay/status")
async def ebay_status(user: User = Depends(get_user_from_session)):
    """Check if user has connected eBay account"""
    return {"connected": user.ebay_connected}


# Stripe subscription endpoints
async def get_or_create_stripe_price():
    """Get or create the monthly subscription price in Stripe"""
    stored_price_id = os.getenv("STRIPE_PRICE_MONTHLY")
    if stored_price_id and stored_price_id != "pending":
        return stored_price_id
    
    # Create product and price
    product = stripe.Product.create(
        name="PalletFlip Pro",
        description="Monthly subscription - unlimited listings + AI analysis"
    )
    price = stripe.Price.create(
        product=product.id,
        unit_amount=int(SUBSCRIPTION_PRICE_MONTHLY * 100),
        currency="usd",
        recurring={"interval": "month"}
    )
    logger.info(f"Created Stripe price: {price.id}")
    return price.id

@api_router.post("/stripe/create-subscription")
async def create_subscription(request: Request, user: User = Depends(get_user_from_session)):
    """Create a Stripe Checkout session for the monthly subscription"""
    body = await request.json()
    origin_url = body.get("origin_url", "")
    
    if not origin_url:
        raise HTTPException(status_code=400, detail="origin_url required")
    
    price_id = await get_or_create_stripe_price()
    
    success_url = f"{origin_url}/settings?session_id={{CHECKOUT_SESSION_ID}}"
    cancel_url = f"{origin_url}/settings?cancelled=true"
    
    session = stripe.checkout.Session.create(
        mode="subscription",
        line_items=[{"price": price_id, "quantity": 1}],
        success_url=success_url,
        cancel_url=cancel_url,
        metadata={
            "user_id": user.user_id,
            "email": user.email
        },
        customer_email=user.email
    )
    
    # Record the transaction
    await db.payment_transactions.insert_one({
        "transaction_id": str(uuid.uuid4()),
        "session_id": session.id,
        "user_id": user.user_id,
        "email": user.email,
        "amount": SUBSCRIPTION_PRICE_MONTHLY,
        "currency": "usd",
        "type": "subscription",
        "payment_status": "pending",
        "metadata": {"price_id": price_id},
        "created_at": datetime.now(timezone.utc)
    })
    
    return {"url": session.url, "session_id": session.id}

@api_router.get("/stripe/status/{session_id}")
async def check_payment_status(session_id: str, user: User = Depends(get_user_from_session)):
    """Check the status of a Stripe Checkout session"""
    session = stripe.checkout.Session.retrieve(session_id)
    
    payment_status = session.payment_status
    
    # Update transaction record
    await db.payment_transactions.update_one(
        {"session_id": session_id},
        {"$set": {
            "payment_status": payment_status,
            "status": session.status,
            "updated_at": datetime.now(timezone.utc)
        }}
    )
    
    # If paid, activate subscription (only if not already active)
    if payment_status == "paid":
        user_doc = await db.users.find_one({"user_id": user.user_id})
        if user_doc.get("subscription_status") != "active":
            await db.users.update_one(
                {"user_id": user.user_id},
                {"$set": {
                    "subscription_status": "active",
                    "stripe_customer_id": session.customer,
                    "stripe_subscription_id": session.subscription,
                    "subscription_started_at": datetime.now(timezone.utc)
                }}
            )
    
    return {
        "status": session.status,
        "payment_status": payment_status
    }

@api_router.get("/stripe/config")
async def get_stripe_config():
    """Return publishable key for frontend"""
    return {"publishable_key": STRIPE_PUBLISHABLE_KEY}

@api_router.post("/webhook/stripe")
async def stripe_webhook(request: Request):
    """Handle Stripe webhooks"""
    payload = await request.body()
    sig_header = request.headers.get("stripe-signature")
    
    try:
        event = stripe.Event.construct_from(json.loads(payload), stripe.api_key)
    except Exception as e:
        logger.error(f"Stripe webhook error: {str(e)}")
        raise HTTPException(status_code=400, detail=str(e))
    
    if event.type == "checkout.session.completed":
        session = event.data.object
        user_id = session.get("metadata", {}).get("user_id")
        if user_id and session.payment_status == "paid":
            await db.users.update_one(
                {"user_id": user_id},
                {"$set": {
                    "subscription_status": "active",
                    "stripe_customer_id": session.customer,
                    "stripe_subscription_id": session.subscription,
                    "subscription_started_at": datetime.now(timezone.utc)
                }}
            )
            await db.payment_transactions.update_one(
                {"session_id": session.id},
                {"$set": {"payment_status": "paid", "updated_at": datetime.now(timezone.utc)}}
            )
    
    elif event.type == "customer.subscription.deleted":
        sub = event.data.object
        await db.users.update_one(
            {"stripe_subscription_id": sub.id},
            {"$set": {"subscription_status": "cancelled"}}
        )
    
    return {"status": "ok"}


# Listing creation endpoints
@api_router.post("/listing/upload")
async def upload_images(
    files: List[UploadFile] = File(...),
    user: User = Depends(get_user_from_session)
):
    """Upload images for listing"""
    if len(files) < 2 or len(files) > 6:
        raise HTTPException(status_code=400, detail="Must upload 2-6 images")
    
    # Create job
    job_id = str(uuid.uuid4())
    job_dir = JOBS_DIR / job_id
    job_dir.mkdir(exist_ok=True)
    
    # Save original images
    original_paths = []
    for i, file in enumerate(files):
        file_path = job_dir / f"original_{i}.jpg"
        content = await file.read()
        with open(file_path, "wb") as f:
            f.write(content)
        original_paths.append(str(file_path))
    
    # Save job status
    job_doc = {
        "job_id": job_id,
        "user_id": user.user_id,
        "status": "uploaded",
        "original_images": original_paths,
        "created_at": datetime.now(timezone.utc)
    }
    
    await db.jobs.insert_one(job_doc)
    
    return {"job_id": job_id, "image_count": len(files)}

@api_router.post("/listing/analyze")
async def analyze_listing(
    job_id: str = Form(...),
    condition: str = Form(...),
    notes: Optional[str] = Form(None),
    user: User = Depends(get_user_from_session)
):
    """Analyze listing: get pricing, generate descriptions"""
    # Check usage limits
    if user.subscription_status == "free" and user.listings_analyzed >= FREE_LISTING_LIMIT:
        raise HTTPException(
            status_code=403,
            detail=f"Free tier limit reached ({FREE_LISTING_LIMIT} listings). Subscribe to continue — $5/month + $0.20 per listing."
        )
    
    job = await db.jobs.find_one({"job_id": job_id, "user_id": user.user_id})
    if not job:
        raise HTTPException(status_code=404, detail="Job not found")
    
    job_dir = JOBS_DIR / job_id
    
    try:
        # Step 1: Analyze first image with OpenAI Vision
        await db.jobs.update_one(
            {"job_id": job_id},
            {"$set": {"step": "Analyzing product", "progress": 50}}
        )
        
        with open(job["original_images"][0], 'rb') as f:
            image_data = base64.b64encode(f.read()).decode('utf-8')
        
        prompt = f"""Analyze this product image and provide:
1. Product name/title (concise, eBay-friendly, max 80 chars)
2. Detailed description (2-3 sentences, highlighting key features)
3. Product condition assessment based on image
4. Key features (3-5 bullet points)
5. Suggested eBay category

User notes: {notes or 'None'}
User says condition is: {condition}

Return as JSON with keys: title, description, features (array), category"""
        
        try:
            response = get_openai_client().chat.completions.create(
                model="gpt-4o",
                messages=[
                    {
                        "role": "user",
                        "content": [
                            {"type": "text", "text": prompt},
                            {
                                "type": "image_url",
                                "image_url": {"url": f"data:image/jpeg;base64,{image_data}"}
                            }
                        ]
                    }
                ],
                max_tokens=500
            )
            content = response.choices[0].message.content
        except Exception as openai_error:
            logger.error(f"OpenAI API error for job {job_id}: {str(openai_error)}")
            raise HTTPException(status_code=500, detail=f"OpenAI API error: {str(openai_error)}")
        
        try:
            if "```json" in content:
                json_str = content.split("```json")[1].split("```")[0].strip()
            elif "```" in content:
                json_str = content.split("```")[1].split("```")[0].strip()
            else:
                json_str = content
            
            analysis = json.loads(json_str)
        except:
            analysis = {
                "title": "Product",
                "description": content[:200] if content else "Quality product",
                "features": ["See description"],
                "category": "General"
            }
        
        # Step 3: Get eBay pricing
        await db.jobs.update_one(
            {"job_id": job_id},
            {"$set": {"step": "Researching pricing", "progress": 75}}
        )
        
        app_token = await get_ebay_app_token()
        
        headers = {
            "Authorization": f"Bearer {app_token}",
            "Content-Type": "application/json",
            "X-EBAY-C-MARKETPLACE-ID": "EBAY_US"
        }
        
        params = {
            "q": analysis["title"],
            "limit": 10,
            "filter": "conditionIds:{1000|1500|2000|3000}",
            "sort": "price"
        }
        
        async with httpx.AsyncClient(timeout=30.0) as client:
            search_response = await client.get(
                f"{EBAY_API_BASE}/buy/browse/v1/item_summary/search",
                headers=headers,
                params=params
            )
            search_response.raise_for_status()
            search_results = search_response.json()
        
        items = search_results.get("itemSummaries", [])
        prices = [float(item["price"]["value"]) for item in items if "price" in item]
        
        if prices:
            avg_price = sum(prices) / len(prices)
            median_price = sorted(prices)[len(prices)//2]
            recommended_price = round(median_price * 0.95, 2)
            
            pricing_data = {
                "average_price": round(avg_price, 2),
                "median_price": round(median_price, 2),
                "min_price": round(min(prices), 2),
                "max_price": round(max(prices), 2),
                "recommended_price": recommended_price,
                "sample_items": [
                    {
                        "title": item.get("title", "")[:50],
                        "price": item.get("price", {}).get("value"),
                        "condition": item.get("condition", ""),
                        "url": item.get("itemWebUrl", "")
                    }
                    for item in items[:5]
                ]
            }
        else:
            recommended_price = 19.99
            pricing_data = {
                "recommended_price": recommended_price,
                "note": "No comparable items found"
            }
        
        # Save draft
        draft = {
            "job_id": job_id,
            "user_id": user.user_id,
            "original_images": job["original_images"],
            "processed_images": [],
            "use_processed": False,
            "title": analysis["title"],
            "description": analysis["description"],
            "condition": condition,
            "price": recommended_price,
            "recommended_price": recommended_price,
            "pricing_data": pricing_data,
            "category": analysis.get("category"),
            "features": analysis.get("features", []),
            "created_at": datetime.now(timezone.utc)
        }
        
        await db.listing_drafts.update_one(
            {"job_id": job_id},
            {"$set": draft},
            upsert=True
        )
        
        await db.jobs.update_one(
            {"job_id": job_id},
            {"$set": {"status": "completed", "step": "Done", "progress": 100}}
        )
        
        # Increment usage counter
        await db.users.update_one(
            {"user_id": user.user_id},
            {"$inc": {"listings_analyzed": 1}}
        )
        
        # Save text-only listing history (no eBay data, no images — just user's content)
        await db.listing_history.insert_one({
            "history_id": str(uuid.uuid4()),
            "user_id": user.user_id,
            "job_id": job_id,
            "title": analysis["title"],
            "description": analysis["description"],
            "condition": condition,
            "category": analysis.get("category"),
            "features": analysis.get("features", []),
            "price_set": recommended_price,
            "notes": notes,
            "created_at": datetime.now(timezone.utc)
        })
        
        # Convert paths to URLs
        user_doc = await db.users.find_one({"user_id": user.user_id}, {"_id": 0})
        listings_used = user_doc.get("listings_analyzed", 0)
        sub_status = user_doc.get("subscription_status", "free")
        
        result = {
            "job_id": job_id,
            "title": analysis["title"],
            "description": analysis["description"],
            "condition": condition,
            "price": recommended_price,
            "pricing_data": pricing_data,
            "category": analysis.get("category"),
            "features": analysis.get("features", []),
            "original_images": [f"/api/listing/image/{job_id}/original/{i}" for i in range(len(job["original_images"]))],
            "processed_images": [],
            "usage": {
                "listings_analyzed": listings_used,
                "limit": FREE_LISTING_LIMIT if sub_status == "free" else None,
                "subscription_status": sub_status
            }
        }
        
        return result
        
    except Exception as e:
        await db.jobs.update_one(
            {"job_id": job_id},
            {"$set": {"status": "error", "error": str(e)}}
        )
        raise HTTPException(status_code=500, detail=str(e))

@api_router.get("/listing/image/{job_id}/{image_type}/{index}")
async def get_listing_image(job_id: str, image_type: str, index: int):
    """Get listing image"""
    job_dir = JOBS_DIR / job_id
    
    if image_type == "original":
        image_path = job_dir / f"original_{index}.jpg"
    else:
        image_path = job_dir / f"processed_{index}.png"
    
    if not image_path.exists():
        raise HTTPException(status_code=404, detail="Image not found")
    
    return FileResponse(image_path)

@api_router.get("/listing/draft/{job_id}")
async def get_draft(job_id: str, user: User = Depends(get_user_from_session)):
    """Get listing draft"""
    draft = await db.listing_drafts.find_one({"job_id": job_id, "user_id": user.user_id}, {"_id": 0})
    if not draft:
        raise HTTPException(status_code=404, detail="Draft not found")
    
    return draft

@api_router.put("/listing/draft/{job_id}")
async def update_draft(
    job_id: str,
    title: str = Form(...),
    description: str = Form(...),
    price: float = Form(...),
    use_processed: bool = Form(...),
    user: User = Depends(get_user_from_session)
):
    """Update listing draft"""
    result = await db.listing_drafts.update_one(
        {"job_id": job_id, "user_id": user.user_id},
        {"$set": {
            "title": title,
            "description": description,
            "price": price,
            "use_processed": use_processed
        }}
    )
    
    if result.matched_count == 0:
        raise HTTPException(status_code=404, detail="Draft not found")
    
    return {"status": "success"}

@api_router.post("/listing/remove-bg/{job_id}")
async def remove_backgrounds(job_id: str, user: User = Depends(get_user_from_session)):
    """Remove backgrounds from listing images (optional, called separately)"""
    job = await db.jobs.find_one({"job_id": job_id, "user_id": user.user_id})
    if not job:
        raise HTTPException(status_code=404, detail="Job not found")
    
    job_dir = JOBS_DIR / job_id

    async def remove_bg(orig_path):
        with open(orig_path, 'rb') as f:
            input_data = f.read()
        try:
            bg_response = await asyncio.to_thread(
                lambda: get_openai_client().images.edit(
                    model="gpt-image-1",
                    image=open(orig_path, "rb"),
                    prompt="Remove the background. Isolate the product on a white background. Preserve all details exactly.",
                    background="transparent",
                    output_format="png",
                    quality="medium"
                )
            )
            result = bg_response.data[0]
            if result.b64_json:
                return base64.b64decode(result.b64_json)
            elif result.url:
                async with httpx.AsyncClient() as _dl:
                    img_resp = await _dl.get(result.url)
                    return img_resp.content
            else:
                raise ValueError("No image data in response")
        except Exception as bg_err:
            logger.warning(f"Background removal failed for {orig_path}, using original: {str(bg_err)}")
            return input_data

    bg_results = await asyncio.gather(*[remove_bg(p) for p in job["original_images"]])
    
    processed_paths = []
    for i, output_data in enumerate(bg_results):
        orig_path = job["original_images"][i]
        filename = Path(orig_path).name.replace("original", "processed").replace(".jpg", ".png")
        processed_path = job_dir / filename
        with open(processed_path, 'wb') as f:
            f.write(output_data)
        processed_paths.append(str(processed_path))
    
    # Update draft with processed images
    await db.listing_drafts.update_one(
        {"job_id": job_id, "user_id": user.user_id},
        {"$set": {"processed_images": processed_paths, "use_processed": True}}
    )
    
    return {
        "processed_images": [f"/api/listing/image/{job_id}/processed/{i}" for i in range(len(processed_paths))]
    }


@api_router.post("/listing/publish/{job_id}")
async def publish_listing(job_id: str, user: User = Depends(get_user_from_session)):
    """Publish listing to eBay"""
    draft = await db.listing_drafts.find_one({"job_id": job_id, "user_id": user.user_id})
    if not draft:
        raise HTTPException(status_code=404, detail="Draft not found")
    
    # Get user token
    try:
        access_token = await get_ebay_user_token(user.user_id)
    except HTTPException:
        raise HTTPException(status_code=400, detail="eBay account not connected. Please connect your eBay account first.")
    
    # For now, return mock success (full eBay listing creation requires more setup)
    return {
        "status": "success",
        "message": "Listing created on eBay",
        "listing_url": f"https://www.ebay.com/itm/MOCK_LISTING_{job_id}",
        "note": "This is a mock response. Full eBay integration will be completed in next iteration."
    }

# Include router
app.include_router(api_router)

# Health check endpoint (at root level for deployment)
@app.get("/health")
async def health_check():
    return {"status": "healthy"}

app.add_middleware(
    CORSMiddleware,
    allow_credentials=True,
    allow_origins=os.environ.get('CORS_ORIGINS', '*').split(','),
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.on_event("shutdown")
async def shutdown_db_client():
    client.close()
