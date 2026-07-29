from app.workflow.graph import create_workflow
from app.workflow.states import AgentState
from app.workflow.utils import get_llm_client
from langchain_core.messages import HumanMessage
from app.core.db import get_checkpointer, get_store


def print_page_content(results):
    for result in results:
        print(result.page_content)
        print("-" * 100)


def test_workflow():
    with get_checkpointer() as checkpointer, get_store() as store:
        checkpointer.setup()
        store.setup()
        # ingest_faq("data/faq.pdf")
        # ingest_course("data/courses.csv")
        # ingest_consultant("data/consultant.pdf")
        # ingest_consultant("data/cv-interview.pdf")
        query = "Are my courses good for backend?"
        user_id = "user_123"
        # ingest_resume("data/resume.pdf", user_id)
        # namespace = (user_id, "profile")
        # profile = {
        #     "name": "John Doe",
        #     "email": "john.doe@example.com",
        #     "profile_summary": "I am a second year RMIT student in IT, want to be a Backend Developer",
        #     "preferences": ["Detailed explanations", "Code examples", "Step-by-step guidance"],
        #     "courses_taken": ["COSC2502", "COSC2501", "MATH1234"],
        # }
        # memory_id = str(uuid.uuid4())
        # store.put(namespace, memory_id,profile)

        graph = create_workflow().compile(checkpointer=checkpointer, store=store)
        config = {"configurable": {"thread_id": "1", "user_id": user_id}}
        input_messages = [HumanMessage(content=query)]
        initial_state = AgentState(messages=input_messages, intent=None, services=[])

        for chunk in graph.stream(
            input=initial_state, config=config, stream_mode="values"
        ):
            chunk["messages"][-1].pretty_print()
            print("intent: ", chunk.get("intent", None))
            print("services: ", chunk.get("services", None))
            recommended_courses = chunk.get("course_docs", [])
            print("length_recommended_courses: ", len(recommended_courses))
            print("length_faq_docs: ", len(chunk.get("faq_docs", [])))
            print("resume_review: ", chunk.get("resume_review", None))
            print("consultant_result_length: ", len(chunk.get("consultant_docs", [])))

        # for msg, metadata in graph.stream(
        #     input=initial_state, config=config, stream_mode="messages"
        # ):
        #     if msg.content and metadata["langgraph_node"] == NonService.GENERATE_RESPONSE:
        #         print(msg.content, end="|", flush=True)
        # print(msg)
        # print(metadata)


def test_llm():
    llm = get_llm_client()
    print(llm)
    messages = [
        (
            "system",
            "You are a helpful assistant that translates English to French. Translate the user sentence.",
        ),
        ("human", "I love programming."),
    ]
    ai_msg = llm.invoke(messages)
    print(ai_msg)


if __name__ == "__main__":
    test_workflow()
    # test_llm()
