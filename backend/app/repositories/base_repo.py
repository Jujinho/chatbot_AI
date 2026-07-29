import math
from collections.abc import Sequence
from typing import Generic, TypeVar

from sqlalchemy import func
from sqlalchemy.sql.expression import Select
from sqlmodel import Session, SQLModel, select

from app.app_types import ID
from app.models.pagination import Page, Pageable

T = TypeVar("T", bound=SQLModel)


class BaseRepository(Generic[T, ID]):  # noqa: UP046
    def __init__(self, session: Session, model_class: type[T], id_class: type[ID]):
        self.session = session
        self.model_class = model_class
        self.id_class = id_class

    def _paginate(
        self, pageable: Pageable, query: Select[tuple[T]] | None = None
    ) -> Page[T]:
        # First, get the total count
        count_query = select(func.count(self.model_class.id))  # type: ignore[attr-defined]
        if query is not None and query.whereclause is not None:
            count_query = count_query.where(query.whereclause)
        total_elements = self.session.exec(count_query).first() or 0

        # Then get the paginated content
        content_query = select(self.model_class)
        if query is not None and query.whereclause is not None:
            content_query = content_query.where(query.whereclause)
        if pageable.order_by and hasattr(self.model_class, pageable.order_by):
            if pageable.order_direction == "desc":
                content_query = content_query.order_by(
                    getattr(self.model_class, pageable.order_by).desc()
                )
            else:
                content_query = content_query.order_by(
                    getattr(self.model_class, pageable.order_by).asc()
                )

        content = self.session.exec(
            content_query.offset(pageable.page * pageable.size).limit(pageable.size)
        ).all()

        # Calculate pagination info
        total_pages = (
            math.ceil(total_elements / pageable.size) if pageable.size > 0 else 0
        )
        is_last = pageable.page >= total_pages - 1

        return Page(
            content=list(content),
            total_pages=total_pages,
            total_elements=total_elements,
            page_number=pageable.page,
            page_size=pageable.size,
            is_last=is_last,
        )

    def _find_all(self) -> Sequence[T]:
        return self.session.exec(select(self.model_class)).all()

    def find_all(
        self,
        pageable: Pageable | None = None,
        query: Select[tuple[T]] | None = None,
    ) -> Page[T]:
        return self._paginate(pageable or Pageable(), query)

    def find_by_id(self, id: ID) -> T | None:
        return self.session.get(self.model_class, id)

    def save(self, model: T) -> T | None:
        self.session.add(model)
        self.session.commit()
        self.session.refresh(model)
        return model

    def delete(self, model: T) -> None:
        self.session.delete(model)
        self.session.commit()

    def delete_by_id(self, id: ID) -> None:
        # Fix: Use proper delete syntax
        model = self.find_by_id(id)
        if model:
            self.session.delete(model)
            self.session.commit()
