
import requests

url = "http://localhost:11434/api/generate"




prompt = """
You are a professional customer feedback analyst.

Analyze this feedback:
Good product but poor packaging.

Your task:
1. Identify the positive aspect.
2. Identify the negative aspect.
3. Classify the overall sentiment.
4. Suggest one business improvement.

STRICT SENTIMENT RULES:

Positive = Only positive opinions.
Negative = Only negative opinions.
Neutral = No positive or negative opinions.
Mixed = Both positive and negative opinions.

IMPORTANT EXAMPLE:
Feedback: Good product but poor packaging.
Positive aspect: Good product.
Negative aspect: Poor packaging.
Correct sentiment: Mixed.

For this feedback, you MUST return Mixed.
Do not classify it as Negative or Neutral.

Return the result in this format:
Positive aspect:
Negative aspect:
Overall sentiment:
Business improvement:
"""




data = {
    "model": "qwen2.5:1.5b",
    "prompt": prompt,
    "stream": False,
    "options": {
        "temperature": 0
    }
}


response = requests.post(url, json=data)

result = response.json()

print("\nAI GENERATED ANALYSIS:")
print(result["response"])
