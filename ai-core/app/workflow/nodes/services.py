from app.workflow.states import ResumeReview
from app.workflow.prompts.services import CV_REVIEW_PROMPT
from app.workflow.retrievers import (
    get_faq_retriever,
    get_resume_retriever,
    get_course_retriever,
    get_consultant_retriever,
)
from app.workflow.utils import get_llm_client
from langchain_core.prompts import PromptTemplate
from app.workflow.states import AgentState
from langchain_core.output_parsers import PydanticOutputParser
from langchain_core.runnables import RunnablePassthrough, RunnableConfig


def faq_node(state: AgentState) -> AgentState:
    """FAQ node"""
    print("--- FAQ NODE ---")
    prompt = state["messages"][-1].content
    faq_retriever = get_faq_retriever()
    docs = faq_retriever.invoke(prompt)
    return {"faq_docs": docs}


def course_to_career_node(state: AgentState) -> AgentState:
    """Course to career node"""
    print("--- COURSE TO CAREER NODE ---")
    user_message = state["messages"][-1].content
    course_retriever = get_course_retriever()
    courses = course_retriever.invoke(user_message)
    return {"course_docs": courses}


def cv_review_node(state: AgentState, config: RunnableConfig) -> AgentState:
    print("--- CV REVIEW NODE ---")
    user_message = state["messages"][-1].content
    user_id = config.get("configurable").get("user_id", None)
    resume_retriever = get_resume_retriever(user_id)
    prompt_template = PromptTemplate(
        template=CV_REVIEW_PROMPT,
        input_variables=["user_message", "cv_resume"],
    )
    llm = get_llm_client()
    chain = (
        {"user_message": RunnablePassthrough(), "cv_resume": resume_retriever}
        | prompt_template
        | llm
        | PydanticOutputParser(pydantic_object=ResumeReview)
    )
    resume_review = chain.invoke(user_message)
    return {"resume_review": resume_review}


def consultant_node(state: AgentState) -> AgentState:
    print("--- CONSULTANT NODE ---")
    user_message = state["messages"][-1].content
    consultant_retriever = get_consultant_retriever()
    docs = consultant_retriever.invoke(user_message)
    return {"consultant_docs": docs}
