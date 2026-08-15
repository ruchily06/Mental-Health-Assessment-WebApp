# Mental Health Assessment & Companion Web Application

A web-based mental health application developed using **Flask** that provides mental health assessments, mood tracking, journaling, and support features through a single platform.

## Features

* **Mental Health Assessment** — Allows users to complete mental health assessments and view their results.
* **Assessment History** — Stores and displays previous assessment results.
* **Mood Tracking** — Allows users to log and track their mood.
* **Gratitude Journal** — Provides a space for users to record gratitude entries.
* **Monthly Report** — Displays a monthly overview based on recorded user data.
* **AI Chatbot** — Provides chatbot-based interaction using **Gemini 2.5 Flash**.
* **Depression Help** — Provides information and resources related to depression.
* **Panic Attack Help** — Provides guidance for dealing with panic attacks.
* **Therapist Finder** — Helps users find therapists.
* **User Authentication** — Includes user registration and login.

## Tech Stack

* **Frontend:** HTML, CSS, JavaScript
* **Backend:** Python, Flask
* **Database:** SQL
* **AI Integration:** Gemini 2.5 Flash
* **API:** Google Generative AI API

## Project Structure

```text
mental_health_app/
│
├── models/
│   ├── gratitude_model.py
│   ├── mood_model.py
│   └── user_model.py
│
├── static/
│
├── templates/
│   ├── assessment.html
│   ├── assessment_history.html
│   ├── assessment_result.html
│   ├── chatbot.html
│   ├── dashboard.html
│   ├── depression_help.html
│   ├── gratitude_journal.html
│   ├── log_mood.html
│   ├── login.html
│   ├── monthly_report.html
│   ├── panic_attack_help.html
│   ├── register.html
│   └── therapist_finder.html
│
├── app.py
├── schema.sql
├── gratitude_sql.sql
├── requirements.txt
└── README.md
```

## Running the Project

Clone the repository:

```bash
git clone <repository-url>
cd mental_health_app
```

Install the required Python packages:

```bash
pip install -r requirements.txt
```

Create a `.env` file and add the required environment variables and API credentials.

Run the Flask application:

```bash
python app.py
```

Open the local development URL displayed in the terminal in your browser.

## Environment Variables

API keys and other sensitive configuration values are stored in the `.env` file. The `.env` file should not be committed to the repository.

```text
.env
```

Add it to `.gitignore` to prevent credentials from being uploaded to GitHub.
