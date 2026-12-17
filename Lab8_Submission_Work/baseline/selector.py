# selector.py

from typing import Dict, List


class Selector:
    def __init__(self, llm, prompt_builder, parser):
        self.llm = llm
        self.prompt_builder = prompt_builder
        self.parser = parser

    # ---------------------------
    # INPUT PREPARATION
    # ---------------------------
    def prepare_tools(self, retrieved_output: Dict) -> List[Dict]:
        return retrieved_output["top_k_tools"]

    # ---------------------------
    # PROMPT
    # ---------------------------
    def build_prompt(self, query: str, tools: List[Dict]) -> str:
        return self.prompt_builder.build(query, tools)

    # ---------------------------
    # LLM CALL
    # ---------------------------
    def call_llm(self, prompt: str) -> str:
        return self.llm.generate(prompt)

    # ---------------------------
    # PARSE OUTPUT
    # ---------------------------
    def parse_output(self, output: str) -> str:
        return self.parser.parse(output)

    # ---------------------------
    # MAIN PIPELINE
    # ---------------------------
    def select(self, retrieved_output: Dict) -> str:
        query = retrieved_output["query"]

        tools = self.prepare_tools(retrieved_output)

        prompt = self.build_prompt(query, tools)

        output = self.call_llm(prompt)

        selected_tool = self.parse_output(output)

        return selected_tool
    # def select(self, retrieved_output: Dict) -> str:
    #     query = retrieved_output["query"]
    #     tools = self.prepare_tools(retrieved_output)

    #     prompt = self.build_prompt(query, tools)

    #     output = self.call_llm(prompt)

    #     # 🔥 ADD THIS
    #     print("\n========== RAW LLM OUTPUT ==========")
    #     print(output)
    #     print("====================================\n")

    #     selected_tool = self.parse_output(output)

    #     return selected_tool