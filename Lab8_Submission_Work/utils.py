from __future__ import annotations

from typing import List
import requests
import os

import json
import re



# 🔹 Base class (interface)
class BaseEncoder:
    def encode(self, texts: List[str]) -> np.ndarray:
        raise NotImplementedError


# 🔹 SBERT Encoder
class SBERTEncoder(BaseEncoder):
    def __init__(self, model_name="sentence-transformers/all-MiniLM-L6-v2"):
        try:
            from sentence_transformers import SentenceTransformer
        except ImportError as exc:
            raise ImportError("sentence-transformers is required for SBERTEncoder") from exc

        self.model = SentenceTransformer(model_name)

    def encode(self, texts: List[str]) -> np.ndarray:
        return self.model.encode(
            texts,
            convert_to_numpy=True,
            normalize_embeddings=True
        )

class BGEEncoder(BaseEncoder):
    def __init__(self, model_name="BAAI/bge-base-en-v1.5"):
        try:
            from sentence_transformers import SentenceTransformer
        except ImportError as exc:
            raise ImportError("sentence-transformers is required for BGEEncoder") from exc

        self.model = SentenceTransformer(model_name)

    def encode(self, texts, is_query=False):
        if isinstance(texts, str):
            texts = [texts]

        # 🔥 CRITICAL: BGE requires prefixes
        if is_query:
            texts = ["query: " + t for t in texts]
        else:
            texts = ["passage: " + t for t in texts]

        embeddings = self.model.encode(
            texts,
            convert_to_tensor=True,
            normalize_embeddings=True
        )

        return embeddings.cpu()
    
# 🔹 Contriever Encoder
class ContrieverEncoder(BaseEncoder):
    def __init__(self, model_name="facebook/contriever"):
        try:
            import torch
            from transformers import AutoTokenizer, AutoModel
        except ImportError as exc:
            raise ImportError("torch and transformers are required for ContrieverEncoder") from exc

        self.torch = torch
        self.tokenizer = AutoTokenizer.from_pretrained(model_name)
        self.model = AutoModel.from_pretrained(model_name)
        self.model.eval()

    def encode(self, texts: List[str]) -> np.ndarray:
        inputs = self.tokenizer(
            texts,
            padding=True,
            truncation=True,
            return_tensors="pt"
        )

        with self.torch.no_grad():
            outputs = self.model(**inputs)

        embeddings = outputs.last_hidden_state.mean(dim=1)
        embeddings = embeddings / torch.norm(embeddings, dim=1, keepdim=True)

        return embeddings.cpu().numpy()


# 🔹 (Optional) Factory function
def get_encoder(name: str):
    if name == "sbert":
        return SBERTEncoder()
    elif name == "bge":
        return BGEEncoder()
    elif name == "contriever":
        return ContrieverEncoder()
    else:
        raise ValueError(f"Unknown encoder: {name}")

# ================================
# 🔹 ENCODERS
# ================================

class BaseLLM:
    def generate(self, prompt: str) -> str:
        raise NotImplementedError


# 🔹 Ollama
class OllamaLLM(BaseLLM):
    def __init__(self, model_name="qwen2.5:0.5b-instruct", base_url="http://localhost:11434"):
        self.model_name = model_name
        self.base_url = base_url

    def generate(self,prompt: str,max_new_tokens=32,temperature=0.0) -> str:

        url = f"{self.base_url}/api/generate"

        payload = {

            "model": self.model_name,

            "prompt": prompt,

            "stream": False,

            "options": {

                "temperature": temperature,

                "num_predict": max_new_tokens,

                "top_p": 0.9
            }
        }

        try:

            response = requests.post(

                url,

                json=payload,

                timeout=300
            )

            if response.status_code != 200:

                print(
                    "\nOllama error:\n",
                    response.text
                )

                return ""

            result = response.json()

            return (
                result
                .get("response", "")
                .strip()
            )

        except Exception as e:

            print(
                "\nOllama connection error:\n",
                e
            )

            return ""


# 🔹 Groq
class GroqLLM(BaseLLM):

    def __init__(
        self,
        model_name="llama-3.3-70b-versatile"
    ):

        try:
            from groq import Groq

        except ImportError:

            raise ImportError(
                "groq is not installed "
                "in the active Python environment"
            )

        try:
            from dotenv import load_dotenv

            load_dotenv()

        except ImportError:

            print(
                "dotenv not installed, "
                "skipping .env loading"
            )

        api_key = os.getenv(
            "GROQ_API_KEY"
        )

        if not api_key:

            raise ValueError(
                "GROQ_API_KEY not set"
            )

        self.client = Groq(
            api_key=api_key
        )

        self.model_name = model_name

    def generate(
        self,
        prompt: str,
        max_new_tokens=256,
        temperature=0.01
    ) -> str:

        response = self.client.chat.completions.create(

            model=self.model_name,

            messages=[
                {
                    "role": "user",
                    "content": prompt
                }
            ],

            temperature=temperature,

            max_tokens=max_new_tokens
        )

        return (
            response
            .choices[0]
            .message
            .content
            .strip()
        )

# 🔹 FastAPI (Remote GPU LLM)
class FastAPILLM(BaseLLM):
    def __init__(self, base_url="http://localhost:8000"):
        self.base_url = base_url

    def generate(self, prompt: str, max_new_tokens=256, temperature=0.01) -> str:
        url = f"{self.base_url}/generate"

        payload = {
            "prompt": prompt,
            "max_new_tokens": max_new_tokens,
            "temperature": temperature
        }

        try:
            response = requests.post(url, json=payload, timeout=60)

            if response.status_code != 200:
                print("FastAPI error:", response.text)
                return ""

            result = response.json()
            return result.get("response", "").strip()

        except Exception as e:
            print("FastAPI connection error:", e)
            return ""

# ================================
# 🔹 PROMPT BUILDER
# ================================
class BasePromptBuilder:
    def build(self, query: str, tools: list) -> str:
        raise NotImplementedError


class DefaultPromptBuilder(BasePromptBuilder):
    def build(self, query: str, tools: list) -> str:

        # 🔹 Build tool descriptions (paper format)
        tool_str = "\n".join([
            f"tool_name: {t['tool_name']}, tool_description: {t['tool_description']} -> task [{t['tool_name']}]"
            for t in tools
        ])

        # 🔹 Build tool names list
        tool_names = ", ".join([t["tool_name"] for t in tools])

        return f"""Your task is to choose the most suitable tool to solve the user's question: {query}

                # Selected tools
                {tool_str}

                # Please note that
                1. Choose exactly one tool to answer the question.
                2. The chosen tool must be one of:
                {tool_names}.
                3. Select the tool whose description BEST matches the user's query.
                3. Only output the name of the selected tool in a parsable JSON format. For example: {{"select_tool": "tool_name"}}
                4. Do not output anything else.
                """.strip()

# ================================
# 🔹 OUTPUT PARSER
# ================================
class BaseParser:
    def parse(self, output: str) -> str:
        raise NotImplementedError


class JSONParser(BaseParser):

    def _extract_json(self, text: str):
        """
        Robust JSON extraction:
        - removes markdown/code fences
        - removes assistant prefixes
        - finds balanced JSON object
        - safely parses JSON
        """

        if not text:
            return None

        # -----------------------------------------
        # Cleanup common LLM formatting junk
        # -----------------------------------------

        text = text.strip()

        text = text.replace("```json", "")
        text = text.replace("```", "")

        text = text.replace("assistant", "")
        text = text.replace("Here is my response:", "")
        text = text.replace("Here is the response:", "")

        text = text.strip()

        # -----------------------------------------
        # Find first balanced JSON object
        # -----------------------------------------

        start = text.find("{")

        if start == -1:
            return None

        brace_count = 0
        end = None

        for i in range(start, len(text)):

            if text[i] == "{":
                brace_count += 1

            elif text[i] == "}":
                brace_count -= 1

                if brace_count == 0:
                    end = i + 1
                    break

        if end is None:
            return None

        json_text = text[start:end]

        # -----------------------------------------
        # Remove comments
        # -----------------------------------------

        json_text = re.sub(
            r"#.*",
            "",
            json_text
        )

        # -----------------------------------------
        # Attempt parse
        # -----------------------------------------

        try:
            return json.loads(json_text)

        except Exception:
            return None

    # =================================================
    # Main parser entry
    # =================================================

    def parse(self, output: str) -> str:

        parsed = self._extract_json(output)

        if parsed is None:
            return None

        # -----------------------------------------
        # Extract tool name
        # -----------------------------------------

        tool = parsed.get(
            "select_tool",
            ""
        )

        if not isinstance(tool, str):
            return None

        tool = tool.strip()

        # -----------------------------------------
        # Reject invalid outputs
        # -----------------------------------------

        invalid = {
            "",
            "none",
            "null",
            "tool_name"
        }

        if tool.lower() in invalid:
            return None

        return tool


# ================================
# 🔹 FACTORY FUNCTIONS
# ================================
def get_llm(provider="ollama"):
    if provider == "ollama":
        return OllamaLLM()
    elif provider == "groq":
        return GroqLLM()
    elif provider == "fastapi":
        return FastAPILLM()
    else:
        raise ValueError(f"Unknown provider: {provider}")


def get_prompt_builder(name="default"):
    if name == "default":
        return DefaultPromptBuilder()
    else:
        raise ValueError(f"Unknown prompt builder: {name}")


def get_parser(name="json"):
    if name == "json":
        return JSONParser()
    else:
        raise ValueError(f"Unknown parser: {name}")
