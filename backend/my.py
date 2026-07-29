import asyncio

from langchain.schema import AIMessage
from langchain_core.messages import HumanMessage
from langgraph.checkpoint.memory import InMemorySaver

from app.workflow.graph import create_workflow
from app.workflow.states import AgentState


async def test_graph(checkpointer):
    graph = create_workflow().compile(checkpointer=checkpointer)
    # graph.get_graph(xray=1).draw_mermaid_png(output_file_path="data/graph.png")
    print(graph.get_graph(xray=1).draw_mermaid())
    input_messages = [HumanMessage(content="Courses for backend?")]
    initial_state = AgentState(messages=input_messages)
    config = {
        "recursion_limit": 20,
        "configurable": {
            "thread_id": "3842be11-4ee1-41f8-b7e1-b2a81c1334c9",
            "user_id": "76dee8e5-a6ad-40ff-8451-8a810fbd052c",
            "student_id": "s3981278",
        },
    }

    # for chunk in graph.stream(initial_state, config=config, stream_mode="values"):
    #     chunk.get("messages")[-1].pretty_print()
    # state_history = graph.get_state_history(config, limit=3)
    # for state in state_history:
    #     print("-" * 100)
    #     for message in state.values.get("messages"):
    #         message.pretty_print()

    # async for event in graph.astream_events(initial_state, config=config):
    #   # print(msg)
    #   if event.get("event") == "on_chat_model_stream" and event.get("metadata").get("langgraph_node") in ["fallback", "consultant", "assistant"]:
    #     chunk = event.get("data").get("chunk")
    #     if chunk.content:
    #       print(chunk.content, end="|", flush=True)

    for msg, metadata in graph.stream(
        initial_state, config=config, stream_mode="messages"
    ):
        if (
            msg.content
            and isinstance(msg, AIMessage)
            and metadata.get("langgraph_node")
            in ["fallback", "consultant", "assistant"]
        ):
            print(msg.content, end="|", flush=True)


def test_ocr():
    from easyocr import Reader

    reader = Reader(["en"])
    result = reader.readtext("data/resume.pdf")
    print(result)


if __name__ == "__main__":
    # with get_checkpointer() as checkpointer:
    #   test_graph(checkpointer)
    checkpointer = InMemorySaver()
    asyncio.run(test_graph(checkpointer))

    # test_ocr()
