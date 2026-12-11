
import pandas as pd
from pathlib import Path

# Project folders
BASE_DIR = Path(__file__).resolve().parent
DATA_FILE = BASE_DIR / "data" / "customer_feedback.csv"
REALTIME_FILE = BASE_DIR / "output" / "customer_feedback.csv"
OUTPUT_FILE = BASE_DIR / "output" / "cleaned_feedback.csv"

# Step 1: Load existing customer feedback
df_old = pd.read_csv(DATA_FILE)

# Step 2: Load real-time webhook feedback
if REALTIME_FILE.exists():
    df_new = pd.read_csv(REALTIME_FILE)
else:
    df_new = pd.DataFrame()

print("EXISTING FEEDBACK ROWS:", len(df_old))
print("REAL-TIME FEEDBACK ROWS:", len(df_new))


# Step 3: Convert existing data into a common format
def prepare_old_data(data):
    data = data.copy()

    if "feedback_id" not in data.columns:
        data["feedback_id"] = None

    if "date" not in data.columns:
        data["date"] = pd.NaT

    if "customer_name" not in data.columns:
        data["customer_name"] = ""

    if "source" not in data.columns:
        data["source"] = "Existing Dataset"

    if "received_at" not in data.columns:
        data["received_at"] = ""

    return data[
        ["feedback_id", "date", "customer_feedback",
         "customer_name", "source", "received_at"]
    ]


# Step 4: Convert webhook data into the same format
def prepare_realtime_data(data):
    data = data.copy()

    if data.empty:
        return pd.DataFrame(columns=[
            "feedback_id", "date", "customer_feedback",
            "customer_name", "source", "received_at"
        ])

    data["date"] = pd.to_datetime(
    data["received_at"],
    errors="coerce",
    utc=True
).dt.tz_convert("Asia/Kolkata").dt.tz_localize(None)

    data["feedback_id"] = None

    for column in ["customer_name", "source", "received_at"]:
        if column not in data.columns:
            data[column] = ""

    return data[
        ["feedback_id", "date", "customer_feedback",
         "customer_name", "source", "received_at"]
    ]


df_old = prepare_old_data(df_old)
df_new = prepare_realtime_data(df_new)

# Step 5: Combine both datasets
df = pd.concat([df_old, df_new], ignore_index=True)

# Step 6: Clean feedback messages
original_rows = len(df)

df["customer_feedback"] = (
    df["customer_feedback"].fillna("").astype(str).str.strip()
)

df = df[df["customer_feedback"] != ""].copy()

# Remove duplicate records
duplicate_count = df.duplicated().sum()
df = df.drop_duplicates().copy()

# Convert dates safely into datetime format
df["date"] = pd.to_datetime(
    df["date"],
    errors="coerce"
)

# Generate IDs for new records without an ID
missing_ids = (
    df["feedback_id"].isna()
    | df["feedback_id"].astype(str).str.strip().eq("")
)

df.loc[missing_ids, "feedback_id"] = [
    f"RT-{i}" for i in range(1, missing_ids.sum() + 1)
]

df = df.reset_index(drop=True)

print("\nDUPLICATE RECORDS REMOVED:", duplicate_count)



# Step 7: Sentiment Classification

positive_words = [
    "excellent", "good", "affordable",
    "thank you", "great", "friendly", "amazing"
]

negative_words = [
    "late", "poor", "damaged",
    "not satisfied", "not been processed",
    "failed", "not processed",
    "missing order", "order is missing",
    "not received", "never received",
    "not resolved", "unresolved",
    "not working", "broken",
    "very bad", "terrible", "disappointed"
]


def classify_sentiment(feedback):
    feedback = feedback.lower()

    has_positive = any(word in feedback for word in positive_words)
    has_negative = any(word in feedback for word in negative_words)

    # Serious missing-order or unresolved complaints are negative
    serious_negative_words = [
        "missing order", "order is missing",
        "not received", "never received",
        "not resolved", "unresolved"
    ]

    if any(word in feedback for word in serious_negative_words):
        return "Negative"
    elif has_positive and has_negative:
        return "Mixed"
    elif has_negative:
        return "Negative"
    elif has_positive:
        return "Positive"
    else:
        return "Neutral"


df["sentiment"] = df["customer_feedback"].apply(classify_sentiment)

print("\nSENTIMENT CLASSIFICATION:")
print(df[["customer_feedback", "sentiment"]])

print("\nSENTIMENT SUMMARY:")
print(df["sentiment"].value_counts())


# Step 8: Complaint Detection

def detect_complaint(row):
    feedback = row["customer_feedback"].lower()

    if row["sentiment"] not in ["Negative", "Mixed"]:
        return "No complaint"

    # Unresolved customer support complaints
    elif any(word in feedback for word in [
        "customer support", "customer service",
        "support has not resolved",
        "support did not resolve",
        "not resolved my issue",
        "poor service"
    ]):
        return "Customer Service"

    # Missing or undelivered orders
    elif any(word in feedback for word in [
        "missing order", "order is missing",
        "not received", "never received",
        "order not delivered"
    ]):
        return "Delivery Issue"

    elif "delivery" in feedback or "late" in feedback or "delayed" in feedback:
        return "Delivery Issue"

    elif "packaging" in feedback or "damaged" in feedback:
        return "Packaging Issue"

    elif "product quality" in feedback:
        return "Product Quality"

    elif "refund" in feedback:
        return "Refund Issue"

    elif "payment" in feedback:
        return "Payment Issue"

    else:
        return "Other"


df["complaint_category"] = df.apply(detect_complaint, axis=1)

print("\nCOMPLAINT SUMMARY:")
print(df["complaint_category"].value_counts())


# Step 9: Priority Detection

high_priority_words = [
    "missing order", "order is missing",
    "not received", "never received",
    "not resolved", "unresolved",
    "injury", "unsafe", "dangerous", "fraud",
    "scam", "charged twice", "money deducted",
    "account hacked", "harassment"
]

medium_priority_words = [
    "late", "delayed", "damaged",
    "refund", "payment failed",
    "poor customer service",
    "not satisfied", "packaging"
]


def detect_priority(feedback):
    feedback = feedback.lower()

    if any(word in feedback for word in high_priority_words):
        return "High"
    elif any(word in feedback for word in medium_priority_words):
        return "Medium"
    else:
        return "Low"


df["priority"] = df["customer_feedback"].apply(detect_priority)



# Step 10: Daily Sentiment Trend

valid_dates = df.dropna(subset=["date"]).copy()

daily_sentiment = (
    valid_dates.groupby([
        valid_dates["date"].dt.strftime("%Y-%m-%d"),
        "sentiment"
    ])
    .size()
    .unstack(fill_value=0)
)

daily_sentiment = daily_sentiment.reindex(
    columns=["Positive", "Negative", "Neutral", "Mixed"],
    fill_value=0
)

print("\nDAILY SENTIMENT TREND:")
print(daily_sentiment)

# Step 11: Weekly Sentiment Trend
valid_dates = df.dropna(subset=["date"]).copy()

weekly_sentiment = (
    valid_dates.groupby(valid_dates["date"].dt.to_period("W"))["sentiment"]
    .value_counts()
    .unstack(fill_value=0)
)

weekly_sentiment = weekly_sentiment.reindex(
    columns=["Positive", "Negative", "Neutral", "Mixed"],
    fill_value=0
)

print("\nWEEKLY SENTIMENT TREND:")
print(weekly_sentiment)


# Step 12: Save cleaned dataset
OUTPUT_FILE.parent.mkdir(parents=True, exist_ok=True)

df.to_csv(OUTPUT_FILE, index=False)

print("\nFINAL COMBINED CUSTOMER FEEDBACK:")
print(df)

print("\nCLEANING SUMMARY:")
print("Original rows:", original_rows)
print("Cleaned rows:", len(df))
print("Rows removed:", original_rows - len(df))

print("\nDATA TYPES:")
print(df.dtypes)

print("\nSUCCESS: Combined feedback dataset saved!")
print("Output file:", OUTPUT_FILE)
