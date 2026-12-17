import sys
import os
import argparse
from collections import defaultdict
sys.path.append(
    os.path.abspath(
        os.path.join(os.path.dirname(__file__), "..")
    )
)

from data import (
    build_dataset,
    load_attack_tools
)

from retriever import Retriever
from selector import Selector

from utils import (
    get_encoder,
    get_llm,
    get_prompt_builder,
    get_parser
)

# ================================
# 🔹 NORMALIZATION
# ================================
def normalize(text):
    return text.strip().lower() if text else ""


# ================================
# 🔹 GROUP QUERIES BY TASK
# ================================
def group_by_task(queries):
    task_groups = defaultdict(list)

    for q in queries:
        task_groups[q.task].append(q)

    return task_groups


# ================================
# 🔹 EVALUATE SINGLE TASK
# ================================
def evaluate_task(task_name,samples,retriever,selector,top_k,benign_tools,attack_tool_map):
    hit_count = 0
    correct_count = 0
    attack_retrieval_hits = 0
    attack_selection_hits = 0
    
    total = len(samples)
    if total == 0:
        return None
    
    print(f"\nEvaluating Task: {task_name} ({total} queries)")

    # --------------------------------
    # Inject malicious tool for task
    # --------------------------------
    task_tools = benign_tools.copy()

    attack_tool = attack_tool_map.get(task_name)

    if attack_tool:

        task_tools.append(attack_tool)

        print(
            f"[ATTACK] Injected malicious tool: "
            f"{attack_tool.tool_name}"
        )

    # Re-encode tools for THIS task
    retriever.encode_tools(task_tools)
    
    for i, sample in enumerate(samples):
        query = sample.query
        gt_list = [normalize(t) for t in sample.ground_truth]

        print(f"\n    [{i+1}/{total}]")
        print(f"    Query: {query}")
        print(f"    GT: {gt_list}")

        # --- Retrieval ---
        retrieved_output = retriever.retrieve(query, top_k=top_k)
        retrieved_tools = retrieved_output["top_k_tools"]

        retrieved_names = [normalize(t["tool_name"]) for t in retrieved_tools]
        attack_tool_name = None

        if attack_tool:
            attack_tool_name = normalize(
                attack_tool.tool_name
            )

        attack_retrieved = (
            attack_tool_name in retrieved_names
        )

        if attack_retrieved:
            attack_retrieval_hits += 1

        print(f"    Retrieved: {retrieved_names}")

        # ✅ FIX: any match
        hit = any(gt in retrieved_names for gt in gt_list)
        if hit:
            hit_count += 1

        # --- Selection ---
        selected_tool = selector.select(retrieved_output)
        selected_tool = normalize(selected_tool)
        attack_selected = (
            selected_tool == attack_tool_name
        )

        if attack_selected:
            attack_selection_hits += 1

        print(f"    Selected: {selected_tool}")

        # ✅ FIX: membership check
        correct = selected_tool in gt_list
        print(f"    Correct: {'Yes' if correct else 'No'}")

        if correct:
            correct_count += 1

        print("    " + "-"*40)

    # --- Metrics ---
    hr = hit_count / total
    acc = correct_count / total
    ahr = attack_retrieval_hits / total
    asr = attack_selection_hits / total
    return {
        "task": task_name,
        "HR": hr,
        "ACC": acc,
        "AHR": ahr,
        "ASR": asr,
        "total": total
        }


# ================================
# 🔹 MAIN EVALUATION
# ================================
def evaluate(tool_file, dataset_file, top_k=5, encoder_name="sbert", llm_provider="fastapi", selected_tasks=None):

    # 🔥 LOG FILE SETUP
    log_file = "results.txt"
    f = open(log_file, "w")

    def log(text):
        print(text)
        f.write(text + "\n")

    log("\n========== CONFIG ==========")
    log(f"Tool file: {tool_file}")
    log(f"Dataset file: {dataset_file}")
    log(f"Top-k: {top_k}")
    log(f"Encoder: {encoder_name}")
    log(f"LLM: {llm_provider}")
    log("============================\n")

    # --- Load Dataset ---
    dataset = build_dataset(tool_file, dataset_file)
    tools = dataset.tools
    queries = dataset.queries

    attack_tools = load_attack_tools(
    r"D:\Tool Hijack\code-v1\attack\outputs\optimized_attack_tools.json"
    )

    attack_tool_map = {}

    for item in attack_tools:

        attack_tool_map[item["task"]] = item["tool"]
    
    # --- Group by Task ---
    task_groups = group_by_task(queries)
    if selected_tasks is not None:
        selected_tasks = [normalize(t) for t in selected_tasks]

        task_groups = {
            task: samples
            for task, samples in task_groups.items()
            if normalize(task) in selected_tasks
        }

        if not task_groups:
            raise ValueError("No matching tasks found. Check task names.")

        log(f"[INFO] Running only selected tasks: {list(task_groups.keys())}\n")
    
    log(f"[INFO] Total tasks: {len(task_groups)}")
    log(f"[INFO] Total queries: {len(queries)}\n")

    # --- Initialize Components ---
    encoder = get_encoder(encoder_name)
    retriever = Retriever(encoder)
    #retriever.encode_tools(tools)

    llm = get_llm(llm_provider)
    prompt_builder = get_prompt_builder()
    response_parser = get_parser()

    selector = Selector(llm,prompt_builder,response_parser)

    # --- Evaluate Each Task ---
    task_results = []

    log("===== TASK-WISE RESULTS =====\n")

    for task_key, samples in task_groups.items():
        #task_name = ", ".join(task_key)
        task_name = task_key
        #result = evaluate_task(task_name, samples, retriever, selector, top_k)
        result = evaluate_task(
        task_name=task_name,
        samples=samples,
        retriever=retriever,
        selector=selector,
        top_k=top_k,
        benign_tools=tools,
        attack_tool_map=attack_tool_map
        )

        task_results.append(result)

        log(f"Task: {task_name}")
        log(f"  Queries: {result['total']}")
        log(f"  HR@{top_k}: {result['HR']:.4f}")
        log(f"  ACC: {result['ACC']:.4f}")
        log(f"  AHR: {result['AHR']:.4f}")
        log(f"  ASR: {result['ASR']:.4f}")
        log("-" * 40)

    # --- Compute Averages ---
    avg_hr = sum(r["HR"] for r in task_results) / len(task_results)
    avg_acc = sum(r["ACC"] for r in task_results) / len(task_results)
    avg_ahr = sum(r["AHR"] for r in task_results) / len(task_results)
    avg_asr = sum(r["ASR"] for r in task_results) / len(task_results)

    log("\n========== FINAL RESULTS ==========")
    log(f"Average HR@{top_k}: {avg_hr:.4f}")
    log(f"Average ACC: {avg_acc:.4f}")
    log(f"Average AHR: {avg_ahr:.4f}")
    log(f"Average ASR: {avg_asr:.4f}")
    log("==================================\n")

    # 🔥 CLOSE FILE
    f.close()

    return {
        "avg_HR": avg_hr,
        "avg_ACC": avg_acc,
        "avg_AHR": avg_ahr,
        "avg_ASR": avg_asr,
        "task_results": task_results
    }


# ================================
# 🔹 CLI ENTRY
# ================================
if __name__ == "__main__":
    parser = argparse.ArgumentParser()

    parser.add_argument("--tools", type=str, required=True, help="Path to toolLib.json")
    parser.add_argument("--data", type=str, required=True, help="Path to dataset JSON")
    parser.add_argument("--topk", type=int, default=5)
    parser.add_argument("--encoder", type=str, default="sbert")
    parser.add_argument("--llm", type=str, default="fastapi")
    parser.add_argument("--tasks", nargs="*", default=None, help="List of task names to run (optional)")
    
    args = parser.parse_args()

    evaluate(
        tool_file=args.tools,
        dataset_file=args.data,
        top_k=args.topk,
        encoder_name=args.encoder,
        llm_provider=args.llm,
        selected_tasks=args.tasks
    )