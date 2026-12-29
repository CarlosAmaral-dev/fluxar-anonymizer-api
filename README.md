# Fluxar - Data Anonymization & Pseudonymization API

Flask REST API separating sensitive personal data from pseudonymized identifiers, with Argon2 password hashing and Google Sheets storage.

## About

First Flask backend project, built as part of the **Fluxar** ecosystem. Handles sensitive data aligned with LGPD principles by storing original records separately from pseudonymized identifiers across Google Sheets worksheets.

> **Security check:** No credentials, spreadsheet IDs, or personal data are committed. All configuration is loaded via environment variables (`python-dotenv`).

## Key Features

- Anonymization & pseudonymization across Company, Employee, and Admin entities.
- Password hashing with **Argon2** (`argon2-cffi`).
- Google Sheets integration via `gspread`, `oauth2client`, and `pandas` (18 POST endpoints).

## Getting Started

    git clone https://github.com/Carlos-droid-max/fluxar-anonymizer-api.git
    cd fluxar-anonymizer-api
    python -m venv .venv
    pip install flask python-dotenv pandas argon2-cffi gspread oauth2client
    cp .env.example .env
    python main.py