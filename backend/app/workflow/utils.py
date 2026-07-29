import os
import tempfile

from fastapi import UploadFile
from langchain.schema import Document
from langchain_chroma import Chroma
from langchain_community.vectorstores import AzureSearch, VectorStore
from langchain_core.embeddings import Embeddings
from langchain_core.messages import trim_messages
from langchain_docling import DoclingLoader
from langchain_ollama import ChatOllama, OllamaEmbeddings
from langchain_openai import (
    AzureChatOpenAI,
    AzureOpenAIEmbeddings,
    ChatOpenAI,
    OpenAIEmbeddings,
)

from app.core.config import settings


def get_llm_client(temperature: float = 0.0):
    model = settings.LLM_MODEL
    max_completion_tokens = settings.LLM_MAX_COMPLETION_TOKENS
    if settings.LLM_PROVIDER == "ollama":
        return ChatOllama(
            model=model,
            max_completion_tokens=max_completion_tokens,
            temperature=temperature,
        )
    if settings.LLM_PROVIDER == "openai":
        return ChatOpenAI(
            model=model,
            max_completion_tokens=max_completion_tokens,
            temperature=temperature,
        )
    if settings.LLM_PROVIDER == "azure-openai":
        return AzureChatOpenAI(
            api_key=settings.AZURE_OPENAI_API_KEY,
            api_version=settings.AZURE_OPENAI_API_VERSION,
            azure_endpoint=settings.AZURE_OPENAI_ENDPOINT,
            azure_deployment=settings.AZURE_OPENAI_DEPLOYMENT,
            temperature=None,
            model_kwargs={"max_completion_tokens": max_completion_tokens},
        )

    raise ValueError(f"Invalid LLM provider: {settings.LLM_PROVIDER}")


def get_embeddings():
    model = settings.LLM_EMBEDDING_MODEL
    if settings.LLM_EMBEDDING_PROVIDER == "ollama":
        return OllamaEmbeddings(model=model)
    if settings.LLM_EMBEDDING_PROVIDER == "openai":
        return OpenAIEmbeddings(model=model)
    if settings.LLM_EMBEDDING_PROVIDER == "azure-openai":
        return AzureOpenAIEmbeddings(model=model)
    raise ValueError(
        f"Invalid LLM embedding provider: {settings.LLM_EMBEDDING_PROVIDER}"
    )


def get_vector_store(collection: str, embedding_service: Embeddings) -> VectorStore:
    if settings.ENVIRONMENT == "local":
        return Chroma(
            collection_name=collection,
            embedding_function=embedding_service,
            persist_directory="data/chroma",
        )
    return AzureSearch(
        azure_search_endpoint=settings.AZURE_AI_SEARCH_ENDPOINT,
        azure_search_key=settings.AZURE_AI_SEARCH_API_KEY,
        index_name=f"{collection}-idx",
        embedding_function=embedding_service,
        additional_search_client_options={"retry_total": 4},
    )


def get_trimmer(token_counter):
    return trim_messages(
        strategy="last",
        max_tokens=3000,
        token_counter=token_counter,
        start_on="human",
        end_on=("human", "tool"),
        include_system=True,
        allow_partial=False,
    )


async def process_file(file: UploadFile) -> list[Document]:
    suffix = os.path.splitext(file.filename)[1]
    docs = []
    with tempfile.NamedTemporaryFile(
        delete=True, suffix=suffix, prefix=file.filename
    ) as temp_file:
        content = await file.read()
        temp_file.write(content)
        tmp_path = temp_file.name
        loader = DoclingLoader(tmp_path)
        docs = loader.load()
    return docs
