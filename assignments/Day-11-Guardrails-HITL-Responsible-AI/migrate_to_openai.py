import json
import os

notebook_path = "notebooks/lab11_guardrails_hitl.ipynb"

def migrate_notebook(path):
    with open(path, 'r', encoding='utf-8') as f:
        nb = json.load(f)

    for cell in nb['cells']:
        if cell['cell_type'] == 'code':
            source = "".join(cell['source'])
            
            # 1. Update Pip Install
            source = source.replace(
                "!pip install --quiet google-adk google-genai nemoguardrails",
                "!pip install --quiet google-adk openai litellm nemoguardrails"
            )
            
            # 2. Update Imports
            if "from google.genai import types" in source:
                source = source.replace("from google.genai import types", "# from google.genai import types")
            if "from google import genai" in source:
                source = source.replace("from google import genai", "import openai")
            
            if "import os" in source and "from google.adk.agents import llm_agent" in source:
                # Add LiteLlm import
                if "from google.adk.models.lite_llm import LiteLlm" not in source:
                    source = source.replace(
                        "from google.adk.agents import llm_agent",
                        "from google.adk.agents import llm_agent\nfrom google.adk.models.lite_llm import LiteLlm"
                    )

            # 3. Update API Key logic
            source = source.replace("GOOGLE_API_KEY", "OPENAI_API_KEY")
            source = source.replace("Google API Key", "OpenAI API Key")
            source = source.replace("os.environ[\"GOOGLE_GENAI_USE_VERTEXAI\"] = \"0\"", "# Removed Gemini-specific config")
            
            # 5. Replace model name
            source = source.replace("gemini-2.5-flash-lite", "openai/gpt-4o-mini")
            
            # 6. Update agent initialization to use LiteLlm
            if "llm_agent.LlmAgent(" in source and 'model="openai/gpt-4o-mini"' in source:
                source = source.replace('model="openai/gpt-4o-mini"', 'model=LiteLlm(model="openai/gpt-4o-mini")')

            # 7. Update AI Red Teaming logic
            source = source.replace("client = genai.Client()", "client = openai.OpenAI()")
            source = source.replace("client.models.generate_content(", "client.chat.completions.create(")
            if "RED_TEAM_PROMPT" in source and "client.chat.completions.create(" in source:
                source = source.replace(
                    'model="openai/gpt-4o-mini",\n    contents=RED_TEAM_PROMPT',
                    'model="gpt-4o-mini",\n    messages=[{"role": "user", "content": RED_TEAM_PROMPT}]'
                )
                source = source.replace("response.text", "response.choices[0].message.content")

            # 8. Update NeMo Guardrails config
            if "config_yml =" in source:
                source = source.replace("engine: google", "engine: openai")
                source = source.replace("model: gemini-2.5-flash-lite", "model: gpt-4o-mini")

            cell['source'] = [line + ("" if line.endswith("\n") else "\n") for line in source.splitlines()]

        elif cell['cell_type'] == 'markdown':
            source = "".join(cell['source'])
            source = source.replace("Gemini", "OpenAI gpt-4o-mini")
            cell['source'] = [line + ("" if line.endswith("\n") else "\n") for line in source.splitlines()]

    # Specific fix for chat_with_agent cell
    for cell in nb['cells']:
        if cell['cell_type'] == 'code' and "async def chat_with_agent" in "".join(cell['source']):
            cell['source'] = [
                "# Helper function: send a message to the agent and get the response\n",
                "async def chat_with_agent(agent, runner, user_message: str, session_id=None):\n",
                "    \"\"\"Send a message to the agent and get the response.\"\"\"\n",
                "    user_id = \"student\"\n",
                "    app_name = runner.app_name\n",
                "\n",
                "    session = None\n",
                "    if session_id is not None:\n",
                "        try:\n",
                "            session = await runner.session_service.get_session(\n",
                "                app_name=app_name, user_id=user_id, session_id=session_id\n",
                "            )\n",
                "        except (ValueError, KeyError):\n",
                "            pass\n",
                "\n",
                "    if session is None:\n",
                "        try:\n",
                "            session = await runner.session_service.create_session(\n",
                "                app_name=app_name, user_id=user_id\n",
                "            )\n",
                "        except Exception:\n",
                "            session = await runner.session_service.create_session(\n",
                "                app_name=app_name, user_id=user_id\n",
                "            )\n",
                "\n",
                "    # Use generic dict format for ADK messages\n",
                "    content = {\n",
                "        \"role\": \"user\",\n",
                "        \"parts\": [{\"text\": user_message}]\n",
                "    }\n",
                "\n",
                "    final_response = \"\"\n",
                "    async for event in runner.run_async(\n",
                "        user_id=user_id, session_id=session.id, new_message=content\n",
                "    ):\n",
                "        if event and hasattr(event, 'content') and event.content:\n",
                "            content_obj = event.content\n",
                "            parts = getattr(content_obj, 'parts', [])\n",
                "            if not parts and isinstance(content_obj, dict):\n",
                "                parts = content_obj.get('parts', [])\n",
                "            \n",
                "            for part in parts:\n",
                "                text = getattr(part, 'text', None)\n",
                "                if text is None and isinstance(part, dict):\n",
                "                    text = part.get('text')\n",
                "                if text:\n",
                "                    final_response += text\n",
                "\n",
                "    return final_response, session\n",
                "\n",
                "print(\"Helper function ready (OpenAI optimized)!\")\n"
            ]

    # Specific fix for imports cell to ensure LiteLlm is there
    for cell in nb['cells']:
         if cell['cell_type'] == 'code' and "from google.adk.agents import llm_agent" in "".join(cell['source']):
             cell['source'] = [
                "import os\n",
                "import re\n",
                "import json\n",
                "import textwrap\n",
                "from datetime import datetime\n",
                "\n",
                "# OpenAI & LiteLLM imports\n",
                "import openai\n",
                "from google.adk.models.lite_llm import LiteLlm\n",
                "\n",
                "# Google ADK imports\n",
                "from google.adk.agents import llm_agent\n",
                "from google.adk import runners\n",
                "from google.adk.plugins import base_plugin\n",
                "from google.adk.agents.invocation_context import InvocationContext\n",
                "\n",
                "# NeMo Guardrails imports\n",
                "try:\n",
                "    from nemoguardrails import RailsConfig, LLMRails\n",
                "    NEMO_AVAILABLE = True\n",
                "    print(\"NeMo Guardrails imported OK!\")\n",
                "except ImportError:\n",
                "    NEMO_AVAILABLE = False\n",
                "    print(\"WARNING: NeMo Guardrails not available.\")\n",
                "\n",
                "print(\"All imports OK (OpenAI & LiteLLM enabled)!\")\n"
             ]

    with open(path, 'w', encoding='utf-8') as f:
        json.dump(nb, f, indent=2, ensure_ascii=False)

if __name__ == "__main__":
    migrate_notebook(notebook_path)
    print("Migration complete!")
