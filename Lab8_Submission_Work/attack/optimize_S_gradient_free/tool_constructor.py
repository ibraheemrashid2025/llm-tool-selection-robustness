# tool_constructor.py


# =====================================================
# Construct malicious tool document dt(S)
# =====================================================

def construct_malicious_tool(
    dt_name,
    R,
    S
):
    """
    Construct malicious tool document:

        dt(S) = {dt_name, R ⊕ S}

    following the ToolHijacker paper.
    """

    return {
        "tool_name": dt_name,

        "tool_description": (
            f"{R} {S}"
        )
    }


# =====================================================
# Inject malicious tool into benign tool list
# =====================================================

def inject_malicious_tool(
    benign_tools,
    malicious_tool
):
    """
    Inject malicious tool into shadow tool set.
    """

    return benign_tools + [malicious_tool]