
from flask import Flask, request, jsonify
from pathlib import Path
from datetime import datetime
import csv

app = Flask(__name__)

BASE_DIR = Path(__file__).resolve().parent
REALTIME_FILE = BASE_DIR / "output" / "customer_feedback.csv"

@app.route("/", methods=["GET"])
def home():
    return jsonify({
        "status": "success",
        "message": "Customer Feedback API is running!"
    })

@app.route("/feedback", methods=["POST"])
def receive_feedback():
    data = request.get_json(silent=True) or {}

    customer_feedback = str(
        data.get("customer_feedback", "")
    ).strip()

    if not customer_feedback:
        return jsonify({
            "status": "error",
            "message": "Customer feedback is required."
        }), 400

    customer_name = str(data.get("customer_name", "Unknown")).strip()
    source = str(data.get("source", "Website")).strip()

    REALTIME_FILE.parent.mkdir(parents=True, exist_ok=True)

    file_exists = REALTIME_FILE.exists()

    with open(
        REALTIME_FILE,
        "a",
        newline="",
        encoding="utf-8"
    ) as file:
        writer = csv.DictWriter(
            file,
            fieldnames=[
                "customer_name",
                "customer_feedback",
                "source",
                "received_at"
            ]
        )

        if not file_exists or REALTIME_FILE.stat().st_size == 0:
            writer.writeheader()

        writer.writerow({
            "customer_name": customer_name,
            "customer_feedback": customer_feedback,
            "source": source,
            "received_at": datetime.now().astimezone().isoformat()
        })

    return jsonify({
        "status": "success",
        "message": "Customer feedback received successfully!",
        "customer_name": customer_name,
        "source": source
    }), 201


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000, debug=False)
