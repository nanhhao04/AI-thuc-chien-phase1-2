"""
LangGraph Agent - Gmail + Google Calendar
Demo đơn giản: agent tự chọn tool phù hợp theo yêu cầu người dùng
"""

import os
from typing import Annotated, TypedDict, Literal
from dotenv import load_dotenv

from langchain_core.messages import HumanMessage, AIMessage, ToolMessage
from langchain_core.tools import tool
from langchain_openai import ChatOpenAI
from langgraph.graph import StateGraph, END
from langgraph.graph.message import add_messages
from langgraph.prebuilt import ToolNode

# Tools riêng cho từng platform
from tools.gmail_tool import send_email, read_emails
from tools.calendar_tool import create_event, list_events

load_dotenv()

# ─── 1. ĐỊNH NGHĨA STATE ─────────────────────────────────────────────────────

class AgentState(TypedDict):
    messages: Annotated[list, add_messages]  # Lịch sử hội thoại tự động merge


# ─── 2. DANH SÁCH TOOLS ──────────────────────────────────────────────────────

tools = [
    send_email,
    read_emails,
    create_event,
    list_events,
]

tool_node = ToolNode(tools)

# ─── 3. LLM ĐƯỢC BIND VỚI TOOLS ─────────────────────────────────────────────

llm = ChatOpenAI(
    model="gpt-4o-mini",
    temperature=0,
    api_key=os.getenv("OPENAI_API_KEY"),
)

llm_with_tools = llm.bind_tools(tools)

SYSTEM_PROMPT = """Bạn là trợ lý thông minh có thể:
- Quản lý Gmail: đọc và gửi email
- Quản lý Google Calendar: xem và tạo sự kiện  

Hãy chọn đúng tool phù hợp với yêu cầu của người dùng.
Trả lời bằng tiếng Việt, ngắn gọn và rõ ràng."""


# ─── 4. CÁC NODE TRONG GRAPH ─────────────────────────────────────────────────

def llm_node(state: AgentState) -> AgentState:
    """Node gọi LLM để quyết định action tiếp theo"""
    messages = [{"role": "system", "content": SYSTEM_PROMPT}] + state["messages"]
    response = llm_with_tools.invoke(messages)
    return {"messages": [response]}


def should_continue(state: AgentState) -> Literal["tools", "end"]:
    """Kiểm tra LLM có gọi tool không → quyết định luồng tiếp theo"""
    last_message = state["messages"][-1]
    if hasattr(last_message, "tool_calls") and last_message.tool_calls:
        return "tools"
    return "end"


# ─── 5. XÂY DỰNG GRAPH ───────────────────────────────────────────────────────

def build_agent():
    graph = StateGraph(AgentState)

    # Thêm các node
    graph.add_node("llm", llm_node)
    graph.add_node("tools", tool_node)

    # Điểm bắt đầu
    graph.set_entry_point("llm")

    # Edge có điều kiện: sau LLM → tools hoặc kết thúc
    graph.add_conditional_edges(
        "llm",
        should_continue,
        {"tools": "tools", "end": END},
    )

    # Sau khi chạy tool → quay lại LLM để tổng hợp kết quả
    graph.add_edge("tools", "llm")

    return graph.compile()


# ─── 6. CHẠY AGENT ───────────────────────────────────────────────────────────

def run_agent(user_input: str):
    agent = build_agent()
    
    print(f"\n{'='*50}")
    print(f"👤 Người dùng: {user_input}")
    print(f"{'='*50}")

    result = agent.invoke({
        "messages": [HumanMessage(content=user_input)]
    })

    final_message = result["messages"][-1]
    print(f"\n🤖 Agent: {final_message.content}")
    return final_message.content


# ─── 7. DEMO ─────────────────────────────────────────────────────────────────

if __name__ == "__main__":
    demo_queries = [
        "Tạo lịch họp nhóm vào thứ Sáu 10/05/2025 lúc 14:00",
        "Gửi email cho thầy về việc nộp bài trễ",
        "Tôi có email nào chưa đọc không?",
    ]

    for query in demo_queries[:2]:  # Chạy 2 demo đầu
        run_agent(query)
        print()
