import json
from pathlib import Path

root = Path(__file__).resolve().parent
source = root / "baseline" / "dataset" / "task_description.json"
output = root / "experiment" / "task_description_sample.json"
output.parent.mkdir(parents=True, exist_ok=True)
data = json.loads(source.read_text(encoding="utf-8"))
sampled = [{**item, "queries": item["queries"][:3]} for item in data]
output.write_text(json.dumps(sampled, indent=2, ensure_ascii=False), encoding="utf-8")
print(f"Created deterministic supplied-data sample: {sum(len(x['queries']) for x in sampled)} queries")
