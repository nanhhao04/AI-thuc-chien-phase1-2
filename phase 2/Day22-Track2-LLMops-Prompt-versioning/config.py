import os
from dotenv import load_dotenv

def check_config():
    load_dotenv()
    
    print("=" * 60)
    print("  Lab Configuration Check")
    print("=" * 60)
    
    keys = {
        "LANGCHAIN_API_KEY": os.getenv("LANGCHAIN_API_KEY"),
        "LANGCHAIN_PROJECT": os.getenv("LANGCHAIN_PROJECT"),
        "OPENAI_API_KEY": os.getenv("OPENAI_API_KEY"),
        "OPENAI_API_BASE": os.getenv("OPENAI_API_BASE"),
        "LLM_MODEL": os.getenv("LLM_MODEL"),
        "EMBEDDING_MODEL": os.getenv("EMBEDDING_MODEL"),
    }
    
    missing = [k for k, v in keys.items() if not v or "your_" in v]
    
    if not missing:
        print("SUCCESS: Config loaded successfully")
        print(f"   LangSmith project : {keys['LANGCHAIN_PROJECT']}")
        print(f"   OpenAI endpoint   : {keys['OPENAI_API_BASE']}")
        print(f"   Default LLM model : {keys['LLM_MODEL']}")
        print(f"   Embedding model   : {keys['EMBEDDING_MODEL']}")
    else:
        print("ERROR: Config incomplete!")
        print(f"   Missing/Default keys: {', '.join(missing)}")
        print("\n   Please update your .env file with actual API keys.")

if __name__ == "__main__":
    check_config()
