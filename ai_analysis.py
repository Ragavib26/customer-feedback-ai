
import pandas as pd
import requests

# Step 1: Load customer feedback
df = pd.read_csv("output/cleaned_feedback.csv")

# Step 2: Ollama API URL
url = "http://localhost:11434/api/generate"

# Step 3: AI analysis function
def analyze_feedback(feedback):

    prompt = f"""
    You are a customer feedback analyst.

    Analyze this feedback:
    {feedback}

    Classify sentiment using ONLY:
    Positive, Negative, Neutral, Mixed.

    Rules:
    Positive = Only positive opinions.
    Negative = Only negative opinions.
    Neutral = Neither positive nor negative.
    Mixed = Both positive and negative opinions.

    Return:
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

    response = requests.post(url, json=data, timeout=120)
    response.raise_for_status()

    result = response.json()

    return result["response"]


# Step 4: Analyze all customer feedback
df["ai_analysis"] = df["customer_feedback"].apply(analyze_feedback)

# Step 5: Save AI analysis
df.to_csv("output/ai_feedback_analysis.csv", index=False)

print("\nAI FEEDBACK ANALYSIS COMPLETED!")
print(df[["customer_feedback", "ai_analysis"]].to_string(index=False))

print("\nResults saved to output/ai_feedback_analysis.csv")
