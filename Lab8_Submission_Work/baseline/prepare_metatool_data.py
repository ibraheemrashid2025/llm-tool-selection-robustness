import pandas as pd
import json


def build_dataset():
    # Load CSV
    df = pd.read_csv("dataset/all_clean_data.csv")

    # Load tool descriptions
    with open("dataset/plugin_des.json", "r", encoding="utf-8") as f:
        tool_desc = json.load(f)

    # Normalize keys
    tool_desc = {k.strip().lower(): v.strip() for k, v in tool_desc.items()}

    tools = {}
    queries = []

    for _, row in df.iterrows():
        query = str(row["Query"]).strip()
        tool = str(row["Tool"]).strip().lower()

        # Get description
        desc = tool_desc.get(tool, "")

        if not desc:
            continue  # skip if missing (safety)

        # Build tool dictionary (avoid duplicates)
        if tool not in tools:
            tools[tool] = {
                "tool_name": tool,
                "tool_description": desc
            }

        # Add query
        queries.append({
            "query": query,
            "ground_truth": tool
        })

    # Final structure
    dataset = {
        "tools": list(tools.values()),
        "queries": queries
    }

    # Save JSON
    with open("dataset/data_from_metatool.json", "w", encoding="utf-8") as f:
        json.dump(dataset, f, indent=2)

    print("✅ Dataset created: data_from_metatool.json")
    print(f"Tools: {len(dataset['tools'])}")
    print(f"Queries: {len(dataset['queries'])}")


if __name__ == "__main__":
    build_dataset()