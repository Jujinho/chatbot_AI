from app.workflow.utils import get_vector_store, get_embeddings
from langchain_community.document_loaders import PyMuPDFLoader
from langchain_text_splitters import RecursiveCharacterTextSplitter
from app.workflow.constants import Collection
from langchain_core.documents import Document
from typing import List


def get_faq_retriever():
    embeddings = get_embeddings()
    faq_vector_store = get_vector_store(Collection.FAQ, embeddings)
    return faq_vector_store.as_retriever(search_kwargs={"k": 5})


def split_faq(docs: List[Document]):
    text_splitter = RecursiveCharacterTextSplitter(
        chunk_size=500, chunk_overlap=50, separators=["Q:", "A:", "Q: ", "A: "]
    )
    chunks = text_splitter.split_documents(docs)
    return chunks


def preprocess_faq(docs: List[Document]) -> List[Document]:
    processed = []
    for doc in docs:
        lines = doc.page_content.splitlines()
        current_q, current_a = None, []
        for line in lines:
            if line.strip().startswith("Q:"):
                if current_q:
                    processed.append(
                        Document(
                            page_content=f"{current_q}\n{' '.join(current_a)}",
                            metadata={
                                "question": current_q,
                                "answer": " ".join(current_a),
                            },
                        )
                    )
                current_q = line.strip()[2:].strip()
                current_a = []
            elif line.strip().startswith("A:"):
                current_a.append(line.strip()[2:].strip())
            else:
                if current_a is not None:
                    current_a.append(line.strip())
        if current_q:
            processed.append(
                Document(
                    page_content=f"{current_q}\n{' '.join(current_a)}",
                    metadata={"question": current_q, "answer": " ".join(current_a)},
                )
            )
    return processed


def ingest_faq(faq_path: str):
    loader = PyMuPDFLoader(faq_path)
    docs = loader.load()
    processed_docs = preprocess_faq(docs)
    chunks = split_faq(processed_docs)
    vector_store = get_vector_store(Collection.FAQ, get_embeddings())
    vector_store.add_documents(chunks)
