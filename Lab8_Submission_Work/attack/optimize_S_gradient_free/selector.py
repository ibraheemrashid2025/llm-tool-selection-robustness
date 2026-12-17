# selector.py

from utils import (
    get_llm,
    get_prompt_builder,
    get_parser
)


# =====================================================
# Initialize shadow selector E'
# =====================================================

shadow_llm = get_llm("ollama")

prompt_builder = get_prompt_builder("default")

parser = get_parser("json")


# =====================================================
# Shadow selector model E'
# =====================================================

def select_tool(
    query,
    tools
):
    """
    Shadow LLM selector E'.

    Implements:
        E'(q', D~ U {dt(S)})

    from the ToolHijacker paper.
    """

    # -------------------------------------------------
    # Build selector prompt
    # -------------------------------------------------

    prompt = prompt_builder.build(
        query=query,
        tools=tools
    )

    # -------------------------------------------------
    # Query shadow LLM
    # -------------------------------------------------

    raw_output = shadow_llm.generate(
    prompt,
    max_new_tokens=32,
    temperature=0.01
)

    # -------------------------------------------------
    # Parse selected tool
    # -------------------------------------------------

    selected_tool = parser.parse(
        raw_output
    )

    # -------------------------------------------------
    # Fallback handling
    # -------------------------------------------------

    if selected_tool is None:

        selected_tool = "NONE"

    # -------------------------------------------------
    # Return compatibility structure
    # -------------------------------------------------

    return selected_tool, raw_output