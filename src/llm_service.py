import json
import os

from openai import OpenAI


def enhance_with_openai(result: dict, document_excerpt: str, additional_requirements: str) -> str:
    api_key = os.getenv("OPENAI_API_KEY")
    if not api_key:
        return "OPENAI_API_KEY is not configured. The rule-based analysis remains available."

    client = OpenAI(api_key=api_key)
    prompt = f"""
You are a university curriculum quality-assurance specialist.
Review the following rule-based curriculum analysis and programme-booklet excerpt.
Provide concise, evidence-grounded recommendations under:
1. Critical compliance issues
2. Curriculum gaps
3. Progression and duplication
4. Employability and emerging technology
5. Prioritised improvement plan

Do not invent facts not present in the material.

Rule-based analysis:
{json.dumps(result, ensure_ascii=False)[:16000]}

Additional requirements:
{additional_requirements}

Booklet excerpt:
{document_excerpt}
"""
    response = client.responses.create(
        model=os.getenv("OPENAI_MODEL", "gpt-5-mini"),
        input=prompt,
    )
    return response.output_text
