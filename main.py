from fastapi import FastAPI, HTTPException, Header, Depends, Cookie, Response
from fastapi.responses import JSONResponse
import uuid
import time
from datetime import datetime
from itsdangerous import Signer

from models import UserCreate, CommonHeaders

app = FastAPI(title="Контрольная работа №2 — FastAPI")

SECRET_KEY = "super-secret-key-12345-change-in-production"
signer = Signer(SECRET_KEY)

HARDCODED_USER = {"username": "user123", "password": "password123"}

sample_products = [
    {"product_id": 123, "name": "Smartphone", "category": "Electronics", "price": 599.99},
    {"product_id": 456, "name": "Phone Case", "category": "Accessories", "price": 19.99},
    {"product_id": 789, "name": "Iphone", "category": "Electronics", "price": 1299.99},
    {"product_id": 101, "name": "Headphones", "category": "Accessories", "price": 99.99},
    {"product_id": 202, "name": "Smartwatch", "category": "Electronics", "price": 299.99},
]

# ================== ЗАДАНИЕ 3.1 ==================
@app.post("/create_user", response_model=UserCreate)
async def create_user(user: UserCreate):
    return user

# ================== ЗАДАНИЕ 3.2 ==================
@app.get("/product/{product_id}")
async def get_product(product_id: int):
    for p in sample_products:
        if p["product_id"] == product_id:
            return p
    raise HTTPException(status_code=404, detail="Product not found")

@app.get("/products/search")
async def search_products(keyword: str, category: str | None = None, limit: int = 10):
    result = []
    kw = keyword.lower()
    for p in sample_products:
        if kw in p["name"].lower():
            if category is None or p["category"].lower() == category.lower():
                result.append(p)
    return result[:limit]

# ================== ЗАДАНИЕ 5.3 (полная версия с подписью и временем) ==================
@app.post("/login")
async def login(username: str, password: str, response: Response):
    if username == HARDCODED_USER["username"] and password == HARDCODED_USER["password"]:
        user_id = str(uuid.uuid4())
        ts = int(time.time())
        value = f"{user_id}.{ts}"
        token = signer.sign(value.encode()).decode()

        response.set_cookie(
            key="session_token",
            value=token,
            httponly=True,
            secure=False,      
            max_age=300        
        )
        return {"message": "Успешный вход. Cookie установлен."}
    raise HTTPException(status_code=401, detail="Неверные учётные данные")

@app.get("/profile")
async def get_profile(session_token: str = Cookie(None), response: Response = None):
    if not session_token:
        return JSONResponse(status_code=401, content={"message": "Unauthorized"})

    try:
        data = signer.unsign(session_token.encode()).decode()
        user_id, ts_str = data.rsplit(".", 1)
        last_activity = int(ts_str)
        current = int(time.time())
        delta = current - last_activity

        if delta > 300:   
            return JSONResponse(status_code=401, content={"message": "Session expired"})
 
        if 180 < delta <= 300:
            new_ts = int(time.time())
            new_value = f"{user_id}.{new_ts}"
            new_token = signer.sign(new_value.encode()).decode()
            response.set_cookie(
                key="session_token",
                value=new_token,
                httponly=True,
                secure=False,
                max_age=300
            )

        return {
            "user_id": user_id,
            "last_activity": last_activity,
            "profile": "Расширенный профиль с динамической сессией"
        }

    except Exception:
        return JSONResponse(status_code=401, content={"message": "Invalid session"})

# ================== ЗАДАНИЕ 5.4 + 5.5 ==================
def get_common_headers(
    user_agent: str = Header(..., alias="User-Agent"),
    accept_language: str = Header(..., alias="Accept-Language")
) -> CommonHeaders:
    return CommonHeaders(user_agent=user_agent, accept_language=accept_language)

@app.get("/headers")
async def headers_pydantic(headers: CommonHeaders = Depends(get_common_headers)):
    return headers.model_dump()

@app.get("/info")
async def info(
    headers: CommonHeaders = Depends(get_common_headers),
    response: Response = None
):
    response.headers["X-Server-Time"] = datetime.now().isoformat()
    return {
        "message": "Добро пожаловать! Ваши заголовки успешно обработаны.",
        "headers": headers.model_dump()
    }
 
if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="127.0.0.1", port=8000)