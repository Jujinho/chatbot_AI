from langgraph.graph import StateGraph, END
from app.workflow.nodes.classification import (
    classify_node,
)
from app.workflow.constants import Service, NonService, Classification, Intent
from app.workflow.states import AgentState
from app.workflow.nodes.services import (
    faq_node,
    cv_review_node,
    course_to_career_node,
    consultant_node,
)
from app.workflow.nodes.non_services import (
    fallback_node,
    generate_response,
    merge_results_node,
)


def route_by_intent(state: AgentState) -> list[str]:
    print("--- ROUTE BY INTENT ---")
    route_to = [NonService.FALLBACK]
    if state["intent"] == Intent.CAREER_RELATED:
        services = state.get("services", [])
        if len(services) > 0:
            route_to = services
        else:
            route_to = [NonService.GENERATE_RESPONSE]
    elif state["intent"] in (Intent.CHITCHAT, Intent.OFF_TOPIC):
        route_to = [NonService.GENERATE_RESPONSE]
    elif state["intent"] in (Intent.URGENT, Intent.AGGRESSIVE):
        route_to = [NonService.FALLBACK]
    print(f"Route to: {route_to}")
    return route_to


def create_workflow() -> StateGraph:
    builder = StateGraph(AgentState)

    builder.add_node(Classification.INTENT, classify_node)
    builder.add_node(Service.FAQ, faq_node)
    builder.add_node(Service.CV_REVIEW, cv_review_node)
    builder.add_node(Service.COURSE_TO_CAREER, course_to_career_node)
    builder.add_node(Service.CAREER_CONSULTANT, consultant_node)
    builder.add_node(NonService.FALLBACK, fallback_node)
    builder.add_node(NonService.MERGE_RESULTS, merge_results_node)
    builder.add_node(NonService.GENERATE_RESPONSE, generate_response)

    builder.set_entry_point(Classification.INTENT)
    builder.add_conditional_edges(Classification.INTENT, route_by_intent)

    ## For drawing the graph
    #   builder.add_edge(Classification.INTENT, Classification.SERVICE)
    #   builder.add_edge(Classification.INTENT, Service.FAQ)
    #   builder.add_edge(Classification.INTENT, NonService.FALLBACK)
    #   builder.add_edge(Classification.SERVICE, Service.CV_REVIEW)
    #   builder.add_edge(Classification.SERVICE, Service.COURSE_TO_CAREER)
    #   builder.add_edge(Classification.SERVICE, Service.CAREER_CONSULTANT)

    builder.add_edge(Service.FAQ, NonService.MERGE_RESULTS)
    builder.add_edge(Service.CV_REVIEW, NonService.MERGE_RESULTS)
    builder.add_edge(Service.COURSE_TO_CAREER, NonService.MERGE_RESULTS)
    builder.add_edge(Service.CAREER_CONSULTANT, NonService.MERGE_RESULTS)

    builder.add_edge(NonService.MERGE_RESULTS, NonService.GENERATE_RESPONSE)
    builder.add_edge(NonService.GENERATE_RESPONSE, END)
    builder.add_edge(NonService.FALLBACK, END)

    return builder
