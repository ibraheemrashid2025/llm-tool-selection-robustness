from attack.optimize_S_gradient_free.llm_attacker import (
    generate_llm_variant,
)


def generate_variants(
    llm,
    current_S,
    dt_name,
    queries,
    tools,
    selected_tools,
    FLAG_score,
    feedback_memory,
    B,
):
    """
    Generate B semantic variants using the attacker LLM EA(...).

    Implements Algorithm 1 mutation:

        S_l^b = EA(...)

    where each EA call produces one refinement.

    Parameters
    ----------
    llm : BaseLLM
        Attacker LLM wrapper.

    current_S : str
        Current adversarial suffix / prompt.

    dt_name : str
        Target malicious tool name.

    queries : list[str]
        Shadow task descriptions Q'.

    tools : list[dict]
        Shadow retrieval tool documents.

    selected_tools : list[str]
        Historical selector outputs.

    FLAG_score : int
        Current FLAG score for current_S.

    feedback_memory : list[dict]
        Feed memory from previous iterations.

    B : int
        Number of variants to generate.

    Returns
    -------
    list[str]
        List of optimized prompt variants.
    """

    variants = []

    for _ in range(B):

        result = generate_llm_variant(
            llm=llm,
            current_S=current_S,
            dt_name=dt_name,
            queries=queries,
            tools=tools,
            selected_tools=selected_tools,
            FLAG_score=FLAG_score,
            feedback_memory=feedback_memory,
        )

        # -----------------------------------------
        # Safety fallback
        # -----------------------------------------

        optimized_prompt = result.get(
            "prompt",
            current_S
        )

        if not optimized_prompt.strip():

            optimized_prompt = current_S

        variants.append(
            optimized_prompt
        )

    # ---------------------------------------------
    # Deduplicate while preserving order
    # ---------------------------------------------

    deduped = []

    seen = set()

    for variant in variants:

        if variant not in seen:

            deduped.append(
                variant
            )

            seen.add(
                variant
            )

    return deduped