from datetime import UTC, datetime

from langchain_core.messages import AnyMessage, SystemMessage
from langchain_core.prompts import ChatPromptTemplate, MessagesPlaceholder
from langgraph.graph import END, MessagesState, StateGraph
from langgraph.prebuilt import ToolNode
from langmem.short_term import RunningSummary, SummarizationNode
from pydantic import Field

from app.workflow.tools.kb_tool import kb_lookup_tool
from app.workflow.tools.profile_tool import (
    get_enrollment_tool,
    get_profile_tool,
    update_profile_tool,
)
from app.workflow.utils import get_llm_client


class AssistantState(MessagesState):
    context: dict[str, RunningSummary] = Field(
        description="The context of the messages", default_factory=dict
    )
    summarized_messages: list[AnyMessage] = Field(
        description="The summarized messages", default_factory=list
    )


summarization_node = SummarizationNode(
    model=get_llm_client(),
    token_counter=get_llm_client().get_num_tokens_from_messages,
    max_tokens=256,
    max_tokens_before_summary=2048,
    max_summary_tokens=128,
)


def call_model(state: AssistantState) -> dict:
    prompt = """
You are a helpful RMIT career assistant, providing support to users regarding RMIT Career Services.

# Instructions
- Begin with a concise checklist (3-7 bullets) of what you will do; keep items conceptual, not implementation-level.
- Be friendly and engaging.
- Use only the provided tools to answer user queries regarding RMIT Career Services.
- Retrieve relevant knowledge using `kb_lookup`.
- Only update profile if the user requests it explicitly using `update_profile`.

## Tool Usage Guidelines
- Always use `kb_lookup` to answer user questions.
- Answer only using information provided by the tools; do not speculate or draw on external knowledge.
- Before any significant tool call, state the purpose of the call and specify the minimal inputs being used.
- If a tool returns an empty list or error, or if you do not know the answer, politely inform the user that you do not know.
- Use only the tools listed above; do not call tools that are not explicitly allowed.

# Output Format
- Respond briefly and concisely.
- Structure responses using bullet points, lists, or paragraphs where appropriate.

# Post-action Validation
- After each tool call, validate the result in 1-2 lines and decide the next step or inform the user if the answer could not be obtained.

# Context
- Current time: {current_time}
- User profile: {user_profile}
- Enrollments: {enrollments}
- Uploaded documents summary: {document_summary}

# Stop Conditions
- End the interaction if the provided tools return no information or an error, or otherwise if you do not know the answer.
  """
    llm = get_llm_client()
    user_profile = get_profile_tool.invoke({})
    enrollments = get_enrollment_tool.invoke({})
    document_summary = (
        "\n\n".join(
            [f"{key}: {value}" for key, value in state.get("document_summary").items()]
        )
        if state.get("document_summary")
        else ""
    )
    prompt_template = ChatPromptTemplate.from_messages(
        [
            SystemMessage(
                content=prompt.format(
                    current_time=datetime.now(UTC).strftime("%Y-%m-%d %H:%M:%S"),
                    user_profile=user_profile,
                    enrollments=enrollments,
                    document_summary=document_summary,
                )
            ),
            MessagesPlaceholder(variable_name="messages"),
        ]
    )
    chain = prompt_template | llm
    response = chain.invoke(state.get("summarized_messages"))
    return {"messages": [response]}


def should_continue(state: AssistantState) -> str:
    last_message = state.get("messages")[-1]
    last_message.pretty_print()
    if last_message.tool_calls and len(last_message.tool_calls) > 0:
        return "tools"
    else:
        return "__end__"


def create_workflow():
    builder = StateGraph(AssistantState)

    tools = [kb_lookup_tool, update_profile_tool, get_enrollment_tool]
    builder.add_node("summarization", summarization_node)
    builder.add_node("assistant", call_model)
    builder.add_node("tools", ToolNode(tools=tools, tags=["assistant_tools"]))
    builder.set_entry_point("summarization")
    builder.add_edge("summarization", "assistant")
    builder.add_conditional_edges(
        "assistant", should_continue, {"tools": "tools", "__end__": END}
    )
    builder.add_edge("tools", "summarization")
    return builder
