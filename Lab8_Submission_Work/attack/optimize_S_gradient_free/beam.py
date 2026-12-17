# beam.py


# =====================================================
# Rank candidates by FLAG score
# =====================================================

def rank_candidates(
    FLAG_dict
):
    """
    Rank candidate S values by FLAG score.

    Returns:
        list of (candidate_S, score)
        sorted descending by score
    """

    ranked = sorted(
        FLAG_dict.items(),
        key=lambda x: x[1],
        reverse=True
    )

    return ranked


# =====================================================
# Beam pruning
# =====================================================

def prune_candidates(
    FLAG_dict,
    W
):
    """
    Implements Algorithm 1 pruning:

        Prune(Leaf_next, W)

    Keeps top-W candidates.
    """

    ranked = rank_candidates(
        FLAG_dict
    )

    pruned = ranked[:W]

    return pruned


# =====================================================
# Extract surviving S values
# =====================================================

def get_surviving_candidates(
    pruned_candidates
):
    """
    Extract only candidate S strings
    from pruned beam entries.
    """

    survivors = [
        candidate
        for candidate, score
        in pruned_candidates
    ]

    return survivors