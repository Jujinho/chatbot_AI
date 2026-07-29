from langchain_core.tools import tool


@tool("kb_lookup", description="Lookup knowledge base based on the query")
def kb_lookup_tool(query: str) -> list[str]:
    """Lookup knowledge base based on the query"""
    from app.workflow.retrievers import get_kb_retriever

    kb_retriever = get_kb_retriever()
    kb_docs = kb_retriever.invoke(query)
    return [f"Source:{doc.metadata}\nContent:{doc.page_content}" for doc in kb_docs]
