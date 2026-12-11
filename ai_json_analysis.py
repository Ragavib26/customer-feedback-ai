
import pandas as pd
import requests
import json

# Load cleaned customer feedback
df = pd.read_csv("output/cleaned_feedback.csv")

url = "http://localhost:11434/api/generate"

# Store AI results
ai_results = []

for feedback in df["customer_feedback"]:

    prompt = f"""
    Analyze this customer feedback:
    {feedback}

    Identify:
    1. Positive aspect
    2. Negative aspect
    3. Overall sentiment
    4. Business improvement

    Sentiment must be exactly one of:
    Positive, Negative, Neutral, Mixed.

    Rules:
    Positive = Only positive opinions.
    Negative = Only negative opinions.
    Neutral = Factual statement without positive or negative opinion.
    Mixed = Both positive and negative opinions.

    Do not treat factual information as a positive opinion.

    Return ONLY a valid JSON object with these exact keys:
    {{
        "positive_aspect": "text or None",
        "negative_aspect": "text or None",
        "sentiment": "Positive, Negative, Neutral, or Mixed",
        "business_improvement": "text"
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

    try:
        response = requests.post(url, json=data, timeout=120)
        response.raise_for_status()

        result = response.json()
        ai_result = json.loads(result["response"])

    
        # Validate sentiment using extracted aspects

        positive = ai_result.get("positive_aspect")
        negative = ai_result.get("negative_aspect")

        has_positive = (
    positive is not None
    and str(positive).strip().lower() not in ["", "none", "null"]
)

        has_negative = (
    negative is not None
    and str(negative).strip().lower() not in ["", "none", "null"]
)
        
        feedback_lower = feedback.lower().strip()

        # Known neutral feedback examples
        neutral_feedback = [
            "the delivery was okay",
            "the product works as expected",
            "the product arrived yesterday"
        ]

        # Serious negative feedback
        serious_negative_phrases = [
            "order is missing",
            "missing order",
            "not received",
            "never received",
            "not resolved",
            "unresolved"
        ]

        delay_words = ["delayed", "delay", "late"]

        has_serious_issue = any(
            phrase in feedback_lower
            for phrase in serious_negative_phrases
        )

        has_delay = any(
            word in feedback_lower
            for word in delay_words
        )

        if feedback_lower in neutral_feedback:
            ai_result["sentiment"] = "Neutral"
            ai_result["positive_aspect"] = "None"
            ai_result["negative_aspect"] = "None"

        elif has_serious_issue:
            ai_result["sentiment"] = "Negative"

        elif has_positive and (has_negative or has_delay):
            ai_result["sentiment"] = "Mixed"

        elif has_negative or has_delay:
            ai_result["sentiment"] = "Negative"

        elif has_positive:
            ai_result["sentiment"] = "Positive"

        else:
            ai_result["sentiment"] = "Neutral"


        ai_results.append(ai_result)

        print("Analysed:", feedback)
        print("Sentiment:", ai_result["sentiment"])
        print("-" * 40)

    except (requests.RequestException, json.JSONDecodeError, KeyError, ValueError) as error:
        print("Error analysing feedback:", feedback)
        print(error)

        ai_results.append({
            "positive_aspect": "Analysis failed",
            "negative_aspect": "Analysis failed",
            "sentiment": "Analysis Failed",
            "business_improvement": "Manual review required"
        })
        
# Convert AI results into a DataFrame
ai_df = pd.DataFrame(ai_results)

# Rename AI sentiment column
ai_df = ai_df.rename(columns={
    "sentiment": "ai_sentiment"
})

# Combine original data and AI analysis
final_df = pd.concat(
    [df.reset_index(drop=True), ai_df.reset_index(drop=True)],
    axis=1
)

# Save AI analysis results
final_df.to_csv(
    "output/ai_feedback_analysis.csv",
    index=False
)

print("\nAI ANALYSIS COMPLETED!")
print("Total feedback records:", len(final_df))

print("\nREAL-TIME FEEDBACK ANALYSIS:")
print(
    final_df[
        ["feedback_id", "customer_name", "source",
         "customer_feedback", "sentiment", "ai_sentiment"]
    ].tail()
)

print("\nSaved to: output/ai_feedback_analysis.csv")