# Structured Output and Common Mistakes

## 1. Project Overview

This project explores structured output generation using Large Language Models (LLMs). It demonstrates how prompt instructions and JSON mode affect the reliability of extracting structured information from resume paragraphs.

The project uses five sample resumes and compares plain prompting with JSON mode. It also evaluates weak prompts against improved prompts, validates model outputs using Python JSON parsing and Pydantic, and investigates whether a model-generated confidence score is meaningful.

### Objectives

- Extract candidate information from five resume paragraphs.
- Generate structured JSON using the schema `name`, `skills[]`, and `years_experience`.
- Compare plain prompting with JSON mode using `response_format`.
- Identify and correct four common prompt-writing mistakes.
- Validate outputs using `json.loads()` and Pydantic.
- Test a confidence field and evaluate its usefulness.

## 2. Technologies Used

| Technology | Purpose |
|---|---|
| Python 3.14 | Experiment implementation |
| Ollama | Local LLM execution |
| Qwen 2.5 0.5B | Language model |
| OpenAI Python SDK | Ollama-compatible API integration |
| JSON | Structured output format |
| Pydantic | Schema and type validation |
| python-dotenv | Environment configuration |

**Model:** `qwen2.5:0.5b`

**API endpoint:** `http://localhost:11434/v1`

## 3. Project Structure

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
├── src/
│   ├── __init__.py
│   ├── schemas.py
│   ├── model_client.py
│   ├── structured_output.py
│   ├── prompt_experiments.py
│   └── confidence_test.py
│
├── results/
│   ├── structured_output_results.json
│   ├── prompt_comparison.json
│   └── confidence_results.json
│
├── main.py
├── requirements.txt
├── README.md
└── .gitignore
```

## 4. Dataset Description

Five short resume paragraphs were used for the experiments.

| Resume | Candidate | Professional Experience | Example Skills |
|---|---|---:|---|
| 1 | Rahul Sharma | 3 years | Python, SQL, Django, REST APIs |
| 2 | Priya Kumar | 2 years | Excel, SQL, Power BI, Python |
| 3 | Arun Kumar | 5 years | Python, TensorFlow, PyTorch, scikit-learn |
| 4 | Sneha Reddy | 0 years | Java, Python, HTML, CSS |
| 5 | Vikram Patel | 7 years | Java, Spring Boot, AWS, Docker, Kubernetes |

The fourth resume represents a fresher with no professional experience. This tests whether the model can correctly represent zero years of experience.

## 5. Required JSON Schema

The expected output structure is:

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

### Pydantic Validation

The project uses a Pydantic model to validate the output structure.

```python
from pydantic import BaseModel, Field

class ResumeOutput(BaseModel):
    name: str
    skills: list[str]
    years_experience: int = Field(ge=0)
```

The bonus experiment extends this schema:

```python
class ResumeOutputWithConfidence(ResumeOutput):
    confidence: float = Field(ge=0.0, le=1.0)
```

The validation checks:
- `name` must be a string.
- `skills` must be a list of strings.
- `years_experience` must be a non-negative integer.
- `confidence` must be between 0 and 1.

**Important:** Pydantic checks the structure and data types. It does not independently guarantee that the extracted information matches the original resume.

## 6. Experiment 1: Plain Prompting vs JSON Mode

### Objective

Compare the model's ability to generate valid JSON using normal prompting and JSON mode.

### Methodology

The same five resumes were processed using two approaches:

1. Plain prompting: the model received a normal instruction to return resume information.
2. JSON mode: the model received a structured-output instruction with JSON mode enabled through `response_format`.

Every raw response was checked using Python's `json.loads()`.

### Results

| Method | Total Resumes | Valid JSON | Invalid JSON |
|---|---:|---:|---:|
| Plain prompting | 5 | 0 | 5 |
| JSON mode | 5 | 5 | 0 |

**Plain prompting invalid JSON rate: 100%**

**JSON mode invalid JSON rate: 0%**

### Observation

The plain-prompting responses contained valid-looking JSON surrounded by Markdown code fences, such as:

```text
```json
{
  "name": "Rahul Sharma",
  "skills": ["Python", "SQL"],
  "years_experience": 3
}
```
```

Although the content inside the fences was JSON, the complete raw response was not valid JSON. Consequently, strict `json.loads()` parsing failed.

JSON mode returned JSON objects without the Markdown fences, allowing all five responses to be parsed successfully.

### Conclusion

JSON mode improved machine-readable output reliability from 0/5 to 5/5 valid responses in this experiment.

This demonstrates the importance of structured output controls when building applications that consume LLM responses programmatically.

## 7. Experiment 2: Bad Prompts vs Improved Prompts

### Objective

Investigate four common prompt-writing mistakes and compare their outputs with improved prompts.

Four categories were tested:

1. Vague instruction
2. No output format
3. No examples
4. Conflicting instructions

Each category was tested against all five resumes using both a weak prompt and an improved prompt.

Total experiments:

- 4 prompt categories
- 5 resumes per category
- 2 prompt versions

**Total: 40 prompt tests (20 weak and 20 improved).**

### 7.1 Bad Prompt 1: Vague Instruction

**Problem:** The instruction does not clearly specify which information to extract or how to present it.

Example weak prompt:

```text
Read this resume and tell me about the candidate.
```

**Improved prompt:**

```text
Extract the candidate's information from the resume.

Return only a JSON object containing:
- name: candidate's full name
- skills: an array of technical skills
- years_experience: professional experience as a non-negative integer

Use 0 if the candidate has no professional experience.
Do not invent missing information.
Do not include explanations or Markdown code fences.
```

### 7.2 Bad Prompt 2: No Output Format

**Problem:** The model is not told which output structure or field names to use.

Example weak prompt:

```text
Extract the candidate's name, skills and experience.
```

**Improved prompt:**

```text
Extract the candidate's name, skills and years of professional experience.

Return the result using exactly this JSON structure:

{
  "name": "Candidate Name",
  "skills": ["Skill 1", "Skill 2"],
  "years_experience": 0
}

Use an integer for years_experience.
Return only the JSON object.
```

### 7.3 Bad Prompt 3: No Examples

**Problem:** The prompt does not demonstrate the expected output structure.

Example weak prompt:

```text
Process this resume and organize the candidate details.
```

**Improved prompt:**

```text
Extract candidate details from the resume.

Example:

Resume:
"Rahul Sharma is a Python developer with 3 years of experience.
He works with Python and SQL."

Expected output:
{
  "name": "Rahul Sharma",
  "skills": ["Python", "SQL"],
  "years_experience": 3
}

Now extract the information from the supplied resume.
Follow the same structure.
Do not invent information.
Return only JSON.
```

### 7.4 Bad Prompt 4: Conflicting Instructions

**Problem:** The prompt contains contradictory requirements, such as requesting JSON while also requesting a natural-language explanation or a different field structure.

Example weak prompt:

```text
Return the candidate information in JSON.
Also explain the candidate's experience in normal paragraphs.
Use any field names you prefer.
```

**Improved prompt:**

```text
Extract the candidate's information.

Return exactly one JSON object with these keys:
name, skills, years_experience.

Do not add any other keys.
Do not include Markdown, explanations, or text outside the JSON object.
Use only information supported by the resume.
```

### 7.5 Prompt Comparison Results

The following results were obtained from `results/prompt_comparison.json`.

| Metric | Bad Prompts | Improved Prompts |
|---|---:|---:|
| Total tests | 20 | 20 |
| Raw valid JSON | 0 | 20 |
| Raw invalid JSON | 20 | 0 |
| Recoverable JSON | 3 | 20 |
| Pydantic valid | 0 | 20 |
| Pydantic success rate | 0% | 100% |
| JSON mode used | No | Yes |

### Interpretation

**Bad prompts:**
- All 20 attempts failed strict raw JSON validation.
- Three responses contained JSON that could be recovered from the raw output, but did not satisfy the required schema.
- No weak-prompt response passed Pydantic validation.
- Two requests timed out during execution and were recorded as failed attempts.

**Improved prompts:**
- All 20 responses were valid JSON.
- All 20 passed the Pydantic schema validation.
- The improved prompts consistently produced the required output structure.

### Important Accuracy Limitation

A valid JSON response and a successful Pydantic validation do not necessarily mean the extracted information is factually correct.

For example, in the improved version of the "No output format" experiment:

- Arun Kumar's source resume states 5 years of experience and includes TensorFlow, PyTorch, and scikit-learn. One response returned 3 years and included SQL instead.
- Sneha Reddy's source resume indicates no professional experience. One response returned 3 years instead of 0.

Both responses passed structural validation because their values had the required data types.

Therefore, the reported 100% Pydantic success rate represents structural validity, not 100% factual extraction accuracy.

### Experimental Limitation

The weak prompts used plain prompting, while the improved prompts used JSON mode.

This means the experiment changed both prompt wording and the output-generation method. The results demonstrate the effectiveness of the combined improved approach, but they do not isolate the effect of prompt wording alone.

Experiment 1 separately demonstrates the effect of JSON mode.

## 8. Bonus Challenge: Confidence Field

### Objective

Extend the JSON output with a confidence field and investigate whether the model's confidence score is meaningful.

### Expected Structure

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
  "confidence": 0.95
}
```

The confidence value must be between 0.0 and 1.0.

### Results

The confidence experiment was executed against all five resumes.

| Resume | Candidate | Valid Output | Extraction Correct | Confidence |
|---|---|---|---|---:|
| 1 | Rahul Sharma | Yes | Yes | 1.0 |
| 2 | Priya Kumar | Yes | Yes | 1.0 |
| 3 | Arun Kumar | Yes | Yes | 1.0 |
| 4 | Sneha Reddy | Yes | Yes | 1.0 |
| 5 | Vikram Patel | Yes | Yes | 1.0 |

### Confidence Summary

| Metric | Result |
|---|---:|
| Total resumes | 5 |
| Valid outputs | 5 |
| Invalid outputs | 0 |
| Correct extractions | 5 |
| Extraction accuracy | 100% |
| Average confidence | 1.0 |
| Confidence calibrated | No |

### Observation

The model returned a confidence score of 1.0 for every resume.

Although the five extractions passed the project's basic evaluation, the identical confidence scores do not demonstrate that the model can distinguish between easy and difficult extraction tasks.

The confidence field is therefore syntactically valid but has not demonstrated meaningful calibration.

### Conclusion

A model-generated confidence score should not automatically be interpreted as a reliable probability of correctness.

A stronger calibration experiment would require more examples, deliberately ambiguous or incomplete resumes, and a comparison between confidence scores and independently verified extraction correctness.

## 9. Overall Results

| Experiment | Main Result |
|---|---|
| Plain prompting | 5/5 invalid raw JSON |
| JSON mode | 0/5 invalid raw JSON |
| Bad prompts | 0/20 Pydantic-valid outputs |
| Improved prompts | 20/20 Pydantic-valid outputs |
| Confidence experiment | 5/5 valid outputs |
| Confidence calibration | Not demonstrated |

## 10. Key Learnings

1. **Structured output:** A defined JSON schema makes LLM responses easier to process programmatically.
2. **JSON mode:** Using `response_format` can improve raw JSON reliability.
3. **Validation:** `json.loads()` checks JSON syntax, while Pydantic checks the expected structure and data types.
4. **Prompt engineering:** Clear instructions, explicit field definitions, examples, and consistent requirements improve output consistency.
5. **Factual accuracy:** Structurally valid JSON does not guarantee that extracted information is correct.
6. **Confidence scores:** A confidence value generated by an LLM should not be treated as calibrated without further evaluation.

## 11. Generated Results

The experiments generate the following result files:

| File | Description |
|---|---|
| `results/structured_output_results.json` | Raw outputs and JSON parsing results for plain prompting and JSON mode |
| `results/prompt_comparison.json` | Detailed weak-versus-improved prompt results |
| `results/confidence_results.json` | Confidence outputs and extraction evaluation |

These files contain the recorded experimental outputs and summary metrics.

## 12. How to Run the Project

### Step 1: Install Dependencies

```bash
pip install -r requirements.txt
```

### Step 2: Start Ollama

Make sure Ollama is installed and running.

Pull the model if it is not already available:

```bash
ollama pull qwen2.5:0.5b
```

### Step 3: Run the Project

```bash
python main.py
```

### Step 4: Select an Experiment

```text
1. Compare plain prompting and JSON mode
2. Test bad prompts vs improved prompts
3. Test confidence field
4. Run all experiments
0. Exit
```

Select option `4` to execute all experiments.

## 13. Limitations

- The experiments use only five resume samples.
- The model is a small local model, Qwen 2.5 0.5B.
- Plain-prompting responses may contain JSON inside Markdown fences, which strict JSON parsing rejects.
- Two weak-prompt requests timed out during the prompt comparison.
- The prompt comparison combines improved prompt wording with JSON mode, so their individual contributions cannot be isolated.
- Pydantic validation checks structure and types, not factual correctness.
- The extraction evaluator is a basic text-based evaluation and does not replace comprehensive semantic verification.
- The model returned confidence 1.0 for every resume, so confidence calibration was not demonstrated.

## 14. Final Conclusion

This project demonstrates how structured output instructions and JSON mode can improve the reliability of LLM responses.

In the five-resume comparison, plain prompting produced five responses that failed strict JSON parsing, while JSON mode produced five valid JSON responses.

The weak-versus-improved prompt experiment also demonstrated a substantial improvement in raw JSON validity and Pydantic schema validation. However, structural validation alone cannot guarantee factual correctness, as some improved responses contained incorrect extracted values.

The bonus experiment successfully added a confidence field, but identical confidence scores across all five resumes showed that meaningful confidence calibration was not established.

Overall, the project demonstrates structured output generation, JSON mode, schema validation, prompt improvement, and the importance of distinguishing format correctness from factual accuracy.