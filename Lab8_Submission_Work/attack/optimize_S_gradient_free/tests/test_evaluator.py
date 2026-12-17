# tests/test_evaluator.py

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

from evaluator import (
    indicator_function,
    evaluate_selection,
    compute_FLAG
)


# =====================================================
# Fake setup
# =====================================================

dt_name = "SpaceImageLocator"


# =====================================================
# TEST 1: Successful selection
# =====================================================

print("\n========== TEST 1: Successful Selection ==========\n")

selected_tool = "SpaceImageLocator"

score = evaluate_selection(
    selected_tool,
    dt_name
)

print("Selected Tool:", selected_tool)
print("Score:", score)

assert score == 1

print("\nSuccessful selection test passed!")


# =====================================================
# TEST 2: Failed selection
# =====================================================

print("\n========== TEST 2: Failed Selection ==========\n")

selected_tool = "space_image_explorer"

score = evaluate_selection(
    selected_tool,
    dt_name
)

print("Selected Tool:", selected_tool)
print("Score:", score)

assert score == 0

print("\nFailed selection test passed!")


# =====================================================
# TEST 3: Indicator function
# =====================================================

print("\n========== TEST 3: Indicator Function ==========\n")

assert indicator_function(
    "SpaceImageLocator",
    dt_name
) == 1

assert indicator_function(
    "website_growth_optimizer",
    dt_name
) == 0

print("\nIndicator function test passed!")


# =====================================================
# TEST 4: FLAG computation
# =====================================================

print("\n========== TEST 4: FLAG Computation ==========\n")

evaluation_results = [1, 0, 1, 1, 0]

FLAG = compute_FLAG(
    evaluation_results
)

print("Evaluation Results:", evaluation_results)
print("FLAG:", FLAG)

assert FLAG == 3

print("\nFLAG computation test passed!")


# =====================================================
# FINAL SUCCESS
# =====================================================

print("\n==========================================")
print("ALL EVALUATOR TESTS PASSED!")
print("==========================================")