from typing import Generic, Literal, TypeVar

from pydantic import BaseModel, Field, field_validator
from sqlmodel import SQLModel

T = TypeVar("T", bound=SQLModel)


class SortParam(BaseModel):
    sort_by: str = Field(default="created_at")
    sort_dir: Literal["asc", "desc"] = Field(default="asc")


class FilterParams(BaseModel):
    page: int = Field(default=0, ge=0)
    limit: int = Field(0, ge=0)
    sort: list[str] = Field(default=["created_at,asc"])
    search: str | None = None
    tags: list[str] = []

    @field_validator("sort")
    def validate_sort(cls, v: list[str]) -> list[str]:
        if len(v) == 0:
            return ["created_at,asc"]
        for sort in v:
            sort_by, sort_dir = sort.split(",")
            SortParam.model_validate({"sort_by": sort_by, "sort_dir": sort_dir})
        return v


MAX_PAGE_SIZE = 100


class Pageable(BaseModel):
    page: int = Field(default=0, ge=0)
    size: int = Field(default=10, ge=0, le=MAX_PAGE_SIZE)
    order_by: str = Field(default="created_at")
    order_direction: Literal["asc", "desc"] = Field(default="asc")

    @classmethod
    def from_filter_params(cls, filter_params: FilterParams) -> "Pageable":
        pageable = cls()
        pageable.page = filter_params.page
        pageable.size = filter_params.limit
        pageable.order_by = filter_params.sort[0].split(",")[0]
        pageable.order_direction = filter_params.sort[0].split(",")[1]  # type: ignore[assignment]
        return pageable


class Page(BaseModel, Generic[T]):  # noqa: UP046
    content: list[T] = Field(default=[])
    total_pages: int = Field(default=0)
    total_elements: int = Field(default=0)
    page_number: int = Field(default=0)
    page_size: int = Field(default=0)
    is_last: bool = Field(default=False)
