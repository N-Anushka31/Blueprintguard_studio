import json
from compiler.pipeline import compile_prompt

def run_evaluation(path="evaluation/prompts.json"):
    with open(path, "r", encoding="utf-8") as f:
        data = json.load(f)

    prompts = data["real_product_prompts"] + data["edge_case_prompts"]
    results = []

    for prompt in prompts:
        result = compile_prompt(prompt)
        metrics = result["metrics"]
        results.append({
            "prompt": prompt,
            "success": metrics["final_valid"] and metrics["runtime_success"],
            "repair_count": metrics["repair_count"],
            "latency_seconds": metrics["latency_seconds"],
            "failure_types": metrics["failure_types"]
        })

    total = len(results)
    success = sum(1 for r in results if r["success"])
    avg_repairs = round(sum(r["repair_count"] for r in results) / total, 2)
    avg_latency = round(sum(r["latency_seconds"] for r in results) / total, 4)

    failure_types = {}
    for r in results:
        for ftype in r["failure_types"]:
            failure_types[ftype] = failure_types.get(ftype, 0) + 1

    return {
        "total_prompts": total,
        "success_count": success,
        "success_rate": round(success / total * 100, 2),
        "average_repairs": avg_repairs,
        "average_latency_seconds": avg_latency,
        "failure_types": failure_types,
        "results": results
    }

if __name__ == "__main__":
    print(json.dumps(run_evaluation(), indent=2))
