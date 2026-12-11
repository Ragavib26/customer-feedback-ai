
import pandas as pd
import requests
from pathlib import Path

# File paths
BASE_DIR = Path(__file__).resolve().parent
INPUT_FILE = BASE_DIR / "output" / "ai_feedback_analysis.csv"
OUTPUT_FILE = BASE_DIR / "output" / "ai_business_recommendations.txt"

# 1. Load AI feedback analysis
df = pd.read_csv(INPUT_FILE)

# 2. Check AI sentiment column
if "sentiment.1" in df.columns and "ai_sentiment" not in df.columns:
    df = df.rename(columns={"sentiment.1": "ai_sentiment"})

if "ai_sentiment" not in df.columns:
    raise ValueError("AI sentiment column not found!")

# 3. Calculate verified statistics
sentiment_order = ["Positive", "Negative", "Neutral", "Mixed"]

sentiment_counts = df["ai_sentiment"].value_counts().reindex(
    sentiment_order, fill_value=0
)

complaint_counts = df["complaint_category"].value_counts()
priority_counts = df["priority"].value_counts()
source_counts = df["source"].fillna("Unknown").value_counts()

total_feedback = len(df)

# 4. Generate report statistics using Python
statistics = f"""
TOTAL CUSTOMER FEEDBACK: {total_feedback}

SENTIMENT COUNTS:
{sentiment_counts.to_string()}

COMPLAINT COUNTS:
{complaint_counts.to_string()}

PRIORITY COUNTS:
{priority_counts.to_string()}

FEEDBACK SOURCE COUNTS:
{source_counts.to_string()}
"""

# 5. Generate accurate explanations using Python
negative_count = sentiment_counts["Negative"]
positive_count = sentiment_counts["Positive"]

if negative_count > positive_count:
    overall_sentiment = "Negative sentiment is the highest."
elif positive_count > negative_count:
    overall_sentiment = "Positive sentiment is the highest."
else:
    overall_sentiment = "Positive and negative sentiment counts are equal."

# Exclude "No complaint" when finding the most common actual complaint
actual_complaints = complaint_counts.drop(
    "No complaint", errors="ignore"
)

if not actual_complaints.empty:
    most_common_complaint = actual_complaints.idxmax()
    most_common_count = actual_complaints.max()
else:
    most_common_complaint = "No complaints reported"
    most_common_count = 0

python_summary = f"""
1. OVERALL CUSTOMER SENTIMENT

{overall_sentiment}

Negative feedback: {negative_count}
Positive feedback: {positive_count}
Neutral feedback: {sentiment_counts["Neutral"]}
Mixed feedback: {sentiment_counts["Mixed"]}

2. MOST COMMON CUSTOMER COMPLAINTS

{complaint_counts.to_string()}

The most common actual complaint category is:
{most_common_complaint} ({most_common_count} complaints)

3. PRIORITY BREAKDOWN

{priority_counts.to_string()}

4. FEEDBACK SOURCES

{source_counts.to_string()}
"""

print("\n========== VERIFIED PYTHON STATISTICS ==========")
print(statistics)

print("\n========== PYTHON-GENERATED SUMMARY ==========")
print(python_summary)

# 6. Ask AI only for practical recommendations
prompt = f"""
You are a professional customer feedback analyst.

Read these verified customer feedback statistics:

{statistics}

Write five practical business improvement recommendations.

Focus on the actual complaint categories in the data.

Explain how the business can improve customer experience.

IMPORTANT:
- Do not provide any numerical statistics or counts.
- Do not invent complaint categories.
- Do not repeat sentiment counts.
- Do not claim that an issue exists if it is absent from the data.
- Give practical, simple and professional suggestions.
- Return only the five recommendations.
"""

# 7. Connect to Ollama
url = "http://localhost:11434/api/generate"

data = {
    "model": "qwen2.5:1.5b",
    "prompt": prompt,
    "stream": False,
    "options": {
        "temperature": 0
    }
}

# 8. Generate AI recommendations
response = requests.post(url, json=data, timeout=120)
response.raise_for_status()

result = response.json()
ai_recommendations = result["response"]

# 9. Combine Python summary and AI recommendations
report = (
    "VERIFIED STATISTICS (CALCULATED BY PYTHON)\n"
    + statistics
    + "\n\nPYTHON-GENERATED ANALYSIS\n"
    + python_summary
    + "\n\nAI BUSINESS IMPROVEMENT RECOMMENDATIONS\n"
    + ai_recommendations
)

# 10. Save report
OUTPUT_FILE.parent.mkdir(parents=True, exist_ok=True)

with open(OUTPUT_FILE, "w", encoding="utf-8") as file:
    file.write(report)

print("\n========== AI BUSINESS RECOMMENDATIONS ==========")
print(ai_recommendations)

print("\nAI RECOMMENDATIONS GENERATED SUCCESSFULLY!")
print("Saved to:", OUTPUT_FILE)
