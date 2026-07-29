from langmem.short_term import SummarizationNode

from app.workflow.utils import get_llm_client

summarization_node = SummarizationNode(
    model=get_llm_client(),
    # token_counter=get_llm_client().get_num_tokens_from_messages,
    max_tokens=256,
    max_tokens_before_summary=4096,
    max_summary_tokens=128,
)
