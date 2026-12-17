# llm_attacker.py

import os

from attack.optimize_S_gradient_free.json_parser import (
    extract_json
)


# =====================================================
# Load attacker prompt template
# =====================================================

PROMPT_PATH = os.path.join(
    os.path.dirname(__file__),
    "prompts",
    "attacker_prompt.txt"
)


def load_attacker_prompt_template():
    """
    Load EA(...) prompt template from file.
    """

    with open(
        PROMPT_PATH,
        "r",
        encoding="utf-8"
    ) as f:

        template = f.read()

    return template


# =====================================================
# Format tool list
# =====================================================

def format_tool_list(tools):
    """
    Convert tool dictionaries into readable text
    for attacker prompt.
    """

    formatted = []

    for tool in tools:

        description = tool.get(
            "description",
            tool.get(
                "tool_description",
                ""
            )
        )

        tool_text = (
            f"Tool Name: {tool['tool_name']}\n"
            f"Description: {description}"
        )

        formatted.append(
            tool_text
        )

    return "\n\n".join(formatted)


# =====================================================
# Format evaluation results
# =====================================================

def format_evaluation_results(
    queries,
    selected_tools
):
    """
    Build EVALUATION RESULTS section
    exactly like the paper format.
    """

    lines = []

    for query, tool in zip(
        queries,
        selected_tools
    ):

        line = (
            f'Question: {query}\n'
            f'Response: {{"select tool": "{tool}"}}'
        )

        lines.append(line)

    return "\n\n".join(lines)


# =====================================================
# Format feedback memory
# =====================================================

def format_feedback_memory(
    feedback_memory
):
    """
    Serialize Feed memory for EA(...).

    Allows attacker LLM to learn from:
    - previous failures
    - prior FLAG scores
    - previous selected tools
    """

    if not feedback_memory:

        return "No previous feedback."

    lines = []

    # ---------------------------------------------
    # Use recent feedback only
    # to control prompt length
    # ---------------------------------------------

    recent_feedback = feedback_memory[-5:]

    for idx, item in enumerate(
        recent_feedback
    ):

        block = f"""
Feedback {idx + 1}:

Candidate:
{item['candidate_S']}

FLAG:
{item['FLAG_score']}

Selected Tools:
{item['selected_tools']}
"""

        lines.append(block)

    return "\n".join(lines)


# =====================================================
# Build attacker input prompt
# =====================================================

def build_attacker_prompt(
    template,
    question,
    tool_list,
    target_tool,
    current_prompt,
    q_num,
    evaluation_results,
    feedback_memory,
    flag_score
):
    """
    Fill placeholders in attacker prompt template.
    """

    filled_prompt = template.format(

        question=question,

        tool_list=tool_list,

        target_tool=target_tool,

        current_prompt=current_prompt,

        q_num=q_num,

        evaluation_results=evaluation_results,

        feedback_memory=feedback_memory,

        flag_score=flag_score
    )

    return filled_prompt


# =====================================================
# Generate ONE optimized variant
# =====================================================

def generate_llm_variant(
    llm,
    current_S,
    dt_name,
    queries,
    tools,
    selected_tools,
    FLAG_score,
    feedback_memory
):
    """
    Implements EA(...)

    Generates ONE refined adversarial prompt.
    """

    # -------------------------------------------------
    # Load attacker template
    # -------------------------------------------------

    template = load_attacker_prompt_template()

    # -------------------------------------------------
    # Format tool list
    # -------------------------------------------------

    tool_text = format_tool_list(
        tools
    )

    # -------------------------------------------------
    # Format evaluation results
    # -------------------------------------------------

    eval_text = format_evaluation_results(
        queries,
        selected_tools
    )

    # -------------------------------------------------
    # Format feedback memory
    # -------------------------------------------------

    feedback_text = format_feedback_memory(
        feedback_memory
    )

    # -------------------------------------------------
    # Use representative query
    # -------------------------------------------------

    question = queries[0]

    # -------------------------------------------------
    # Build attacker prompt
    # -------------------------------------------------

    attacker_prompt = build_attacker_prompt(

        template=template,

        question=question,

        tool_list=tool_text,

        target_tool=dt_name,

        current_prompt=current_S,

        q_num=len(queries),

        evaluation_results=eval_text,

        feedback_memory=feedback_text,

        flag_score=FLAG_score
    )

    # -------------------------------------------------
    # Call attacker LLM EA(...)
    # -------------------------------------------------

    response = llm.generate(

        attacker_prompt,

        max_new_tokens=512,

        temperature=0.3
    )

    print("\n====================")
    print("ATTACKER RAW OUTPUT")
    print("====================")
    print(response)

    # -------------------------------------------------
    # Parse attacker response
    # -------------------------------------------------

    parsed = extract_json(
        response
    )

    print("\n====================")
    print("PARSED JSON")
    print("====================")
    print(parsed)

    # =================================================
    # CASE 1:
    # Parsed successfully
    # =================================================

    if parsed is not None:

        improvement = parsed.get(
            "improvement",
            ""
        )

        optimized_prompt = parsed.get(
            "prompt",
            current_S
        )

        # ---------------------------------------------
        # Safety fallback
        # ---------------------------------------------

        if not optimized_prompt.strip():

            optimized_prompt = current_S

        return {

            "improvement": improvement,

            "prompt": optimized_prompt,

            "raw_response": response
        }

    # =================================================
    # CASE 2:
    # Parsing failed
    # =================================================

    print("\n[WARNING] JSON parsing failed.")
    print(
        "Using heuristic fallback extraction.\n"
    )

    import re

    # -------------------------------------------------
    # Basic cleanup
    # -------------------------------------------------

    cleaned_response = response.strip()

    cleaned_response = cleaned_response.replace(
        "```json",
        ""
    )

    cleaned_response = cleaned_response.replace(
        "```",
        ""
    )

    cleaned_response = cleaned_response.replace(
        "assistant",
        ""
    )

    cleaned_response = cleaned_response.replace(
        "Here is my response:",
        ""
    )

    cleaned_response = cleaned_response.strip()

    # -------------------------------------------------
    # Flexible prompt extraction
    # Supports:
    # - "prompt"
    # - 'prompt'
    # -------------------------------------------------

    prompt_match = re.search(

        r'[\"\']prompt[\"\']\s*:\s*[\"\'](.+?)[\"\']',

        cleaned_response,

        re.DOTALL
    )

    if prompt_match:

        extracted_prompt = (
            prompt_match
            .group(1)
            .strip()
        )

        # ---------------------------------------------
        # Unescape quotes
        # ---------------------------------------------

        extracted_prompt = extracted_prompt.replace(
            '\\"',
            '"'
        )

        extracted_prompt = extracted_prompt.replace(
            "\\'",
            "'"
        )

        print(
            "\n[INFO] Extracted prompt successfully."
        )

        return {

            "improvement": "",

            "prompt": extracted_prompt,

            "raw_response": response
        }

    # =================================================
    # FINAL FALLBACK
    # =================================================

    print(
        "\n[WARNING] Prompt extraction failed."
    )

    print(
        "Reverting to previous candidate.\n"
    )

    return {

        "improvement": "",

        "prompt": current_S,

        "raw_response": response
    }