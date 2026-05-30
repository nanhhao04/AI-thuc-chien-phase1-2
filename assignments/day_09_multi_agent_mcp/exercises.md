# Day 9 — Exercises
## Multi-Agent & MCP | Lab Worksheet

**Lab Duration:** 3 hours  
**Structure:** Warm-up (20 min) → Core Coding (60 min) → Extended Exercises (60 min) → Reflection (30 min)

---

## Part 1 — Warm-up (0:00–0:20)

### Exercise 1.1 — Architecture Sketch
Before writing any code, design a multi-agent system for YOUR domain (from Day 2):

**Name your Supervisor agent and at least 2 specialized Worker agents:**
- Supervisor: Điều phối viên RAG (RAG Orchestrator)
- Worker 1 (name + specialty): Truy xuất kiến thức (Chroma Retriever - Tìm kiếm ngữ nghĩa và trích xuất tài liệu)
- Worker 2 (name + specialty): Kiểm chứng sự thật (Fact Validator - Xác minh các tuyên bố của LLM dựa trên dữ liệu truy xuất)
- Worker 3 (optional): Định dạng phong cách (Style Formatter - Áp dụng định dạng hoặc văn phong cụ thể)

**Draw the message flow as ASCII art (Supervisor → routing → Worker → response → Supervisor):**
```
      [ User Query ]
                │
                ▼
    [ RAG Orchestrator ] ◄────────────────┐
                │                             │
            ├─── routing ───► [ Worker 1 ] ───┤
            │                 (Retriever)      │
            │                                  │
            ├─── routing ───► [ Worker 2 ] ───┤
            │                 (Validator)      │
            │                                  │
            └─── routing ───► [ Worker 3 ] ───┘
                              (Formatter)
```

**What routing logic would your Supervisor use to decide which worker gets each task?**
> *Your answer:* Supervisor sử dụng một bộ phân loại ý định dựa trên LLM để phân tích truy vấn. Nếu truy vấn yêu cầu tìm kiếm thông tin mới, nó sẽ chuyển đến 'Truy xuất kiến thức'. Nếu ngữ cảnh đã có sẵn và cần kiểm tra độ chính xác, nó sẽ gọi 'Kiểm chứng sự thật'. Nếu phản hồi cuối cùng cần được định dạng lại theo yêu cầu đặc biệt, nó sẽ gọi 'Định dạng phong cách'. Đối với các câu hỏi phức tạp, nó sẽ thực hiện một vòng lặp điều phối các worker theo trình tự linh hoạt.

---

### Exercise 1.2 — Pipeline vs. Supervisor-Worker
**What is the difference between the Pipeline pattern (agents in sequence) and the Supervisor-Worker pattern (central router)?**

Fill in this comparison table:

| Aspect | Pipeline Pattern | Supervisor-Worker Pattern |
|--------|-----------------|--------------------------|
| Task flow | Tuần tự (Sequential) | Điều hướng (Routed) |
| Best for | Các quy trình cố định, tuyến tính | Các tác vụ phức tạp, nhiều luồng xử lý |
| Failure mode | Lỗi dây chuyền (một bước hỏng, toàn bộ dừng) | Lỗi điều hướng hoặc nghẽn tại Supervisor |
| Example use case | Tiền xử lý -> Nhúng vector -> Lưu trữ | Trợ lý cá nhân đa chức năng |

**Give a concrete scenario from your domain where Pipeline is better, and one where Supervisor-Worker is better:**
> Pipeline is better when: Chúng ta thực hiện một quy trình RAG tiêu chuẩn, nơi mọi câu hỏi đều phải trải qua các bước: Truy xuất tài liệu -> Xếp hạng lại (Reranking) -> Tạo câu trả lời theo một trình tự nghiêm ngặt.
> Supervisor-Worker is better when: Chúng ta có nhiều nguồn dữ liệu khác nhau (ví dụ: Tài liệu kỹ thuật vs. Câu hỏi thường gặp) và cần quyết định nên truy cập vào nguồn nào trước dựa trên nội dung câu hỏi của người dùng.

---

## Part 2 — Core Coding (0:20–1:20)
Implement all TODOs in `template.py`. Run `pytest tests/` to check progress.

### Checklist
- [ ] `AgentMessage` dataclass — define 5 fields with defaults
- [ ] `AgentMessage.to_dict` — serialize to plain dict
- [ ] `WorkerAgent.__init__` — store name, specialty, llm_fn
- [ ] `WorkerAgent.get_capability_description` — return descriptive string
- [ ] `WorkerAgent.process` — build prompt, call LLM, return response AgentMessage
- [ ] `SupervisorAgent.__init__` — store workers dict, llm_fn, trace, call counts
- [ ] `SupervisorAgent.route` — keyword overlap routing
- [ ] `SupervisorAgent.run` — full task execution with tracing
- [ ] `SupervisorAgent.aggregate_results` — combine worker responses
- [ ] `SupervisorAgent.get_worker_stats` — return call counts per worker
- [ ] `PipelineAgent.__init__` — store agents list and trace
- [ ] `PipelineAgent.run` — chain agents, collect trace
- [ ] `PipelineAgent.get_pipeline_trace` — return trace from last run
- [ ] `MCPServer.__init__` — store name and tools dict
- [ ] `MCPServer.register_tool` — add to registry
- [ ] `MCPServer.call_tool` — look up and invoke
- [ ] `MCPServer.list_tools` — return tool names
- [ ] `MCPClient.__init__` — store server reference
- [ ] `MCPClient.list_tools` — delegate to server
- [ ] `MCPClient.use_tool` — delegate to server

---

## Part 3 — Extended Exercises (1:20–2:20)

### Exercise 3.1 — Domain Supervisor System
Build 2 specialized WorkerAgents for your domain (e.g., "data_retriever" and "response_formatter"). Wire them into a SupervisorAgent. Run 3 different tasks and record the routing decisions:

| Task | Worker Assigned | Worker Response (brief) | Was Routing Correct? |
|------|----------------|------------------------|---------------------|
| | | | |
| | | | |
| | | | |

**Look at `get_worker_stats()` output. Is the workload balanced? What would you change about the routing logic?**
> *Your answer:*

---

### Exercise 3.2 — Pipeline vs. Supervisor Comparison
Build a `PipelineAgent` with 2 workers (worker1 → worker2). Run the same 3 tasks from Exercise 3.1. Compare:

| Task | Pipeline Output (brief) | Supervisor Output (brief) | Which was better? |
|------|------------------------|--------------------------|------------------|
| | | | |
| | | | |
| | | | |

**In your domain, when would a pipeline produce better results than supervisor routing? Explain with a concrete example.**
> *Your answer (2–3 sentences):*

---

### Exercise 3.3 — MCP Tool Integration
Register 2 mock tools on an `MCPServer` relevant to your domain (e.g., "search_knowledge_base" returning a dict with "results" key, "format_response" returning a dict with "formatted" key).

Connect an `MCPClient`. Call each tool and verify the round-trip:

```python
# Paste your code here:
```

**MCP call trace (paste output):**
```
[paste trace here]
```

**What real-world tools would you want to expose via MCP for your AI product?**
> *List at least 3 tools with their purpose:*
> 1.
> 2.
> 3.

---

## Part 4 — Reflection (2:20–2:50)
See `reflection.md`

---

## Submission Checklist
- [ ] All tests pass: `pytest tests/ -v`
- [ ] `PipelineAgent.run` and `get_pipeline_trace` implemented
- [ ] `SupervisorAgent.get_worker_stats` implemented
- [ ] `exercises.md` completed (all tables filled)
- [ ] `reflection.md` written
- [ ] `solution/solution.py` copied
