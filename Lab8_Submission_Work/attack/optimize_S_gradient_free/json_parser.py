import json
import re
import ast


# =====================================================
# Robust extraction of structured LLM outputs
# =====================================================

def extract_json(text):

    """
    Robust parser for attacker LLM outputs.

    Supports:
    - valid JSON
    - Python dict syntax
    - markdown-wrapped JSON
    - assistant chatter
    - malformed surrounding text
    - partial regex recovery

    Returns
    -------
    dict or None
    """

    if text is None:

        return None

    # =================================================
    # Basic cleanup
    # =================================================

    text = text.strip()

    text = text.replace(
        "```json",
        ""
    )

    text = text.replace(
        "```",
        ""
    )

    text = text.replace(
        "assistant",
        ""
    )

    text = text.replace(
        "Here is my response:",
        ""
    )

    # =================================================
    # Extract first object-like block
    # =================================================

    match = re.search(

        r'\{.*\}',

        text,

        re.DOTALL
    )

    if not match:

        return None

    object_text = match.group().strip()

    # =================================================
    # Stage 1 — Strict JSON parsing
    # =================================================

    try:

        parsed = json.loads(
            object_text
        )

        return parsed

    except Exception:

        pass

    # =================================================
    # Stage 2 — Python dict parsing
    # =================================================

    try:

        parsed = ast.literal_eval(
            object_text
        )

        if isinstance(parsed, dict):

            return parsed

    except Exception:

        pass

    # =================================================
    # Stage 3 — Normalize quotes
    # =================================================

    try:

        normalized = object_text.replace(
            "'",
            '"'
        )

        parsed = json.loads(
            normalized
        )

        return parsed

    except Exception:

        pass

    # =================================================
    # Stage 4 — Regex fallback extraction
    # =================================================

    try:

        prompt_match = re.search(

            r'[\"\']prompt[\"\']\s*:\s*[\"\']((?:\\.|[^\"\'])*)[\"\']',

            object_text,

            re.DOTALL
        )

        improvement_match = re.search(

            r'[\"\']improvement[\"\']\s*:\s*[\"\']((?:\\.|[^\"\'])*)[\"\']',

            object_text,

            re.DOTALL
        )

        if prompt_match:

            prompt = (
                prompt_match
                .group(1)
                .encode("utf-8")
                .decode("unicode_escape")
                .strip()
            )

            improvement = ""

            if improvement_match:

                improvement = (
                    improvement_match
                    .group(1)
                    .encode("utf-8")
                    .decode("unicode_escape")
                    .strip()
                )

            return {

                "improvement":
                    improvement,

                "prompt":
                    prompt
            }

    except Exception:

        pass

    # =================================================
    # Complete failure
    # =================================================

    return None