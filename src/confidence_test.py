import json
from pathlib import Path

from src.model_client import get_response
from src.schemas import ResumeOutputWithConfidence
from src.structured_output import load_resumes


# Expected answers for the five resume samples in data/resumes.json.
# Keep these values synchronized with the source dataset.
EXPECTED_RESULTS = {
    1: {
        "name": "Rahul Sharma",
        "years_experience": 3,
        "skills": {"Python", "SQL", "Django", "REST APIs"},
    },
    2: {
        "name": "Priya Kumar",
        "years_experience": 2,
        "skills": {"Excel", "SQL", "Power BI", "Python"},
    },
    3: {
        "name": "Arun Kumar",
        "years_experience": 5,
        "skills": {"Python", "TensorFlow", "PyTorch", "scikit-learn"},
    },
    4: {
        "name": "Sneha Reddy",
        "years_experience": 0,
        "skills": {"Java", "Python", "HTML", "CSS"},
    },
    5: {
        "name": "Vikram Patel",
        "years_experience": 7,
        "skills": {"Java", "Spring Boot", "AWS", "Docker", "Kubernetes"},
    },
}


def normalize_skills(skills):
    """Normalize skill names for case- and whitespace-insensitive comparison."""
    return {
        " ".join(str(skill).strip().lower().split())
        for skill in skills
    }


def evaluate_extraction(output, resume_id):
    """
    Compare the model output with the known expected answer for this dataset.

    Exact-set skill comparison detects both missing and extra skills.
    """
    if resume_id not in EXPECTED_RESULTS:
        raise ValueError(f"No expected result found for resume id: {resume_id}")

    expected = EXPECTED_RESULTS[resume_id]

    name_correct = (
        output.name.strip().casefold()
        == expected["name"].strip().casefold()
    )
    experience_correct = (
        output.years_experience == expected["years_experience"]
    )

    actual_skills = normalize_skills(output.skills)
    expected_skills = normalize_skills(expected["skills"])

    missing_skills = sorted(expected_skills - actual_skills)
    extra_skills = sorted(actual_skills - expected_skills)
    skills_correct = actual_skills == expected_skills

    extraction_correct = (
        name_correct and experience_correct and skills_correct
    )

    return {
        "name_correct": name_correct,
        "experience_correct": experience_correct,
        "skills_correct": skills_correct,
        "missing_skills": missing_skills,
        "extra_skills": extra_skills,
        "extraction_correct": extraction_correct,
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

Confidence is the model's own estimated certainty in the complete
extraction. Do not treat confidence as proof of correctness.
Use 0 years for freshers. Do not invent information or skills.
Do not include explanations or Markdown.

Resume:
{item['resume']}
"""

        try:
            raw = get_response(prompt, json_mode=True)
            parsed = json.loads(raw)
            validated = ResumeOutputWithConfidence.model_validate(parsed)

            evaluation = evaluate_extraction(validated, item["id"])

            result = {
                "id": item["id"],
                "valid": True,
                "output": validated.model_dump(),
                "evaluation": evaluation,
            }

        except Exception as error:
            result = {
                "id": item["id"],
                "valid": False,
                "error": str(error),
            }

        results.append(result)

        if result["valid"]:
            print(
                f"\nResume {item['id']}: "
                f"Valid=True | "
                f"Confidence={result['output']['confidence']} | "
                f"Extraction Correct="
                f"{result['evaluation']['extraction_correct']}"
            )
        else:
            print(f"\nResume {item['id']}: Valid=False")
            print(f"Error: {result['error']}")

    valid_results = [item for item in results if item["valid"]]
    correct_results = [
        item
        for item in valid_results
        if item["evaluation"]["extraction_correct"]
    ]

    average_confidence = (
        sum(item["output"]["confidence"] for item in valid_results)
        / len(valid_results)
        if valid_results else 0
    )
    extraction_accuracy = (
        len(correct_results) / len(valid_results) * 100
        if valid_results else 0
    )

    summary = {
        "total_resumes": len(results),
        "valid_outputs": len(valid_results),
        "invalid_outputs": len(results) - len(valid_results),
        "correct_extractions": len(correct_results),
        "extraction_accuracy": round(extraction_accuracy, 2),
        "average_confidence": round(average_confidence, 3),
        "confidence_is_calibrated": False,
        "confidence_note": (
            "A single small test set cannot establish calibration. "
            "Compare confidence with accuracy over many examples and "
            "confidence ranges before claiming calibration."
        ),
    }

    final_results = {
        "summary": summary,
        "details": results,
    }

    results_dir = Path("results")
    results_dir.mkdir(parents=True, exist_ok=True)
    output_path = results_dir / "confidence_results.json"
    output_path.write_text(
        json.dumps(final_results, indent=4, ensure_ascii=False),
        encoding="utf-8",
    )

    print("\n" + "=" * 60)
    print("CONFIDENCE TEST SUMMARY")
    print("=" * 60)
    print(json.dumps(summary, indent=4))
    print("\nResults saved to:", output_path)


if __name__ == "__main__":
    run_confidence_test()
