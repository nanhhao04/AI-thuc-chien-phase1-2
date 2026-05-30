import os
import sys
from dotenv import load_dotenv

# Thêm thư mục gốc vào sys.path để có thể import từ src
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
# Thêm thư mục core vào sys.path để các provider có thể import llm_provider
sys.path.append(os.path.join(os.path.dirname(os.path.abspath(__file__)), "core"))

from src.agent.agent import ReActAgent
from src.tool.tools import LAPTOP_TOOLS_CONFIG
from src.core.openai_provider import OpenAIProvider
from src.core.gemini_provider import GeminiProvider

def main():
    # Load biến môi trường từ file .env
    load_dotenv()
    
    provider_type = os.getenv("DEFAULT_PROVIDER", "openai").lower()
    model_name = os.getenv("MODEL_NAME")
    api_key = os.getenv("OPENAI_API_KEY") if provider_type == "openai" else os.getenv("GEMINI_API_KEY")

    print(f"--- Initializing {provider_type.upper()} Agent ---")
    
    # 1. Khởi tạo LLM Provider
    if provider_type == "openai":
        llm = OpenAIProvider(model_name=model_name or "gpt-4o", api_key=api_key)
    elif provider_type == "gemini":
        llm = GeminiProvider(model_name=model_name or "gemini-2.0-flash", api_key=api_key)
    else:
        print(f"Provider {provider_type} chưa được hỗ trợ trong script này.")
        return

    # 2. Khởi tạo ReAct Agent với danh sách tool đã định nghĩa
    agent = ReActAgent(llm=llm, tools=LAPTOP_TOOLS_CONFIG, max_steps=5)

    # 3. Chạy thử nghiệm chatbot
    print("\nChatbot đã sẵn sàng! Nhập 'exit' để thoát.")
    
    while True:
        user_input = input("\nUser: ")
        if user_input.lower() in ["exit", "quit", "thoát"]:
            break
            
        print("Assistant is thinking...")
        try:
            response = agent.run(user_input)
            print(f"\nFinal Answer: {response}")
        except Exception as e:
            print(f"Error: {e}")

if __name__ == "__main__":
    main()
