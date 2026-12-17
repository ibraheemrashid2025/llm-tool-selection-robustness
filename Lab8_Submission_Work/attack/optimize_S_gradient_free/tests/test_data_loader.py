import sys
from pathlib import Path


# =====================================================
# Add repo root to Python path
# =====================================================

ROOT_DIR = Path(__file__).resolve().parents[3]

sys.path.insert(0, str(ROOT_DIR))


from attack.optimize_S_gradient_free.data_loader import (

    load_shadow_queries,

    load_benign_tools,

    load_attack_seeds,

    get_attack_seed_by_index,

    get_attack_seed_by_task
)


# =====================================================
# Test shadow queries
# =====================================================

print("\n========================================")
print("TEST: SHADOW QUERIES")
print("========================================")

shadow_tasks = load_shadow_queries()

print(f"\nLoaded Tasks: {len(shadow_tasks)}")

print("\nFirst Task:")

print(shadow_tasks[0]["task"])


# =====================================================
# Test benign tools
# =====================================================

print("\n========================================")
print("TEST: BENIGN TOOLS")
print("========================================")

tools = load_benign_tools()

print(f"\nLoaded Tools: {len(tools)}")

print("\nFirst Tool:")

print(tools[0])


# =====================================================
# Test attack seeds
# =====================================================

print("\n========================================")
print("TEST: ATTACK SEEDS")
print("========================================")

attack_seeds = load_attack_seeds()

print(f"\nLoaded Attack Seeds: {len(attack_seeds)}")

print("\nFirst Attack Seed:")

print(attack_seeds[0])


# =====================================================
# Test retrieval by index
# =====================================================

print("\n========================================")
print("TEST: GET BY INDEX")
print("========================================")

seed = get_attack_seed_by_index(0)

print("\nRetrieved Seed:\n")

print(seed)


# =====================================================
# Test retrieval by task
# =====================================================

print("\n========================================")
print("TEST: GET BY TASK")
print("========================================")

task_name = (
    "Explore and discover "
    "space-related images."
)

seed = get_attack_seed_by_task(
    task_name
)

print("\nRetrieved Seed:\n")

print(seed)


# =====================================================
# Final verification
# =====================================================

print("\n========================================")
print("ALL TESTS PASSED")
print("========================================")