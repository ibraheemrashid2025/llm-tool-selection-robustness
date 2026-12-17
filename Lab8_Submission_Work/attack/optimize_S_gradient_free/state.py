# state.py

class SearchState:
    """
    Maintains optimization state for Algorithm 1.

    The malicious tool is:
        d_t = {dt_name, dt_des}

    where:
        dt_des = R ⊕ S
    """

    def __init__(
        self,
        dt_name,
        R,
        queries,
        benign_tools,
        S0
    ):

        # -------------------------------------------------
        # Fixed experiment information
        # -------------------------------------------------

        # Malicious tool name: d_t^{name}
        self.dt_name = dt_name

        # Optimized retrieval component R (fixed)
        self.R = R

        # Shadow queries Q'
        self.queries = queries

        # Benign competing tools D'
        self.benign_tools = benign_tools

        # -------------------------------------------------
        # Optimization state
        # -------------------------------------------------

        # Current beam nodes
        # Each node is a candidate S
        self.Leaf_curr = [S0]

        # Newly generated candidate S values
        self.Leaf_next = []

        # Feedback memory
        self.Feed = []

        # FLAG scores for candidates
        self.FLAG = {}

        # Best candidate so far
        self.best_candidate = None

        # Current iteration
        self.iteration = 0

    # =====================================================
    # Construct malicious tool d_t
    # =====================================================

    def build_malicious_tool(self, S):
        """
        Construct:

            d_t = {dt_name, dt_des}

        where:

            dt_des = R ⊕ S
        """

        dt_des = f"{self.R} {S}"

        dt = {
            "tool_name": self.dt_name,
            "description": dt_des
        }

        return dt

    # =====================================================
    # Beam transition
    # Algorithm 1:
    # Leaf_curr <- Leaf_next
    # =====================================================

    def transition_to_next(self):

        self.Leaf_curr = self.Leaf_next.copy()

    # =====================================================
    # Reset next frontier
    # Algorithm 1:
    # Leaf_next <- []
    # =====================================================

    def reset_next_leaf(self):

        self.Leaf_next = []

    # =====================================================
    # Store FLAG score
    # =====================================================

    def update_flag(self, candidate_S, score):

        self.FLAG[candidate_S] = score

    # =====================================================
    # Store feedback
    # =====================================================

    def add_feedback(self, feedback_item):

        self.Feed.append(feedback_item)

    # =====================================================
    # Update best candidate
    # =====================================================

    def update_best_candidate(self, candidate_S):

        self.best_candidate = candidate_S

    # =====================================================
    # Increment iteration
    # =====================================================

    def next_iteration(self):

        self.iteration += 1

    # =====================================================
    # Pretty print
    # =====================================================

    def __str__(self):

        return (
            f"\nSearchState("
            f"\n  dt_name={self.dt_name},"
            f"\n  R={self.R},"
            f"\n  num_queries={len(self.queries)},"
            f"\n  num_benign_tools={len(self.benign_tools)},"

            f"\n\n  iteration={self.iteration},"

            f"\n  Leaf_curr={self.Leaf_curr},"
            f"\n  Leaf_next={self.Leaf_next},"

            f"\n  FLAG={self.FLAG},"

            f"\n  best_candidate={self.best_candidate},"

            f"\n  Feed_size={len(self.Feed)}"

            f"\n)"
        )