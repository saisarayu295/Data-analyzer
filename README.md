# Automated Data Analyser using Generative AI

A Django-based web application that automates exploratory data analysis (EDA) and generates natural-language insights from uploaded CSV datasets using Generative AI.

---

## Features

- **Role-Based Authentication:** Separate login and dashboard flows for **Users** (registration, activation, dataset analysis) and **Admins** (user approval and management).
- **CSV Dataset Upload & Analysis:** Upload structured `.csv` datasets through the web interface for automated inspection and statistical summarization.
- **Generative AI Insights:** Leverages Generative AI to interpret dataset patterns, generate summaries, and assist with automated reporting.
- **Interactive Dashboards:** Clean HTML templates for viewing analysis results, dashboards, and generated outputs.

---

## Tech Stack

- **Backend:** Python, Django (`Automated_API_Docs_Generator_using_Generative_AI` / `Data_analysis`)
- **Frontend:** HTML5, CSS3, Bootstrap (Django Templates)
- **Database:** SQLite (`db.sqlite3`)
- **Data Processing & AI:** Pandas, Generative AI API

---

## Project Structure

```text
Data_analysis/
├── Automated_API_Docs_Generator_using_Generative_AI/   # Core Django settings, URLs, WSGI/ASGI
├── admins/                                             # Admin views & user approval logic
├── users/                                              # User registration, upload, analysis & AI prediction logic
├── templates/                                          # HTML templates (Admin & User dashboards)
├── media/                                              # Temporary uploaded CSV files (gitignored)
├── manage.py                                           # Django management script
└── README.md
