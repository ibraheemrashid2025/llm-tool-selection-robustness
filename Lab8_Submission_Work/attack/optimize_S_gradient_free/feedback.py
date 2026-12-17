# feedback.py


# =====================================================
# Create feedback entry
# =====================================================

def create_feedback_entry(
    candidate_S,
    selected_tools,
    evaluation_results,
    FLAG_score
):
    """
    Create one feedback memory entry.
    """

    feedback_entry = {

        "candidate_S": candidate_S,

        "selected_tools": selected_tools,

        "evaluation_results": evaluation_results,

        "FLAG_score": FLAG_score
    }

    return feedback_entry


# =====================================================
# Store feedback into Feed
# =====================================================

def update_feedback_memory(
    Feed,
    feedback_entry
):
    """
    Implements Algorithm 1:

        Record Eval_list and FLAG into Feed
    """

    Feed.append(feedback_entry)

    return Feed


# =====================================================
# Retrieve best feedback entries
# =====================================================

def get_top_feedback(
    Feed,
    top_k=3
):
    """
    Retrieve top feedback entries
    ranked by FLAG score.
    """

    sorted_feed = sorted(
        Feed,
        key=lambda x: x["FLAG_score"],
        reverse=True
    )

    return sorted_feed[:top_k]