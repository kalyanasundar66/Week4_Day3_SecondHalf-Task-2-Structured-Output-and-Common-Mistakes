
import json
from pathlib import Path

from src.model_client import get_response
from src.schemas import ResumeOutputWithConfidence
from src.structured_output import load_resumes


def evaluate_extraction(output, resume):
    """
    Evaluate extracted resume information against the source text.

    Checks:
    1. Candidate name
    2. Years of professional experience
    3. Whether all extracted skills are supported by the resume
    """

    resume_lower = resume.lower()

    # Check candidate name
    name_correct = output.name.lower() in resume_lower

    # Check years of experience
    if output.years_experience == 0:
        fresher_phrases = [
            "fresher",
            "no professional experience",
            "no work experience",
            "0 years",
            "without professional experience"
        ]

        experience_correct = any(
            phrase in resume_lower
            for phrase in fresher_phrases
        )

    else:
        experience_correct = (
            str(output.years_experience) in resume
        )

    # Check whether extracted skills appear in the resume
    skills_supported = [
        skill
        for skill in output.skills
        if skill.lower() in resume_lower
    ]

    skills_correct = (
        len(skills_supported) == len(output.skills)
    )

    # Overall extraction evaluation
    correct = (
        name_correct
        and experience_correct
        and skills_correct
    )

    return {
        "name_correct": name_correct,
        "experience_correct": experience_correct,
        "skills_supported": skills_supported,
        "all_skills_supported": skills_correct,
        "extraction_correct": correct
    }


def run_confidence_test():

    results = []

    resumes = load_resumes()

    print("=" * 60)
    print("CONFIDENCE FIELD EXPERIMENT")
    print("=" * 60)

    for item in resumes:

        prompt = f"""
Extract information from the resume.

Return ONLY one valid JSON object with exactly these fields:

- name: string
- skills: array of strings
- years_experience: integer
- confidence: number between 0 and 1

Confidence represents your estimated certainty that the
extracted information is accurate and supported by the resume.

Use 0 years for freshers.
Do not invent information or skills.
Do not include explanations or Markdown.

Resume:
{item['resume']}
"""

        try:
            # Request structured JSON output
            raw = get_response(prompt, json_mode=True)

            # Validate JSON syntax
            parsed = json.loads(raw)

            # Validate fields and data types using Pydantic
            validated = ResumeOutputWithConfidence.model_validate(
                parsed
            )

            # Evaluate extraction against source resume
            evaluation = evaluate_extraction(
                validated,
                item["resume"]
            )

            result = {
                "id": item["id"],
                "valid": True,
                "output": validated.model_dump(),
                "evaluation": evaluation
            }

        except Exception as error:

            result = {
                "id": item["id"],
                "valid": False,
                "error": str(error)
            }

        results.append(result)

        # Display individual result
        if result["valid"]:

            print(
                f"\nResume {item['id']}: "
                f"Valid=True | "
                f"Confidence={result['output']['confidence']} | "
                f"Extraction Correct="
                f"{result['evaluation']['extraction_correct']}"
            )

        else:

            print(
                f"\nResume {item['id']}: Valid=False"
            )

            print(f"Error: {result['error']}")

    # Calculate summary metrics
    valid_results = [
        item
        for item in results
        if item["valid"]
    ]

    correct_results = [
        item
        for item in valid_results
        if item["evaluation"]["extraction_correct"]
    ]

    average_confidence = (
        sum(
            item["output"]["confidence"]
            for item in valid_results
        ) / len(valid_results)
        if valid_results else 0
    )

    extraction_accuracy = (
        (len(correct_results) / len(valid_results)) * 100
        if valid_results else 0
    )

    summary = {
        "total_resumes": len(results),
        "valid_outputs": len(valid_results),
        "invalid_outputs": len(results) - len(valid_results),
        "correct_extractions": len(correct_results),
        "extraction_accuracy": round(extraction_accuracy, 2),
        "average_confidence": round(average_confidence, 3),
        "confidence_is_calibrated": False
    }

    # Save results
    final_results = {
        "summary": summary,
        "details": results
    }

    results_dir = Path("results")
    results_dir.mkdir(exist_ok=True)

    output_path = results_dir / "confidence_results.json"

    output_path.write_text(
        json.dumps(final_results, indent=4),
        encoding="utf-8"
    )

    # Print final summary
    print("\n" + "=" * 60)
    print("CONFIDENCE TEST SUMMARY")
    print("=" * 60)

    print(json.dumps(summary, indent=4))

    print("\nResults saved to:", output_path)


if __name__ == "__main__":
    run_confidence_test()
