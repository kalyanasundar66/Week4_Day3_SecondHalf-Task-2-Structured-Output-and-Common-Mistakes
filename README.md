# Structured Output and Common Mistakes

## Project Overview

This project explores how structured prompting and output constraints improve the reliability of Large Language Model (LLM) responses.

The experiment uses Ollama with the `qwen2.5:0.5b` model to extract structured information from five sample resumes. It compares plain prompting with JSON mode, evaluates common prompting mistakes, validates model responses using Python's `json` module and Pydantic, and tests whether a confidence field provides meaningful information.

## Objectives

- Extract candidate information from five resume paragraphs.
- Compare plain prompting with JSON mode using `response_format`.
- Count invalid JSON outputs.
- Validate model responses using `json.loads()` and Pydantic.
- Demonstrate four common prompting mistakes and their improved versions.
- Compare the results of bad and improved prompts.
- Test an additional confidence field and evaluate its usefulness.

## Tech Stack

| Technology | Purpose |
|---|---|
| Python 3.14 | Main programming language |
| Ollama | Run the LLM locally |
| Qwen2.5:0.5b | Language model |
| OpenAI-compatible API | Communicate with Ollama |
| Pydantic | Schema validation |
| JSON | Structured data storage |
| VS Code | Development environment |
| Git and GitHub | Version control and project hosting |

## Model Configuration

- **Model:** `qwen2.5:0.5b`
- **Provider:** Ollama
- **API endpoint:** `http://localhost:11434/v1`
- **Temperature:** 0
- **Execution:** Local machine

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
│   ├── schemas.py
│   ├── model_client.py
│   ├── structured_output.py
│   ├── prompt_experiments.py
│   └── confidence_test.py
│
├── main.py
├── requirements.txt
├── .gitignore
└── README.md
```

## Dataset

Five sample resume paragraphs were used for the experiments.

| ID | Candidate | Experience | Skills |
|---|---|---:|---|
| 1 | Rahul Sharma | 3 years | Python, SQL, Django, REST APIs |
| 2 | Priya Kumar | 2 years | Excel, SQL, Power BI, Python |
| 3 | Arun Kumar | 5 years | Python, TensorFlow, PyTorch, scikit-learn |
| 4 | Sneha Reddy | 0 years | Java, Python, HTML, CSS |
| 5 | Vikram Patel | 7 years | Java, Spring Boot, AWS, Docker, Kubernetes |

The dataset includes an entry-level candidate with zero professional experience to test whether the model handles fresher profiles correctly.

## 1. Structured Output: Plain Prompting vs JSON Mode

### Objective

Extract the following fields from each resume:

- `name`: string
- `skills`: array of strings
- `years_experience`: integer

The experiment compares normal text generation with JSON mode.

### Example JSON Output

```json
{
  "name": "Rahul Sharma",
  "skills": [
    "Python",
    "SQL",
    "Django",
    "REST APIs"
  ],
  "years_experience": 3
}
```

### Validation Process

Each response is evaluated through three stages:

1. **Raw JSON validation:** Use `json.loads()` to check whether the original response is valid JSON without modification.
2. **JSON recovery:** If raw parsing fails, remove Markdown code fences or extract the JSON object from surrounding text and attempt parsing again.
3. **Pydantic validation:** Validate the parsed data against the required schema.

This separates formatting problems from schema validation problems.

### Results

| Metric | Plain Prompting | JSON Mode |
|---|---:|---:|
| Total resumes | 5 | 5 |
| Valid raw JSON | 0 | 5 |
| Invalid raw JSON | 5 | 0 |
| Recoverable JSON | 5 | 5 |
| Pydantic valid | 5 | 5 |
| Pydantic success rate | 100% | 100% |

### Observations

**Plain prompting:**

- All five responses contained JSON wrapped in Markdown code fences.
- Strict `json.loads()` parsing failed on all five original responses.
- Removing the Markdown fences made all five responses parseable.
- All five recovered outputs passed Pydantic validation.

**JSON mode:**

- All five responses were returned as raw JSON objects.
- No Markdown cleanup was required.
- All five outputs passed JSON parsing and Pydantic validation.

### Conclusion

JSON mode improved output-format consistency by returning machine-readable JSON directly. Plain prompting also produced recoverable structured information, but additional preprocessing was required.

## 2. Common Prompting Mistakes

### Objective

Test four common prompting mistakes using the same five resumes, then compare the results with improved prompts.

The four mistakes are:

1. Vague instruction
2. No output format
3. No examples
4. Conflicting instructions

Each category was tested with five resumes, giving 20 bad-prompt tests and 20 improved-prompt tests.

### A. Vague Instruction

**Bad prompt:**

```text
Read this resume and tell me about the candidate.
```

**Problem:**

The instruction does not specify which fields to extract or how the response should be structured.

**Improved prompt:**

```text
Extract the candidate's name, skills, and
years of professional experience.

Return a JSON object with exactly these fields:
- name: string
- skills: array of strings
- years_experience: integer

Use 0 for freshers.
Do not invent information.
```

**Observation:**

The bad prompt generated descriptive text rather than the required JSON structure. The improved prompt produced recoverable JSON that passed Pydantic validation for all five resumes. However, the raw responses still failed strict JSON parsing.

### B. No Output Format

**Bad prompt:**

```text
Extract the candidate's name, skills,
and experience from this resume.
```

**Problem:**

The model is not told whether to return JSON, plain text, a table, or another format.

**Improved prompt:**

```text
Extract the candidate's information.

Return only a JSON object:
{
  "name": "string",
  "skills": ["string"],
  "years_experience": 0
}

Use the exact field names and data types.
Do not add explanations.
```

**Observation:**

The improved prompt produced recoverable JSON and passed Pydantic validation for all five resumes. However, strict raw JSON parsing failed for all five responses.

### C. No Examples

**Bad prompt:**

```text
Process this resume and provide candidate information.
```

**Problem:**

The instruction does not provide a clear example of the expected output or specify the required structure.

**Improved prompt:**

```text
Extract resume information using this structure.

Example:
{
  "name": "Example Candidate",
  "skills": ["Python", "SQL"],
  "years_experience": 2
}

Now extract the same fields from the supplied resume.
Use the exact schema and do not invent information.
```

**Observation:**

The bad prompt produced invalid JSON for four returned responses, while one request timed out. The improved prompt produced raw valid JSON and passed Pydantic validation for all five resumes.

### D. Conflicting Instructions

**Bad prompt:**

```text
Extract the candidate information.

Use JSON, but explain your answer in paragraphs.
Use fields such as experience, languages, and skills.
Keep the response concise and include detailed explanations.
```

**Problem:**

The instructions conflict regarding output format, field names, and response style.

**Improved prompt:**

```text
Extract only the candidate's name, skills,
and years of professional experience.

Return one JSON object with exactly these fields:
- name
- skills
- years_experience

Do not include explanations, Markdown,
additional fields, or text outside the JSON object.
```

**Observation:**

The bad prompt produced four unsuccessful responses and one timeout. The improved prompt produced recoverable JSON and passed Pydantic validation for all five resumes, although strict raw JSON parsing failed for all five.

## 3. Bad Prompts vs Improved Prompts: Results

### Experiment Summary

The latest experiment used plain prompting for both bad and improved prompts. JSON mode was disabled for both versions.

| Metric | Bad Prompts | Improved Prompts |
|---|---:|---:|
| Total tests | 20 | 20 |
| Raw valid JSON | 0 | 5 |
| Raw invalid JSON | 20 | 15 |
| Recoverable JSON | 4 | 20 |
| Pydantic valid | 0 | 20 |
| Pydantic success rate | 0% | 100% |
| Request timeouts | 2 | 0 |

### Category-Level Results

| Prompt mistake | Bad prompt outcome | Improved prompt outcome |
|---|---|---|
| Vague instruction | 0/5 recoverable | 5/5 Pydantic-valid |
| No output format | 0/5 recoverable | 5/5 Pydantic-valid |
| No examples | 0/5 recoverable; 1 timeout | 5/5 raw JSON-valid and Pydantic-valid |
| Conflicting instructions | 4/5 recoverable; 1 timeout | 5/5 Pydantic-valid |

### Understanding the Results

The improved prompts increased Pydantic validation success from 0% to 100%.

They also increased recoverable JSON from 4/20 to 20/20.

However, only 5 of the 20 improved responses were valid raw JSON without preprocessing. The remaining 15 responses required JSON recovery, such as removing Markdown code fences or extracting the JSON object.

The bad-prompt experiment recorded two request timeouts:

- No examples: Resume 4.
- Conflicting instructions: Resume 3.

These timeouts were counted as unsuccessful tests in the summary.

### Experimental Control

In the latest version of the experiment, both bad and improved prompts use plain prompting:

```python
use_json_mode = False
```

This means the output mode is held constant across both groups.

Therefore, the comparison provides a better test of prompt wording than the earlier experiment, where the bad prompts used plain prompting and improved prompts used JSON mode.

### Important Observation: Schema Validity vs Factual Accuracy

Pydantic validates field names and data types. It does not independently verify whether the extracted information matches the original resume.

For example, a response can contain:

- The correct candidate name.
- A skills array containing strings.
- An integer for years of experience.

Yet the experience or skills may still be factually incorrect.

Therefore, structural validation and factual accuracy must be evaluated separately.

## 4. Bonus Experiment: Confidence Field

### Objective

Extend the output schema by adding a confidence field and evaluate whether the model's confidence values provide meaningful information.

### Extended JSON Schema

```json
{
  "name": "Rahul Sharma",
  "skills": [
    "Python",
    "SQL",
    "Django",
    "REST APIs"
  ],
  "years_experience": 3,
  "confidence": 1.0
}
```

### Confidence Field

- Data type: Float
- Minimum value: 0.0
- Maximum value: 1.0

### Results

| Metric | Result |
|---|---:|
| Total resumes | 5 |
| Valid outputs | 5 |
| Invalid outputs | 0 |
| Correct extractions | 5 |
| Extraction accuracy | 100% |
| Average confidence | 1.0 |
| Confidence calibrated | No |

### Observations

- All five responses passed schema validation.
- The evaluator marked all five extractions as correct.
- Every response returned a confidence value of 1.0.
- The confidence value did not vary across the five resumes.
- Calibration was not demonstrated by this experiment.

### Conclusion

The confidence field can be included in structured output, but a value of 1.0 for every response does not demonstrate reliable confidence estimation.

A larger evaluation dataset with difficult examples, incorrect predictions, and confidence-versus-accuracy comparisons would be needed to assess calibration properly.

## 5. Overall Results

| Experiment | Main Result |
|---|---|
| Plain prompting | 0/5 raw JSON valid; 5/5 recoverable and Pydantic-valid |
| JSON mode | 5/5 raw JSON valid and Pydantic-valid |
| Bad prompts | 0/20 Pydantic-valid; 4/20 recoverable |
| Improved prompts | 5/20 raw JSON-valid; 20/20 recoverable and Pydantic-valid |
| Confidence experiment | 5/5 valid and evaluator-correct; confidence not calibrated |

## 6. Key Learnings

1. Explicit output instructions help models produce predictable structured responses.
2. JSON mode improves machine-readable output consistency.
3. Markdown code fences can cause strict JSON parsing failures even when the enclosed JSON is valid.
4. Pydantic helps enforce required fields and data types.
5. Schema validation does not guarantee factual correctness.
6. Conflicting instructions and vague prompts can produce inconsistent or unusable outputs.
7. Confidence values should be evaluated against actual prediction correctness rather than accepted at face value.
8. Experiments should control variables to distinguish prompt improvements from output-mode improvements.

## 7. Generated Result Files

The project saves experiment outputs in the `results/` directory.

| File | Description |
|---|---|
| `structured_output_results.json` | Plain prompting and JSON mode results |
| `prompt_comparison.json` | Bad-prompt and improved-prompt comparison |
| `confidence_results.json` | Confidence field experiment and evaluation |

These files contain the detailed outputs and validation results used to prepare this report.

## 8. Installation and Execution

### Prerequisites

- Python 3.14
- Ollama installed and running
- Qwen2.5:0.5b model downloaded

### Step 1: Clone the repository

```bash
git clone https://github.com/kalyanasundar66/Week4_Day3_SecondHalf-Task-2-Structured-Output-and-Common-Mistakes.git
```

### Step 2: Navigate to the project

```bash
cd Week4_Day3_SecondHalf-Task-2-Structured-Output-and-Common-Mistakes
```

### Step 3: Create a virtual environment

```bash
python -m venv .venv
```

Activate it on Windows:

```powershell
.venv\Scripts\Activate.ps1
```

### Step 4: Install dependencies

```bash
pip install -r requirements.txt
```

### Step 5: Download the model

```bash
ollama pull qwen2.5:0.5b
```

### Step 6: Start Ollama

Ensure the Ollama service is running.

### Step 7: Run the project

```bash
python main.py
```

### Available Menu Options

```text
STRUCTURED OUTPUT AND COMMON MISTAKES

1. Compare plain prompting and JSON mode
2. Test bad prompts vs improved prompts
3. Test confidence field
4. Run all experiments
0. Exit
```

Select option `4` to execute all experiments.

## 9. Limitations

- The experiments use only five sample resumes.
- The model is a small local model (`qwen2.5:0.5b`).
- Some bad-prompt requests timed out.
- Improved prompts sometimes returned JSON wrapped in Markdown code fences, requiring recovery.
- Pydantic checks schema compliance, not factual correctness.
- The factual evaluator used in the confidence experiment is basic and has limited coverage.
- A constant confidence score of 1.0 does not establish confidence calibration.
- Results may differ with other models, prompts, and execution environments.

## 10. Conclusion

This project demonstrates how structured prompting, JSON mode, and Pydantic validation can improve the consistency and usability of LLM-generated outputs.

Plain prompting produced recoverable JSON for all five resumes, but Markdown code fences prevented direct parsing. JSON mode returned valid raw JSON for all five resumes.

The latest common-mistakes experiment showed that improved prompt wording increased Pydantic validation success from 0% to 100% when both groups used plain prompting. However, only 5 of the 20 improved responses were raw-valid JSON, demonstrating that recoverable JSON and directly parseable JSON are different outcomes.

Finally, the confidence experiment showed that adding a confidence field is technically possible, but meaningful calibration requires more extensive testing.

**Overall, reliable structured output requires clear instructions, controlled generation, schema validation, and independent factual verification.**

---

**Repository:** [Structured Output and Common Mistakes – GitHub](https://github.com/kalyanasundar66/Week4_Day3_SecondHalf-Task-2-Structured-Output-and-Common-Mistakes)

**Model:** `qwen2.5:0.5b`  
**Environment:** Python 3.14 + Ollama  
**Status:** Experiments completed and results documented.