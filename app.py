
from flask import Flask, request, jsonify
from pathlib import Path
from datetime import datetime
import csv
import subprocess
import sys
import json
import urllib.request
import urllib.error

app = Flask(__name__)

BASE_DIR = Path(__file__).resolve().parent
REALTIME_FILE = BASE_DIR / "output" / "customer_feedback.csv"

# n8n production webhook URL
N8N_WEBHOOK_URL = "http://localhost:5678/webhook/customer-feedback-alert"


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

    customer_name = str(
        data.get("customer_name", "Unknown")
    ).strip()

    source = str(
        data.get("source", "Website")
    ).strip()

    received_at = datetime.now().astimezone().isoformat()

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
            "received_at": received_at
        })

    # Run the existing Python analysis scripts
    scripts = [
        "main.py",
        "ai_json_analysis.py",
        "ai_recommendations.py"
    ]

    results = []

    for script in scripts:

        try:
            process = subprocess.run(
                [sys.executable, str(BASE_DIR / script)],
                cwd=str(BASE_DIR),
                capture_output=True,
                text=True,
                timeout=600
            )

            results.append({
                "script": script,
                "returncode": process.returncode,
                "output": process.stdout,
                "error": process.stderr
            })

            if process.returncode != 0:
                return jsonify({
                    "status": "error",
                    "message": f"{script} failed.",
                    "customer_feedback_saved": True,
                    "results": results
                }), 500

        except subprocess.TimeoutExpired:
            return jsonify({
                "status": "error",
                "message": f"{script} took too long.",
                "customer_feedback_saved": True,
                "results": results
            }), 500

    # Send the new customer feedback to n8n
    webhook_data = {
        "customer_name": customer_name,
        "customer_feedback": customer_feedback,
        "source": source,
        "received_at": received_at
    }

    webhook_request = urllib.request.Request(
        N8N_WEBHOOK_URL,
        data=json.dumps(webhook_data).encode("utf-8"),
        headers={
            "Content-Type": "application/json"
        },
        method="POST"
    )

    try:
        with urllib.request.urlopen(
            webhook_request,
            timeout=30
        ) as response:

            webhook_response = response.read().decode("utf-8")

        return jsonify({
            "status": "success",
            "message": "Feedback saved, Python analysis completed, and n8n workflow triggered!",
            "customer_name": customer_name,
            "source": source,
            "n8n_response": webhook_response,
            "analysis_results": results
        }), 201

    except (urllib.error.URLError, TimeoutError) as error:

        return jsonify({
            "status": "partial_success",
            "message": "Feedback saved and Python analysis completed, but n8n webhook failed.",
            "customer_feedback_saved": True,
            "n8n_error": str(error),
            "analysis_results": results
        }), 502


if __name__ == "__main__":
    app.run(
        host="0.0.0.0",
        port=5000,
        debug=False
    )
