from bson import ObjectId
from motor.motor_asyncio import AsyncIOMotorDatabase
from model.db.book_model import book_db_model
from datetime import datetime ,timezone
from fastapi import HTTPException,status ,Response

async def get_books(db : AsyncIOMotorDatabase,response :Response,limit : int = 20,offset : int = 0,author_id : str = None, category_id : str = None):

    bookCollection = db["books"]
    query = {}
    if author_id and author_id != "None":
        query["author_id"] = author_id

    if category_id and category_id != "None":
        query["categories"] = {"$in": [category_id]}
    
    cursor = bookCollection.find(query).skip(offset).limit(limit)
    result_list = [book async for book in cursor]
    
    for book in result_list:
        book["id"] = str(book["_id"])
        del book["_id"]
    
    count = len(result_list)
    next = None
    if offset + limit < count:
        next = f"/books/?limit={limit}&offset={offset + limit}&author_id={author_id}&category_id={category_id}"

    prev = None
    if offset > 0:
        new_prev_offset = max(0, offset - limit)
        prev = f"/books/?limit={limit}&offset={new_prev_offset}&author_id={author_id}&category_id={category_id}"
    
    response.status_code = status.HTTP_200_OK
    return {
        "count": count,
        "next": next,
        "previous": prev,
        "results": result_list
        }

async def create_book(db : AsyncIOMotorDatabase,bookDetail : book_db_model,response : Response):

    bookCollection = db["books"]
    authorCollection = db["authors"]
    categoriesCollection = db["categories"]
    
    if not bookDetail.author_id or not ObjectId.is_valid(bookDetail.author_id.id):
        raise HTTPException(400,"Invalid author ID format")
    
    if not bookDetail.categories:
        raise HTTPException(400,"At least one category is required")
    
    author = await authorCollection.find_one({"_id": ObjectId(bookDetail.author_id.id)})
    
    if not author:
        raise HTTPException(404,"Author not found")
    
    for category_id in bookDetail.categories:
        if not ObjectId.is_valid(category_id.id):
            raise HTTPException(400,f"Invalid category ID format: {category_id.id}")
        category = await categoriesCollection.find_one({"_id": ObjectId(category_id.id)})

        if not category:
            raise HTTPException(404,f"Category with ID {category_id.id} not found")
        
    for category_id in bookDetail.categories:
        await categoriesCollection.update_one({"_id": ObjectId(category_id.id)}, {"$inc": {"book_count": 1}})  

    

    result = await bookCollection.insert_one(bookDetail.model_dump())
    
    response.status_code = status.HTTP_201_CREATED
    return {
        "id" : str(result.inserted_id),
        **bookDetail.model_dump()
    }

async def get_book_by_id(db : AsyncIOMotorDatabase,book_id : str,response :Response):
    bookCollection = db["books"]
    if not ObjectId.is_valid(book_id):
        raise HTTPException(400,"Invalid book ID format")
    
    book = await bookCollection.find_one({"_id": ObjectId(book_id)})
    if not book:
        raise HTTPException(404,"Book not found")
    
    book["id"] = str(book["_id"])
    del book["_id"]

    response.status_code = status.HTTP_200_OK
    return book

async def update_book(db : AsyncIOMotorDatabase,book_request,book_id,response : Response):

    bookCollection = db["books"]
    authorCollection = db["authors"]
    categoriesCollection = db["categories"]

    if not book_id or not ObjectId.is_valid(book_id):
        raise HTTPException(400,"Invalid book ID format")
    
    existing_book = await bookCollection.find_one({"_id": ObjectId(book_id)})
    if not existing_book:
        raise HTTPException(404,"Book not found")

    update_data = {k: v for k, v in book_request.model_dump().items() if v is not None }

    if "author_id" in update_data:
        author_id = update_data["author_id"]
        if not ObjectId.is_valid(author_id):
            raise HTTPException(400,"Invalid author ID format")
        author = await authorCollection.find_one({"_id": ObjectId(author_id)})
        if not author:
            raise HTTPException(404,"Author not found")

    if "categories" in update_data:
        category_ids = update_data["categories"]
        if not category_ids:
            raise HTTPException(400,"At least one category is required")
        for category_id in category_ids:
            if not ObjectId.is_valid(category_id):
                raise HTTPException(400,f"Invalid category ID format: {category_id}")
            category = await categoriesCollection.find_one({"_id": ObjectId(category_id)})
            if not category:
                raise HTTPException(404,f"Category with ID {category_id} not found")

    if update_data:
        update_data["updated_at"] = datetime.now(timezone.utc)
        await bookCollection.update_one({"_id": ObjectId(book_id)}, {"$set": update_data})
    
    updated_book = await bookCollection.find_one({"_id": ObjectId(book_id)})
    
    updated_book["id"] = str(updated_book["_id"])
    del updated_book["_id"]

    response.status_code = status.HTTP_200_OK
    return updated_book

async def delete_book(db : AsyncIOMotorDatabase,book_id : str,response :Response):
    
    bookCollection = db["books"]
    categoriesCollection = db["categories"]

    if not ObjectId.is_valid(book_id):
        raise HTTPException(400,"Invalid book ID format")
    
    existing_book = await bookCollection.find_one({"_id": ObjectId(book_id)})
    if not existing_book:
        raise HTTPException(404,"Book not found")
    
    for category_id in existing_book["categories"]:
        await categoriesCollection.update_one({"_id": ObjectId(category_id["id"])}, {"$inc": {"book_count": -1}})

    await bookCollection.delete_one({"_id": ObjectId(book_id)})
    
    response.status_code = status.HTTP_200_OK
    return {
        "message" : f"Book with ID {book_id} has been deleted."
    }

