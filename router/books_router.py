from fastapi import APIRouter, Depends ,Response
from typing import Optional
from motor.motor_asyncio import AsyncIOMotorDatabase
from model.db.book_model import book_db_model
from model.pydantic.books_model import BooksCreateRequest, BooksCreateResponse, BooksDeleteResponse, BooksGetByIdResponse, BooksGetResponse, BooksUpdateRequest, BooksUpdateResponse
from service import book_service
from database import get_database
from security.deps import get_current_user

books_router = APIRouter(prefix="/books", tags=["books"])

@books_router.get("/",response_model= BooksGetResponse)
async def get_books(response : Response ,db : AsyncIOMotorDatabase = Depends(get_database),current_user : str = Depends(get_current_user) ,limit: Optional[int] = 20 , offset : Optional[int] =0 , author_id : Optional[str] = None , category_id : Optional[str] = None):
   return await book_service.get_books(db,response ,limit ,offset,author_id,category_id)

@books_router.post("/",response_model = BooksCreateResponse)
async def create_book( response :Response ,userRequest : BooksCreateRequest,db : AsyncIOMotorDatabase = Depends(get_database),current_user : str = Depends(get_current_user)):
    bookDbModel = book_db_model(**userRequest.model_dump(exclude={"category_ids"}),categories=[c.model_dump() for c in userRequest.category_ids])
    return await book_service.create_book(db,bookDbModel,response)

@books_router.get("/{book_id}",response_model = BooksGetByIdResponse)
async def get_book_by_id(book_id : str,response : Response ,db : AsyncIOMotorDatabase = Depends(get_database),current_user : str = Depends(get_current_user)):
    return await book_service.get_book_by_id(db,book_id,response)

@books_router.put("/{book_id}",response_model = BooksUpdateResponse)
async def update_book(book_id : str ,response : Response ,userRequest : BooksUpdateRequest,db : AsyncIOMotorDatabase = Depends(get_database),current_user : str = Depends(get_current_user)):
    return await book_service.update_book(db,userRequest,book_id,response)

@books_router.delete("/{book_id}",response_model = BooksDeleteResponse)
async def delete_book(book_id : str,response : Response ,db : AsyncIOMotorDatabase = Depends(get_database),current_user : str = Depends(get_current_user)):
    return await book_service.delete_book(db,book_id,response)