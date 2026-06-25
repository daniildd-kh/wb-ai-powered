from langgraph.graph import END, START, StateGraph

from app.workflows.nodes import (
    classify_review,
    generate_reply_draft,
    load_review,
    retrieve_product_context,
    save_reply_draft,
    validate_reply,
)
from app.workflows.review_reply_state import ReviewReplyState


def build_review_reply_graph():
    graph = StateGraph(ReviewReplyState)

    graph.add_node("load_review", load_review)
    graph.add_node("classify_review", classify_review)
    graph.add_node("retrieve_product_context", retrieve_product_context)
    graph.add_node("generate_reply_draft", generate_reply_draft)
    graph.add_node("validate_reply", validate_reply)
    graph.add_node("save_reply_draft", save_reply_draft)

    graph.add_edge(START, "load_review")
    graph.add_edge("load_review", "classify_review")
    graph.add_edge("classify_review", "retrieve_product_context")
    graph.add_edge("retrieve_product_context", "generate_reply_draft")
    graph.add_edge("generate_reply_draft", "validate_reply")
    graph.add_edge("validate_reply", "save_reply_draft")
    graph.add_edge("save_reply_draft", END)

    return graph.compile()
