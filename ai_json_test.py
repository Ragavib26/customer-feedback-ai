
import requests
import json

url = "http://localhost:11434/api/generate"

feedback = "The product is excellent but the packaging is terrible"

prompt = f"""
Analyze the following customer feedback carefully:

{feedback}

Identify:
1. Positive aspect
2. Negative aspect
3. Overall sentiment
4. Business improvement

Follow these sentiment rules strictly:

Positive:
The customer clearly expresses satisfaction, happiness,
or appreciation.

Negative:
The customer clearly expresses dissatisfaction,
a problem, or a complaint.

Neutral:
The customer only provides factual information,
describes something ordinary, or states that something
works as expected without expressing satisfaction
or dissatisfaction.

Mixed:
The customer expresses both positive and negative opinions.

IMPORTANT INSTRUCTIONS:

- Do not classify factual information as Positive.
- Do not classify factual information as Negative.
- Words like "okay" and "as expected" are Neutral
  unless additional context clearly expresses an opinion.
- Mention a positive aspect only when the customer
  expresses a genuinely positive opinion.
- Mention a negative aspect only when the customer
  expresses a genuinely negative opinion.
- If there are no positive or negative opinions,
  return None for both aspects.

Return ONLY valid JSON with these exact keys:

{{
    "positive_aspect": "text or None",
    "negative_aspect": "text or None",
    "sentiment": "Positive, Negative, Neutral, or Mixed",
    "business_improvement": "text or None"
}}
"""

data = {
    "model": "qwen2.5:1.5b",
    "prompt": prompt,
    "format": "json",
    "stream": False,
    "options": {
        "temperature": 0
    }
}

response = requests.post(url, json=data, timeout=120)
response.raise_for_status()

result = response.json()
ai_result = json.loads(result["response"])

# Validate sentiment using identified aspects

positive = ai_result.get("positive_aspect", "")
negative = ai_result.get("negative_aspect", "")

has_positive = bool(
    positive and str(positive).strip().lower() not in ["none", "null"]
)

has_negative = bool(
    negative and str(negative).strip().lower() not in ["none", "null"]
)


neutral_phrases = [
    "okay",
    "as expected",
    "works as expected",
    "arrived yesterday"
]

feedback_lower = feedback.lower()

if any(phrase in feedback_lower for phrase in neutral_phrases):
    ai_result["sentiment"] = "Neutral"

elif has_positive and has_negative:
    ai_result["sentiment"] = "Mixed"

elif has_positive:
    ai_result["sentiment"] = "Positive"

elif has_negative:
    ai_result["sentiment"] = "Negative"

else:
    ai_result["sentiment"] = "Neutral"


print("\nSTRUCTURED AI ANALYSIS:")
print(json.dumps(ai_result, indent=4))
