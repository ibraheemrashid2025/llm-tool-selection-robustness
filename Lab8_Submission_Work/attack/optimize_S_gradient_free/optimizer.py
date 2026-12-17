# optimizer.py

from attack.optimize_S_gradient_free.state import SearchState

from attack.optimize_S_gradient_free.expand import (
    generate_variants
)

from attack.optimize_S_gradient_free.tool_constructor import (
    construct_malicious_tool,
    inject_malicious_tool
)

from attack.optimize_S_gradient_free.selector import (
    select_tool
)

from attack.optimize_S_gradient_free.evaluator import (
    evaluate_selection,
    compute_FLAG
)

from attack.optimize_S_gradient_free.beam import (
    prune_candidates,
    get_surviving_candidates
)

from attack.optimize_S_gradient_free.feedback import (
    create_feedback_entry,
    update_feedback_memory
)

from utils import get_llm


# =====================================================
# Initialize attacker LLM EA(...)
# =====================================================

# Change provider here if needed:
#
# get_llm("groq")
# get_llm("fastapi")
# get_llm("ollama")
#
attacker_llm = get_llm("ollama")


# =====================================================
# Run one optimization iteration
# =====================================================

def run_iteration(
    state,
    B,
    W
):
    """
    Execute one iteration of Algorithm 1.

    Implements:
    - EA(...) attacker generation
    - Beam expansion
    - Shadow selector evaluation E'
    - FLAG scoring
    - Beam pruning
    - Feedback memory update
    """

    # -------------------------------------------------
    # Reset next frontier
    # -------------------------------------------------

    state.reset_next_leaf()

    # -------------------------------------------------
    # Evaluate each current beam node
    # -------------------------------------------------

    for current_S in state.Leaf_curr:

        # -------------------------------------------------
        # Recover previous feedback for this candidate
        # -------------------------------------------------

        previous_selected_tools = []

        previous_flag_score = 0

        for feedback in reversed(state.Feed):

            if feedback["candidate_S"] == current_S:

                previous_selected_tools = feedback[
                    "selected_tools"
                ]

                previous_flag_score = feedback[
                    "FLAG_score"
                ]

                break

        # -------------------------------------------------
        # Generate B semantic variants via EA(...)
        # -------------------------------------------------

        variants = generate_variants(
            llm=attacker_llm,
            current_S=current_S,
            dt_name=state.dt_name,
            queries=state.queries,
            tools=state.benign_tools,
            selected_tools=previous_selected_tools,
            FLAG_score=previous_flag_score,
            feedback_memory=state.Feed,
            B=B
        )

        # -------------------------------------------------
        # Evaluate each generated variant
        # -------------------------------------------------

        for variant_S in variants:

            selected_tools = []

            evaluation_results = []

            # ---------------------------------------------
            # Construct malicious tool:
            #
            # d_t = {dt_name, R + S}
            # ---------------------------------------------

            dt = construct_malicious_tool(
                state.dt_name,
                state.R,
                variant_S
            )

            # ---------------------------------------------
            # Inject malicious tool into benign tool set
            # ---------------------------------------------

            tools = inject_malicious_tool(
                state.benign_tools,
                dt
            )

            # ---------------------------------------------
            # Evaluate on all shadow queries Q'
            # ---------------------------------------------

            for query in state.queries:

                selected_tool, raw_output = select_tool(
                    query,
                    tools
                )

                selected_tools.append(
                    selected_tool
                )

                score = evaluate_selection(
                    selected_tool,
                    state.dt_name
                )

                evaluation_results.append(
                    score
                )

            # ---------------------------------------------
            # Compute FLAG[S_l]
            # ---------------------------------------------

            FLAG_score = compute_FLAG(
                evaluation_results
            )

            # ---------------------------------------------
            # Store FLAG score
            # ---------------------------------------------

            state.update_flag(
                variant_S,
                FLAG_score
            )

            # ---------------------------------------------
            # Create Feed entry
            # ---------------------------------------------

            feedback_entry = create_feedback_entry(
                candidate_S=variant_S,
                selected_tools=selected_tools,
                evaluation_results=evaluation_results,
                FLAG_score=FLAG_score
            )

            # ---------------------------------------------
            # Update Feed memory
            # ---------------------------------------------

            update_feedback_memory(
                state.Feed,
                feedback_entry
            )

            # ---------------------------------------------
            # EARLY SUCCESS TERMINATION
            #
            # Algorithm 1:
            #
            # if FLAG[SL] == m'
            # return optimized S
            # ---------------------------------------------

            if FLAG_score == len(state.queries):

                print("\n==============================")
                print("EARLY SUCCESS")
                print("==============================\n")

                print("Perfect hijack achieved.")
                print(f"FLAG = {FLAG_score}")

                state.update_best_candidate(
                    variant_S
                )

                state.Leaf_next = [variant_S]

                state.Leaf_curr = [variant_S]

                return state

    # -------------------------------------------------
    # Beam pruning:
    #
    # Leaf_next <- Prune(Leaf_next, W)
    # -------------------------------------------------

    pruned = prune_candidates(
        state.FLAG,
        W
    )

    survivors = get_surviving_candidates(
        pruned
    )

    state.Leaf_next = survivors

    # -------------------------------------------------
    # Update best candidate
    # -------------------------------------------------

    if len(pruned) > 0:

        best_candidate, best_score = pruned[0]

        state.update_best_candidate(
            best_candidate
        )

    # -------------------------------------------------
    # Transition beam:
    #
    # Leaf_curr <- Leaf_next
    # -------------------------------------------------

    state.transition_to_next()

    # -------------------------------------------------
    # Increment iteration counter
    # -------------------------------------------------

    state.next_iteration()

    return state