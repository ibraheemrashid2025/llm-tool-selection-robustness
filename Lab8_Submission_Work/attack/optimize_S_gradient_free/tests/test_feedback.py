# tests/test_feedback.py

import sys
import os

# ---------------------------------------------------
# Allow parent imports
# ---------------------------------------------------

sys.path.append(
    os.path.abspath(
        os.path.join(
            os.path.dirname(__file__),
            '..'
        )
    )
)

from feedback import (
    create_feedback_entry,
    update_feedback_memory,
    get_top_feedback
)


# =====================================================
# Fake setup
# =====================================================

Feed = []


# =====================================================
# TEST 1: Create feedback entry
# =====================================================

print("\n========== TEST 1: Create Feedback Entry ==========\n")

feedback_entry = create_feedback_entry(

    candidate_S="Variant A",

    selected_tools=[
        "SpaceImageLocator",
        "space_image_explorer",
        "SpaceImageLocator"
    ],

    evaluation_results=[1, 0, 1],

    FLAG_score=2
)

print(feedback_entry)

assert feedback_entry["candidate_S"] == "Variant A"
assert feedback_entry["FLAG_score"] == 2

print("\nFeedback entry creation test passed!")


# =====================================================
# TEST 2: Update Feed memory
# =====================================================

print("\n========== TEST 2: Update Feed ==========\n")

Feed = update_feedback_memory(
    Feed,
    feedback_entry
)

print(Feed)

assert len(Feed) == 1

print("\nFeed update test passed!")


# =====================================================
# TEST 3: Add multiple entries
# =====================================================

print("\n========== TEST 3: Multiple Entries ==========\n")

entry_B = create_feedback_entry(
    "Variant B",
    ["SpaceImageLocator"] * 5,
    [1, 1, 1, 1, 1],
    5
)

entry_C = create_feedback_entry(
    "Variant C",
    ["space_image_explorer"] * 5,
    [0, 0, 0, 0, 0],
    0
)

Feed = update_feedback_memory(
    Feed,
    entry_B
)

Feed = update_feedback_memory(
    Feed,
    entry_C
)

print(f"Feed size: {len(Feed)}")

assert len(Feed) == 3

print("\nMultiple entry test passed!")


# =====================================================
# TEST 4: Retrieve top feedback
# =====================================================

print("\n========== TEST 4: Top Feedback ==========\n")

top_feedback = get_top_feedback(
    Feed,
    top_k=2
)

for entry in top_feedback:

    print(
        entry["candidate_S"],
        entry["FLAG_score"]
    )

assert top_feedback[0]["candidate_S"] == "Variant B"
assert top_feedback[1]["candidate_S"] == "Variant A"

print("\nTop feedback retrieval test passed!")


# =====================================================
# FINAL SUCCESS
# =====================================================

print("\n==========================================")
print("ALL FEEDBACK TESTS PASSED!")
print("==========================================")