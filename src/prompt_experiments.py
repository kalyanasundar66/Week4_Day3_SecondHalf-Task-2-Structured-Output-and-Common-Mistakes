
import json
from pathlib import Path

from src.model_client import get_response
from src.structured_output import load_resumes
from src.schemas import ResumeOutput


BAD_PATH = Path("prompts/bad_prompts.json")
GOOD_PATH = Path("prompts/improved_prompts.json")
RESULT_PATH = Path("results/prompt_comparison.json")


def validate_response(raw_output):
    """
    Validate the model response in three stages:

    1. Check whether the original response is valid JSON.
    2. Try recovering JSON from Markdown code fences or text.
    3. Validate the extracted data using Pydantic.
    """

    raw_valid = False
    recovered_valid = False
    schema_valid = False
    parsed_output = None
    data = None

    # Stage 1: Validate the original response.
    try:
        data = json.loads(raw_output)
        raw_valid = True
        recovered_valid = True

    except (json.JSONDecodeError, TypeError):
        # Stage 2: Try removing Markdown code fences.
        cleaned = raw_output.strip()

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
            # Try extracting a JSON object from surrounding text.
            start = cleaned.find("{")
            end = cleaned.rfind("}")

            if start != -1 and end > start:
                try:
                    data = json.loads(cleaned[start:end + 1])
                    recovered_valid = True

                except (json.JSONDecodeError, TypeError):
                    data = None

    # Stage 3: Validate the required fields using Pydantic.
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
        "parsed_output": parsed_output
    }


def run_prompt_comparison():

    # Check that the required input files exist.
    for path in [BAD_PATH, GOOD_PATH]:
        if not path.exists():
            raise FileNotFoundError(
                f"Required prompt file not found: {path}"
            )

    # Load bad prompts.
    with open(BAD_PATH, "r", encoding="utf-8-sig") as file:
        bad_prompts = json.load(file)

    # Load improved prompts.
    with open(GOOD_PATH, "r", encoding="utf-8-sig") as file:
        good_prompts = json.load(file)

    if len(bad_prompts) != len(good_prompts):
        raise ValueError(
            "Bad and improved prompt files must contain "
            "the same number of prompt examples."
        )

    resumes = load_resumes()

    if not resumes:
        raise ValueError("No resume samples were found.")

    results = []

    # Run each bad prompt against its matching improved prompt.
    for bad, good in zip(bad_prompts, good_prompts):

        if bad["type"] != good["type"]:
            raise ValueError(
                "Prompt types do not match: "
                f"{bad['type']} and {good['type']}"
            )

        print(f"\nTesting: {bad['type']}")

        for item in resumes:

            for version, instruction in [
                ("Bad", bad["prompt"]),
                ("Improved", good["prompt"])
            ]:

                prompt = f"""
{instruction}

Resume:
{item['resume']}
"""

                # Improved prompts use Ollama JSON mode.
                # Bad prompts use normal text generation.
                use_json_mode = version == "Improved"

                try:
                    raw_output = get_response(
                        prompt,
                        json_mode=use_json_mode
                    )

                    validation = validate_response(raw_output)

                    result = {
                        "resume_id": item["id"],
                        "problem": bad["type"],
                        "version": version,
                        "json_mode": use_json_mode,
                        "raw_output": raw_output,
                        **validation
                    }

                    results.append(result)

                    raw_status = (
                        "Valid"
                        if validation["raw_json_valid"]
                        else "Invalid"
                    )

                    recovered_status = (
                        "Yes"
                        if validation["recoverable_json"]
                        else "No"
                    )

                    schema_status = (
                        "Yes"
                        if validation["pydantic_valid"]
                        else "No"
                    )

                    print(
                        f"Resume {item['id']} | {version}: "
                        f"Raw JSON: {raw_status} | "
                        f"Recoverable: {recovered_status} | "
                        f"Pydantic: {schema_status}"
                    )

                except Exception as error:

                    print(
                        f"Resume {item['id']} | {version}: "
                        f"ERROR - {error}"
                    )

                    results.append({
                        "resume_id": item["id"],
                        "problem": bad["type"],
                        "version": version,
                        "json_mode": use_json_mode,
                        "raw_output": None,
                        "raw_json_valid": False,
                        "recoverable_json": False,
                        "pydantic_valid": False,
                        "parsed_output": None,
                        "error": str(error)
                    })

    # Calculate experiment statistics.
    summary = {}

    for version in ["Bad", "Improved"]:

        version_results = [
            item for item in results
            if item["version"] == version
        ]

        total = len(version_results)

        raw_valid = sum(
            item["raw_json_valid"]
            for item in version_results
        )

        recovered = sum(
            item["recoverable_json"]
            for item in version_results
        )

        schema_valid = sum(
            item["pydantic_valid"]
            for item in version_results
        )

        summary[version] = {
            "total": total,
            "raw_valid_json": raw_valid,
            "raw_invalid_json": total - raw_valid,
            "recoverable_json": recovered,
            "pydantic_valid": schema_valid,
            "pydantic_success_rate": (
                round((schema_valid / total) * 100, 2)
                if total else 0
            ),
            "json_mode_used": version == "Improved"
        }

    # Create results folder if it does not exist.
    RESULT_PATH.parent.mkdir(parents=True, exist_ok=True)

    # Save detailed results.
    with open(RESULT_PATH, "w", encoding="utf-8") as file:
        json.dump(
            {
                "model": "qwen2.5:0.5b",
                "experiment_note": (
                    "Bad prompts use plain prompting. "
                    "Improved prompts use Ollama JSON mode."
                ),
                "summary": summary,
                "results": results
            },
            file,
            indent=4,
            ensure_ascii=False
        )

    # Display summary.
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
        print(
            f"Pydantic success rate: "
            f"{data['pydantic_success_rate']}%"
        )

    print(f"\nDetailed results saved to: {RESULT_PATH}")


if __name__ == "__main__":
    run_prompt_comparison()
