import json
import sys

# Đảm bảo terminal có thể in được tiếng Việt trên Windows
if sys.platform == "win32":
    sys.stdout.reconfigure(encoding='utf-8')

from template import WorkerAgent, SupervisorAgent, PipelineAgent, AgentMessage

# --- Mock LLM với logic mô phỏng RAG thực tế ---
def mock_llm(prompt: str) -> str:
    lp = prompt.lower()
    if "truy xuất" in lp or "retrieve" in lp:
        return "[DATA] Kết quả tìm kiếm: AI Agents đang thay đổi cách lập trình phần mềm trong năm 2024."
    elif "kiểm chứng" in lp or "validate" in lp:
        return "[CHECK] Xác minh: Thông tin chính xác. Nguồn tin cậy từ TechCrunch."
    elif "định dạng" in lp or "format" in lp:
        return "### BÁO CÁO CÔNG NGHỆ\n- Nội dung: AI Agents phát triển mạnh.\n- Trạng thái: Đã kiểm chứng."
    return "Phản hồi chung từ LLM cho: " + prompt[:30]

def print_separator(title):
    print(f"\n{'='*20} {title} {'='*20}")

if __name__ == "__main__":
    # 1. Khởi tạo 3 Agent chuyên biệt
    retriever = WorkerAgent("Retriever", "truy xuất tài liệu từ cơ sở dữ liệu ChromaDB", mock_llm)
    validator = WorkerAgent("Validator", "kiểm chứng sự thật và xác minh thông tin", mock_llm)
    formatter = WorkerAgent("Formatter", "định dạng văn bản và tối ưu hóa hiển thị", mock_llm)

    workers = [retriever, validator, formatter]

    # -----------------------------------------------------------------------
    # PHẦN 1: DEMO SUPERVISOR AGENT (ĐIỀU HƯỚNG LINH HOẠT)
    # -----------------------------------------------------------------------
    print_separator("SUPERVISOR MODE: DYNAMIC ROUTING")
    supervisor = SupervisorAgent(workers, mock_llm)
    
    task_input = "Hãy truy xuất thông tin về AI Agents"
    print(f"[*] User Request: {task_input}")
    
    result = supervisor.run(task_input)
    
    print("\n[!] Message Flow Details (Trace):")
    for idx, step in enumerate(result['trace']):
        print(f"\n--- Step {idx+1} ---")
        print(json.dumps(step, indent=4, ensure_ascii=False))
    
    print(f"\n[+] Final Result: {result['result']}")
    print(f"[#] Worker Stats: {supervisor.get_worker_stats()}")


    # -----------------------------------------------------------------------
    # PHẦN 2: DEMO PIPELINE AGENT (QUY TRÌNH TUẦN TỰ)
    # -----------------------------------------------------------------------
    print_separator("PIPELINE MODE: SEQUENTIAL FLOW")
    # Luồng: Tìm kiếm -> Kiểm chứng -> Định dạng
    pipeline = PipelineAgent([retriever, validator, formatter])
    
    print("[*] Starting sequential process: Retriever -> Validator -> Formatter")
    pipe_result = pipeline.run("Nghiên cứu AI 2024")
    
    print(f"\n[!] Total steps executed: {pipe_result['steps']}")
    
    print("\n[!] Data transformation through steps:")
    for idx, step in enumerate(pipe_result['trace']):
        owner = step['sender']
        output = step['context']['result']
        print(f" -> Step {idx+1} [{owner}]: {output}")

    print(f"\n[+] Final Pipeline Report:\n{pipe_result['result']}")

    # -----------------------------------------------------------------------
    # PHẦN 3: KIỂM TRA ĐỘ CHI TIẾT CỦA AGENT MESSAGE
    # -----------------------------------------------------------------------
    print_separator("DETAILED MESSAGE INSPECTION")
    sample_msg = AgentMessage(
        sender="System",
        receiver="Retriever",
        task="Tìm dữ liệu",
        context={"session_id": "DE-123", "priority": "high"}
    )
    print("AgentMessage structure (to_dict):")
    print(json.dumps(sample_msg.to_dict(), indent=4, ensure_ascii=False))
