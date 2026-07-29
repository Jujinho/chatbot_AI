from fastapi import Depends
from langgraph.store.base import BaseStore
from app.core.db import get_store
from typing import Annotated


storeDeps = Annotated[BaseStore, Depends(get_store)]
