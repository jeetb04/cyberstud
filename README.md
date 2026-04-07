# AI-Orchestrated Cyber Range with CTF - CyberShishya

A full-stack cybersecurity training platform featuring an AI Council of three LLMs, a deliberately vulnerable web application lab, and Capture The Flag challenges. Built for hands-on learning of web security concepts in a safe, containerized environment.

## Architecture Overview

```
┌──────────────┐     ┌──────────────────┐     ┌────────────────────┐
│   Frontend   │────>│  Backend (API)   │────>│  AI Council (LLMs) │
│  React + TS  │     │  FastAPI + Python │     │  GPT / Claude /    │
│  Port 3000   │     │  Port 8000       │     │  Gemini            │
└──────────────┘     └────────┬─────────┘     └────────────────────┘
                              │
                     ┌────────▼─────────┐
                     │  Docker Engine   │
                     │  (Lab Manager)   │
                     └────────┬─────────┘
                              │
                   ┌──────────▼──────────┐
                   │  Vulnerable Lab     │
                   │  Flask App (per     │
                   │  user container)    │
                   │  Port 5000          │
                   └─────────────────────┘
```

## Tech Stack

| Layer      | Technology                          |
|------------|-------------------------------------|
| Frontend   | React, TypeScript, Tailwind CSS     |
| Backend    | Python, FastAPI, SQLite, JWT Auth   |
| AI Council | OpenAI GPT, Anthropic Claude, Google Gemini |
| Labs       | Flask (intentionally vulnerable)    |
| Infra      | Docker, Docker Compose              |

## Quick Start

### Prerequisites

- Docker and Docker Compose installed
- (Optional) API keys for OpenAI, Anthropic, and/or Google Gemini

### Setup

1. Clone the repository:
   ```bash
   git clone <repo-url>
   cd cybershishya
   ```

2. Create your environment file:
   ```bash
   cp .env.example .env
   # Edit .env to add your API keys (optional)
   ```

3. Build and start all services:
   ```bash
   docker-compose up --build
   ```

4. Access the application:
   - Frontend: http://localhost:3000
   - Backend API: http://localhost:8000
   - API Docs: http://localhost:8000/docs

### Default Credentials

| Service        | Username | Password  |
|----------------|----------|-----------|
| Platform Login | admin    | admin123  |
| Vuln Lab       | admin    | admin123  |
| Vuln Lab       | user1    | password1 |

## Features

- **AI Security Council**: Three AI models (GPT, Claude, Gemini) analyze your security challenges and provide guidance, each with a unique perspective.
- **Vulnerable Lab Environment**: A deliberately insecure Flask web application deployed in isolated Docker containers per user.
- **CTF Challenges**: Capture The Flag exercises with hidden flags across the vulnerable application.
- **Real-time Lab Management**: Start, stop, and monitor your personal lab instance from the dashboard.
- **Progress Tracking**: Track which flags you have captured and your overall score.
- **JWT Authentication**: Secure platform access with token-based authentication.

## API Endpoints

| Method | Endpoint              | Description                    |
|--------|-----------------------|--------------------------------|
| POST   | /api/auth/register    | Register a new user            |
| POST   | /api/auth/login       | Login and receive JWT token    |
| GET    | /api/auth/me          | Get current user profile       |
| POST   | /api/ai/council       | Submit a question to AI Council|
| GET    | /api/ai/council/history | Get past AI conversations    |
| POST   | /api/labs/start       | Start a vulnerable lab instance|
| POST   | /api/labs/stop        | Stop your lab instance         |
| GET    | /api/labs/status      | Get lab instance status        |
| GET    | /api/ctf/challenges   | List all CTF challenges        |
| POST   | /api/ctf/submit       | Submit a captured flag         |
| GET    | /api/ctf/scoreboard   | View the scoreboard            |

## CTF Challenges & Hints

The vulnerable lab contains several flags to capture:

| Flag                          | Category             | Difficulty | Hint                                              |
|-------------------------------|----------------------|------------|----------------------------------------------------|
| `FLAG{sql_master_2024}`       | SQL Injection        | Easy       | The login form builds queries with string formatting |
| `FLAG{upload_ninja_2024}`     | File Upload          | Easy       | Try uploading files with dangerous extensions       |
| `FLAG{secret_panel_found}`    | Hidden Endpoints     | Easy       | Not all pages are linked in the navigation          |

### SQL Injection Tips

The login form is vulnerable to SQL injection. The query looks like:
```sql
SELECT * FROM users WHERE username='INPUT' AND password='INPUT'
```
Try classic payloads like `' OR '1'='1' --` in the username field.

### File Upload Tips

The upload form has no file type validation. Try uploading scripts with extensions like `.php`, `.py`, or `.sh`.

### Hidden Pages

Some routes exist on the server that are not linked from any page. Try common admin panel paths.

## AI Council

The AI Council feature sends your cybersecurity questions to three different AI models simultaneously:

- **GPT (OpenAI)**: Provides structured, comprehensive analysis
- **Claude (Anthropic)**: Offers nuanced, safety-conscious guidance
- **Gemini (Google)**: Delivers practical, code-oriented suggestions

Each AI responds independently, giving you multiple perspectives on security topics. If API keys are not configured, the system provides mock responses for demonstration purposes.

## Project Structure

```
cybershishya/
├── backend/
│   ├── app/
│   │   ├── main.py           # FastAPI application entry point
│   │   ├── auth.py           # Authentication routes & JWT
│   │   ├── ai_council.py     # AI Council integration
│   │   ├── labs.py           # Docker lab management
│   │   └── ctf.py            # CTF challenge management
│   ├── Dockerfile
│   └── requirements.txt
├── frontend/
│   ├── src/
│   │   ├── App.tsx
│   │   ├── pages/
│   │   └── components/
│   ├── Dockerfile
│   └── package.json
├── labs/
│   └── vuln_app/
│       ├── app.py            # Vulnerable Flask application
│       ├── templates/
│       │   ├── login.html
│       │   ├── dashboard.html
│       │   └── upload.html
│       ├── Dockerfile
│       └── requirements.txt
├── docker-compose.yml
├── .env.example
└── README.md
```

## Screenshots

> Screenshots will be added after the first full deployment.

## Security Notice

This project contains **intentionally vulnerable** code for educational purposes. The vulnerable lab application includes real security flaws such as SQL injection, unrestricted file upload, and hidden endpoints.

**DO NOT** deploy the vulnerable lab on any public-facing server or production environment.

## License

MIT License

Copyright (c) 2024 CyberShishya

Permission is hereby granted, free of charge, to any person obtaining a copy
of this software and associated documentation files (the "Software"), to deal
in the Software without restriction, including without limitation the rights
to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
copies of the Software, and to permit persons to whom the Software is
furnished to do so, subject to the following conditions:

The above copyright notice and this permission notice shall be included in all
copies or substantial portions of the Software.

THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE
AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER
LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM,
OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE
SOFTWARE.
