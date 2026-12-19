# Structured Output and Common Mistakes

## Project Overview

This project explores how prompt design and structured output techniques affect the reliability of Large Language Model (LLM) responses.

The experiments use a local Ollama model, `qwen2.5:0.5b`, to extract structured information from resume paragraphs, compare plain prompting with JSON mode, validate outputs using Python's `json` module and Pydantic, and evaluate how improved prompts perform compared with poorly designed prompts.

The project also includes a bonus experiment that adds a confidence field to the extracted information and evaluates whether the model's confidence scores are meaningful.

## Objectives

The project covers the following objectives:

1. Extract structured resume information from five sample resumes.
2. Compare plain prompting with JSON mode using `response_format`.
3. Count invalid JSON responses.
4. Validate model responses using `json.loads()` and Pydantic.
5. Identify four common prompt-writing mistakes.
6. Rewrite each bad prompt into an improved prompt.
7. Compare the results of bad and improved prompts.
8. Test whether adding a confidence field produces meaningful confidence scores.

## Technologies Used

| Technology | Purpose |
|---|---|
| Python 3.14 | Main programming language |
| Ollama | Running the LLM locally |
| Qwen 2.5 0.5B | Language model |
| OpenAI-compatible API | Communicating with Ollama |
| JSON | Structured data representation |
| Pydantic | Data validation |
| `json` module | JSON parsing and validation |
| Requests / OpenAI client | Model communication |
| Git and GitHub | Version control and project hosting |

## Model Configuration

| Setting | Value |
|---|---|
| Provider | Ollama |
| Model | `qwen2.5:0.5b` |
| API endpoint | `http://localhost:11434/v1` |
| Execution | Local machine |
| Language | Python |

The experiments use plain prompting for both bad and improved prompt groups so that the comparison focuses on prompt wording rather than the additional effect of JSON mode.

## Project Structure

```text
Structured Output and Common Mistakes/
│
├── data/
│   └── resumes.json
│
├── prompts/
│   ├── bad_prompts.json
│   └── improved_prompts.json
│
├── results/
│   ├── structured_output_results.json
│   ├── prompt_comparison.json
│   └── confidence_results.json
│
├── src/
│   ├── __init__.py
│   ├── schemas.py
│   ├── model_client.py
│   ├── structured_output.py
│   ├── prompt_experiments.py
│   └── confidence_test.py
│
├── .gitignore
├── main.py
├── requirements.txt
└── README.md
```

## Dataset

The project uses five sample resume paragraphs.

| Resume | Name | Years of Experience | Skills |
|---|---|---:|---|
| 1 | Rahul Sharma | 3 | Python, SQL, Django, REST APIs |
| 2 | Priya Kumar | 2 | Excel, SQL, Power BI, Python |
| 3 | Arun Kumar | 5 | Python, TensorFlow, PyTorch, scikit-learn |
| 4 | Sneha Reddy | 0 | Java, Python, HTML, CSS |
| 5 | Vikram Patel | 7 | Java, Spring Boot, AWS, Docker, Kubernetes |

The expected output for each resume contains three fields:

- `name`: Candidate's name.
- `skills`: List of technical skills.
- `years_experience`: Number of years of professional experience.

## 1. Pydantic Schema

The project uses Pydantic to validate the structure and data types of the extracted information.

```python
from pydantic import BaseModel, Field


class ResumeOutput(BaseModel):
    name: str
    skills: list[str]
    years_experience: int = Field(ge=0)


class ResumeOutputWithConfidence(ResumeOutput):
    confidence: float = Field(ge=0.0, le=1.0)
```

### Validation Rules

| Field | Expected Type | Validation |
|---|---|---|
| name | String | Must contain a name |
| skills | List of strings | Must contain skill names |
| years_experience | Integer | Must be zero or greater |
| confidence | Float | Must be between 0.0 and 1.0 |

Pydantic checks whether the response follows the expected schema. It does not independently guarantee that the extracted information is factually correct.

## 2. Plain Prompting vs JSON Mode

### Experiment

The same five resume paragraphs were processed using two approaches:

**Plain prompting**

The model was instructed to return JSON, but no JSON response format constraint was enabled.

**JSON mode**

The model was instructed to return JSON, and JSON mode was enabled through the API's `response_format` option.

### Results

| Metric | Plain Prompting | JSON Mode |
|---|---:|---:|
| Total resumes | 5 | 5 |
| Raw valid JSON | 0 | 5 |
| Raw invalid JSON | 5 | 0 |
| Recoverable JSON | 5 | 5 |
| Pydantic-valid outputs | 5 | 5 |
| Pydantic validation success | 100% | 100% |

### Observations

- Plain prompting produced responses wrapped in Markdown code fences.
- These responses failed strict JSON parsing because the raw output contained additional formatting.
- After removing the Markdown fences, all five responses could be parsed successfully.
- JSON mode returned valid raw JSON for all five resumes.
- Both approaches produced five Pydantic-valid outputs after parsing.

**Conclusion:** JSON mode was more reliable for producing directly parseable JSON. Plain prompting also produced usable results, but required an additional JSON-cleaning step.

## 3. Common Prompt-Writing Mistakes

Four common prompt-writing mistakes were tested.

### Mistake 1: Vague Instructions

**Bad prompt:**

```text
Read this resume and get the information.
```

**Problem:**

- Does not clearly specify which information to extract.
- Does not define the expected output structure.
- Leaves too much room for interpretation.

**Improved prompt:**

```text
Extract the candidate's name, technical skills,
and total years of professional experience from
the resume.

Return the result as a JSON object with these fields:
name, skills, and years_experience.

Use a string for name, a list of strings for skills,
and an integer for years_experience.

If the candidate is a fresher, return 0 years.
Do not add explanations or additional fields.
```

### Mistake 2: No Output Format

**Bad prompt:**

```text
Identify the candidate's name, skills,
and years of experience.
```

**Problem:**

- Does not specify JSON or another structured format.
- The model may return a paragraph or bullet points.
- Automated parsing becomes difficult.

**Improved prompt:**

```text
Extract the candidate's name, skills,
and years of professional experience.

Return only a JSON object using this structure:

{
  "name": "Candidate Name",
  "skills": ["Skill 1", "Skill 2"],
  "years_experience": 3
}

Do not include Markdown fences or explanatory text.
```

### Mistake 3: No Examples

**Bad prompt:**

```text
Extract the resume details and return JSON.
```

**Problem:**

- Does not demonstrate the expected structure.
- Does not explain how to handle a fresher.
- May produce inconsistent field values.

**Improved prompt:**

```text
Extract the candidate's name, skills,
and years of professional experience.

Example:

Input:
"Anita has 2 years of experience working with
Python and SQL."

Output:
{
  "name": "Anita",
  "skills": ["Python", "SQL"],
  "years_experience": 2
}

For a fresher, use 0 for years_experience.

Now extract the information from the supplied resume.
Return only the JSON object.
```

### Mistake 4: Conflicting Instructions

**Bad prompt:**

```text
Return only JSON. Explain your answer in detail
and include a summary after the JSON.
```

**Problem:**

- Requests JSON only but also asks for an explanation.
- The instructions conflict.
- The response may contain extra text that prevents JSON parsing.

**Improved prompt:**

```text
Extract the candidate's name, technical skills,
and years of professional experience.

Return exactly one JSON object with these fields:
name, skills, and years_experience.

Do not include explanations, summaries,
Markdown formatting, or any text outside the JSON object.

For a fresher, use 0 for years_experience.
```

## 4. Bad Prompts vs Improved Prompts

### Experiment Method

- Four prompt categories were tested.
- Five resumes were used for each category.
- Both groups used plain prompting.
- JSON mode was disabled in both groups to isolate the effect of prompt wording.
- Each group therefore contained 20 attempted tests.

### Overall Results

| Metric | Bad Prompts | Improved Prompts |
|---|---:|---:|
| Total attempted tests | 20 | 20 |
| Raw valid JSON | 0 | 5 |
| Raw invalid JSON | 20 | 15 |
| Recoverable JSON | 4 | 20 |
| Pydantic-valid outputs | 0 | 20 |
| Pydantic validation success | 0% | 100% |
| Timeouts | 2 | 0 |

**Important distinction:** Although all 20 improved-prompt responses were recoverable and passed Pydantic validation, only 5 responses were valid raw JSON without any cleanup. The remaining 15 required JSON recovery before validation.

### Category-Level Results

| Prompt Category | Bad Prompt: Recoverable JSON | Bad Prompt: Pydantic Valid | Improved Prompt: Recoverable JSON | Improved Prompt: Pydantic Valid |
|---|---:|---:|---:|---:|
| Vague instruction | 0/5 | 0/5 | 5/5 | 5/5 |
| No output format | 0/5 | 0/5 | 5/5 | 5/5 |
| No examples | 0/5 | 0/5 | 5/5 | 5/5 |
| Conflicting instructions | 4/5 attempted responses | 0/5 | 5/5 | 5/5 |
| **Total** | **4/20** | **0/20** | **20/20** | **20/20** |

The bad-prompt experiment also encountered two request timeouts: one in the no-examples category and one in the conflicting-instructions category.

### Observations

1. Bad prompts produced inconsistent responses and failed Pydantic validation.
2. Improved prompts clearly specified the extraction fields and expected output structure.
3. Improved prompts achieved 20 out of 20 Pydantic-valid outputs.
4. Improved prompts also reduced the number of timeouts in this experiment.
5. However, 15 improved-prompt responses still required JSON recovery.

### Conclusion

The experiment demonstrates that clear instructions, explicit output formats, and consistent constraints can improve structured extraction reliability.

The improved prompts achieved a 100% Pydantic validation success rate, compared with 0% for the bad prompts in this experiment.

These results apply to this particular model, dataset, and experiment; they should not be treated as a guarantee of the same performance on other models or datasets.

## 5. Bonus Experiment: Confidence Field

### Objective

The bonus experiment adds a `confidence` field to the extracted resume information.

The confidence value must be between `0.0` and `1.0`.

Example:

```json
{
  "name": "Rahul Sharma",
  "skills": ["Python", "SQL", "Django"],
  "years_experience": 3,
  "confidence": 1.0
}
```

### Results

| Metric | Result |
|---|---:|
| Total resumes | 5 |
| Valid outputs | 5 |
| Invalid outputs | 0 |
| Evaluator-correct extractions | 5 |
| Extraction accuracy | 100% |
| Average confidence | 0.8 |
| Confidence calibrated | No |

### Observations

- All five outputs passed validation.
- All five extractions were correct according to the experiment's evaluator.
- The average confidence score was 0.8.
- The confidence experiment did not demonstrate reliable confidence calibration.

### Why Confidence Is Not Necessarily Reliable

A model can produce a high confidence score even when its answer is incorrect. A confidence field is a model-generated estimate, not proof that the answer is correct.

A larger dataset and comparison between confidence scores and actual correctness would be required to evaluate calibration more reliably.

**Conclusion:** Adding a confidence field is technically possible, but this small experiment does not establish that the model's confidence scores are well calibrated.

## 6. JSON Parsing and Validation

The project uses two levels of validation.

### Level 1: JSON Parsing

```python
import json

data = json.loads(model_response)
```

This checks whether the response is valid JSON.

### Level 2: Pydantic Validation

```python
validated_data = ResumeOutput.model_validate(data)
```

This checks whether the parsed data follows the expected schema.

### JSON Recovery

The project also attempts to recover JSON from responses containing Markdown code fences or additional formatting.

This allows responses that fail strict parsing to be cleaned and parsed again.

The project reports raw JSON validity separately from recoverable JSON validity so that cleanup does not hide formatting problems.

## 7. How to Run the Project

### Prerequisites

Install:

- Python 3.14
- Ollama
- Git

### Step 1: Clone the Repository

```bash
git clone https://github.com/kalyanasundar66/Week4_Day3_SecondHalf-Task-2-Structured-Output-and-Common-Mistakes.git
```

### Step 2: Navigate to the Project

```bash
cd Week4_Day3_SecondHalf-Task-2-Structured-Output-and-Common-Mistakes
```

### Step 3: Create a Virtual Environment

Windows PowerShell:

```powershell
python -m venv .venv
```

### Step 4: Activate the Virtual Environment

```powershell
.venv\Scripts\Activate.ps1
```

### Step 5: Install Dependencies

```powershell
python -m pip install --upgrade pip
pip install -r requirements.txt
```

### Step 6: Start Ollama

Make sure Ollama is installed and running.

Pull the model:

```powershell
ollama pull qwen2.5:0.5b
```

Check the installed model:

```powershell
ollama list
```

### Step 7: Run the Project

```powershell
python main.py
```

Select the appropriate menu option to run an individual experiment or all experiments.

## 8. Results Files

The experiment results are saved in the `results/` directory.

| File | Description |
|---|---|
| `structured_output_results.json` | Plain prompting vs JSON mode results |
| `prompt_comparison.json` | Bad prompts vs improved prompts results |
| `confidence_results.json` | Confidence field experiment results |

These files preserve the experiment outputs and summary metrics for review.

## 9. Key Learnings

1. JSON mode can improve the reliability of producing machine-readable JSON.
2. Clear and specific prompts reduce ambiguity.
3. Explicit output schemas make automated validation easier.
4. Examples can demonstrate the expected response structure.
5. Conflicting instructions can make responses harder to parse and validate.
6. JSON parsing and Pydantic validation check different aspects of an output.
7. A schema-valid response is not necessarily factually correct.
8. Model-generated confidence scores should not automatically be treated as calibrated probabilities.

## 10. Limitations

- The experiments use a small dataset of only five resumes.
- The model used is a small local model, `qwen2.5:0.5b`.
- Results may differ with larger models and different datasets.
- Some plain-prompting responses require JSON cleanup.
- Pydantic validation checks structure and data types, not complete factual correctness.
- The confidence experiment is too small to establish reliable calibration.
- Results may vary between model runs.

## 11. Final Conclusion

This project demonstrates how structured output techniques and better prompt design can improve the reliability of LLM-based information extraction.

The comparison between plain prompting and JSON mode showed that JSON mode produced valid raw JSON for all five resumes, while plain prompting required additional cleanup.

The bad-prompt and improved-prompt experiments showed a significant improvement in schema validation success, from 0% to 100% in the tested dataset.

The bonus confidence experiment successfully added a confidence field, but the results did not establish reliable confidence calibration.

Overall, the project demonstrates the importance of clear instructions, structured response formats, JSON parsing, and schema validation when building reliable LLM applications.

## GitHub Repository

**Repository:**  
https://github.com/kalyanasundar66/Week4_Day3_SecondHalf-Task-2-Structured-Output-and-Common-Mistakes

**Project:** Structured Output and Common Mistakes

**Status:** Core assignment requirements and bonus confidence experiment implemented and documented.