from app.workflow.utils import get_embeddings, get_vector_store


def get_kb_retriever():
    embeddings = get_embeddings()
    kb_vector_store = get_vector_store("knowledge_base", embeddings)
    return kb_vector_store.as_retriever(search_kwargs={"k": 5})
