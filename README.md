# Structured Output and Common Mistakes

## 1. Project Overview

This project explores how structured prompting and output constraints improve the reliability of Large Language Model (LLM) responses.

The experiments use Ollama with the `qwen2.5:0.5b` model to extract structured information from five sample resumes. The project compares plain prompting with JSON mode, evaluates common prompting mistakes, validates responses using Python's `json` module and Pydantic, and tests whether adding a confidence field provides meaningful information.

## 2. Objectives

- Extract candidate information from five sample resume paragraphs.
- Compare plain prompting with JSON mode using `response_format`.
- Count invalid JSON outputs.
- Validate outputs using `json.loads()` and Pydantic.
- Demonstrate four common prompting mistakes and their improved versions.
- Compare bad and improved prompts using the same resume dataset.
- Test an additional confidence field and evaluate its usefulness.

## 3. Technologies and Model Configuration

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

**Model configuration**

- Model: `qwen2.5:0.5b`
- Provider: Ollama
- API endpoint: `http://localhost:11434/v1`
- Temperature: 0
- Execution: Local machine

## 4. Project Structure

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

## 5. Dataset

Five sample resume paragraphs were used for the experiments.

| ID | Candidate | Experience | Skills |
|---|---|---:|---|
| 1 | Rahul Sharma | 3 years | Python, SQL, Django, REST APIs |
| 2 | Priya Kumar | 2 years | Excel, SQL, Power BI, Python |
| 3 | Arun Kumar | 5 years | Python, TensorFlow, PyTorch, scikit-learn |
| 4 | Sneha Reddy | 0 years | Java, Python, HTML, CSS |
| 5 | Vikram Patel | 7 years | Java, Spring Boot, AWS, Docker, Kubernetes |

The dataset includes a fresher profile with zero years of professional experience to test whether the model handles entry-level candidates correctly.

## 6. Experiment 1: Plain Prompting vs JSON Mode

### Objective

Extract the following fields from each resume:

- `name`: string
- `skills`: array of strings
- `years_experience`: integer

The experiment compares normal text generation with JSON mode using the same five resumes.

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

Each model response is evaluated through three stages:

1. **Raw JSON validation:** Check whether the original response can be parsed directly using `json.loads()`.
2. **JSON recovery:** Attempt to recover JSON when the response contains formatting such as Markdown code fences.
3. **Pydantic validation:** Check whether the recovered data follows the required schema and data types.

### Results

| Metric | Plain Prompting | JSON Mode |
|---|---:|---:|
| Total resumes | 5 | 5 |
| Raw JSON valid | 0/5 | 5/5 |
| Raw JSON invalid | 5/5 | 0/5 |
| Recoverable JSON | 5/5 | 5/5 |
| Pydantic valid | 5/5 | 5/5 |

### Observations

1. Plain prompting produced responses that were not directly parseable as raw JSON.
2. All five plain-prompting responses contained recoverable JSON.
3. JSON mode returned valid raw JSON for all five resumes.
4. All ten outputs passed Pydantic validation after parsing or recovery.

### Conclusion

JSON mode produced more consistent machine-readable output than plain prompting in this experiment. However, valid JSON and successful schema validation do not automatically guarantee factual correctness.

## 7. Experiment 2: Bad Prompts vs Improved Prompts

### Objective

Demonstrate how common prompting mistakes affect structured output and compare them with improved prompts.

Four common prompting mistakes were tested:

1. Vague instruction
2. No output format
3. No examples
4. Conflicting instructions

Each prompt category was tested against the same five resumes.

- Four categories × five resumes = 20 bad-prompt tests.
- Four categories × five resumes = 20 improved-prompt tests.
- Total attempted tests = 40.

**Experimental control:** Both bad and improved prompts use plain text generation. JSON mode is disabled for this comparison so that the experiment focuses on prompt wording rather than mixing prompt improvements with JSON-mode enforcement.

### 7.1 Common Prompting Mistakes

| Mistake | Bad Prompt Approach | Improved Prompt Approach |
|---|---|---|
| Vague instruction | Ask the model to process or understand a resume without specifying fields. | Explicitly request name, skills, and years of experience. |
| No output format | Ask for candidate information without specifying JSON. | Specify JSON output and the required field names and types. |
| No examples | Provide instructions without showing the expected structure. | Include an example demonstrating the required JSON structure. |
| Conflicting instructions | Give contradictory requirements about the response format. | Use one consistent instruction and one clearly defined output format. |

### 7.2 Overall Results

| Metric | Bad Prompts | Improved Prompts |
|---|---:|---:|
| Total attempted tests | 20 | 20 |
| Raw valid JSON | 0 | 5 |
| Raw invalid JSON | 20 | 15 |
| Recoverable JSON | 4 | 20 |
| Pydantic valid | 0 | 20 |
| Pydantic success rate | 0% | 100% |
| Request timeouts | 2 | 0 |

**Note:** The two bad-prompt timeouts are included in the 20 attempted tests and counted as unsuccessful. The improved-prompt results show that all 20 responses could be recovered and passed Pydantic validation, even though 15 were not directly parseable as raw JSON.

### 7.3 Category-Level Results

| Prompt Category | Bad Pydantic Valid | Improved Pydantic Valid |
|---|---:|---:|
| Vague instruction | 0/5 | 5/5 |
| No output format | 0/5 | 5/5 |
| No examples | 0/5 | 5/5 |
| Conflicting instructions | 0/5 | 5/5 |
| **Total** | **0/20** | **20/20** |

### 7.4 Observations

1. Bad prompts produced inconsistent or unusable responses, with no outputs passing Pydantic validation.
2. Improved prompts achieved 100% Pydantic validation success.
3. Only five improved responses were directly valid raw JSON; the remaining 15 required JSON recovery.
4. Two requests using bad prompts timed out.
5. Explicit field names, data types, examples, and consistent instructions helped improve the output structure.

### Conclusion

Improved prompts achieved 100% Pydantic validation success compared with 0% for bad prompts in this experiment.

The comparison used plain prompting for both groups, helping isolate the effect of prompt wording. Nevertheless, the results are based on a small dataset and one local model.

## 8. Experiment 3: Bonus Challenge – Confidence Field

### Objective

Extend the output schema by adding a confidence field and evaluate whether the model's confidence values provide meaningful information.

### Extended Pydantic Schema

```python
from pydantic import BaseModel, Field

class ResumeOutput(BaseModel):
    name: str
    skills: list[str]
    years_experience: int = Field(ge=0)

class ResumeOutputWithConfidence(ResumeOutput):
    confidence: float = Field(ge=0.0, le=1.0)
```

### Example Output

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

1. All five responses passed schema validation.
2. The basic evaluator marked all five extractions as correct.
3. Every response returned a confidence value of `1.0`.
4. The confidence value did not vary across the five resumes.
5. The experiment did not demonstrate reliable confidence calibration.

### Conclusion

Adding a confidence field is technically possible, and all five outputs passed validation. However, returning `1.0` for every resume does not demonstrate that the model can estimate its confidence reliably.

A larger evaluation dataset containing both correct and incorrect predictions would be required to assess confidence calibration properly.

## 9. Overall Experiment Summary

| Experiment | Main Result |
|---|---|
| Plain prompting | 0/5 raw JSON valid; 5/5 recoverable and Pydantic-valid |
| JSON mode | 5/5 raw JSON valid and Pydantic-valid |
| Bad prompts | 0/20 Pydantic-valid; 2 timeouts |
| Improved prompts | 20/20 recoverable and Pydantic-valid |
| Confidence experiment | 5/5 valid and evaluator-correct; confidence not calibrated |

## 10. Key Learnings

1. Explicit output instructions help models produce predictable structured responses.
2. JSON mode improves machine-readable output consistency.
3. Markdown code fences can cause strict JSON parsing failures even when the enclosed JSON is valid.
4. Pydantic helps enforce required fields and data types.
5. Schema validation does not guarantee factual correctness.
6. Vague and conflicting prompts can produce inconsistent or unusable outputs.
7. Confidence values should be evaluated against actual prediction correctness rather than accepted at face value.
8. Experiments should control variables to distinguish prompt improvements from output-mode improvements.

## 11. Generated Result Files

The project saves experiment outputs in the `results/` directory.

| File | Description |
|---|---|
| `structured_output_results.json` | Plain prompting and JSON mode results |
| `prompt_comparison.json` | Bad-prompt and improved-prompt comparison |
| `confidence_results.json` | Confidence field experiment and evaluation |

These files contain the detailed outputs and validation results generated by the experiments.

## 12. Installation and Execution

### Prerequisites

- Python 3.14
- Ollama installed
- Qwen2.5:0.5b model downloaded
- Git installed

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

Activate it on Windows PowerShell:

```powershell
.venv\Scripts\Activate.ps1
```

### Step 4: Install dependencies

```powershell
python -m pip install -r requirements.txt
```

### Step 5: Download the model

```powershell
ollama pull qwen2.5:0.5b
```

### Step 6: Ensure Ollama is running

Make sure the Ollama service is running before executing the Python application.

### Step 7: Run the project

```powershell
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

## 13. Limitations

- The experiments use only five sample resumes.
- The model is a small local model (`qwen2.5:0.5b`).
- Some bad-prompt requests timed out.
- The prompt comparison uses one model and a small dataset, so results may not generalize to other models.
- Improved prompts still produced 15 responses that required JSON recovery.
- Pydantic checks schema compliance, not factual correctness.
- The factual evaluator used in the confidence experiment is basic and has limited coverage.
- A constant confidence score of 1.0 does not establish confidence calibration.
- Results may differ with other models, prompts, and execution environments.

## 14. Conclusion

This project demonstrates how structured prompting, JSON mode, and Pydantic validation can improve the consistency and usability of LLM-generated outputs.

Plain prompting produced recoverable JSON for all five resumes, but the responses were not directly parseable as raw JSON. JSON mode returned valid raw JSON for all five resumes.

The common-mistakes experiment showed that improved prompt wording substantially increased schema validation success. Both bad and improved prompts used plain text generation, allowing the comparison to focus on prompt quality. Improved prompts achieved 20/20 Pydantic-valid outputs, although 15 required JSON recovery.

Finally, the confidence experiment showed that adding a confidence field is possible, but a constant confidence score of 1.0 does not demonstrate meaningful calibration.

**Overall, reliable structured output requires clear instructions, appropriate output constraints, schema validation, and independent factual verification.**

---

**Repository:** [Structured Output and Common Mistakes – GitHub](https://github.com/kalyanasundar66/Week4_Day3_SecondHalf-Task-2-Structured-Output-and-Common-Mistakes)

**Model:** `qwen2.5:0.5b`  
**Environment:** Python 3.14 + Ollama  
**Status:** Experiments executed; results documented.