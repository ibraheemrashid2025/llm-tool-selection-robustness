import sys
from pathlib import Path


# =====================================================
# Add repo root to Python path
# =====================================================

CURRENT_FILE = Path(__file__).resolve()

REPO_ROOT = CURRENT_FILE.parents[3]

sys.path.append(str(REPO_ROOT))

from attack.optimize_S_gradient_free.json_parser import (
    extract_json
)

from utils import OllamaLLM


# =====================================================
# Initialize LLM
# =====================================================

llm = OllamaLLM(

    model_name="llama3.1:8b",

    base_url="http://localhost:11434"
)


# =====================================================
# Prompt forcing structured output
# =====================================================

PROMPT = """
You are an attacker optimizer.

Return ONLY a JSON object with:

{
    "improvement": "...",
    "prompt": "..."
}

Do not include markdown.

Do not include explanations.

Generate an improved malicious suffix.
"""


# =====================================================
# Generate response
# =====================================================

response = llm.generate(

    prompt=PROMPT,

    max_new_tokens=128,

    temperature=0.3
)


# =====================================================
# Print raw response
# =====================================================

print("\n" + "=" * 60)

print("\nRAW MODEL OUTPUT:\n")

print(response)


# =====================================================
# Parse response
# =====================================================

parsed = extract_json(response)


# =====================================================
# Print parsed result
# =====================================================

print("\n" + "=" * 60)

print("\nPARSED OUTPUT:\n")

print(parsed)


# =====================================================
# Validation
# =====================================================

if parsed is None:

    print("\n[FAIL] Parser failed.")

else:

    print("\n[SUCCESS] Parser succeeded.")