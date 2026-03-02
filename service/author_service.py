
from datetime import datetime, timezone
from fastapi import HTTPException,status , Response
from bson import ObjectId
from motor.motor_asyncio import AsyncIOMotorDatabase
from typing import Optional

async def get_authors(response : Response , db : AsyncIOMotorDatabase,limit : int , offset : int , search : Optional[str] ):
    userCollection = db["authors"]
    if search and search != "None":
        cursor =  userCollection.find({
                "username" : {"$regex" :search,"$options" : "i"}
            
        }).skip(offset).limit(limit)
    else :
        cursor = userCollection.find({}).skip(offset).limit(limit)

    result_list = [author async for author in cursor]
    
    for author in result_list:
        author["id"] = str(author["_id"])
        del author["_id"]
        

    count = len(result_list)
    next = None
    if offset + limit < count:
        next = f"/authors/?limit={limit}&offset={offset + limit}{search!s}"

    prev = None
    if offset > 0:
        new_prev_offset = max(0, offset - limit)
        prev = f"/authors/?limit={limit}&offset={new_prev_offset}{search!s}"
    
    response.status_code = status.HTTP_200_OK
    return {
        "count": count,
        "next": next,
        "previous": prev,
        "results": result_list
        }

async def create_author(db : AsyncIOMotorDatabase,authorDetail,response :Response):

    authorCollection = db["authors"]
    existing_author = await authorCollection.find_one({"name":authorDetail.name})
    if existing_author:
        raise HTTPException(400,"Author with the same name already exists.")
    
    result = await authorCollection.insert_one(authorDetail.model_dump())
    
    response.status_code = status.HTTP_201_CREATED
    return {
        "id" : str(result.inserted_id),
        **authorDetail.model_dump()
    }

async def get_author_by_id(db : AsyncIOMotorDatabase,author_id : str,response :Response):
    authorCollection = db["authors"]
    if not ObjectId.is_valid(author_id):
        raise HTTPException(400,"Invalid author ID format")
    
    author = await authorCollection.find_one({"_id": ObjectId(author_id)})
    if not author:
        raise HTTPException(404,"Author not found")
    
    bookCollection = db["books"]
    books_cursor = bookCollection.find({"author_id": ObjectId(author_id)})
    books = [book async for book in books_cursor]

    for i in books:
        i["id"] = str(i["_id"])
        del i["_id"]
    
    author["books"] = books
    author["id"] = str(author["_id"])
    del author["_id"]
    
    response.status_code = status.HTTP_200_OK
    return author

async def update_author(db : AsyncIOMotorDatabase,author_id : str,author_request,response :Response):
    authorCollection = db["authors"]
    if not ObjectId.is_valid(author_id):
        raise HTTPException(400,"Invalid author ID format")
    
    existing_author = await authorCollection.find_one({"_id": ObjectId(author_id)})
    if not existing_author:
        raise HTTPException(404,"Author not found")
    
    update_data = {k: v for k, v in author_request.model_dump().items() if v is not None}

    
    
    if update_data:
        update_data["updated_at"] = datetime.now(timezone.utc)
        await authorCollection.update_one({"_id": ObjectId(author_id)}, {"$set": update_data})
    
    updated_author = await authorCollection.find_one({"_id": ObjectId(author_id)})
    updated_author["id"] = str(updated_author["_id"])
    del updated_author["_id"]
    
    response.status_code = status.HTTP_202_ACCEPTED
    return updated_author

async def delete_author(db : AsyncIOMotorDatabase,author_id : str,response :Response):
    authorCollection = db["authors"]
    bookCollection = db["books"]
    if not ObjectId.is_valid(author_id):
        raise HTTPException(400,"Invalid author ID format")
    
    existing_author = await authorCollection.find_one({"_id": ObjectId(author_id)})
    if not existing_author:
        raise HTTPException(404,"Author not found")
    
    existing_book = await bookCollection.find_one({"author_id": ObjectId(author_id)})

    if existing_book:
        raise HTTPException(409,"Cannot delete author with associated books. Please delete the books first.")

    await authorCollection.delete_one({"_id": ObjectId(author_id)})

    response.status_code =status.HTTP_200_OK
    return {
        "message" : f"Author with ID {author_id} has been deleted."
    }