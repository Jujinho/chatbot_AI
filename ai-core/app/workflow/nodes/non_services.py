from app.workflow.constants import Intent, Service
from app.workflow.prompts.non_services import (
    CHITCHAT_PROMPT,
    GENERATE_RESPONSE_PROMPT,
    OFF_TOPIC_PROMPT,
    FALLBACK_PROMPT,
)
from app.workflow.states import AgentState
from langchain_core.messages import AIMessage, SystemMessage
from langchain_core.prompts import MessagesPlaceholder, ChatPromptTemplate
from app.workflow.utils import get_llm_client, get_trimmer
from langgraph.store.base import BaseStore
from langchain_core.runnables import RunnableConfig


def fallback_node(state: AgentState) -> AgentState:
    print("--- FALLBACK NODE ---")
    state["messages"] = [AIMessage(content=FALLBACK_PROMPT)]
    return state


def generate_response(
    state: AgentState, config: RunnableConfig, *, store: BaseStore
) -> AgentState:
    print("--- GENERATE RESPONSE NODE ---")
    user_intent = state.get("intent")
    user_id = config["configurable"].get("user_id")
    namespace = (str(user_id), "profile")
    query = str(state["messages"][-1].content)
    print("query: ", query)
    profiles = store.search(namespace, query=query)
    print("profiles: ", profiles)
    profile = profiles[-1].dict().get("value") if profiles else None
    print("profile: ", profile)
    if user_intent == Intent.CHITCHAT:
        prompt = CHITCHAT_PROMPT.format(profile=profile)
    elif user_intent == Intent.OFF_TOPIC:
        prompt = OFF_TOPIC_PROMPT
    else:
        prompt = GENERATE_RESPONSE_PROMPT.format(
            faq_docs="\n".join([doc.page_content for doc in state.get("faq_docs", [])]),
            recommended_courses="\n".join(
                doc.page_content for doc in state.get("course_docs", [])
            ),
            cv_review=state.get("resume_review", None),
            consultant_result="\n".join(
                [doc.page_content for doc in state.get("consultant_docs", [])]
            ),
            profile=profile,
        )

    llm = get_llm_client()
    trimmer = get_trimmer()
    prompt_template = ChatPromptTemplate.from_messages(
        [
            SystemMessage(content=prompt),
            MessagesPlaceholder(variable_name="messages"),
        ]
    )
    chain = trimmer | prompt_template | llm
    response = chain.invoke(state["messages"])
    state["messages"] = [response]
    return state


def merge_results_node(state: AgentState) -> AgentState:
    print("--- MERGE RESULTS NODE ---")
    has_faq_docs = bool(state.get("faq_docs"))
    services = state.get("services", [])

    # Track readiness for each service
    resume_review = state.get("resume_review", None)
    recommended_courses = state.get("course_docs", None)
    consultant_docs = state.get("consultant_docs", None)
    ready = [True] * len(services)
    for service in services:
        if service == Service.COURSE_TO_CAREER and not recommended_courses:
            ready[services.index(service)] = False
        elif service == Service.CV_REVIEW and not (resume_review):
            ready[services.index(service)] = False
        elif service == Service.CAREER_CONSULTANT and not consultant_docs:
            ready[services.index(service)] = False

    if not (has_faq_docs and all(ready)):
        print("Waiting for FAQ and all chosen services to complete...")
        return {}

    print("Merging results and continuing...")
    return state
