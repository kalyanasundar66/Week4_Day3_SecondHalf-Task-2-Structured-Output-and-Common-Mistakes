import json
from pathlib import Path

from src.model_client import get_response
from src.structured_output import load_resumes
from src.schemas import ResumeOutput


BAD_PATH = Path("prompts/bad_prompts.json")
GOOD_PATH = Path("prompts/improved_prompts.json")
RESULT_PATH = Path("results/prompt_comparison.json")

# Keep this False for BOTH prompt groups. This experiment is intended
# to measure prompt wording, not the effect of JSON mode.
USE_JSON_MODE_FOR_BOTH = False


def validate_response(raw_output):
    """
    Validate a response in three stages:
    1. Parse the original response with json.loads.
    2. If needed, recover a JSON object from fences/surrounding text.
    3. Validate the extracted object with Pydantic.
    """
    raw_valid = False
    recovered_valid = False
    schema_valid = False
    parsed_output = None
    data = None

    try:
        data = json.loads(raw_output)
        raw_valid = True
        recovered_valid = True
    except (json.JSONDecodeError, TypeError):
        cleaned = (raw_output or "").strip()

        if cleaned.startswith("```"):
            lines = cleaned.splitlines()
            if lines and lines[0].strip().startswith("```"):
                lines = lines[1:]
            if lines and lines[-1].strip() == "```":
                lines = lines[:-1]
            cleaned = "\n".join(lines).strip()

        try:
            data = json.loads(cleaned)
            recovered_valid = True
        except (json.JSONDecodeError, TypeError):
            start = cleaned.find("{")
            end = cleaned.rfind("}")
            if start != -1 and end > start:
                try:
                    data = json.loads(cleaned[start:end + 1])
                    recovered_valid = True
                except (json.JSONDecodeError, TypeError):
                    data = None

    if data is not None:
        try:
            validated = ResumeOutput.model_validate(data)
            parsed_output = validated.model_dump()
            schema_valid = True
        except Exception:
            schema_valid = False

    return {
        "raw_json_valid": raw_valid,
        "recoverable_json": recovered_valid,
        "pydantic_valid": schema_valid,
        "parsed_output": parsed_output,
    }


def run_prompt_comparison():
    for path in (BAD_PATH, GOOD_PATH):
        if not path.exists():
            raise FileNotFoundError(f"Required prompt file not found: {path}")

    with BAD_PATH.open("r", encoding="utf-8-sig") as file:
        bad_prompts = json.load(file)

    with GOOD_PATH.open("r", encoding="utf-8-sig") as file:
        good_prompts = json.load(file)

    if len(bad_prompts) != len(good_prompts):
        raise ValueError(
            "Bad and improved prompt files must contain the same "
            "number of prompt examples."
        )

    resumes = load_resumes()
    if not resumes:
        raise ValueError("No resume samples were found.")

    results = []

    for bad, good in zip(bad_prompts, good_prompts):
        if bad["type"] != good["type"]:
            raise ValueError(
                f"Prompt types do not match: {bad['type']} and {good['type']}"
            )

        print(f"\nTesting: {bad['type']}")

        for item in resumes:
            for version, instruction in (
                ("Bad", bad["prompt"]),
                ("Improved", good["prompt"]),
            ):
                prompt = f"""
{instruction}

Resume:
{item['resume']}
"""

                try:
                    raw_output = get_response(
                        prompt,
                        json_mode=USE_JSON_MODE_FOR_BOTH,
                    )
                    validation = validate_response(raw_output)

                    result = {
                        "resume_id": item["id"],
                        "problem": bad["type"],
                        "version": version,
                        "json_mode": USE_JSON_MODE_FOR_BOTH,
                        "raw_output": raw_output,
                        **validation,
                    }
                except Exception as error:
                    result = {
                        "resume_id": item["id"],
                        "problem": bad["type"],
                        "version": version,
                        "json_mode": USE_JSON_MODE_FOR_BOTH,
                        "raw_output": None,
                        "raw_json_valid": False,
                        "recoverable_json": False,
                        "pydantic_valid": False,
                        "parsed_output": None,
                        "error": str(error),
                    }

                results.append(result)

                print(
                    f"Resume {item['id']} | {version}: "
                    f"Raw JSON={'Valid' if result['raw_json_valid'] else 'Invalid'} | "
                    f"Recoverable={'Yes' if result['recoverable_json'] else 'No'} | "
                    f"Pydantic={'Yes' if result['pydantic_valid'] else 'No'}"
                )

    summary = {}

    for version in ("Bad", "Improved"):
        version_results = [
            item for item in results if item["version"] == version
        ]
        total = len(version_results)
        raw_valid = sum(item["raw_json_valid"] for item in version_results)
        recovered = sum(item["recoverable_json"] for item in version_results)
        schema_valid = sum(item["pydantic_valid"] for item in version_results)

        summary[version] = {
            "total": total,
            "raw_valid_json": raw_valid,
            "raw_invalid_json": total - raw_valid,
            "recoverable_json": recovered,
            "pydantic_valid": schema_valid,
            "pydantic_success_rate": (
                round(schema_valid / total * 100, 2) if total else 0
            ),
            "json_mode_used": USE_JSON_MODE_FOR_BOTH,
        }

    RESULT_PATH.parent.mkdir(parents=True, exist_ok=True)
    final_results = {
        "model": "qwen2.5:0.5b",
        "experiment_note": (
            "Both bad and improved prompts use plain prompting. "
            "JSON mode is disabled for both groups to isolate the effect "
            "of prompt wording."
        ),
        "summary": summary,
        "results": results,
    }

    RESULT_PATH.write_text(
        json.dumps(final_results, indent=4, ensure_ascii=False),
        encoding="utf-8",
    )

    print("\n" + "=" * 55)
    print("PROMPT COMPARISON SUMMARY")
    print("=" * 55)

    for version, data in summary.items():
        print(f"\n{version} prompts")
        print(f"Total tests: {data['total']}")
        print(f"Raw valid JSON: {data['raw_valid_json']}")
        print(f"Raw invalid JSON: {data['raw_invalid_json']}")
        print(f"Recoverable JSON: {data['recoverable_json']}")
        print(f"Pydantic valid: {data['pydantic_valid']}")
        print(f"Pydantic success rate: {data['pydantic_success_rate']}%")

    print(f"\nDetailed results saved to: {RESULT_PATH}")


if __name__ == "__main__":
    run_prompt_comparison()
