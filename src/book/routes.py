from fastapi import APIRouter, Depends, status
from sqlmodel.ext.asyncio.session import AsyncSession
from .service import BookServices
from src.db.main import get_session
from src.config.protect_route import require_role, get_current_user
from .schema import BookModel, ReadBook, UpdateBook, DeleteBooksRequest, AssignTag

book_router = APIRouter()
book_services = BookServices()

@book_router.post('/', status_code=status.HTTP_201_CREATED)
async def create_book(book_data: BookModel, session: AsyncSession = Depends(get_session), current_user: dict = Depends(require_role(["user", "admin"]))):
    return await book_services.create_book(book_data, session, current_user)

@book_router.get('/', status_code=status.HTTP_200_OK, response_model=list[ReadBook])
async def get_all_books(session: AsyncSession = Depends(get_session), _: dict = Depends(get_current_user)):
    return await book_services.get_all_books(session)

@book_router.delete('/delete-books', status_code=status.HTTP_200_OK)
async def delete_books(ids: DeleteBooksRequest,session: AsyncSession = Depends(get_session), _:dict = Depends(require_role(["user"]))):
    return await book_services.delete_books(ids, session)

@book_router.delete('/{id}', status_code=status.HTTP_204_NO_CONTENT)
async def delete_book_by_id(id: int,session: AsyncSession = Depends(get_session), _:dict = Depends(require_role(["user"]))):
    return await book_services.delete_book_by_id(id, session)

@book_router.get('/my-books', status_code=status.HTTP_200_OK, response_model=list[ReadBook])
async def get_all_books(session: AsyncSession = Depends(get_session), current_user: dict = Depends(require_role(["user"]))):
    return await book_services.get_user_books(session, current_user)

@book_router.get('/{book_uid}', status_code=status.HTTP_200_OK, response_model=ReadBook)
async def get_book_by_id(book_uid: int, session: AsyncSession = Depends(get_session), _: dict = Depends(require_role(["user"]))):
    return await book_services.get_book_by_id(book_uid,session)

@book_router.patch('/update-book/{id}', status_code=status.HTTP_200_OK)
async def update_book(id: int, book_data: UpdateBook, session: AsyncSession = Depends(get_session), _: dict = Depends(require_role(["user"]))):
    return await  book_services.update_book(id, book_data,session)

@book_router.post('/assign-tags')
async def assign_tag(data: AssignTag, session: AsyncSession = Depends(get_session), _: dict = Depends(require_role(["user"]))):
    return await book_services.assign_tag(data, session)
