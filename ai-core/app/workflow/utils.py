from langchain_chroma import Chroma
from langchain_ollama import ChatOllama, OllamaEmbeddings
from langchain_openai import (
    ChatOpenAI,
    AzureChatOpenAI,
    OpenAIEmbeddings,
    AzureOpenAIEmbeddings,
)
from app.core.config import settings
from langchain_core.embeddings import Embeddings
from langchain_community.vectorstores import VectorStore
from langchain_postgres import PGEngine, PGVectorStore
from app.workflow.constants import Collection
from langchain_core.messages import trim_messages
from langchain_core.messages.utils import count_tokens_approximately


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


def get_vector_store(
    collection: Collection, embedding_service: Embeddings
) -> VectorStore:
    if settings.ENVIRONMENT == "local":
        return Chroma(
            collection_name=collection.value,
            embedding_function=embedding_service,
            persist_directory="data/chroma",
        )
    pg_engine = PGEngine.from_connection_string(url=settings.SQLALCHEMY_DATABASE_URI)
    return PGVectorStore.create_sync(
        pg_engine=pg_engine,
        table_name=collection.value,
        embedding_service=embedding_service,
    )


def get_trimmer():
    return trim_messages(
        strategy="last",
        max_tokens=1000,
        token_counter=count_tokens_approximately,
        start_on="human",
        include_system=True,
        allow_partial=False,
    )


# Custom reducers
def merge_list(x, y):
    if x is None:
        return y or []
    if y is None:
        return x or []
    return x if len(x) > len(y) else y


def merge_services(x, y):
    if x is None:
        return y or []
    if y is None:
        return x or []
    return list(set(x + y))


def merge_usage_metadata(x, y):
    """Special reducer for usage metadata that handles None values properly"""
    print(f"Merging usage metadata: {x} and {y}")
    if x is None and y is None:
        return {}
    if x is None:
        return y
    if y is None:
        return x

    # Merge the metadata
    result = x.copy()
    for key, value in y.items():
        if key in result:
            result[key] = result[key] + value
        else:
            result[key] = value
    return result
