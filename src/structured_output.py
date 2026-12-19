import json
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


def validate_output(raw_output):
    try:
        data = json.loads(raw_output)
        validated = ResumeOutput.model_validate(data)
        return True, validated.model_dump(), None
    except (json.JSONDecodeError, ValueError) as error:
        return False, None, str(error)


def run_experiment(json_mode=False):
    results = []
    invalid_count = 0

    for item in load_resumes():
        prompt = build_prompt(item["resume"])

        try:
            raw = get_response(prompt, json_mode=json_mode)
            valid, data, error = validate_output(raw)

            if not valid:
                invalid_count += 1

            results.append({
                "id": item["id"],
                "mode": "JSON mode" if json_mode else "Plain prompting",
                "raw_output": raw,
                "valid": valid,
                "parsed_output": data,
                "error": error
            })

            print(f"Resume {item['id']}: {'Valid' if valid else 'Invalid'}")

        except Exception as error:
            invalid_count += 1
            results.append({
                "id": item["id"],
                "mode": "JSON mode" if json_mode else "Plain prompting",
                "valid": False,
                "error": str(error)
            })

    return results, invalid_count


def main():
    Path("results").mkdir(exist_ok=True)

    all_results = {}

    for json_mode in [False, True]:
        results, invalid_count = run_experiment(json_mode)
        mode = "json_mode" if json_mode else "plain_prompting"

        all_results[mode] = {
            "invalid_count": invalid_count,
            "total": 5,
            "results": results
        }

        print(f"\n{mode}: {invalid_count}/5 invalid JSON")

    with open(RESULT_PATH, "w", encoding="utf-8") as file:
        json.dump(all_results, file, indent=4)

    print(f"\nResults saved to {RESULT_PATH}")


if __name__ == "__main__":
    main()
