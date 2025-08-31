
from .schema import BookModel, UpdateBook, DeleteBooksRequest, AssignTag
from sqlmodel.ext.asyncio.session import AsyncSession
from .models import Book
from sqlmodel import select, delete
from sqlalchemy.orm import selectinload
from sqlalchemy.exc import SQLAlchemyError
from src.errors import DatabaseError, ResourceNotFound, BadRequest
from fastapi import HTTPException
from src.tags.models import Tag, BookTagLink

class BookServices:
    async def create_book(self, book_data: BookModel, session: AsyncSession, current_user: dict):
        try:
            b_data = book_data.model_dump()
            b_data.pop("user_id", None)  
            new_book = Book(**b_data, user_id=current_user["uid"])
            session.add(new_book)
            await session.commit()
            await session.refresh(new_book)
            return new_book
        except SQLAlchemyError as e:
            await session.rollback()
            raise DatabaseError(str(e))
        
    async def get_all_books(self, session: AsyncSession):
        try:
            statement = select(Book).options(selectinload(Book.tags)).order_by(Book.created_at)
            result = await session.exec(statement)
            return result.all()
        except SQLAlchemyError as e:
            raise DatabaseError(str(e))
        
    async def get_user_books(self, session:AsyncSession, current_user: dict):
        try:
            user_id = current_user["uid"]
            statement = select(Book).where(Book.user_id == user_id).options(selectinload(Book.tags)).order_by(Book.created_at)
            result = await session.exec(statement)
            return result.all()
        except SQLAlchemyError as e:
            raise DatabaseError(str(e))
        
    
    async def get_book_by_id(self, book_uid: int, session: AsyncSession):
        try:
            statement = select(Book).where(Book.id == book_uid).options(selectinload(Book.tags))
            result = await session.exec(statement)
            book = result.first()
            if not book:
                raise ResourceNotFound(f"Book with id {book_uid} not found")
            return book
        except SQLAlchemyError as e:
            raise DatabaseError(str(e))
        
    async def update_book(self, id: int, book_data: UpdateBook, session: AsyncSession):
        try:
            statement = select(Book).where(Book.id == id)
            result = await session.exec(statement)
            book = result.first()
            if not book:
                raise ResourceNotFound(f'Book with id: {id} not found')
            update_data = book_data.model_dump(exclude_unset=True) 
            # If client didn't send any updatable fields
            if not update_data:
                raise BadRequest("No fields provided for update")
            for key, value in update_data.items():
                setattr(book,key, value)
            await session.commit()
            await session.refresh(book)
            return book
        except SQLAlchemyError as e:
            await session.rollback()
            raise DatabaseError(str(e))
        
    async def delete_book_by_id(self, id: int, session: AsyncSession):
        try:
            statement = select(Book).where(Book.id == id)
            result = await session.exec(statement)
            book = result.first()
            if not book:
                raise ResourceNotFound(f'Book with id: {id} not found')
            await session.delete(book)
            await session.commit()
        except SQLAlchemyError as e:
            await session.rollback()
            raise DatabaseError(str(e))
        
    async def delete_books(self, request: DeleteBooksRequest, session: AsyncSession):
        try:
            ids = request.ids  

            # fetch only ids from DB
            statement = select(Book.id).where(Book.id.in_(ids))
            result = await session.exec(statement)
            existing_ids = set(result.all())  # ✅ scalars() to get plain ints

            if not existing_ids:
                raise ResourceNotFound("No books found for the provided ids")

            # delete only found books
            delete_stmt = delete(Book).where(Book.id.in_(existing_ids))
            await session.exec(delete_stmt)
            await session.commit()

            not_found_ids = set(ids) - existing_ids
            print(existing_ids,"not_found_ids", not_found_ids)
            return {
                "deleted_ids": list(existing_ids),
                "not_found_ids": list(not_found_ids)
            }
        except SQLAlchemyError as e:
            await session.rollback()
            raise DatabaseError(str(e))

    async def assign_tag(self,data: AssignTag, session: AsyncSession):
        b_data = data.model_dump()
        book_id = b_data["book_id"]
        tag_ids = b_data["tag_ids"]
        result = await session.exec(select(Book).where(Book.id == book_id))
        book_found = result.first()
        if not book_found:
            raise ResourceNotFound(f"Book with {book_id} ot found")
        tag_result = await session.exec(select(Tag).where(Tag.uid.in_(tag_ids)))
        valid_tags = tag_result.all()
        if len(valid_tags) != len(tag_ids):
            raise ResourceNotFound("One or more tags not found")
        # 3️⃣ Get existing tag links for the book
        existing_links_result = await session.exec(
            select(BookTagLink.tag_id).where(BookTagLink.book_id == book_id)
        )
        existing_tag_ids = set(existing_links_result.all())
        
        for tag_id in tag_ids:
            if tag_id not in existing_tag_ids:
                link = BookTagLink(book_id=book_id, tag_id=tag_id)
                session.add(link)
                
        await session.commit()

        return {
            "book_id": book_id,
            "added_tags": [str(t.uid) for t in valid_tags if t.uid not in existing_tag_ids]
        }
        
        