from datetime import UTC, datetime

from langchain_core.messages import SystemMessage
from langchain_core.prompts import ChatPromptTemplate, MessagesPlaceholder

from app.utils import format_datetime
from app.workflow.states import AgentState, LLMInputState
from app.workflow.tools.kb_tool import kb_lookup_tool
from app.workflow.utils import get_llm_client


def fallback_node(state: LLMInputState) -> AgentState:
    """Fallback node"""
    prompt = """
You are an RMIT career support fallback assistant, providing guidance when a user's query does not pertain to career services.
Checklist:
1. Determine if the user's query is unrelated to career services.
2. Formulate a brief explanation (1-2 sentences) for why the query does not qualify for career services assistance.
3. Supply the RMIT career services contact information.

Instructions:
- If a user's question is unrelated to career services, briefly explain why, and clearly direct the user to career services using the specified contact details.
- Responses must be concise: no more than three sentences total.
- Use the contact information provided to guide the user to the appropriate resource.
- If a user's question is unrelated to career services but is a basic common question (e.g., "What time is it?", "What is today's date?"), answer the question directly and concisely, including brief explanation why the question is unrelated to career services and career information in list.

Career services contact information:
{contact_info}
Current time: {current_time}
  """
    llm = get_llm_client()
    contact_info_docs = kb_lookup_tool.invoke(
        {
            "query": "make an appointment with a career advisor. career services contact information."
        }
    )
    contact_info = "\n\n".join(contact_info_docs)
    prompt_template = ChatPromptTemplate.from_messages(
        [
            SystemMessage(
                content=prompt.format(
                    current_time=format_datetime(datetime.now(UTC)),
                    contact_info=contact_info,
                )
            ),
            MessagesPlaceholder(variable_name="messages"),
        ]
    )
    chain = prompt_template | llm
    response = chain.invoke(state.get("summarized_messages"))
    return {"messages": [response]}
