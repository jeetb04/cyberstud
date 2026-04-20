# CyberShishya - Complete Project Skills & Features Document

## Project Overview

**Project Name:** CyberShishya - AI-Orchestrated Cyber Range with CTF  
**Type:** Full-stack cybersecurity training platform  
**Purpose:** Hands-on cybersecurity learning with AI Council guidance, vulnerable lab environments, and CTF challenges  
**Version:** 1.0.0 | **License:** MIT

---

## 1. Tech Stack

| Layer | Technology | Purpose |
|-------|-----------|---------|
| Frontend | React 18.2 | SPA interface |
| Styling | Tailwind CSS 3.4 | Utility-first CSS |
| Build Tool | Vite 5.0 | Dev & production builds |
| HTTP Client | Axios 1.6 | API calls with JWT interceptors |
| Routing | React Router DOM 6.20 | Page navigation |
| Backend | FastAPI (Python 3.11) | Async API server |
| Server | Uvicorn | ASGI server |
| Database | SQLite + SQLAlchemy ORM | Persistent storage |
| Auth | JWT (python-jose) + Bcrypt | Token-based auth |
| Rate Limiting | SlowAPI | Request throttling |
| Containers | Docker Compose 3.8 | Multi-container orchestration |
| AI APIs | OpenAI, Anthropic, Gemini, Groq, Mistral | LLM integration |
| Async HTTP | httpx | Async API requests to LLMs |

---

## 2. Architecture Overview

```
                    +-----------------------+
                    |     Frontend (3000)   |
                    |  React + Tailwind     |
                    |  Nginx (production)   |
                    +-----------+-----------+
                                |
                    +-----------v-----------+
                    |     Backend (8000)    |
                    |       FastAPI         |
                    +-----------+-----------+
                       |        |        |
          +------------+   +----+----+   +-------------+
          |                |         |                  |
  +-------v------+  +-----v---+  +--v-----------+  +--v-----------+
  |   SQLite DB  |  | Docker  |  | AI Council   |  | Governance   |
  |  SQLAlchemy  |  |  API    |  | (5 LLMs)     |  |   Layer      |
  +--------------+  +---------+  +--------------+  +--------------+
                        |
              +---------v----------+
              | Vulnerable Labs    |
              | (Flask per-user)   |
              | Ports 9000-9100    |
              +--------------------+
```

---

## 3. Directory Structure

```
bajrangbali_k_shishya/
├── .env.example                      # Environment template
├── docker-compose.yml                # Docker orchestration
├── README.md                         # Documentation
│
├── backend/                          # FastAPI Backend
│   ├── Dockerfile
│   ├── requirements.txt
│   └── app/
│       ├── main.py                   # Entry point + seed data
│       ├── database.py               # DB setup (SQLite + SQLAlchemy)
│       ├── models/
│       │   └── models.py             # All ORM models
│       ├── routes/
│       │   ├── auth.py               # Authentication (JWT)
│       │   ├── ctf.py                # CTF challenges & submissions
│       │   ├── labs.py               # Docker lab management
│       │   ├── council.py            # AI Council endpoints
│       │   ├── gamification.py       # XP, badges, ranks, skills
│       │   ├── hints.py              # AI-powered hints
│       │   ├── daily.py              # Daily challenge generation
│       │   ├── learning.py           # Learning paths
│       │   └── admin.py             # Admin endpoints
│       └── services/
│           ├── audit.py              # Structured audit logging
│           ├── governance.py         # AI content validation
│           └── ai/
│               ├── base_provider.py  # Abstract AI provider
│               ├── council.py        # AI Council orchestration
│               ├── openai_provider.py
│               ├── claude_provider.py
│               ├── gemini_provider.py
│               ├── groq_provider.py
│               └── mistral_provider.py
│
├── frontend/                         # React Frontend
│   ├── Dockerfile
│   ├── nginx.conf
│   ├── package.json
│   ├── vite.config.js
│   ├── tailwind.config.js
│   └── src/
│       ├── main.jsx
│       ├── App.jsx                   # Root + routing
│       ├── api/
│       │   └── axios.js              # API client
│       ├── components/
│       │   └── Navbar.jsx
│       └── pages/
│           ├── Login.jsx
│           ├── Register.jsx
│           ├── Dashboard.jsx
│           ├── CTF.jsx
│           ├── Scoreboard.jsx
│           ├── Profile.jsx
│           ├── LearningPaths.jsx
│           └── Admin.jsx
│
└── labs/                             # Vulnerable Lab
    └── vuln_app/
        ├── Dockerfile
        ├── app.py                    # Intentionally vulnerable Flask app
        ├── requirements.txt
        └── templates/
            ├── login.html
            ├── dashboard.html
            └── upload.html
```

---

## 4. Database Models

### User
| Field | Type | Description |
|-------|------|-------------|
| id | Integer, PK | Auto-increment |
| username | String, unique | Login identifier |
| email | String, unique | User email |
| hashed_password | String | Bcrypt hashed |
| is_admin | Boolean | Admin flag (default: False) |
| created_at | DateTime | Registration time |
| xp | Integer | Experience points (default: 0) |
| rank | String | Current rank (default: "Script Kiddie") |
| streak_days | Integer | Consecutive daily solves |
| last_active | DateTime | Last activity timestamp |

### Lab
| Field | Type | Description |
|-------|------|-------------|
| id | Integer, PK | Auto-increment |
| user_id | FK → User | Owner |
| container_id | String | Docker container ID |
| lab_type | String | Lab type (default: "vuln-lab") |
| status | String | Running state |
| port | Integer | Mapped host port |
| created_at | DateTime | Creation time |

### CTFChallenge
| Field | Type | Description |
|-------|------|-------------|
| id | Integer, PK | Auto-increment |
| title | String | Challenge name |
| description | Text | Full description |
| difficulty | String | L1, L2, L3 |
| flag | String | Correct flag answer |
| points | Integer | Score value |
| category | String | web, pwn, crypto, forensics, misc, network, recon |
| is_ai_generated | Boolean | AI-created flag |
| mitre_attack_id | String | MITRE ATT&CK reference |
| owasp_category | String | OWASP Top 10 classification |
| nice_category | String | NICE framework mapping |
| tags | Text | Comma-separated tags |
| designed_by | String | AI model name |
| approved_by | String | Approver |

### CTFSubmission
| Field | Type | Description |
|-------|------|-------------|
| id | Integer, PK | Auto-increment |
| user_id | FK → User | Submitter |
| challenge_id | FK → CTFChallenge | Target challenge |
| submitted_flag | String | User's attempt |
| is_correct | Boolean | Correctness |
| submitted_at | DateTime | Submission time |

### LearningPath
| Field | Type | Description |
|-------|------|-------------|
| id | Integer, PK | Auto-increment |
| name | String, unique | Path name |
| description | Text | Path overview |
| difficulty | String | beginner, intermediate, advanced |
| category | String | Topic area |
| estimated_hours | Integer | Completion estimate |
| icon | String | Display icon |
| order | Integer | Display order |
| is_active | Boolean | Active flag |

### LearningPathChallenge (Junction)
| Field | Type | Description |
|-------|------|-------------|
| id | Integer, PK | Auto-increment |
| path_id | FK → LearningPath | Parent path |
| challenge_id | FK → CTFChallenge | Linked challenge |
| order | Integer | Sequence in path |

### UserPathProgress
| Field | Type | Description |
|-------|------|-------------|
| id | Integer, PK | Auto-increment |
| user_id | FK → User | Learner |
| path_id | FK → LearningPath | Enrolled path |
| started_at | DateTime | Enrollment date |
| completed_at | DateTime | Completion date |
| current_challenge_order | Integer | Current position |

### UserBadge
| Field | Type | Description |
|-------|------|-------------|
| id | Integer, PK | Auto-increment |
| user_id | FK → User | Badge holder |
| badge_name | String | Badge identifier |
| badge_icon | String | Display icon |
| badge_description | String | Description text |
| earned_at | DateTime | Award time |

### UserSkill
| Field | Type | Description |
|-------|------|-------------|
| id | Integer, PK | Auto-increment |
| user_id | FK → User | Skill owner |
| category | String | Skill category |
| score | Integer | Proficiency score |
| challenges_solved | Integer | Solve count |
| last_updated | DateTime | Last update |

### ChallengeHint
| Field | Type | Description |
|-------|------|-------------|
| id | Integer, PK | Auto-increment |
| challenge_id | FK → CTFChallenge | Target challenge |
| hint_level | Integer | 1, 2, or 3 |
| hint_text | Text | Hint content |
| points_cost | Integer | XP cost |
| is_ai_generated | Boolean | AI-created flag |

### HintRequest
| Field | Type | Description |
|-------|------|-------------|
| id | Integer, PK | Auto-increment |
| user_id | FK → User | Requester |
| challenge_id | FK → CTFChallenge | Target challenge |
| hint_level | Integer | Requested level |
| ai_response | Text | AI-generated hint |
| requested_at | DateTime | Request time |

### DailyChallenge
| Field | Type | Description |
|-------|------|-------------|
| id | Integer, PK | Auto-increment |
| challenge_id | FK → CTFChallenge | Daily challenge |
| date | String | "YYYY-MM-DD" |
| cve_id | String | CVE reference |
| is_active | Boolean | Active flag |

---

## 5. Complete API Endpoints

### Authentication (`/auth`)
| Method | Endpoint | Description | Rate Limit |
|--------|----------|-------------|------------|
| POST | `/auth/register` | Register new user | 5/min |
| POST | `/auth/login` | Login, returns JWT | 10/min |
| GET | `/auth/me` | Get current user profile | - |

### CTF Challenges (`/ctf`)
| Method | Endpoint | Description | Rate Limit |
|--------|----------|-------------|------------|
| GET | `/ctf/list` | List all challenges | - |
| POST | `/ctf/start` | Start a challenge | - |
| POST | `/ctf/submit-flag` | Submit flag answer | 20/min |
| GET | `/ctf/scoreboard` | Global scoreboard | - |

### Labs (`/labs`)
| Method | Endpoint | Description |
|--------|----------|-------------|
| POST | `/labs/start` | Start Docker lab instance |
| POST | `/labs/stop` | Stop lab container |
| GET | `/labs/list` | List user's labs |

### Gamification (`/gamification`)
| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/gamification/profile` | XP, rank, badges, skills |
| GET | `/gamification/badges` | All badge definitions |
| POST | `/gamification/check-badges` | Award earned badges |

### Hints (`/hints`)
| Method | Endpoint | Description | Rate Limit |
|--------|----------|-------------|------------|
| POST | `/hints/request` | Request AI hint (costs XP) | 10/min |
| GET | `/hints/challenge/{id}` | Get unlocked hints | - |

### Daily Challenge (`/daily`)
| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/daily/challenge` | Get today's challenge |
| GET | `/daily/history` | Last 30 daily challenges |

### Learning Paths (`/learning`)
| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/learning/paths` | List all paths |
| GET | `/learning/paths/{id}` | Path detail + progress |
| POST | `/learning/paths/{id}/start` | Enroll in path |
| GET | `/learning/progress` | Overall progress |

### AI Council (`/council`)
| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/council/status` | Council member status |
| POST | `/council/generate-challenge` | AI-generate challenge |
| POST | `/council/generate-lab` | AI-generate lab config |

### Admin (`/admin`) - Admin Only
| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/admin/users` | List all users |
| GET | `/admin/labs` | List all labs |
| GET | `/admin/challenges` | List all challenges |
| POST | `/admin/generate-challenge` | Generate by category/difficulty |
| POST | `/admin/generate-challenge-topic` | Generate by custom topic |
| POST | `/admin/generate-lab` | Generate lab config |
| GET | `/admin/council-status` | Council details |

### Health
| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/` | API info |
| GET | `/health` | Health check |

**Total: 30+ API endpoints**

---

## 6. AI Council System

### Architecture

```
┌──────────────────────────────────────────────────────────┐
│                   AI COUNCIL PIPELINE                    │
├──────────────────────────────────────────────────────────┤
│                                                          │
│  ROLE 1: CTF Challenge Designer                         │
│  Model: OpenAI GPT-4o / Anthropic Claude (fallback)     │
│  Task: Generate creative CTF challenges                 │
│                                                          │
│  ROLE 2: Lab Environment Architect                      │
│  Model: Google Gemini 2.0 Flash                         │
│  Task: Design Docker lab configurations                 │
│                                                          │
│  ROLE 3: Quality Evaluator                              │
│  Model: Groq Llama 3.3 70B                              │
│  Task: Review quality, validate structure               │
│                                                          │
│  ROLE 4: Boss - Security Governor                       │
│  Model: Mistral AI                                      │
│  Task: Final approval/rejection with governance         │
│                                                          │
└──────────────────────────────────────────────────────────┘
```

### Pipeline Flows

**Challenge Generation:**
```
Designer (GPT-4o) → Evaluator (Groq) → Boss (Mistral) → Save
```

**Lab Generation:**
```
Architect (Gemini) → Evaluator (Groq) → Boss (Mistral) → Save
```

### AI Provider Classes
| Provider | Model | Role | Fallback |
|----------|-------|------|----------|
| OpenAIProvider | GPT-4o | Challenge Designer | Mock data |
| ClaudeProvider | Claude Sonnet | Backup Designer | Mock data |
| GeminiProvider | Gemini 2.0 Flash | Lab Architect | Mock data |
| GroqProvider | Llama 3.3 70B | Quality Evaluator | Mock data |
| MistralProvider | Mistral AI | Security Governor | Mock data |

### Governance Layer
- Validates CTF challenge structure (title, description, difficulty, flag, points, category)
- Enforces flag format (`FLAG{...}`)
- Maps difficulty to points (L1=100, L2=200, L3=300)
- Blocks dangerous commands in descriptions
- Validates lab configurations for isolation
- Checks for external access (internal networks only)

---

## 7. Gamification System

### Rank Progression
| Rank | XP Required |
|------|-------------|
| Script Kiddie | 0 |
| Apprentice | 100 |
| Hacker | 300 |
| Cyber Warrior | 600 |
| Elite Hacker | 1000 |
| Master | 1500 |
| Grandmaster | 2500 |
| Legend | 4000 |
| Omniscient | 6000 |

### Badge Types (10)
| Badge | Condition |
|-------|-----------|
| First Blood | First challenge solved |
| Streak Master | 7-day solve streak |
| Web Warrior | 5 web challenges solved |
| Crypto King | 5 crypto challenges solved |
| PWN Master | 3 pwn challenges solved |
| Network Ninja | 3 network challenges solved |
| Forensic Eye | 3 forensics challenges solved |
| Perfect Score | Challenge solved without hints |
| Speed Demon | Challenge solved within 5 minutes |
| Centurion | 100+ XP earned |

### XP Awards
| Action | XP |
|--------|-----|
| Correct flag (L1) | 100 |
| Correct flag (L2) | 200 |
| Correct flag (L3) | 300 |
| Hint cost (Level 1) | -10 |
| Hint cost (Level 2) | -25 |
| Hint cost (Level 3) | -50 |

### Skill Categories
web, pwn, crypto, forensics, network, recon, misc

---

## 8. Vulnerable Lab Environment

### Lab Application (Flask)
- Intentionally vulnerable Flask web app
- Docker containerized, per-user instances
- Accessible on ports 9000-9100

### Embedded Vulnerabilities & CTF Flags

| Vulnerability | Location | Flag | Exploitation |
|--------------|----------|------|-------------|
| SQL Injection | `/login` | `FLAG{sql_master_2024}` | `' OR '1'='1' --` |
| Unrestricted File Upload | `/upload` | `FLAG{upload_ninja_2024}` | Upload .php/.py/.sh file |
| Hidden Admin Panel | `/secret-admin-panel` | `FLAG{secret_panel_found}` | Directory enumeration |

### Pre-seeded Lab Users
| Username | Password | Role |
|----------|----------|------|
| admin | admin123 | admin |
| user1 | password1 | user |

---

## 9. Pre-seeded CTF Challenges

| Title | Category | Difficulty | Points | Flag |
|-------|----------|-----------|--------|------|
| SQL Injection 101 | web | L1 | 100 | `FLAG{sql_injection_master}` |
| File Upload Bypass | web | L2 | 200 | `FLAG{upload_bypass_pro}` |
| Hidden Admin Panel | web | L1 | 100 | `FLAG{admin_panel_found}` |
| Buffer Overflow Basics | pwn | L3 | 300 | `FLAG{buffer_overflow_king}` |
| XSS Cookie Stealer | web | L2 | 200 | `FLAG{xss_cookie_monster}` |
| Weak Cipher Cracker | crypto | L1 | 100 | `FLAG{cipher_cracked}` |
| Network Packet Analysis | network | L2 | 200 | `FLAG{packet_detective}` |
| Metadata Forensics | forensics | L1 | 100 | `FLAG{metadata_hunter}` |

---

## 10. Pre-seeded Learning Paths

| Path | Difficulty | Hours | Category |
|------|-----------|-------|----------|
| Web Security Fundamentals | beginner | 10 | web |
| Network Penetration Testing | intermediate | 15 | network |
| Cryptography Attacks | intermediate | 12 | crypto |
| Binary Exploitation | advanced | 20 | pwn |
| OWASP Top 10 Mastery | beginner | 8 | web |
| Digital Forensics & IR | intermediate | 14 | forensics |

---

## 11. Frontend Pages & Components

| Page | File | Key Features |
|------|------|-------------|
| Login | `Login.jsx` | Form-based auth, error handling |
| Register | `Register.jsx` | User registration with validation |
| Dashboard | `Dashboard.jsx` | Stats cards, lab control, daily challenge, quick links |
| CTF | `CTF.jsx` | Challenge listing, filtering, flag submission, hints |
| Scoreboard | `Scoreboard.jsx` | Global rankings sorted by score |
| Profile | `Profile.jsx` | XP, rank, badges, skill radar, path progress |
| Learning Paths | `LearningPaths.jsx` | Path listing, enrollment, progression |
| Admin | `Admin.jsx` | Challenge/lab generation, council status, management |
| Navbar | `Navbar.jsx` | Navigation, logout, current user |

### Frontend Features
- JWT authentication (localStorage)
- Axios interceptors for auto token attachment & 401 redirect
- Auth context provider for state management
- Protected admin routes
- Cybersecurity aesthetic (neon greens, cyans, dark backgrounds)
- Responsive grid layouts with Tailwind CSS

---

## 12. Security Features

### Backend Security
- JWT authentication (HS256, 24-hour expiration)
- Bcrypt password hashing (salted)
- Rate limiting per endpoint (SlowAPI)
- CORS middleware (configurable origins)
- Security headers (X-Content-Type-Options, X-Frame-Options, X-XSS-Protection, etc.)

### Database Security
- SQLite WAL mode (Write-Ahead Logging)
- Foreign keys enabled
- Connection pooling with timeout

### AI Content Governance
- GovernanceLayer validates all AI-generated content
- Blocks dangerous commands (rm -rf, mkfs, dd if=, etc.)
- Enforces flag format
- Validates lab configurations for network isolation

### Audit Logging
- Structured JSON logging
- Tracks: registrations, logins, flag submissions, admin actions
- IP address logging

---

## 13. Docker Deployment

### Services
| Service | Port | Image | Purpose |
|---------|------|-------|---------|
| backend | 8000 | python:3.11-slim | FastAPI server |
| frontend | 3000 | node:18 → nginx | React SPA |
| vuln-lab-build | - | python:3.11-slim | Pre-builds lab image |
| vuln-lab (dynamic) | 9000-9100 | vuln-lab:latest | Per-user lab instances |

### Deployment Command
```bash
docker-compose up --build
```

### Volumes
- `db-data` - Persistent SQLite database storage

---

## 14. Environment Variables

```env
OPENAI_API_KEY=           # OpenAI GPT-4o (Challenge Designer)
ANTHROPIC_API_KEY=        # Anthropic Claude (Backup Designer)
GROQ_API_KEY=             # Groq Llama 3.3 70B (Quality Evaluator)
MISTRAL_API_KEY=          # Mistral AI (Security Governor)
GEMINI_API_KEY=           # Google Gemini 2.0 Flash (Lab Architect)
JWT_SECRET=               # JWT signing secret
ALLOWED_ORIGINS=          # CORS allowed origins
RATE_LIMIT_PER_MINUTE=    # Global rate limit
```

---

## 15. Default Credentials

### Platform Admin
- **Username:** admin | **Password:** admin123

---

## 16. Key Metrics

| Metric | Value |
|--------|-------|
| Total API Endpoints | 30+ |
| Database Models | 11 |
| AI Providers | 5 |
| CTF Categories | 7 |
| Pre-seeded Challenges | 8 |
| Learning Paths | 6 |
| Badge Types | 10 |
| Rank Levels | 9 |
| Frontend Pages | 8 |
| Docker Services | 3 (+ dynamic labs) |

---

*Document generated on 2026-04-10 for CyberShishya v1.0.0*
