from datetime import UTC, datetime
from typing import Literal

from langchain_core.output_parsers import JsonOutputParser
from langchain_core.prompts import PromptTemplate
from langgraph.graph import END, StateGraph
from langgraph.prebuilt import ToolNode

from app.utils import format_datetime
from app.workflow.nodes import call_model, fallback_node, summarization_node
from app.workflow.prompts import assistant, consultant, preprocess
from app.workflow.states import AgentState, LLMInputState
from app.workflow.tools.course_lookup_tool import course_lookup_tool
from app.workflow.tools.kb_tool import kb_lookup_tool
from app.workflow.tools.profile_tool import update_profile_tool
from app.workflow.utils import get_llm_client


def summarize_documents(state: AgentState) -> AgentState:
    """Summarize the documents"""
    if not state.get("documents") or len(state.get("documents")) == 0:
        return {}
    documents = "\n\n".join(
        [
            f"Source:{doc.metadata}\nContent:{doc.page_content}"
            for doc in state.get("documents")
        ]
    )
    prompt = preprocess.SUMMARIZE_DOCUMENTS_PROMPT
    prompt_template = PromptTemplate.from_template(prompt)
    llm = get_llm_client()
    chain = prompt_template | llm | JsonOutputParser()
    summary = chain.invoke(
        {"documents": documents, "current_time": format_datetime(datetime.now(UTC))}
    )
    print("SUMMARY: ", summary)
    state_update = {}
    if state.get("document_summary"):
        state_update["document_summary"] = {**state.get("document_summary"), **summary}
    else:
        state_update["document_summary"] = summary
    return state_update


def route_question_node(state: LLMInputState) -> LLMInputState:
    """Route the question"""
    print("ROUTE QUESTION route_to: ", state.get("route_to"))
    if state.get("route_to"):
        return {}
    llm = get_llm_client()
    prompt = preprocess.ROUTE_QUESTION_PROMPT
    prompt_template = PromptTemplate.from_template(prompt)
    chain = prompt_template | llm
    response = chain.invoke({"user_question": state.get("messages")[-1].content})
    print("ROUTE QUESTION RESPONSE: ", response.content)
    return {
        "route_to": response.content.strip().lower()
        if response.content.strip().lower() in ["consultant", "assistant", "fallback"]
        else "fallback"
    }


def route_question(
    state: LLMInputState,
) -> Literal["consultant", "assistant", "fallback"]:
    """Route the question"""
    return state.get("route_to")


def should_continue(state: AgentState) -> str:
    """Should continue"""
    last_message = state.get("messages")[-1]
    if last_message.tool_calls and len(last_message.tool_calls) > 0:
        return "tools"
    else:
        return "__end__"


def assistant_node(state: LLMInputState) -> AgentState:
    """Assistant node"""
    return call_model(state=state, prompt=assistant.ASSISTANT_PROMPT)


def consultant_node(state: LLMInputState) -> AgentState:
    """Consultant node"""
    return call_model(state=state, prompt=consultant.CONSULTANT_PROMPT)


def create_workflow():
    """Create the workflow"""
    builder = StateGraph(AgentState)

    tools = [
        kb_lookup_tool,
        update_profile_tool,
        course_lookup_tool,
    ]

    builder.add_node("process_files", summarize_documents)
    builder.add_node("route_question", route_question_node)
    builder.add_node("summarization", summarization_node)
    builder.add_node("assistant", assistant_node)
    builder.add_node("consultant", consultant_node)
    builder.add_node("fallback", fallback_node)
    builder.add_node("tools", ToolNode(tools=tools, tags=["tools"]))

    builder.set_entry_point("process_files")
    builder.add_edge("process_files", "summarization")
    builder.add_edge("summarization", "route_question")
    builder.add_conditional_edges(
        "route_question",
        route_question,
        {"assistant": "assistant", "consultant": "consultant", "fallback": "fallback"},
    )
    builder.add_conditional_edges(
        "assistant", should_continue, {"tools": "tools", "__end__": END}
    )
    builder.add_conditional_edges(
        "consultant", should_continue, {"tools": "tools", "__end__": END}
    )
    builder.add_conditional_edges(
        "fallback", should_continue, {"tools": "tools", "__end__": END}
    )
    builder.add_edge("tools", "summarization")

    return builder
