from collections.abc import (
    AsyncGenerator,
    AsyncIterator,
    Callable,
    Coroutine,
    Generator,
)
from typing import TypeVar

from sqlmodel import SQLModel

RETURN_TYPE = TypeVar("RETURN_TYPE")

DependencyCallable = Callable[
    ...,
    RETURN_TYPE
    | AsyncGenerator[RETURN_TYPE]
    | Generator[RETURN_TYPE]
    | Coroutine[RETURN_TYPE, None, None]
    | AsyncIterator[RETURN_TYPE],
]

ID = TypeVar("ID")
T = TypeVar("T", bound=SQLModel)  # Entity type
