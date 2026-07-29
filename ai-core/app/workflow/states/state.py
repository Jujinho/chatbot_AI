from typing import List
from langchain_core.documents import Document
from langgraph.graph.message import MessagesState
from app.workflow.constants import Intent, Service
from pydantic import Field
from .resume import ResumeReview


class AgentState(MessagesState):
    intent: Intent = Field(description="The intent of the user")
    services: List[Service] = Field(description="The list of services to use")
    faq_docs: List[Document] = Field(description="The FAQ documents")
    course_docs: List[Document] = Field(description="The course documents")
    resume_review: ResumeReview = Field(description="The resume review")
    consultant_docs: List[Document] = Field(description="The consultant documents")
