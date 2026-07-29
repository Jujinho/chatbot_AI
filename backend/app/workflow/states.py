from langchain_core.documents import Document
from langchain_core.messages import AnyMessage
from langgraph.graph.message import MessagesState
from langmem.short_term import RunningSummary
from pydantic import Field


class AgentState(MessagesState):
    documents: list[Document] = Field(
        description="The documents to use", default_factory=list
    )
    document_summary: dict | None = Field(description="The summary of the documents")
    context: dict[str, RunningSummary] = Field(
        description="The context of the messages", default_factory=dict
    )


class LLMInputState(AgentState):
    summarized_messages: list[AnyMessage] = Field(
        description="The summarized messages", default_factory=list
    )
    route_to: str = Field(description="The route type", default="")
