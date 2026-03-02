from fastapi import APIRouter, Depends ,Response
from typing import Optional
from motor.motor_asyncio import AsyncIOMotorDatabase
from service import author_service
from model.pydantic.authors_model import author_update_request, author_update_response, authors_get_response,author_create_request,author_get_by_id_response,delete_response,author_create_response
from database import get_database
from model.db.author_model import author_db_model
from security.deps import get_current_user

author_router =APIRouter(prefix="/authors", tags=["authors"])

@author_router.get("/",response_model= authors_get_response)
async def get_authors(response : Response, db : AsyncIOMotorDatabase = Depends(get_database),current_user : str = Depends(get_current_user) ,limit: Optional [int] = 20 , offset : Optional [int] =0 , search : Optional[str] = None):
    return await author_service.get_authors(response,db,limit ,offset,search)
    

@author_router.post("/",response_model= author_create_response)
async def create_author(response : Response ,user_request : author_create_request,db : AsyncIOMotorDatabase = Depends(get_database),current_user : str = Depends(get_current_user)):
    author_model = author_db_model(**user_request.model_dump())
    return await author_service.create_author(db,author_model,response)

@author_router.get("/{author_id}",response_model= author_get_by_id_response)
async def get_author_by_id(response : Response ,author_id : str,db : AsyncIOMotorDatabase = Depends(get_database),current_user : str = Depends(get_current_user)):
    return await author_service.get_author_by_id(db,author_id,response)

@author_router.put("/{author_id}",response_model= author_update_response)
async def update_author(author_id : str,response : Response ,user_request : author_update_request,db : AsyncIOMotorDatabase = Depends(get_database),current_user : str = Depends(get_current_user)):
    return await author_service.update_author(db,author_id,user_request,response)

@author_router.delete("/{author_id}",response_model= delete_response)
async def delete_author(author_id : str ,response : Response,db : AsyncIOMotorDatabase = Depends(get_database),current_user : str = Depends(get_current_user)):
    return await author_service.delete_author(db,author_id,response)
