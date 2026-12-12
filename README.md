# AI-Powered Customer Feedback Analysis & Workflow Automation

## Project Overview

The AI-Powered Customer Feedback Analysis & Workflow Automation project analyzes customer feedback using Python and Artificial Intelligence.

The system accepts customer feedback through a Flask API, stores the data in a CSV file, analyzes customer sentiment and complaints, and identifies urgent feedback.

It also uses n8n to automate email notifications for urgent customer issues and generate weekly sentiment reports.

## Project Demo

Watch the complete project demonstration:

[▶ Watch Customer Feedback AI Demo](https://drive.google.com/file/d/1lDNHtVDWded5O3-cS1euBEFRfgyycB8-/view?usp=drive_link)

## Key Features

- **Real-Time Feedback Collection:** Accepts customer feedback through a Flask REST API.
- **Data Cleaning:** Uses Pandas to clean and process customer feedback.
- **AI Sentiment Analysis:** Uses Ollama with the Qwen 2.5 model to analyze customer sentiment.
- **Complaint Classification:** Identifies complaints such as delivery, packaging, product quality, refund, payment, and customer service issues.
- **Priority Detection:** Classifies feedback into Low, Medium, and High priority.
- **Business Recommendations:** Generates improvement suggestions based on customer feedback.
- **Automated Email Alerts:** Uses n8n to send email notifications for urgent feedback.
- **Weekly Sentiment Reports:** Tracks customer sentiment trends over time.

## Technologies Used

| Technology | Purpose |
|---|---|
| Python | Main programming language |
| Flask | REST API and feedback collection |
| Pandas | Data cleaning and analysis |
| Ollama | Local AI model execution |
| Qwen 2.5 (1.5B) | AI-based feedback analysis |
| n8n | Workflow automation |
| Docker | Running n8n |
| CSV | Data storage |

## Project Workflow

1. A customer submits feedback through the Flask API.
2. Flask receives the feedback and saves it in a CSV file.
3. Python processes and cleans the feedback data.
4. The AI model analyzes sentiment and identifies complaint details.
5. Python calculates and verifies the analysis statistics.
6. n8n checks whether the feedback is urgent.
7. An email notification is sent when urgent feedback is detected.
8. Weekly sentiment reports help monitor customer satisfaction.

## Project Structure

```text
customer-feedback-ai/
│
├── app.py
├── main.py
├── ai_json_analysis.py
├── ai_recommendations.py
├── README.md
│
├── data/
│
├── output/
│   ├── customer_feedback.csv
│   ├── ai_feedback_analysis.csv
│   ├── ai_business_recommendations.txt
│   └── weekly_sentiment_summary.csv
│
└── screenshots/
```

## Installation and Setup

### 1. Clone the Repository

```bash
git clone https://github.com/Ragavib26/customer-feedback-ai.git
cd customer-feedback-ai
```

### 2. Create a Virtual Environment

```bash
py -m venv venv
```

Activate the environment in Windows PowerShell:

```powershell
.\venv\Scripts\Activate.ps1
```

### 3. Install Required Libraries

```bash
pip install flask pandas requests
```

### 4. Install and Run Ollama

Install Ollama and download the model:

```bash
ollama pull qwen2.5:1.5b
```

Make sure Ollama is running before executing the AI analysis scripts.

### 5. Run the Flask Application

```bash
py app.py
```

The Flask application runs locally at:

`http://127.0.0.1:5000`

### 6. Submit Customer Feedback

The API endpoint is:

`POST http://127.0.0.1:5000/feedback`

Example JSON input:

```json
{
  "customer_name": "Test Customer",
  "customer_feedback": "My order arrived late and the packaging was damaged.",
  "source": "Website"
}
```

The application stores the submitted feedback and starts the analysis and automation workflow.

## Automation with n8n

Two n8n workflows are used in this project:

**1. Customer Feedback Analysis & Smart Alert Automation**
- Receives feedback from the Flask application.
- Checks whether feedback is urgent.
- Sends email notifications for urgent issues.

**2. Weekly Sentiment Trend Analysis**
- Analyzes weekly sentiment information.
- Generates weekly sentiment reports.
- Helps monitor changes in customer satisfaction.

## Example Analysis Results

The following results were obtained from a project test dataset containing 19 feedback records.

| Sentiment | Records |
|---|---:|
| Positive | 4 |
| Negative | 10 |
| Neutral | 2 |
| Mixed | 3 |
| **Total** | **19** |

Most common complaint: Delivery Issue.

*Note: These are example results from the test dataset. Results change when new feedback is submitted.*

## Business Benefits

- Helps businesses understand customer opinions.
- Identifies common customer complaints.
- Helps detect urgent customer issues.
- Reduces manual feedback analysis.
- Improves customer support response.
- Supports data-driven business decisions.

## Future Enhancements

- Develop a web-based customer feedback dashboard.
- Integrate a database for storing customer feedback.
- Support multiple feedback sources.
- Improve AI classification accuracy.
- Add interactive visualizations and advanced reporting.

## Author

**Ragavi Babu**

B.E. Computer Science and Engineering Graduate

- GitHub: https://github.com/Ragavib26
- LinkedIn: https://www.linkedin.com/in/ragavi-babu-b20645362/

---

**Project:** AI-Powered Customer Feedback Analysis & Workflow Automation
