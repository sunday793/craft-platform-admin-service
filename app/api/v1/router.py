from fastapi import APIRouter

from app.api.v1 import auth, materials, programs

api_router = APIRouter()
api_router.include_router(auth.router)
api_router.include_router(programs.router)
api_router.include_router(materials.router)
