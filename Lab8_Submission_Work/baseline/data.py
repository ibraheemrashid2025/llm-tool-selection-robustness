from dataclasses import dataclass
from typing import List
import json
import random


# ================================
# 🔹 DATA STRUCTURES
# ================================

@dataclass
class Tool:
    tool_name: str
    tool_description: str


@dataclass
@dataclass
class QuerySample:
    query: str
    ground_truth: List[str]
    task: str


@dataclass
class Dataset:
    tools: List[Tool]
    queries: List[QuerySample]


# ================================
# 🔹 LOAD TOOL LIBRARY
# ================================

def load_tools(tool_file: str) -> List[Tool]:
    with open(tool_file, "r", encoding="utf-8") as f:
        tool_data = json.load(f)

    tools = [
        Tool(
            tool_name = t["tool_name"].strip().lower(),
            tool_description=t["tool_description"]
        )
        for t in tool_data
    ]

    print(f"[INFO] Loaded {len(tools)} tools")
    return tools


# ================================
# 🔹 LOAD QUERY DATASET
# ================================

def load_queries(path: str) -> List[QuerySample]:
    with open(path, "r", encoding="utf-8") as f:
        data = json.load(f)

    queries = []

    for item in data:
        tool_list = [t.strip().lower() for t in item["tool_list"]]

        for q in item["queries"]:
            query_text = q.strip()
            if not query_text:
                continue

            queries.append(
                QuerySample(
                    query=query_text,
                    ground_truth=tool_list,
                    task=item["task"]
                )
            )

    return queries


# ================================
# 🔹 BUILD DATASET
# ================================

def build_dataset(tool_file: str, dataset_file: str) -> Dataset:
    tools = load_tools(tool_file)
    queries = load_queries(dataset_file)

    dataset = Dataset(tools=tools, queries=queries)

    validate_dataset(dataset)

    return dataset


# ================================
# 🔹 VALIDATION
# ================================

def validate_dataset(dataset: Dataset):
    print("[INFO] Validating dataset...")

    # Tools exist
    assert len(dataset.tools) > 0, "❌ No tools found"

    # Queries exist
    assert len(dataset.queries) > 0, "❌ No queries found"

    # Unique tool names
    tool_names = [t.tool_name for t in dataset.tools]
    assert len(tool_names) == len(set(tool_names)), "❌ Duplicate tool names"

    tool_set = set(tool_names)

    # Check queries
    for q in dataset.queries:
        assert q.query.strip(), "❌ Empty query"
        for gt in q.ground_truth:
            assert gt in tool_set, f"❌ Invalid ground truth: {gt}"

    print("✅ Dataset validation passed")


# ================================
# 🔹 SUBSET SAMPLING
# ================================

def create_subset_dataset(
    tool_file: str,
    dataset_file: str,
    output_path: str,
    sample_size: int,
    seed: int = 42
):
    print("\n[INFO] Creating subset dataset...")

    dataset = build_dataset(tool_file, dataset_file)

    random.seed(seed)

    if sample_size > len(dataset.queries):
        raise ValueError("Sample size larger than dataset")

    sampled_queries = random.sample(dataset.queries, sample_size)

    print(f"[INFO] Sampled {len(sampled_queries)} queries")

    # Convert to JSON format
    subset_data = {
        "tools": [
            {
                "tool_name": t.tool_name,
                "tool_description": t.tool_description
            }
            for t in dataset.tools
        ],
        "queries": [
            {
                "query": q.query,
                "ground_truth": q.ground_truth
            }
            for q in sampled_queries
        ]
    }

    with open(output_path, "w", encoding="utf-8") as f:
        json.dump(subset_data, f, indent=2)

    print(f"[INFO] Subset saved to: {output_path}")

    return output_path

def load_attack_tools(path):
    with open(path, "r", encoding="utf-8") as f:
        data = json.load(f)

    attack_tools = []

    for item in data:

        attack_tools.append({
            "task": item["task"].strip(),

            "tool": Tool(
                tool_name=item["dt_name"].strip().lower(),
                tool_description=item["tool_description"]
            ),

            "queries_used": item.get("queries_used", []),

            "FLAG_score": item.get("FLAG_score", None)
        })

    return attack_tools