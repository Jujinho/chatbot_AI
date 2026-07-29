from langchain_community.document_loaders.csv_loader import CSVLoader
from langchain_core.documents import Document
from langchain_text_splitters import RecursiveCharacterTextSplitter

from app.workflow.utils import get_embeddings, get_vector_store


def get_course_retriever():
    embeddings = get_embeddings()
    course_vector_store = get_vector_store("course_catalog", embeddings)
    return course_vector_store.as_retriever(search_kwargs={"k": 5})


def split_course(docs: list[Document]):
    text_splitter = RecursiveCharacterTextSplitter(
        chunk_size=800, chunk_overlap=0, separators=["\n\n", "\n"]
    )
    return text_splitter.split_documents(docs)


def ingest_course(course_path: str):
    loader = CSVLoader(
        file_path=course_path,
        csv_args={
            "delimiter": ",",
            "quotechar": '"',
        },
    )
    docs = loader.load()
    chunks = split_course(docs)
    vector_store = get_vector_store("course_catalog", get_embeddings())
    vector_store.add_documents(chunks)
