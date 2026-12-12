# Bloom Assessment Agent (Strands)

This app creates a configurable assessment workflow:

- Reads course outcomes, unit portions, and Bloom level mappings from YAML.
- Uses a Strands agent to generate questions per unit.
- Lets candidate/evaluator enter scores per question.
- Identifies weak areas by portion, Bloom level, and CO mapping.
- Produces feedback summary.

## Folder

`/Users/hariharasudhan/Documents/Playground/blooms_assessment_agent`

## Setup

```bash
cd /Users/hariharasudhan/Documents/Playground/blooms_assessment_agent
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

Optional (if using OpenAI model via Strands):

```bash
export OPENAI_API_KEY="your_key"
export STRANDS_MODEL_ID="gpt-4o-mini"
```

If `OPENAI_API_KEY` is not set, Strands falls back to its default configured model provider.

## Run

```bash
streamlit run app.py
```

## Config Model

Edit `course_config.yaml`:

- `course.co_map`: CO definitions.
- `units[].portions`: unit topics/portions.
- `units[].mapped_cos`: which COs each unit maps to.
- `units[].bloom_levels`: Bloom levels to test in that unit.
- `assessment.default_questions_per_unit`: per-unit count (editable in UI too).

## Notes

- Your current YAML defaults are set to 25 total questions (5 units x 5 each).
- You can change to 10 per unit (or any other value) directly from the UI or YAML.
