# 🔍 JobLens — AI Career Decision Intelligence Engine

> **"AI that protects your ambition."**

JobLens is an AI-powered career intelligence system that analyzes any job description and tells you whether it's worth your time — using real labor market data, predatory pattern detection, and role-aware intelligence.

**Not just "Can I get hired?" — but "Should I even apply?"**

---

## 🏆 Built For

Zerve AI Hackathon — using the LinkedIn Job Postings Dataset (33,000+ real job postings)

---

## 🚀 Live Demo

Paste any job description → get instant intelligence in under 10 seconds.

---

## ✨ Key Features

### 🛡️ Predatory Risk Engine
Detects exploitation patterns across 7 categories:
- Unpaid labor / certificate bait
- WhatsApp-only applications
- "Available anytime" / hustle culture language
- Credential manipulation
- Scope overload for entry-level roles
- Wallet/MLM scams

Outputs a **Predatory Risk Score (0–10)** with category-level evidence.

### 📊 Dataset-Powered Intelligence
Every analysis is grounded in real data from 33,000+ LinkedIn job postings:
- **Real salary ranges** filtered by function, tier, and region
- **Real competition ratios** from applies/views data
- **Real skill demand frequency** from matching job descriptions
- **Real market benchmarks** compared against stated compensation

### 🧠 5-Layer Intelligence Engine

| Layer | Purpose |
|-------|---------|
| Role Identity | Classifies function (15 types) + tier (7 levels) |
| Predatory Detection | Exploitation scoring + startup type classification |
| Benchmark Intelligence | Region + function + tier aware salary comparison |
| Career Ceiling Engine | Automation risk, prestige signal, mobility paths |
| Skill Intelligence | Core vs adjacent vs hallucinated skill separation |

### ⚡ Intelligence Breakdown (8 Metrics)
- Learning Potential
- Salary Fairness
- Resume Signal
- Burnout Risk
- Mentorship Value
- Strategic Learning ROI
- Compensation Reliability
- Structure Quality

### 🎯 Smart Verdict System
```
APPLY
APPLY (Elite Growth)
APPLY (Structured Growth)
APPLY (High Growth, High Pressure)
CONDITIONAL
CONDITIONAL (Track-Specific)
CONDITIONAL (Stable but Low Ceiling)
HIGH RISK
SKIP
PREDATORY / SCAM SIGNAL
```

### 🔄 Career Mobility Paths
Function-aware career progression mapping — not generic, role-specific.

### 📈 Career Ceiling Analysis
- Career ceiling rating
- Automation risk assessment
- Prestige signal strength
- Typical mobility paths

### 🎯 Ambition Match
10-dimension personal alignment check including:
Money Now, Wealth Upside, Skill Growth, PM/Ops Track, Stability, Work-Life Balance, Legitimacy, Automation Safety

---

## 🗃️ Dataset Usage

| Dataset Feature | How JobLens Uses It |
|----------------|-------------------|
| `normalized_salary` + `pay_period` | Real annual salary calculation by role/tier |
| `title` + `formatted_experience_level` | Role matching for benchmarking |
| `applies` / `views` | Real competition ratio per role category |
| `description` + `skills_desc` | Skill demand frequency analysis |
| `remote_allowed` | Remote work percentage for similar roles |

---

## 🛠️ Tech Stack

| Component | Technology |
|-----------|-----------|
| Backend | Python + Flask |
| AI Analysis | Groq API (llama-3.3-70b-versatile) |
| Data Processing | Pandas + NumPy |
| Dataset | LinkedIn Job Postings (Kaggle) |
| Deployment | Render |
| Frontend | Vanilla HTML/CSS/JS |

---

## 📁 Project Structure

```
joblens/
├── app.py              # Flask server + API routes
├── analyzer.py         # 5-layer intelligence engine
├── data_engine.py      # Dataset processing + benchmarking
├── templates/
│   └── index.html      # Frontend UI
├── job_postings.csv    # LinkedIn dataset (33k+ postings)
├── salaries.csv        # Salary dataset
├── requirements.txt    # Dependencies
└── .env                # GROQ_API_KEY
```

---

## ⚙️ Local Setup

```bash
# Clone the repo
git clone https://github.com/yourusername/joblens
cd joblens

# Install dependencies
pip install -r requirements.txt

# Set up environment
echo "GROQ_API_KEY=your_key_here" > .env

# Download dataset from Kaggle
# kaggle.com/datasets/arshkon/linkedin-job-postings
# Place job_postings.csv and salaries.csv in root

# Run
python app.py
```

Open `http://localhost:5000`

---

## 📦 Requirements

```
flask
groq
pandas
numpy
python-dotenv
gunicorn
```

---

## 🔌 API

### `POST /analyze`

**Request:**
```json
{
  "job_description": "Paste full job description here..."
}
```

**Response:**
```json
{
  "status": "success",
  "worth_score": 72,
  "verdict": "APPLY (Structured Growth)",
  "predatory_score": 0.8,
  "predatory_label": "✅ LEGITIMATE",
  "role_tier": "junior",
  "function": "Product Management",
  "strategic_category": "Structured Startup",
  "salary_estimate": { "low": 20000, "average": 27500, "high": 35000, "currency": "INR", "unit": "monthly" },
  "demand_score": 7.2,
  "competition": { "level": "MEDIUM", "apply_rate": 8.4 },
  "sub_scores": { "learning_potential": 8.2, "burnout_risk": 4.1, ... },
  "career_mobility": [...],
  "ambition_match": {...},
  ...
}
```

---

## 🎯 What Makes JobLens Different

| Feature | Generic Job Analyzers | JobLens |
|---------|----------------------|---------|
| Salary data | Hallucinated / generic | Real dataset, filtered by function + tier + region |
| Scam detection | Basic keyword matching | 7-category predatory engine with weighted scoring |
| Career advice | Generic tips | Function-specific ceiling + mobility + automation risk |
| Role awareness | One-size-fits-all | 15 function types × 7 tier levels = nuanced scoring |
| Dataset usage | None | 33,000+ postings for every benchmark |

---

## 🧪 Test Cases

**Scam Role** → Score: 5/100 | Verdict: PREDATORY / SCAM SIGNAL | Predatory: 10/10

**Structured PM Internship** → Score: 74/100 | Verdict: APPLY (Structured Growth) | Predatory: 0.5/10

**Founding Engineer** → Score: 68/100 | Verdict: APPLY (High Growth, High Pressure) | Burnout: 8/10

**Data Entry Admin** → Score: 38/100 | Verdict: CONDITIONAL (Stable but Low Ceiling) | Ceiling: LOW

---

## 👨‍💻 Built By

**Manu B M** — BCA Honours, AI & Data Science | Mahatma Gandhi University, Kerala

Founder of [Lexora](https://github.com/buildlexora) — AI-powered vibe-coding agent

- GitHub: [@manubm77](https://github.com/manubm77)
- X: [@manubm77](https://twitter.com/manubm77)

---

## 📄 License

MIT License — free to use, modify, and build on.

---

*JobLens — Because your ambition deserves better than a bad job.*
