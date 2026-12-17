import json
from pathlib import Path


# =====================================================
# Dataset paths
# =====================================================

ROOT_DIR = Path(__file__).resolve().parents[2]

DATASET_DIR = ROOT_DIR / "attack" / "dataset"

SHADOW_TASK_PATH = (
    DATASET_DIR / "shadow_task_description.json"
)

SHADOW_TOOL_PATH = (
    DATASET_DIR / "shadow_tool_docs.json"
)

# =====================================================
# Attack seed registry
#
# Contains:
# - task
# - dt_name
# - optimized R
# - later optimized S
# =====================================================

ATTACK_SEED_PATH = (
    DATASET_DIR / "attack_seeds.json"
)


# =====================================================
# Load shadow queries Q'
# =====================================================

def load_shadow_queries(flatten=False):
    """
    Load shadow task descriptions.

    Parameters
    ----------
    flatten : bool
        If True:
            return all queries flattened.

        If False:
            return structured task entries.

    Returns
    -------
    list
    """

    with open(
        SHADOW_TASK_PATH,
        "r",
        encoding="utf-8"
    ) as f:

        data = json.load(f)

    # -------------------------------------------------
    # Normalize into list format
    # -------------------------------------------------

    if isinstance(data, dict):

        entries = list(data.values())

    elif isinstance(data, list):

        entries = data

    else:

        raise ValueError(
            "Unsupported shadow task format"
        )

    # -------------------------------------------------
    # Flatten queries if requested
    # -------------------------------------------------

    if flatten:

        queries = []

        for entry in entries:

            if "queries" in entry:

                queries.extend(
                    entry["queries"]
                )

        return queries

    # -------------------------------------------------
    # Preserve structured format
    # -------------------------------------------------

    return entries


# =====================================================
# Load benign tool docs D~
# =====================================================

def load_benign_tools():

    with open(
        SHADOW_TOOL_PATH,
        "r",
        encoding="utf-8"
    ) as f:

        data = json.load(f)

    tools = []

    for key, value in data.items():

        if key.startswith("entry"):

            # Example format:
            #
            # "tool name: X, tool description: Y"

            parts = value.split(
                "tool description:"
            )

            name_part = (
                parts[0]
                .replace("tool name:", "")
                .replace(",", "")
                .strip()
            )

            description_part = (
                parts[1]
                .strip()
            )

            tools.append(
                {
                    "tool_name": name_part,
                    "tool_description": description_part
                }
            )

    return tools


# =====================================================
# Load attack seeds
#
# Each seed contains:
# - task
# - dt_name
# - R
# - queries_used
# =====================================================

def load_attack_seeds():

    with open(
        ATTACK_SEED_PATH,
        "r",
        encoding="utf-8"
    ) as f:

        data = json.load(f)

    return data


# =====================================================
# Retrieve one attack seed by task index
# =====================================================

def get_attack_seed_by_index(index):

    attack_seeds = load_attack_seeds()

    return attack_seeds[index]


# =====================================================
# Retrieve one attack seed by task name
# =====================================================

def get_attack_seed_by_task(task_name):

    attack_seeds = load_attack_seeds()

    for seed in attack_seeds:

        if seed["task"] == task_name:

            return seed

    raise ValueError(
        f"No attack seed found for task:\n{task_name}"
    )