import os
from typing import Literal
from dotenv import load_dotenv

load_dotenv(
    dotenv_path="../.env",
)


class Config:
    ENVIRONMENT: Literal["local", "staging", "production"] = os.getenv("ENVIRONMENT")
    BACKEND_HOST: str = os.getenv("BACKEND_HOST")
    BACKEND_PORT: str = os.getenv("BACKEND_PORT")
    BACKEND_API_STR: str = os.getenv("BACKEND_API_STR")
    BACKEND_URL: str = f"{BACKEND_HOST}:{BACKEND_PORT}{BACKEND_API_STR}"
    LLM_HOST: str = os.getenv("LLM_HOST")
    LLM_PORT: str = os.getenv("LLM_PORT")
    LLM_API_STR: str = os.getenv("LLM_API_STR")
    LLM_URL: str = f"{LLM_HOST}:{LLM_PORT}{LLM_API_STR}"
    LLM_API_KEY: str = os.getenv("LLM_API_KEY")
    FRONTEND_HOST: str = os.getenv("FRONTEND_HOST")
    FRONTEND_PORT: int = int(os.getenv("FRONTEND_PORT"))


config = Config()
