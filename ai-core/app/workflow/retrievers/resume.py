from langchain_community.document_loaders import PyMuPDFLoader, TextLoader
from app.workflow.constants import Collection
from app.workflow.utils import get_embeddings, get_vector_store
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_core.documents import Document
from typing import List


def get_resume_retriever(resume_id: str = None):
    embeddings = get_embeddings()
    resume_vector_store = get_vector_store(Collection.RESUME, embeddings)
    if resume_id:
        return resume_vector_store.as_retriever(
            search_kwargs={"k": 5, "filter": {"resume_id": resume_id}}
        )
    return resume_vector_store.as_retriever(search_kwargs={"k": 5})


def split_resume(docs: List[Document]):
    text_splitter = RecursiveCharacterTextSplitter(
        chunk_size=500, chunk_overlap=50, separators=["\n\n", "\n"]
    )
    return text_splitter.split_documents(docs)


def preprocess_resume(docs, id: str):
    processed = []
    for i, doc in enumerate(docs):
        processed.append(
            Document(
                page_content=doc.page_content, metadata={"resume_id": id, "chunk": i}
            )
        )
    return processed


def ingest_resume(resume_path: str, id: str):
    """Ingest the resume into the vector store"""
    if resume_path.endswith(".pdf"):
        loader = PyMuPDFLoader(resume_path)
    elif resume_path.endswith(".txt"):
        loader = TextLoader(resume_path)
    else:
        raise ValueError(f"Unsupported file type: {resume_path}")

    docs = loader.load()
    chunks = split_resume(docs)
    docs_with_meta = preprocess_resume(chunks, id)

    embeddings = get_embeddings()
    resume_vector_store = get_vector_store(Collection.RESUME, embeddings)
    resume_vector_store.add_documents(
        docs_with_meta, ids=[f"{id}-{i}" for i in range(len(docs_with_meta))]
    )
