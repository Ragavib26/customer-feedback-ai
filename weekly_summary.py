
import pandas as pd

# Load AI analysis results
df = pd.read_csv("output/ai_feedback_analysis.csv")

# Convert date column
df["date"] = pd.to_datetime(df["date"])

# Rename AI sentiment column
df = df.rename(columns={"sentiment.1": "ai_sentiment"})

# Create weekly period
df["week"] = df["date"].dt.to_period("W").astype(str)

# Weekly sentiment summary
weekly_summary = (
    df.groupby(["week", "ai_sentiment"])
    .size()
    .unstack(fill_value=0)
)

# Ensure all sentiment categories are available
weekly_summary = weekly_summary.reindex(
    columns=["Positive", "Negative", "Neutral", "Mixed"],
    fill_value=0
)

print("\n========== WEEKLY SENTIMENT REPORT ==========")
print(weekly_summary)

# Complaint summary
complaint_summary = (
    df["complaint_category"]
    .value_counts()
)

print("\n========== COMMON CUSTOMER COMPLAINTS ==========")
print(complaint_summary)

# Priority summary
priority_summary = (
    df["priority"]
    .value_counts()
)

print("\n========== CUSTOMER FEEDBACK PRIORITY ==========")
print(priority_summary)

# Save weekly report
weekly_summary.to_csv("output/weekly_sentiment_summary.csv")

# Save complaint report
complaint_summary.to_csv("output/complaint_summary.csv")

print("\nWEEKLY SUMMARY GENERATED SUCCESSFULLY!")
print("Total feedback analysed:", len(df))
print("Reports saved in output folder.")
