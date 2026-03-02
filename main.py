from fastapi import FastAPI
from router.author_router import author_router
from router.user_router import router as user_router
from router.books_router import books_router
from router.categories_router import categories_router
from router.review_router import review_router
from router.auth_router import auth_router


app = FastAPI()

app.include_router(auth_router)

app.include_router(user_router)

app.include_router(author_router)

app.include_router(books_router)

app.include_router(categories_router)

app.include_router(review_router)



