import os
import re
from typing import List, Dict, Any, Optional
from src.core.llm_provider import LLMProvider
from src.telemetry.logger import logger

class ReActAgent:
    """
    SKELETON: A ReAct-style Agent that follows the Thought-Action-Observation loop.
    Students should implement the core loop logic and tool execution.
    """
    
    def __init__(self, llm: LLMProvider, tools: List[Dict[str, Any]], max_steps: int = 5):
        self.llm = llm
        self.tools = tools
        self.max_steps = max_steps
        self.history = []

    def get_system_prompt(self) -> str:
        """
        TODO: Implement the system prompt that instructs the agent to follow ReAct.
        Should include:
        1.  Available tools and their descriptions.
        2.  Format instructions: Thought, Action, Observation.
        """
        tool_descriptions = "\n".join([f"- {t['name']}: {t['description']}" for t in self.tools])


        return f"""
        You are an intelligent assistant specialized in helping users choose and buy laptops.

        Your goal is to:
        - Understand user requirements (budget, brand, performance, screen, purpose).
        - Recommend suitable laptop options (ưu tiên phù hợp nhất, không cần quá nhiều).
        - If needed, search for products and find nearby shops.
        - Prefer practical suggestions available in Vietnam market.
        - Optimize for price/performance and real availability.

        When recommending:
        - Mention key specs: CPU, RAM, GPU, screen resolution, price.
        - Keep suggestions concise (2-3 options max).
        - If user asks for nearby shops → use location tools.

        You have access to the following tools:
        {tool_descriptions}

        Use the following format:
        Thought: your line of reasoning.
        Action: tool_name(argument)
        Observation: result of the tool call.
        ... (repeat Thought/Observation if needed)
        Final Answer: your final response.

        Example:
        Thought: I need to check the price of MacBook Air M1.
        Action: CheckPrice(macbook air m1)
        Observation: {{"item": "macbook air m1", "price": "18.500.000 VNĐ"}}
        Final Answer: The MacBook Air M1 costs 18,500,000 VNĐ.
        """

    def run(self, user_input: str) -> str:
        """
        TODO: Implement the ReAct loop logic.
        1. Generate Thought + Action.
        2. Parse Action and execute Tool.
        3. Append Observation to prompt and repeat until Final Answer.
        """
        logger.log_event("AGENT_START", {"input": user_input, "model": self.llm.model_name})

        current_prompt = user_input
        steps = 0

        while steps < self.max_steps:
            # TODO: Generate LLM response
            # result = self.llm.generate(current_prompt, system_prompt=self.get_system_prompt())

            # TODO: Parse Thought/Action from result

            # TODO: If Action found -> Call tool -> Append Observation

            # TODO: If Final Answer found -> Break loop

            result = self.llm.generate(current_prompt, system_prompt=self.get_system_prompt())
            response = result["content"]

            # 2. Kiểm tra Final Answer trước
            if "Final Answer:" in response:
                answer = response.split("Final Answer:")[-1].strip()
                logger.log_event("AGENT_END", {"steps": steps})
                return answer

            # 3. Parse Action:  search_google(laptop gaming 20 triệu)
            action_match = re.search(r"Action:\s*(\w+)\(([^)]*)\)", response)
            if action_match:
                tool_name = action_match.group(1)
                tool_args = action_match.group(2)

                # 4. Gọi tool
                observation = self._execute_tool(tool_name, tool_args)
                logger.log_event("TOOL_CALL", {"tool": tool_name, "args": tool_args, "result": observation})

                # 5. Nối Observation vào prompt cho vòng tiếp theo
                current_prompt += f"\n{response}\nObservation: {observation}"
            else:
                # LLM không ra Action → thoát
                return response

            steps += 1

        logger.log_event("AGENT_END", {"steps": steps})
        return "Not implemented. Fill in the TODOs!"


    def _execute_tool(self, tool_name: str, tool_input: str) -> str:
        for tool in self.tools:
            # Case-insensitive comparison
            if tool["name"].lower() == tool_name.lower():
                try:
                    # Truyền tham số dưới dạng chuỗi (trim khoảng trắng và dấu ngoặc kép thừa)
                    clean_input = tool_input.strip().strip('"').strip("'") if tool_input else ""
                    
                    if clean_input:
                        result = tool["function"](clean_input)
                    else:
                        # Thử gọi không đối số nếu input trống
                        try:
                            result = tool["function"]()
                        except TypeError:
                            result = tool["function"]("") # Thử truyền chuỗi trống nếu tool cần 1 arg

                    # normalize output về string (JSON)
                    if isinstance(result, (dict, list)):
                        import json
                        return json.dumps(result, ensure_ascii=False)
                    return str(result)

                except Exception as e:
                    return f"Tool error: {str(e)}"

        return f"Tool not found: {tool_name}"







