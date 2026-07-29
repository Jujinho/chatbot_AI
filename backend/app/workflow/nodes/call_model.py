from datetime import datetime

from langchain_core.messages import SystemMessage
from langchain_core.prompts import ChatPromptTemplate, MessagesPlaceholder

from app.workflow.states import LLMInputState
from app.workflow.tools.profile_tool import get_enrollment_tool, get_profile_tool
from app.workflow.utils import get_llm_client


def call_model(state: LLMInputState, prompt: str):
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
                    current_time=datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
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
