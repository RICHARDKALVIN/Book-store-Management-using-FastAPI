
from fastapi import APIRouter,Depends,Response
from typing import Optional
from motor.motor_asyncio import AsyncIOMotorDatabase
from model.db.categories_model import category_db_model
from model.pydantic.categories_model import category_create_request, category_create_response, category_get_by_id_response, category_get_response, category_update_request, category_update_response
from service import categories_service
from database import get_database
from security.deps import get_current_user

categories_router = APIRouter(prefix="/categories", tags=["categories"])

@categories_router.get("/",response_model = category_get_response)
async def get_categories(response :Response ,db : AsyncIOMotorDatabase = Depends(get_database),current_user : str = Depends(get_current_user) ,limit: Optional[int] = 50 , offset : Optional[int] = 0):
    return await categories_service.get_categories(db,response,limit ,offset)   

@categories_router.post("/",response_model = category_create_response)
async def create_category(response : Response ,categoryRequest : category_create_request,db : AsyncIOMotorDatabase = Depends(get_database),current_user : str = Depends(get_current_user)):
    userRequest = category_db_model(**categoryRequest.model_dump())
    return await categories_service.create_category(db,userRequest,response)

@categories_router.get("/{category_id}",response_model = category_get_by_id_response)
async def get_category_by_id(response : Response, category_id : str,db : AsyncIOMotorDatabase = Depends(get_database),current_user : str = Depends(get_current_user)):
    return await categories_service.get_category_by_id(db,category_id,response)

@categories_router.put("/{category_id}",response_model = category_update_response)
async def update_category(response: Response ,category_id : str,categoryRequest : category_update_request,db : AsyncIOMotorDatabase = Depends(get_database),current_user : str = Depends(get_current_user)):
    return await categories_service.update_category(db,category_id,categoryRequest,response)

@categories_router.delete("/{category_id}")
async def delete_category(response : Response ,category_id : str,db : AsyncIOMotorDatabase = Depends(get_database),current_user : str = Depends(get_current_user)):
    return await categories_service.delete_category(db,category_id,response) 

