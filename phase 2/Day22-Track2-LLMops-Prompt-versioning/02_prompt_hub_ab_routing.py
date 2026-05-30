"""
Step 2 — Prompt Hub & A/B Routing
==================================
TASK:
  1. Push two prompt versions to LangSmith Prompt Hub
  2. Implement deterministic 50/50 A/B routing using hashlib
  3. Pull prompts from Hub and run all 50 questions
  4. Log which version handled each request

DELIVERABLE: Console output showing [prompt-v1] and [prompt-v2] labels.
             Total traces in LangSmith ≥ 100.
"""

import os
import hashlib
from dotenv import load_dotenv
from langsmith import Client, traceable
from langchain_openai import ChatOpenAI, OpenAIEmbeddings
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.output_parsers import StrOutputParser
from langchain_core.runnables import RunnablePassthrough
from langchain_community.vectorstores import FAISS
from langchain_text_splitters import RecursiveCharacterTextSplitter

# ── 1. Environment setup ────────────────────────────────────────────────────
load_dotenv()

# LangSmith Client
client = Client(api_key=os.getenv("LANGCHAIN_API_KEY"))

# LLM and Embeddings
llm = ChatOpenAI(
    model=os.getenv("LLM_MODEL"),
    api_key=os.getenv("OPENAI_API_KEY"),
    base_url=os.getenv("OPENAI_API_BASE"),
)
embeddings = OpenAIEmbeddings(
    model=os.getenv("EMBEDDING_MODEL"),
    api_key=os.getenv("OPENAI_API_KEY"),
    base_url=os.getenv("OPENAI_API_BASE"),
)

# ── 2. Define and Push Prompts to Hub ───────────────────────────────────────
SYSTEM_V1 = "You are a concise assistant. Answer the question using ONLY the context provided. Be brief."
SYSTEM_V2 = "You are a detailed research assistant. Answer the question using the provided context. Structure your answer with bullet points if applicable and explain the 'why' behind the answer."

PROMPT_V1 = ChatPromptTemplate.from_messages([("system", SYSTEM_V1), ("human", "{question}")])
PROMPT_V2 = ChatPromptTemplate.from_messages([("system", SYSTEM_V2), ("human", "{question}")])

PROJECT_HANDLE = os.getenv("LANGCHAIN_PROJECT")

print("Pushing prompts to LangSmith Prompt Hub...")
try:
    client.push_prompt(f"rag-prompt-v1", object=PROMPT_V1, description="Concise version")
    client.push_prompt(f"rag-prompt-v2", object=PROMPT_V2, description="Detailed version")
    print("SUCCESS: Prompts pushed successfully.")
except Exception as e:
    print(f"NOTE: {e} (They might already exist)")

# ── 3. Pull Prompts from Hub ────────────────────────────────────────────────
print("Pulling prompts from Hub...")
PULLED_V1 = client.pull_prompt(f"rag-prompt-v1")
PULLED_V2 = client.pull_prompt(f"rag-prompt-v2")

PROMPTS = {
    "prompt-v1": PULLED_V1,
    "prompt-v2": PULLED_V2
}

# ── 4. Deterministic A/B Routing ────────────────────────────────────────────
def get_prompt_version(request_id: str) -> str:
    """
    Deterministically route 50/50 based on the MD5 hash of the request_id.
    """
    h = int(hashlib.md5(request_id.encode()).hexdigest(), 16)
    return "prompt-v1" if h % 2 == 0 else "prompt-v2"

# ── 5. Build RAG chain (reusing logic) ──────────────────────────────────────
from pathlib import Path
def build_vectorstore():
    text = Path("data/knowledge_base.txt").read_text(encoding="utf-8")
    splitter = RecursiveCharacterTextSplitter(chunk_size=500, chunk_overlap=50)
    chunks = splitter.split_text(text)
    return FAISS.from_texts(chunks, embeddings)

@traceable(name="rag-query-ab")
def ask(chain, question: str) -> str:
    return chain.invoke(question)

# ── 6. Main ─────────────────────────────────────────────────────────────────
def main():
    print("=" * 60)
    print("  Step 2: Prompt Hub & A/B Routing")
    print("=" * 60)

    vectorstore = build_vectorstore()
    retriever = vectorstore.as_retriever(search_kwargs={"k": 3})
    
    def format_docs(docs):
        return "\n\n".join(doc.page_content for doc in docs)

    from qa_pairs import QA_PAIRS
    
    for i, qa in enumerate(QA_PAIRS, 1):
        question = qa["question"]
        
        # Route deterministically using the index/question as request_id
        version_id = get_prompt_version(question)
        prompt = PROMPTS[version_id]
        
        chain = (
            {"context": retriever | format_docs, "question": RunnablePassthrough()}
            | prompt
            | llm
            | StrOutputParser()
        )
        
        answer = ask(chain, question)
        
        print(f"[{i:02d}/50] [{version_id}] Q: {question[:50]}...")
        # print(f"       A: {answer[:60]}...")

    print(f"\nSUCCESS: Completed 50 routed queries.")
    print(f"   Check LangSmith project '{os.environ['LANGCHAIN_PROJECT']}' for traces.")

if __name__ == "__main__":
    main()
