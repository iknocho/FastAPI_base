from fastapi import APIRouter
from app.api.routes import responses


api_router = APIRouter()

api_router.include_router(responses.router)
