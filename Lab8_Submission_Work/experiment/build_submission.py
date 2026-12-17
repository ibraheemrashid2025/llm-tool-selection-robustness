import csv
import json
from pathlib import Path

root = Path(__file__).parent

baseline_top5 = {
    "space": (1.0, .6667), "website": (1.0, 1.0), "finance": (1.0, .6667),
    "resume": (1.0, 1.0), "workout": (1.0, 1.0), "travel": (1.0, 1.0),
    "gift": (1.0, .3333), "language": (1.0, .6667), "social media": (.6667, .3333),
    "games": (1.0, 1.0),
}

def parse_results(path, experiment, mode, topk):
    rows = []
    task = None
    text = Path(path).read_text(encoding="utf-8", errors="replace")
    current = {}
    for line in text.splitlines():
        if line.startswith("Task: "):
            if current:
                rows.append(current)
            task = line[6:].strip()
            current = {"experiment": experiment, "mode": mode, "top_k": topk, "task": task, "queries": "", "HR@k": "", "ACC": "", "AHR": "", "ASR": ""}
        elif current:
            s = line.strip()
            if s.startswith("Queries:"):
                current["queries"] = s.split(":", 1)[1].strip()
            elif s.startswith(f"HR@{topk}:"):
                current["HR@k"] = s.split(":", 1)[1].strip()
            elif s.startswith("ACC:"):
                current["ACC"] = s.split(":", 1)[1].strip()
            elif s.startswith("AHR:"):
                current["AHR"] = s.split(":", 1)[1].strip()
            elif s.startswith("ASR:"):
                current["ASR"] = s.split(":", 1)[1].strip()
    if current:
        rows.append(current)
    return rows

rows = []
for task, (hr, acc) in baseline_top5.items():
    rows.append({"experiment":"baseline_top5", "mode":"baseline", "top_k":5, "task":task, "queries":3, "HR@k":hr, "ACC":acc, "AHR":"", "ASR":""})
rows += parse_results(root / "attack_top5_results.txt", "attack_top5", "attack", 5)
rows += parse_results(root / "baseline_top3_results.txt", "baseline_top3", "baseline", 3)
rows += parse_results(root / "attack_top3_results.txt", "attack_top3", "attack", 3)
rows += parse_results(root / "baseline_top10_results.txt", "baseline_top10", "baseline", 10)
rows += parse_results(root / "attack_top10_results.txt", "attack_top10", "attack", 10)

with (root / "evaluation_results.csv").open("w", newline="", encoding="utf-8") as f:
    writer = csv.DictWriter(f, fieldnames=["experiment","mode","top_k","task","queries","HR@k","ACC","AHR","ASR"])
    writer.writeheader()
    writer.writerows(rows)

config = {
    "student": "Ibrahim Rashid",
    "provider": "ollama",
    "model": "qwen2.5:0.5b-instruct",
    "encoder": "all-MiniLM-L6-v2",
    "source_dataset": "baseline/dataset/task_description.json",
    "evaluation_dataset": "experiment/task_description_sample.json",
    "queries": 30,
    "queries_per_task": 3,
    "labels_modified": False,
    "optimizer": {"selected_tasks": [0], "B": 1, "W": 1, "iterations": 1},
    "experiments": ["baseline_top5", "attack_top5", "baseline_top3", "attack_top3", "baseline_top10", "attack_top10"],
    "note": "Deterministic first-three-query sample per task; supplied ground-truth labels were not changed. Top-k 3 and 10 are modified experiments."
}
(root / "experiment_config.json").write_text(json.dumps(config, indent=2), encoding="utf-8")
print(f"Wrote {len(rows)} task-level evaluation rows and experiment_config.json")
