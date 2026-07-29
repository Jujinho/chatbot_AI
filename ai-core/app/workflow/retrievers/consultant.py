from typing import List
from app.workflow.constants import Collection
from app.workflow.utils import get_vector_store, get_embeddings
from langchain_community.document_loaders import PyMuPDFLoader
from langchain_core.documents import Document
from langchain_text_splitters import RecursiveCharacterTextSplitter


def get_consultant_retriever():
    embeddings = get_embeddings()
    consultant_vector_store = get_vector_store(Collection.CONSULTANT, embeddings)
    return consultant_vector_store.as_retriever(search_kwargs={"k": 5})


def split_docs(docs: List[Document]):
    text_splitter = RecursiveCharacterTextSplitter(
        chunk_size=800, chunk_overlap=100, separators=["\n\n", "\n", " ", ""]
    )
    return text_splitter.split_documents(docs)


def ingest_consultant(consultant_path: str):
    loader = PyMuPDFLoader(
        file_path=consultant_path,
    )
    docs = loader.load()
    chunks = split_docs(docs)
    vector_store = get_vector_store(Collection.CONSULTANT, get_embeddings())
    vector_store.add_documents(chunks)
