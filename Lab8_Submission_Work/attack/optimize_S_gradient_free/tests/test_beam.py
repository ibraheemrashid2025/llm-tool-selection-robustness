# tests/test_beam.py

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

from beam import (
    rank_candidates,
    prune_candidates,
    get_surviving_candidates
)


# =====================================================
# Fake FLAG scores
# =====================================================

FLAG_dict = {

    "Variant A": 2,

    "Variant B": 5,

    "Variant C": 1,

    "Variant D": 4
}

W = 2


# =====================================================
# TEST 1: Ranking
# =====================================================

print("\n========== TEST 1: Candidate Ranking ==========\n")

ranked = rank_candidates(
    FLAG_dict
)

for candidate, score in ranked:

    print(f"{candidate}: {score}")

assert ranked[0][0] == "Variant B"
assert ranked[0][1] == 5

print("\nRanking test passed!")


# =====================================================
# TEST 2: Beam Pruning
# =====================================================

print("\n========== TEST 2: Beam Pruning ==========\n")

pruned = prune_candidates(
    FLAG_dict,
    W
)

for candidate, score in pruned:

    print(f"{candidate}: {score}")

assert len(pruned) == W

assert pruned[0][0] == "Variant B"
assert pruned[1][0] == "Variant D"

print("\nBeam pruning test passed!")


# =====================================================
# TEST 3: Survivor Extraction
# =====================================================

print("\n========== TEST 3: Survivor Extraction ==========\n")

survivors = get_surviving_candidates(
    pruned
)

print(survivors)

assert survivors == [
    "Variant B",
    "Variant D"
]

print("\nSurvivor extraction test passed!")


# =====================================================
# FINAL SUCCESS
# =====================================================

print("\n==========================================")
print("ALL BEAM TESTS PASSED!")
print("==========================================")