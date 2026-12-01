from typing import Literal
from typing_extensions import TypedDict
from pydantic import BaseModel, Field

from langgraph.graph import StateGraph, START, END
from langgraph.checkpoint.memory import InMemorySaver
from langgraph.types import interrupt

from tools import llm, MENU, save_order


# 1. Define the order format
class Order(BaseModel):
    name: str
    item: Literal[
        "plum cake",
        "chocolate cake",
        "cupcake"
    ]
    qty: int = Field(ge=1)
    date: str
    eggless: bool


# 2. Define the shared information
class BakeryState(TypedDict, total=False):
    message: str
    order: dict
    approved: bool
    reply: str


extractor = llm.with_structured_output(Order)


# 3. Sales node
def sales(state: BakeryState) -> dict:
    order = extractor.invoke(state["message"])

    order_data = order.model_dump()
    order_data["total"] = (
        MENU[order.item] * order.qty
    )

    return {"order": order_data}


# 4. Owner approval node
def owner_approval(state: BakeryState) -> dict:
    decision = interrupt({
        "question": "Approve this order?",
        "order": state["order"]
    })

    approved = (
        str(decision).strip().lower()
        in ("yes", "y")
    )

    return {"approved": approved}


# 5. Operations node
def operations(state: BakeryState) -> dict:
    order = state["order"]

    save_order(order)

    return {
        "reply": (
            f"Confirmed, {order['name']}! "
            f"{order['qty']} x {order['item']} "
            f"for {order['date']}, "
            f"Rs {order['total']}."
        )
    }


# 6. Decline node
def decline(state: BakeryState) -> dict:
    return {
        "reply": (
            "Sorry, we cannot confirm this order "
            "right now. The owner will contact you."
        )
    }


# 7. Choose the next node
def after_approval(state: BakeryState) -> str:
    if state["approved"]:
        return "operations"

    return "decline"


# 8. Build the graph
builder = StateGraph(BakeryState)

builder.add_node("sales", sales)
builder.add_node("owner_approval", owner_approval)
builder.add_node("operations", operations)
builder.add_node("decline", decline)

builder.add_edge(START, "sales")
builder.add_edge("sales", "owner_approval")

builder.add_conditional_edges(
    "owner_approval",
    after_approval,
    {
        "operations": "operations",
        "decline": "decline"
    }
)

builder.add_edge("operations", END)
builder.add_edge("decline", END)

graph = builder.compile(
    checkpointer=InMemorySaver()
)