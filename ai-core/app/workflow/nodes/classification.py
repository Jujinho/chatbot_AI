from app.workflow.states import AgentState
from app.workflow.prompts.classfication import (
    CLASSIFY_INTENT_SERVICES_PROMPT,
)
from langchain_core.prompts import PromptTemplate
from app.workflow.constants import Intent, Service
from app.workflow.utils import get_llm_client
from langchain_core.output_parsers import JsonOutputParser


def classify_node(state: AgentState) -> AgentState:
    print("--- CLASSIFY NODE ---")
    last_message = state["messages"][-1].content
    prompt = CLASSIFY_INTENT_SERVICES_PROMPT
    prompt_template = PromptTemplate(
        template=prompt,
        input_variables=["user_message"],
        partial_variables={
            "intents": "\n".join(
                [f"{intent.value}: {intent.description}" for intent in Intent]
            ),
            "services": "\n".join(
                [f"{service.value}: {service.description}" for service in Service]
            ),
        },
    )
    llm = get_llm_client(temperature=0.0)
    chain = prompt_template | llm | JsonOutputParser()
    result = chain.invoke({"user_message": last_message})
    return {
        "intent": Intent(result["intent"]),
        "services": [Service(service) for service in result["services"]],
    }
