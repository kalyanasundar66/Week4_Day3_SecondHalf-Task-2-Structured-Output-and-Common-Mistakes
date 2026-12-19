
import json
import re
from pathlib import Path

from src.model_client import get_response
from src.schemas import ResumeOutput


DATA_PATH = Path("data/resumes.json")
RESULT_PATH = Path("results/structured_output_results.json")


def load_resumes():
    """Load resume data from the JSON file."""
    with open(DATA_PATH, "r", encoding="utf-8-sig") as file:
        return json.load(file)


def build_prompt(resume):
    """Build the information extraction prompt."""
    return f"""
Extract information from this resume.

Return only a JSON object with:
- name: string
- skills: array of strings
- years_experience: integer

If the candidate is a fresher, use 0 years.
Do not invent information.

Resume:
{resume}
"""


def clean_markdown_json(raw_output):
    """Remove Markdown JSON code fences when present."""
    cleaned = raw_output.strip()

    # Remove opening ```json or ``` and closing ```
    cleaned = re.sub(
        r"^\s*```(?:json)?\s*",
        "",
        cleaned,
        flags=re.IGNORECASE
    )
    cleaned = re.sub(r"\s*```\s*$", "", cleaned)

    return cleaned.strip()


def validate_output(raw_output):
    """
    Validate model output in three stages:
    1. Raw JSON parsing
    2. JSON recovery after removing Markdown fences
    3. Pydantic schema validation
    """

    result = {
        "raw_json_valid": False,
        "recoverable_json": False,
        "pydantic_valid": False,
        "parsed_output": None,
        "error": None
    }

    if not isinstance(raw_output, str):
        result["error"] = "Model output is not a string."
        return result

    # Stage 1: Try parsing the original response
    try:
        data = json.loads(raw_output)
        result["raw_json_valid"] = True
        result["recoverable_json"] = True

    except json.JSONDecodeError as raw_error:

        # Stage 2: Try recovering JSON from Markdown fences
        cleaned_output = clean_markdown_json(raw_output)

        try:
            data = json.loads(cleaned_output)
            result["recoverable_json"] = True

        except json.JSONDecodeError as recovery_error:
            result["error"] = (
                f"Raw JSON error: {raw_error}. "
                f"Recovery error: {recovery_error}"
            )
            return result

    # Stage 3: Validate parsed data against Pydantic
    try:
        validated = ResumeOutput.model_validate(data)

        result["pydantic_valid"] = True
        result["parsed_output"] = validated.model_dump()

    except Exception as validation_error:
        result["error"] = str(validation_error)

    return result


def run_experiment(json_mode=False):
    """Run extraction on all resumes using the selected mode."""

    results = []
    invalid_raw_json_count = 0

    mode_name = "JSON mode" if json_mode else "Plain prompting"

    print("\n" + "=" * 65)
    print(f"RUNNING EXPERIMENT: {mode_name.upper()}")
    print("=" * 65)

    for item in load_resumes():
        resume_id = item["id"]
        prompt = build_prompt(item["resume"])

        print(f"\nProcessing Resume {resume_id}...")

        try:
            raw_output = get_response(
                prompt,
                json_mode=json_mode
            )

            validation = validate_output(raw_output)

            if not validation["raw_json_valid"]:
                invalid_raw_json_count += 1

            result = {
                "id": resume_id,
                "mode": mode_name,
                "raw_output": raw_output,
                **validation
            }

            results.append(result)

            print(
                "Raw JSON:",
                "Valid" if validation["raw_json_valid"] else "Invalid"
            )

            print(
                "Recoverable JSON:",
                "Yes" if validation["recoverable_json"] else "No"
            )

            print(
                "Pydantic:",
                "Valid" if validation["pydantic_valid"] else "Invalid"
            )

            if validation["error"]:
                print("Error:", validation["error"])

        except Exception as error:
            invalid_raw_json_count += 1

            results.append({
                "id": resume_id,
                "mode": mode_name,
                "raw_output": None,
                "raw_json_valid": False,
                "recoverable_json": False,
                "pydantic_valid": False,
                "parsed_output": None,
                "error": str(error)
            })

            print(f"Request failed: {error}")

    return results, invalid_raw_json_count


def main():
    """Run plain prompting and JSON mode experiments."""

    Path("results").mkdir(exist_ok=True)

    all_results = {}

    for json_mode in [False, True]:

        results, invalid_count = run_experiment(
            json_mode=json_mode
        )

        mode = "json_mode" if json_mode else "plain_prompting"

        total = len(results)

        raw_valid_count = sum(
            item["raw_json_valid"] for item in results
        )

        recoverable_count = sum(
            item["recoverable_json"] for item in results
        )

        pydantic_valid_count = sum(
            item["pydantic_valid"] for item in results
        )

        all_results[mode] = {
            "total": total,
            "valid_raw_json_count": raw_valid_count,
            "invalid_raw_json_count": invalid_count,
            "recoverable_json_count": recoverable_count,
            "pydantic_valid_count": pydantic_valid_count,
            "results": results
        }

        print("\n" + "-" * 65)
        print(f"SUMMARY: {mode.upper()}")
        print("-" * 65)

        print(f"Total resumes: {total}")
        print(
            f"Raw JSON valid: {raw_valid_count}/{total}"
        )
        print(
            f"Raw JSON invalid: {invalid_count}/{total}"
        )
        print(
            f"Recoverable JSON: {recoverable_count}/{total}"
        )
        print(
            f"Pydantic valid: {pydantic_valid_count}/{total}"
        )

    # Save experiment results
    with open(RESULT_PATH, "w", encoding="utf-8") as file:
        json.dump(all_results, file, indent=4, ensure_ascii=False)

    print("\n" + "=" * 65)
    print("EXPERIMENT COMPLETED")
    print("=" * 65)
    print(f"Results saved to: {RESULT_PATH}")


if __name__ == "__main__":
    main()
