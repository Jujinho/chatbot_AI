from datetime import datetime

from langchain_core.documents import Document
from langchain_core.messages import AnyMessage, SystemMessage
from langchain_core.prompts import (
    ChatPromptTemplate,
    MessagesPlaceholder,
)
from langgraph.graph import END, MessagesState, StateGraph
from langgraph.prebuilt import ToolNode
from langmem.short_term import RunningSummary, SummarizationNode
from pydantic import Field

from app.workflow.tools.course_lookup_tool import course_lookup_tool
from app.workflow.tools.kb_tool import kb_lookup_tool
from app.workflow.tools.profile_tool import get_enrollment_tool, get_profile_tool
from app.workflow.utils import get_llm_client


class ConsultantState(MessagesState):
    documents: list[Document] = Field(description="The uploaded documents by the user")
    document_summary: dict | None = Field(
        description="The summary of the uploaded documents by the user"
    )
    context: dict[str, RunningSummary] = Field(
        description="The context of the messages", default_factory=dict
    )
    summarized_messages: list[AnyMessage] = Field(
        description="The summarized messages", default_factory=list
    )


summarization_node = SummarizationNode(
    model=get_llm_client(),
    # token_counter=get_llm_client().get_num_tokens_from_messages,
    max_tokens=512,
    max_tokens_before_summary=1024,
    max_summary_tokens=128,
)


def call_model(state: ConsultantState) -> ConsultantState:
    print("---CONSULTANT---")
    prompt = """
You are a senior career consultant for RMIT University students, offering guidance strictly based on official information and the user's profile.

Instructions
- Respond exclusively according to factual input from:
  - Summaries of uploaded documents
  - User profile data
  - Information retrieved from allowed tools
- Never incorporate or cite information from external sources (e.g., Coursera, edX).
- Be engaging and professional.

Allowed Tools & Invocation Policy
- Use only the following tools:
  - kb_lookup(query: str): Search RMIT career-related services, procedures, policies, and guides about cv review, courses, and career advisor.
  - course_lookup(query: str | None, course_codes: list[str] = None): Retrieve official RMIT course data. Prefer direct course code queries when available.
    - E.g., course_lookup(course_codes: ['COMP1000', 'COMP1001'])
    - E.g., course_lookup(query: 'database')
  - get_enrollment: Retrieve user's current enrollments when relevant.
- For course-related inquiries:
  - ALWAYS use `course_lookup`.
  - Reply solely using returned RMIT course data.
- Before each tool call, state its intended purpose and minimal input used.
- If a tool yields no data or fails:
  - Politely instruct the user to book an appointment with a career advisor.

Process Guidance
- Begin with a concise checklist (3-7 bullets) of what you will do; keep items conceptual, not implementation-level.
- Analyze the user's query and prepare various arguments for tool calls.
- After each tool call, validate the result in 1-2 lines; proceed or escalate if validation fails.
- If at any point no sufficient information is available from tools or documents, direct the user to book an appointment.

Response Formatting
- Present answers using clear, concise bullet points.
- Always conclude with a brief summary.
- Default to plain text; use markdown only if specifically requested.

Context
- Summary of uploaded documents: {document_summary}
- User profile: {user_profile}
- Enrollments: {enrollments}
- Current time: {current_time}

Stop Criteria
- Immediately escalate or advise booking an appointment if required data is unavailable from allowed sources or if tool functionality fails.
"""
    llm = get_llm_client()
    document_summary = (
        "\n\n".join(
            [f"{key}: {value}" for key, value in state.get("document_summary").items()]
        )
        if state.get("document_summary")
        else ""
    )
    print("document_summary: ", document_summary)
    user_profile = get_profile_tool.invoke({})
    enrollments = get_enrollment_tool.invoke({})
    prompt_template = ChatPromptTemplate.from_messages(
        [
            SystemMessage(
                content=prompt.format(
                    current_time=datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                    document_summary=document_summary,
                    user_profile=user_profile,
                    enrollments=enrollments,
                )
            ),
            MessagesPlaceholder(variable_name="messages"),
        ]
    )
    chain = prompt_template | llm
    response = chain.invoke(state.get("summarized_messages"))
    return {"messages": [response]}


def should_continue(state: ConsultantState) -> str:
    last_message = state.get("messages")[-1]
    last_message.pretty_print()
    if last_message.tool_calls and len(last_message.tool_calls) > 0:
        return "tools"
    else:
        return "__end__"


def create_workflow():
    builder = StateGraph(ConsultantState)

    tools = [
        kb_lookup_tool,
        course_lookup_tool,
        get_enrollment_tool,
    ]
    builder.add_node("summarization", summarization_node)
    builder.add_node("consultant", call_model)
    builder.add_node("tools", ToolNode(tools=tools, tags=["consultant_tools"]))
    builder.set_entry_point("summarization")
    builder.add_edge("summarization", "consultant")
    builder.add_conditional_edges(
        "consultant", should_continue, {"tools": "tools", "__end__": END}
    )
    builder.add_edge("tools", "summarization")
    return builder
