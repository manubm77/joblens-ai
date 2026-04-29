import os
import json
import re
from groq import Groq
from dotenv import load_dotenv

load_dotenv()
client = Groq(api_key=os.getenv("GROQ_API_KEY"))

# ══════════════════════════════════════════════════════════════════════════════
# LAYER 1 — ROLE IDENTITY ENGINE
# ══════════════════════════════════════════════════════════════════════════════

FUNCTION_TAXONOMY = {
    "ai_ml": [
        "machine learning", "ml engineer", "ai engineer", "deep learning",
        "nlp engineer", "computer vision", "llm engineer", "ai researcher",
        "model training", "neural network", "data science", "ml intern",
        "reinforcement learning", "generative ai", "pytorch", "tensorflow",
        "model evaluation", "fine tuning", "mlops"
    ],
    "ai_policy_governance": [
        "ai policy", "ai governance", "responsible ai", "ai ethics",
        "algorithmic accountability", "ai regulation", "ai regulatory",
        "public policy", "policy brief", "policy briefs", "governance framework",
        "governance frameworks", "compliance framework", "compliance frameworks",
        "comparative policy", "regulatory analysis", "institutional strategy",
        "public systems", "legal research", "legal analysis", "risk assessment",
        "model governance", "ai safety policy", "technology policy"
    ],
    "data_analytics": [
        "data analyst", "business analyst", "analytics", "business intelligence",
        "data visualization", "reporting analyst", "insights analyst",
        "bi analyst", "data operations", "sql analyst"
    ],
    "product_management": [
        "product manager", "product management", "pm intern", "product intern",
        "product owner", "product lead", "product strategy", "product roadmap",
        "product thinking", "product sense", "prd", "go-to-market"
    ],
    "product_operations": [
        "product operations", "product ops", "program manager",
        "technical program manager", "tpm", "product coordinator"
    ],
    "revenue_operations": [
        "revenue operations", "revops", "sales operations", "sales ops",
        "crm analyst", "crm manager", "customer success", "retention analyst",
        "churn", "customer operations", "account management"
    ],
    "full_stack_engineering": [
        "software engineer", "developer", "backend", "frontend", "full stack",
        "swe", "software developer", "web developer", "api developer",
        "mobile developer", "ios developer", "android developer"
    ],
    "devops_infra": [
        "devops", "sre", "platform engineer", "infrastructure", "cloud engineer",
        "kubernetes", "terraform", "ci/cd", "reliability engineer"
    ],
    "marketing_growth": [
        "marketing intern", "content marketing", "growth marketing",
        "social media", "seo", "performance marketing", "brand manager",
        "growth hacker", "demand generation", "digital marketing"
    ],
    "sales": [
        "sales intern", "business development", "sales representative",
        "account executive", "bdm", "sales associate", "inside sales"
    ],
    "business_development": [
        "business development", "bd intern", "bdm", "partnerships",
        "partnership manager", "strategic partnerships", "channel partnerships"
    ],
    "design": [
        "ui/ux", "product design", "visual design", "figma", "designer",
        "graphic designer", "ux researcher", "interaction designer"
    ],
    "customer_success": [
        "customer success", "customer success manager", "customer onboarding",
        "implementation specialist", "account management", "retention manager"
    ],
    "support_process": [
        "customer support", "support intern", "help desk", "customer service",
        "technical support", "tier 1 support", "process associate",
        "process executive", "call center", "bpo"
    ],
    "administrative": [
        "data entry", "admin", "administrative", "back office", "clerk",
        "coordinator", "office assistant", "virtual assistant",
        "data processing", "excel entry", "form filling"
    ],
    "research": [
        "research intern", "research analyst", "research assistant",
        "academic research", "literature review", "market research"
    ],
    "founder_zero_to_one": [
        "founding engineer", "founding member", "co-founder", "first engineer",
        "early employee", "founding team", "zero to one"
    ],
    "consulting": [
        "consultant", "management consultant", "strategy consultant",
        "advisory", "business consultant"
    ]
}

DOMAIN_ONTOLOGY = {
    "policy": [
        "policy", "policy brief", "public policy", "technology policy",
        "comparative policy", "regulation", "regulatory", "legislation"
    ],
    "governance": [
        "governance", "responsible ai", "ai ethics", "accountability",
        "risk framework", "governance framework", "model governance"
    ],
    "law_compliance": [
        "legal", "compliance", "audit", "privacy", "gdpr", "regulatory analysis",
        "risk assessment", "standards", "controls"
    ],
    "public_systems": [
        "government", "public sector", "public systems", "institutional",
        "civic", "multilateral", "think tank", "ngo"
    ],
    "engineering": [
        "build", "deploy", "api", "backend", "frontend", "software",
        "kubernetes", "terraform", "ci/cd", "docker", "cloud", "sre"
    ],
    "data": [
        "sql", "dashboard", "analytics", "data analysis", "statistics",
        "bi", "reporting"
    ],
    "product": [
        "product", "roadmap", "prd", "user research", "feature",
        "go-to-market"
    ],
    "business": [
        "strategy", "sales", "marketing", "operations", "partnerships",
        "customer"
    ],
    "research": [
        "research", "literature review", "survey", "qualitative",
        "quantitative", "evidence review", "white paper"
    ],
}

TECHNICAL_AI_SIGNALS = [
    "ml engineer", "ai engineer", "llm engineer", "machine learning engineer",
    "deep learning", "model training", "fine tuning", "pytorch", "tensorflow",
    "scikit-learn", "computer vision", "nlp engineer", "mlops", "vector database",
    "model deployment", "inference", "neural network"
]

NON_TECHNICAL_AI_SIGNALS = [
    "ai policy", "ai governance", "responsible ai", "ai ethics",
    "ai regulation", "regulatory analysis", "policy brief",
    "governance framework", "compliance framework", "legal research",
    "public policy", "public systems", "institutional strategy",
    "algorithmic accountability", "comparative framework"
]

BUSINESS_AI_SIGNALS = [
    "ai product", "ai operations", "ai strategy", "ai sales",
    "ai marketing", "ai adoption", "ai transformation", "ai enablement"
]

TIER_SIGNALS = {
    "scam_exploitative": [
        "unpaid", "no stipend", "certificate only", "potential stipend",
        "possible stipend", "performance based stipend", "exposure only",
        "volunteer", "unpaid trial", "unpaid test"
    ],
    "internship": [
        "internship", "intern", "trainee", "summer intern",
        "winter intern", "part-time intern"
    ],
    "junior": [
        "fresher", "entry level", "junior", "graduate", "0-1 year",
        "0-2 years", "recent graduate", "new grad"
    ],
    "mid": [
        "2-4 years", "2-5 years", "3-5 years", "mid level",
        "mid-senior", "associate", "1-3 years"
    ],
    "senior": [
        "senior", "lead", "principal", "staff", "5+ years",
        "7+ years", "tech lead", "engineering manager", "architect"
    ],
    "founding": [
        "founding engineer", "founding member", "co-founder",
        "first engineer", "early employee", "cto", "vp of"
    ],
    "executive": [
        "director", "head of", "chief", "vp", "c-level", "president"
    ]
}

STRATEGIC_CATEGORY_SIGNALS = {
    "Predatory Scam": [
        "unpaid", "certificate only", "whatsapp", "telegram only",
        "no compensation", "exposure", "volunteer work",
        "unpaid trial", "potential stipend"
    ],
    "Fake Prestige": [
        "world-class", "unicorn", "top 1%", "elite team only",
        "harvard", "stanford", "ivy league preferred",
        "revolutionary product", "change the world"
    ],
    "Dead-End Stable": [
        "data entry", "form filling", "data processing",
        "repetitive", "strict quota", "shift based",
        "no growth required", "basic admin", "routine"
    ],
    "Premium Accelerator": [
        "research lab", "phd preferred", "top tier", "prestigious",
        "fellowship", "residency", "well-funded", "series b", "series c",
        "faang", "big tech", "google", "microsoft", "meta"
    ],
    "Founding High Risk High Upside": [
        "founding engineer", "co-founder", "equity", "esop",
        "early stage", "pre-seed", "seed stage", "zero to one"
    ]
}

DEAD_END_SIGNALS = [
    "data entry", "form filling", "copy paste", "data processing",
    "excel sheet", "basic admin", "routine task", "repetitive",
    "no creativity required", "strict target", "shift work",
    "call center", "back office processing", "manual entry"
]

ELITE_ACCELERATOR_SIGNALS = [
    "research lab", "phd", "publications", "top tier", "fellowship",
    "residency", "faang", "prestigious", "well-funded", "series b",
    "series c", "ipo", "high mentorship", "structured program",
    "rotational program", "associate program"
]

# ══════════════════════════════════════════════════════════════════════════════
# LAYER 2 — PREDATORY + LEGITIMACY ENGINE
# ══════════════════════════════════════════════════════════════════════════════

PREDATORY_PHRASES = {
    "unpaid_labor": {
        "phrases": [
            "unpaid", "no stipend", "volunteer", "free internship",
            "certificate only", "only certificate", "for exposure",
            "exposure only", "no compensation", "possible stipend",
            "potential stipend", "stipend later", "performance-based stipend",
            "unpaid for first", "top performers may receive"
        ],
        "weight": 3.5
    },
    "exploitation_language": {
        "phrases": [
            "available anytime", "24/7 availability", "always available",
            "wear multiple hats", "must be hungry", "do whatever it takes",
            "no 9 to 5", "hustle culture", "no excuses",
            "weekend execution", "anytime availability",
            "treat it like your own startup"
        ],
        "weight": 2.2
    },
    "vague_illegitimate_structure": {
        "phrases": [
            "whatsapp only", "apply on whatsapp", "dm on whatsapp",
            "telegram only", "dm founder", "stealth startup",
            "idea stage", "concept stage", "pre-product",
            "undefined responsibilities", "role will evolve",
            "figure it out", "no formal structure", "wear all hats"
        ],
        "weight": 2.0
    },
    "credential_manipulation": {
        "phrases": [
            "certificate of completion", "letter of recommendation on performance",
            "great learning opportunity", "learn while you work",
            "unpaid but great for cv", "performance certificate",
            "ideal for freshers looking", "build your profile"
        ],
        "weight": 2.5
    },
    "founder_pressure": {
        "phrases": [
            "report to founder", "directly with the founder",
            "founder-led", "everyone does everything",
            "24-hour task", "unpaid task", "founder dependency"
        ],
        "weight": 1.2
    },
    "scope_overload_exploitative": {
        "phrases": [
            "marketing and engineering", "sales and development",
            "design and code and hr", "manage clients and build product",
            "growth hacker and ai operations and sales"
        ],
        "weight": 1.8
    },
    "wallet_scam": {
        "phrases": [
            "investment required", "buy our course", "purchase kit",
            "registration fee", "training fee", "deposit required",
            "mlm", "pyramid", "referral based income"
        ],
        "weight": 5.0
    }
}

STRUCTURE_POSITIVE = [
    "mentorship", "mentor", "structured program", "defined responsibilities",
    "clear deliverables", "reporting manager", "team lead", "supervisor",
    "case study", "interview process", "ppo", "pre-placement offer",
    "fixed stipend", "defined scope", "onboarding", "weekly check-in",
    "performance review", "learning goals", "career growth path",
    "sprint", "agile process", "okr", "kpi review", "quarterly goals",
    "team structure", "defined role", "structured feedback",
    "dashboard", "real datasets", "real product", "live product"
]

STRUCTURE_NEGATIVE = [
    "whatsapp", "no formal", "undefined", "figure it out",
    "no team yet", "no structure", "no onboarding",
    "no manager", "self-directed only", "you decide everything"
]

def calculate_predatory_risk(text, tier):
    t = text.lower()
    hits = {}
    total = 0.0

    for category, data in PREDATORY_PHRASES.items():
        matched = [p for p in data["phrases"] if p in t]
        if matched:
            hits[category] = matched
            total += len(matched) * data["weight"]

    # Amplify for internship/junior — exploitation is worse at entry
    multipliers = {
        "scam_exploitative": 2.0,
        "internship": 1.6,
        "junior": 1.3,
        "mid": 1.0,
        "senior": 0.8,
        "founding": 0.7
    }
    total *= multipliers.get(tier, 1.0)

    score = min(round(total, 1), 10.0)

    if score >= 8.0:
        label = "🚨 PREDATORY / SCAM"
    elif score >= 5.5:
        label = "⚠️ HIGH EXPLOITATION RISK"
    elif score >= 2.5:
        label = "🟡 MILD CONCERN"
    else:
        label = "✅ LEGITIMATE"

    return score, label, hits

def calculate_structure_quality(text, predatory_score):
    t = text.lower()
    score = 5.0
    pos = sum(1 for s in STRUCTURE_POSITIVE if s in t)
    neg = sum(1 for s in STRUCTURE_NEGATIVE if s in t)
    score += pos * 0.55
    score -= neg * 0.9
    if predatory_score >= 6:
        score = min(score, 3.0)
    return max(1.0, min(10.0, round(score, 1)))

def classify_startup_type(text, predatory_score, structure_score):
    t = text.lower()
    funded = any(k in t for k in ["series a", "series b", "series c",
                                    "funded", "backed by", "raised", "vc-backed"])
    mentorship = any(k in t for k in ["mentorship", "mentor", "guided by"])
    defined_pay = "₹" in text or "$" in text or "stipend" in t

    if predatory_score >= 7:
        return "Predatory"
    elif predatory_score >= 4.5 and structure_score < 4:
        return "Chaotic"
    elif funded and mentorship and defined_pay and structure_score >= 6.5:
        return "Structured Startup"
    elif funded and structure_score >= 7.5:
        return "Premium Startup"
    elif structure_score >= 5.5 and predatory_score < 2.5:
        return "Conditional Growth"
    else:
        return "Chaotic"

# ══════════════════════════════════════════════════════════════════════════════
# LAYER 1 — CLASSIFICATION ENGINE
# ══════════════════════════════════════════════════════════════════════════════

def detect_function(text):
    t = text.lower()
    domain = interpret_domain(text)
    if domain["function_override"]:
        return domain["function_override"]

    scores = {}
    for func, keywords in FUNCTION_TAXONOMY.items():
        scores[func] = sum(2 if k in t else 0 for k in keywords)

    # Dead end override
    dead_end_hits = sum(1 for s in DEAD_END_SIGNALS if s in t)
    if dead_end_hits >= 2:
        return "administrative"

    best = max(scores, key=scores.get)
    return best if scores[best] > 0 else "support_process"

def interpret_domain(text):
    t = text.lower()
    domain_scores = {
        domain: sum(1 for phrase in phrases if phrase in t)
        for domain, phrases in DOMAIN_ONTOLOGY.items()
    }
    primary_domain = max(domain_scores, key=domain_scores.get)
    top_score = domain_scores.get(primary_domain, 0)

    technical_ai = sum(1 for phrase in TECHNICAL_AI_SIGNALS if phrase in t)
    non_technical_ai = sum(1 for phrase in NON_TECHNICAL_AI_SIGNALS if phrase in t)
    business_ai = sum(1 for phrase in BUSINESS_AI_SIGNALS if phrase in t)

    if non_technical_ai >= 2 or (
        "ai" in t and any(domain_scores.get(d, 0) > 0 for d in [
            "policy", "governance", "law_compliance", "public_systems"
        ])
    ):
        ai_context_type = "AI as regulatory / governance subject matter"
        function_override = "ai_policy_governance"
        benchmark_cluster = "policy_governance"
        skill_ontology = "policy_governance"
        actual_function = "Policy / Governance Research"
    elif technical_ai >= 2:
        ai_context_type = "AI as technical implementation"
        function_override = None
        benchmark_cluster = "technical_ai"
        skill_ontology = "technical_ai"
        actual_function = "Technical AI"
    elif business_ai >= 1:
        ai_context_type = "AI as business / product strategy"
        function_override = None
        benchmark_cluster = "business_ai"
        skill_ontology = "business_ai"
        actual_function = "AI Business Strategy"
    elif "ai" in t:
        ai_context_type = "AI as thematic context"
        function_override = None
        benchmark_cluster = "multi_domain_unclear"
        skill_ontology = "domain_specific"
        actual_function = "Multi-domain / unclear"
    else:
        ai_context_type = "No explicit AI context"
        function_override = None
        benchmark_cluster = primary_domain if top_score else "general"
        skill_ontology = primary_domain if top_score else "general"
        actual_function = primary_domain.replace("_", " ").title() if top_score else "General"

    if top_score == 0:
        primary_domain = "multi_domain_unclear" if "ai" in t else "general"

    confidence = "HIGH" if max(technical_ai, non_technical_ai, business_ai, top_score) >= 3 else "MEDIUM" if max(technical_ai, non_technical_ai, business_ai, top_score) >= 1 else "LOW"
    if ai_context_type == "AI as thematic context":
        confidence = "LOW"

    return {
        "primary_domain": primary_domain,
        "actual_function": actual_function,
        "ai_context_type": ai_context_type,
        "benchmark_cluster": benchmark_cluster,
        "skill_ontology": skill_ontology,
        "function_override": function_override,
        "semantic_classification_confidence": confidence,
        "domain_scores": domain_scores,
        "ai_signal_counts": {
            "technical": technical_ai,
            "non_technical": non_technical_ai,
            "business": business_ai
        }
    }

def calculate_function_confidence(text, function):
    t = text.lower()
    domain = interpret_domain(text)
    if domain["function_override"] == function:
        return domain["semantic_classification_confidence"]
    scores = {
        func: sum(1 for k in keywords if k in t)
        for func, keywords in FUNCTION_TAXONOMY.items()
    }
    best_score = scores.get(function, 0)
    if any(k in t for k in DEAD_END_SIGNALS) and function == "administrative":
        return "HIGH"
    if best_score >= 3:
        return "HIGH"
    if best_score >= 1:
        return "MEDIUM"
    return "LOW"

def calculate_domain_accuracy(domain_interpretation):
    confidence = domain_interpretation.get("semantic_classification_confidence", "LOW")
    cluster = domain_interpretation.get("benchmark_cluster")
    if cluster == "multi_domain_unclear":
        return "LOW"
    return confidence

def calculate_functional_match_integrity(function, domain_interpretation):
    if domain_interpretation.get("function_override") == function:
        return "HIGH"
    if domain_interpretation.get("ai_context_type") == "AI as thematic context":
        return "LOW"
    return domain_interpretation.get("semantic_classification_confidence", "MEDIUM")

def calculate_benchmark_cluster_confidence(function, benchmark_confidence, domain_interpretation):
    if domain_interpretation.get("benchmark_cluster") == "multi_domain_unclear":
        return "LOW"
    if function == "ai_policy_governance" and domain_interpretation.get("benchmark_cluster") == "policy_governance":
        return benchmark_confidence
    return benchmark_confidence

def detect_tier(text, predatory_score):
    t = text.lower()

    # Scam override
    if predatory_score >= 7:
        return "scam_exploitative"

    # Check wallet/MLM
    wallet_hits = sum(1 for p in PREDATORY_PHRASES["wallet_scam"]["phrases"] if p in t)
    if wallet_hits >= 1:
        return "scam_exploitative"

    for tier, signals in TIER_SIGNALS.items():
        if any(s in t for s in signals):
            return tier

    # Salary-based inference
    if "₹" in text:
        monthly = re.findall(r'₹\s*(\d[\d,]*)', text)
        if monthly:
            val = int(monthly[0].replace(",",""))
            if val == 0 or val < 3000:
                return "scam_exploitative"
            elif val < 20000:
                return "internship"
            elif val < 60000:
                return "junior"
            elif val < 150000:
                return "mid"
            else:
                return "senior"

    return "junior"

def calculate_tier_confidence(text, tier, predatory_score):
    t = text.lower()
    if tier == "scam_exploitative" and predatory_score >= 5:
        return "HIGH"
    signal_count = sum(1 for k in TIER_SIGNALS.get(tier, []) if k in t)
    has_years = bool(re.search(r"\b\d+\+?\s*(?:-\s*\d+\s*)?years?\b", t))
    has_comp_signal = any(k in t for k in [
        "salary", "stipend", "ctc", "lpa", "$", "â‚¹", "equity", "esop"
    ])
    if signal_count >= 2 or (signal_count >= 1 and (has_years or has_comp_signal)):
        return "HIGH"
    if signal_count >= 1 or has_years:
        return "MEDIUM"
    return "LOW"

def detect_strategic_category(text, function, tier, predatory_score, structure_score):
    t = text.lower()

    if predatory_score >= 7 or tier == "scam_exploitative":
        return "Predatory Scam"

    # Wallet scam
    if any(p in t for p in PREDATORY_PHRASES["wallet_scam"]["phrases"]):
        return "Predatory Scam"

    # Dead-end detection
    dead_end_hits = sum(1 for s in DEAD_END_SIGNALS if s in t)
    if dead_end_hits >= 2 or function == "administrative":
        return "Dead-End Stable"

    # Elite accelerator
    elite_hits = sum(1 for s in ELITE_ACCELERATOR_SIGNALS if s in t)
    if elite_hits >= 2 and predatory_score < 2:
        return "Premium Accelerator"

    if function == "ai_policy_governance":
        institutional_hits = sum(1 for s in [
            "government", "think tank", "public policy", "regulatory",
            "governance", "responsible ai", "institutional",
            "international", "fellowship", "research lab"
        ] if s in t)
        if institutional_hits >= 3 and structure_score >= 5:
            return "Premium Accelerator"
        return "Conditional Growth"

    # Founding high risk
    if tier == "founding" or function == "founder_zero_to_one":
        return "Founding High Risk / High Upside"

    # Fake prestige
    fake_hits = sum(1 for s in STRATEGIC_CATEGORY_SIGNALS["Fake Prestige"] if s in t)
    if fake_hits >= 2 and predatory_score >= 3:
        return "Fake Prestige"

    # Structured startup
    if structure_score >= 6.5 and predatory_score < 2.5:
        if tier in ["internship", "junior"]:
            return "Structured Startup"
        return "Structured Startup"

    # Conditional growth
    if structure_score >= 4.5 and predatory_score < 4:
        return "Conditional Growth"

    return "Conditional Growth"

def detect_currency(text):
    if "₹" in text or "inr" in text.lower() or "lakh" in text.lower() or "lpa" in text.lower():
        return "INR"
    return "USD"

def detect_has_esop(text):
    t = text.lower()
    return any(k in t for k in ["esop", "equity", "stock options",
                                  "vesting", "ownership stake", "shares"])

# ══════════════════════════════════════════════════════════════════════════════
# LAYER 3 — BENCHMARK INTELLIGENCE ENGINE
# ══════════════════════════════════════════════════════════════════════════════

def extract_stated_salary(text, currency):
    if currency == "INR":
        lpa_range = r'(\d+(?:\.\d+)?)\s*(?:lpa|l\.p\.a|lakh per annum)\s*(?:to|–|-)\s*(\d+(?:\.\d+)?)'
        lpa_alt = r'[₹]?\s*(\d+(?:\.\d+)?)\s*[lL]\s*[-–to]+\s*[₹]?\s*(\d+(?:\.\d+)?)\s*[lL]'
        for pat in [lpa_range, lpa_alt]:
            m = re.findall(pat, text, re.IGNORECASE)
            if m:
                lo = float(m[0][0]) * 100000
                hi = float(m[0][1]) * 100000
                return {"low": int(lo), "average": int((lo+hi)/2), "high": int(hi),
                        "currency": "INR", "unit": "LPA",
                        "confidence": "high", "source": "stated"}, "high"
        lpa_single = r'(\d+(?:\.\d+)?)\s*(?:lpa|l\.p\.a|lakh per annum)'
        s = re.findall(lpa_single, text, re.IGNORECASE)
        if s:
            v = float(s[0]) * 100000
            return {"low": int(v*0.85), "average": int(v), "high": int(v*1.15),
                    "currency": "INR", "unit": "LPA",
                    "confidence": "medium", "source": "stated"}, "medium"
        monthly = r'[₹]?\s*(\d[\d,]*)\s*[–\-to]+\s*[₹]?\s*(\d[\d,]*)\s*(?:/month|per month|monthly)?'
        m = re.findall(monthly, text, re.IGNORECASE)
        if m:
            lo = int(m[0][0].replace(",",""))
            hi = int(m[0][1].replace(",",""))
            if 1000 <= lo <= 300000:
                return {"low": lo, "average": int((lo+hi)/2), "high": hi,
                        "currency": "INR", "unit": "monthly",
                        "confidence": "high", "source": "stated"}, "high"
    else:
        usd = r'\$\s*(\d[\d,]*[kK]?)\s*[–\-to]+\s*\$?\s*(\d[\d,]*[kK]?)'
        m = re.findall(usd, text)
        if m:
            def p(v):
                v = v.replace(",","")
                return int(float(v[:-1])*1000) if v.lower().endswith("k") else int(v)
            lo, hi = p(m[0][0]), p(m[0][1])
            if lo < hi and lo > 0:
                return {"low": lo, "average": int((lo+hi)/2), "high": hi,
                        "currency": "USD", "unit": "annual",
                        "confidence": "high", "source": "stated"}, "high"
    return None, "none"

# INR market benchmarks by function + tier (monthly)
INR_BENCHMARKS_MONTHLY = {
    ("internship", "ai_ml"):              (15000, 30000,  60000),
    ("internship", "full_stack_engineering"): (12000, 20000, 40000),
    ("internship", "data_analytics"):    (10000, 18000,  35000),
    ("internship", "ai_policy_governance"): (12000, 22000, 40000),
    ("internship", "product_management"): (15000, 25000, 45000),
    ("internship", "revenue_operations"): (12000, 20000, 35000),
    ("internship", "product_operations"): (12000, 20000, 35000),
    ("internship", "marketing_growth"):   (8000,  15000, 28000),
    ("internship", "design"):             (10000, 18000, 35000),
    ("internship", "sales"):              (8000,  12000, 22000),
    ("internship", "research"):           (10000, 20000, 40000),
    ("internship", "devops_infra"):       (12000, 22000, 40000),
    ("internship", "administrative"):     (5000,  8000,  15000),
    ("internship", "customer_support"):   (8000,  12000, 20000),
    ("junior", "ai_ml"):                  (40000, 70000, 120000),
    ("junior", "full_stack_engineering"): (25000, 50000, 90000),
    ("junior", "data_analytics"):         (20000, 40000, 70000),
    ("junior", "ai_policy_governance"):   (25000, 45000, 80000),
    ("junior", "product_management"):     (20000, 40000, 80000),
    ("junior", "revenue_operations"):     (18000, 35000, 60000),
    ("junior", "marketing_growth"):       (15000, 28000, 50000),
    ("junior", "design"):                 (15000, 30000, 55000),
    ("junior", "sales"):                  (15000, 25000, 45000),
    ("junior", "administrative"):         (10000, 15000, 25000),
    ("mid", "ai_ml"):                     (80000, 140000, 250000),
    ("mid", "full_stack_engineering"):    (60000, 110000, 180000),
    ("mid", "data_analytics"):            (50000, 90000, 150000),
    ("mid", "ai_policy_governance"):      (70000, 120000, 200000),
    ("mid", "product_management"):        (60000, 100000, 170000),
    ("mid", "revenue_operations"):        (45000, 80000, 130000),
    ("senior", "ai_ml"):                  (150000, 250000, 450000),
    ("senior", "full_stack_engineering"): (120000, 200000, 350000),
    ("senior", "product_management"):     (120000, 180000, 320000),
    ("senior", "ai_policy_governance"):   (140000, 220000, 380000),
}

USD_BENCHMARKS_ANNUAL = {
    ("internship", "ai_ml"):              (60000, 90000,  130000),
    ("internship", "full_stack_engineering"): (50000, 75000, 110000),
    ("internship", "data_analytics"):    (45000, 65000,  95000),
    ("internship", "ai_policy_governance"): (45000, 65000, 95000),
    ("internship", "product_management"): (50000, 72000, 105000),
    ("junior", "ai_ml"):                  (80000, 115000, 160000),
    ("junior", "full_stack_engineering"): (70000, 100000, 140000),
    ("junior", "data_analytics"):         (60000, 85000,  120000),
    ("junior", "ai_policy_governance"):   (60000, 85000, 125000),
    ("junior", "product_management"):     (65000, 92000,  130000),
    ("junior", "revenue_operations"):     (55000, 78000,  110000),
    ("junior", "marketing_growth"):       (45000, 65000,  95000),
    ("mid", "ai_ml"):                     (120000, 170000, 240000),
    ("mid", "full_stack_engineering"):    (100000, 145000, 200000),
    ("mid", "data_analytics"):            (85000, 120000, 165000),
    ("mid", "ai_policy_governance"):      (90000, 130000, 190000),
    ("mid", "product_management"):        (105000, 145000, 200000),
    ("senior", "ai_ml"):                  (180000, 250000, 370000),
    ("senior", "full_stack_engineering"): (155000, 215000, 310000),
    ("senior", "product_management"):     (150000, 210000, 300000),
    ("senior", "ai_policy_governance"):   (135000, 200000, 290000),
    ("founding", "full_stack_engineering"): (100000, 160000, 240000),
    ("founding", "ai_ml"):                (120000, 180000, 280000),
}

def get_market_benchmark(function, tier, currency, stated_salary):
    if tier == "scam_exploitative":
        return {
            "note": "Scam/unpaid role — no legitimate benchmark applicable",
            "confidence": "N/A"
        }

    if currency == "INR":
        key = (tier, function)
        benchmarks = INR_BENCHMARKS_MONTHLY
        unit = "monthly"
        sym = "₹"
    else:
        key = (tier, function)
        benchmarks = USD_BENCHMARKS_ANNUAL
        unit = "annual"
        sym = "$"

    if key in benchmarks:
        lo, av, hi = benchmarks[key]
        confidence = "HIGH"
    elif False:
        lo, av, hi = benchmarks[key]
        confidence = "LOW"
    else:
        return {"note": "Insufficient benchmark confidence for this role", "confidence": "LOW"}

    result = {
        "market_low": lo,
        "market_avg": av,
        "market_high": hi,
        "currency": currency,
        "unit": unit,
        "confidence": confidence,
        "function": function.replace("_"," ").title(),
        "tier": tier
    }

    if stated_salary and stated_salary.get("unit") == unit:
        stated_avg = stated_salary.get("average", 0)
        if stated_avg > 0 and av > 0:
            diff_pct = round(((stated_avg - av) / av) * 100, 1)
            result["vs_market_pct"] = diff_pct
            if diff_pct >= 20:
                result["vs_market_label"] = f"Above market by {abs(diff_pct)}% — strong offer"
            elif diff_pct >= 5:
                result["vs_market_label"] = f"Slightly above market ({abs(diff_pct)}%)"
            elif diff_pct <= -25:
                result["vs_market_label"] = f"Below market by {abs(diff_pct)}% — concerning"
            elif diff_pct <= -10:
                result["vs_market_label"] = f"Below market by {abs(diff_pct)}%"
            else:
                result["vs_market_label"] = "Inline with market range"

    return result

def build_benchmark_string(mb, function, tier):
    if not mb or "note" in mb:
        return mb.get("note", "Benchmark data unavailable") if mb else "Benchmark unavailable"

    curr = mb.get("currency","USD")
    unit = mb.get("unit","annual")
    sym = "₹" if curr == "INR" else "$"
    conf = mb.get("confidence","MEDIUM")

    s = (f"Market range for {function.replace('_',' ').title()} "
         f"({tier}) roles: "
         f"{sym}{mb['market_low']:,} – {sym}{mb['market_high']:,} "
         f"({unit}, avg {sym}{mb['market_avg']:,}). "
         f"Benchmark confidence: {conf}.")

    if mb.get("vs_market_label"):
        s += f" This offer is {mb['vs_market_label'].lower()}."

    return s

# ══════════════════════════════════════════════════════════════════════════════
# LAYER 4 — CAREER CEILING + MOBILITY ENGINE
# ══════════════════════════════════════════════════════════════════════════════

CEILING_PROFILES = {
    "ai_policy_governance": {
        "ceiling": "HIGH",
        "automation_risk": "LOW-MEDIUM",
        "prestige_signal": "HIGH",
        "institutional_leverage": "VERY HIGH",
        "mobility": [
            "AI Policy Analyst", "Governance Researcher",
            "Responsible AI Strategist", "Public Policy Advisor",
            "Regulatory Consultant", "GovTech Strategist",
            "Institutional AI Lead", "AI Ethics Specialist"
        ],
        "note": "Low technical depth does not mean low value. This track can carry high institutional leverage in regulation, governance, compliance, and public systems strategy."
    },
    "administrative": {
        "ceiling": "LOW",
        "automation_risk": "VERY HIGH",
        "prestige_signal": "LOW",
        "mobility": ["Operations Coordinator", "Office Manager", "Admin Lead"],
        "note": "Stable but highly automatable. Limited strategic upside."
    },
    "customer_success": {
        "ceiling": "MEDIUM-HIGH",
        "automation_risk": "MEDIUM",
        "prestige_signal": "MEDIUM",
        "mobility": ["Customer Success Manager", "Account Manager", "CX Strategy Lead"],
        "note": "Good mobility when tied to retention, onboarding, and revenue ownership."
    },
    "support_process": {
        "ceiling": "LOW-MEDIUM",
        "automation_risk": "HIGH",
        "prestige_signal": "LOW",
        "mobility": ["Process Lead", "Quality Analyst", "Customer Success"],
        "note": "Stable but process-heavy. Ceiling improves only with analytics, ownership, or customer success transition."
    },
    "revenue_operations": {
        "ceiling": "MEDIUM-HIGH",
        "automation_risk": "MEDIUM",
        "prestige_signal": "MEDIUM",
        "mobility": ["RevOps Lead", "VP of Revenue", "Product Operations", "PM"],
        "note": "Strong SaaS-era career with real PM/leadership upside."
    },
    "product_management": {
        "ceiling": "HIGH",
        "automation_risk": "LOW",
        "prestige_signal": "HIGH",
        "mobility": ["Senior PM", "Head of Product", "CPO", "Founder"],
        "note": "One of the strongest career tracks. High leverage and ceiling."
    },
    "product_operations": {
        "ceiling": "MEDIUM-HIGH",
        "automation_risk": "LOW-MEDIUM",
        "prestige_signal": "MEDIUM-HIGH",
        "mobility": ["PM", "Product Lead", "Head of Ops", "Startup COO"],
        "note": "Strong ops-to-PM pathway. Underrated track."
    },
    "ai_ml": {
        "ceiling": "VERY HIGH",
        "automation_risk": "VERY LOW",
        "prestige_signal": "VERY HIGH",
        "mobility": ["Senior ML Engineer", "AI Research Lead", "CTO", "AI Founder"],
        "note": "Premium technical track with decade-long demand."
    },
    "data_analytics": {
        "ceiling": "MEDIUM-HIGH",
        "automation_risk": "MEDIUM",
        "prestige_signal": "MEDIUM-HIGH",
        "mobility": ["Senior Analyst", "Data Science", "Product Analytics", "RevOps"],
        "note": "Strong analytical foundation. Ceiling depends on specialization."
    },
    "full_stack_engineering": {
        "ceiling": "HIGH",
        "automation_risk": "LOW-MEDIUM",
        "prestige_signal": "HIGH",
        "mobility": ["Senior Engineer", "Tech Lead", "Engineering Manager", "CTO"],
        "note": "Evergreen technical track with strong leverage."
    },
    "devops_infra": {
        "ceiling": "HIGH",
        "automation_risk": "LOW",
        "prestige_signal": "HIGH",
        "mobility": ["Senior SRE", "Platform Lead", "VP Engineering", "CTO"],
        "note": "Critical infrastructure role with strong compensation ceiling."
    },
    "marketing_growth": {
        "ceiling": "MEDIUM",
        "automation_risk": "MEDIUM-HIGH",
        "prestige_signal": "MEDIUM",
        "mobility": ["Growth Lead", "Head of Marketing", "CMO", "PM"],
        "note": "High creative ceiling but AI pressure on execution tasks."
    },
    "sales": {
        "ceiling": "MEDIUM",
        "automation_risk": "MEDIUM",
        "prestige_signal": "LOW-MEDIUM",
        "mobility": ["Account Executive", "Sales Manager", "VP Sales", "BD Lead"],
        "note": "Performance-driven. Ceiling depends on deal size and territory."
    },
    "design": {
        "ceiling": "MEDIUM-HIGH",
        "automation_risk": "MEDIUM",
        "prestige_signal": "MEDIUM-HIGH",
        "mobility": ["Senior Designer", "Design Lead", "Head of Design", "PM"],
        "note": "Strong portfolio leverage. AI tools shifting execution demands."
    },
    "research": {
        "ceiling": "HIGH",
        "automation_risk": "LOW",
        "prestige_signal": "VERY HIGH",
        "mobility": ["Research Scientist", "PhD", "AI Research Lead", "Founder"],
        "note": "Elite prestige signal. Best for academic/research career tracks."
    },
    "founder_zero_to_one": {
        "ceiling": "VERY HIGH",
        "automation_risk": "VERY LOW",
        "prestige_signal": "VERY HIGH",
        "mobility": ["CTO", "CEO", "Founder", "VC-backed Startup Builder"],
        "note": "Extreme upside. Extreme burnout. Binary outcome: fail or succeed big."
    },
    "consulting": {
        "ceiling": "MEDIUM-HIGH",
        "automation_risk": "MEDIUM",
        "prestige_signal": "HIGH",
        "mobility": ["Senior Consultant", "Manager", "Director", "Partner", "Startup"],
        "note": "Strong brand signal. Structured career with good exit options."
    }
}

def get_ceiling_profile(function, strategic_category):
    profile = CEILING_PROFILES.get(function, {
        "ceiling": "MEDIUM",
        "automation_risk": "MEDIUM",
        "prestige_signal": "MEDIUM",
        "mobility": ["Senior role in same function"],
        "note": "Standard career trajectory for this function."
    })

    if strategic_category == "Dead-End Stable":
        profile = dict(profile)
        profile["ceiling"] = "LOW"
        profile["note"] = "Stable income but limited strategic growth or skill leverage."

    if strategic_category == "Premium Accelerator":
        profile = dict(profile)
        profile["prestige_signal"] = "VERY HIGH"
        profile["note"] = "Elite accelerator — strong prestige and network leverage."

    return profile

# ══════════════════════════════════════════════════════════════════════════════
# LAYER 5 — SKILL INTELLIGENCE ENGINE
# ══════════════════════════════════════════════════════════════════════════════

FUNCTION_CORE_SKILLS = {
    "ai_policy_governance": [
        "policy writing", "governance analysis", "compliance frameworks",
        "policy brief", "policy briefs", "governance framework",
        "compliance framework",
        "structured research", "comparative policy", "documentation",
        "institutional analysis", "legal reading", "public systems",
        "regulatory analysis", "responsible ai", "ai ethics",
        "risk assessment", "stakeholder analysis"
    ],
    "ai_ml": ["python", "tensorflow", "pytorch", "scikit-learn", "nlp",
               "deep learning", "machine learning", "pandas", "numpy",
               "langchain", "llm", "transformers", "model evaluation"],
    "data_analytics": ["sql", "excel", "tableau", "power bi", "python",
                        "google sheets", "data visualization", "statistics",
                        "r", "google analytics", "a/b testing"],
    "product_management": ["product roadmap", "user research", "okr", "kpi",
                             "go-to-market", "stakeholder management", "figma",
                             "sql", "a/b testing", "agile", "jira", "prd"],
    "product_operations": ["jira", "notion", "asana", "okr", "kpi",
                             "sql", "dashboard", "workflow", "reporting"],
    "revenue_operations": ["hubspot", "salesforce", "crm", "excel", "sql",
                             "retention", "churn", "kpi", "dashboard",
                             "google sheets", "reporting", "onboarding"],
    "full_stack_engineering": ["python", "javascript", "react", "node",
                                 "sql", "git", "aws", "docker", "rest api",
                                 "postgresql", "mongodb", "typescript"],
    "devops_infra": ["kubernetes", "docker", "terraform", "aws", "gcp",
                      "azure", "ci/cd", "linux", "bash", "monitoring"],
    "marketing_growth": ["seo", "content marketing", "google analytics",
                           "social media", "email marketing", "hubspot",
                           "copywriting", "performance marketing", "a/b testing"],
    "sales": ["salesforce", "hubspot", "crm", "cold outreach",
               "pipeline management", "negotiation", "excel"],
    "business_development": ["crm", "partnerships", "lead generation",
                              "negotiation", "market research",
                              "pipeline management"],
    "design": ["figma", "sketch", "adobe xd", "prototyping",
                 "user research", "wireframing", "design systems"],
    "research": ["python", "r", "statistics", "literature review",
                   "data collection", "analysis", "academic writing"],
    "administrative": ["excel", "google sheets", "data entry", "ms word",
                         "email management", "scheduling", "reporting"],
    "customer_success": ["crm", "zendesk", "freshdesk", "communication",
                           "retention", "onboarding", "customer handling"],
    "support_process": ["crm", "zendesk", "freshdesk", "communication",
                           "ticketing", "quality audit", "process improvement"],
    "founder_zero_to_one": ["python", "product thinking", "go-to-market",
                              "system design", "fundraising", "agile"],
    "consulting": ["excel", "powerpoint", "sql", "data analysis",
                    "stakeholder management", "project management"]
}

ALL_SKILLS = list(set([
    skill for skills in FUNCTION_CORE_SKILLS.values() for skill in skills
] + [
    "blockchain", "rust", "c++", "elasticsearch", "kafka",
    "redis", "graphql", "microservices", "mlops", "devops",
    "opencv", "automation", "zapier", "notion", "no-code",
    "low-code", "ai agents", "workflow", "github", "api",
    "json", "saas", "agile", "okr", "kpi", "dashboard"
]))

def skill_in_text(skill, text):
    if len(skill) <= 2 or re.fullmatch(r"[a-zA-Z+#.]+", skill):
        return bool(re.search(rf"(?<![a-zA-Z0-9+#.]){re.escape(skill)}(?![a-zA-Z0-9+#.])", text))
    return skill in text

def extract_skills_smart(text, function):
    t = text.lower()
    core = FUNCTION_CORE_SKILLS.get(function, [])

    # Extract only skills actually mentioned in JD
    found_core = [s for s in core if skill_in_text(s, t)]
    found_adjacent = [s for s in ALL_SKILLS if skill_in_text(s, t) and s not in found_core]

    # Limit adjacent to avoid hallucination
    return {
        "core": found_core,
        "adjacent": found_adjacent[:8],
        "all": list(set(found_core + found_adjacent[:8]))
    }

# ══════════════════════════════════════════════════════════════════════════════
# SCORING ENGINE
# ══════════════════════════════════════════════════════════════════════════════

RED_FLAGS = {
    "compensation": [
        "competitive salary", "commission only", "equity only",
        "no salary mentioned", "negotiable", "below market",
        "no fixed salary", "performance based pay"
    ],
    "burnout": [
        "fast-paced", "wear many hats", "hustle", "always on",
        "24/7", "high pressure", "aggressive deadlines",
        "long hours", "move fast", "extreme ownership", "no excuses"
    ],
    "exploitation": [
        "rockstar", "ninja", "wizard", "guru", "unicorn",
        "undefined role", "changing priorities", "do everything"
    ],
    "uncertainty": [
        "potential ppo", "may not convert", "internship may not",
        "based on performance", "no guarantee", "ambiguity"
    ],
    "scope_risk": [
        "build from scratch", "no existing team", "lean team",
        "undefined roadmap", "zero to one"
    ]
}

def detect_red_flags(text, tier, predatory_score):
    t = text.lower()
    found = {}
    for category, flags in RED_FLAGS.items():
        hits = [f for f in flags if f in t]
        if hits:
            found[category] = hits

    # Remove compensation flags if salary is actually stated
    if "compensation" in found:
        has_pay = "₹" in text or "$" in text or "stipend" in t
        if has_pay:
            found["compensation"] = [f for f in found["compensation"]
                                      if f not in ["exposure", "competitive salary"]]
            if not found["compensation"]:
                del found["compensation"]

    if tier == "founding":
        ff = []
        if "esop" not in t and "equity" not in t:
            ff.append("no equity mentioned for founding role")
        if ff:
            found["founding_risk"] = ff

    return found

def classify_pressure_type(text, predatory_score, tier, structure_score):
    t = text.lower()
    if predatory_score >= 6 and any(k in t for k in ["available anytime","24/7","weekend"]):
        return "Predatory Burnout"
    elif tier == "founding" and any(k in t for k in ["fast-paced","move fast","ship fast"]):
        return "Founder Intensity"
    elif any(k in t for k in ["sprint","okr","kpi","milestone","target"]) and structure_score >= 5:
        return "Productive Pressure"
    elif any(k in t for k in ["fast-paced","move fast","early stage"]) and predatory_score < 3:
        return "Startup Hustle"
    return "Standard"

def calculate_burnout_risk(red_flags, tier, predatory_score, pressure_type,
                            structure_score, function, text):
    t = text.lower()
    br = 2.5
    br += len(red_flags.get("burnout", [])) * 0.9
    br += len(red_flags.get("scope_risk", [])) * 0.6
    br += len(red_flags.get("exploitation", [])) * 0.5

    PRESSURE_ADJUSTMENTS = {
        "Predatory Burnout": ("max", 8.5),
        "Founder Intensity": ("max", 7.0),
        "Startup Hustle": ("add", 1.5),
        "Productive Pressure": ("cap", 5.5),
        "Standard": ("none", 0)
    }
    adj_type, adj_val = PRESSURE_ADJUSTMENTS.get(pressure_type, ("none", 0))
    if adj_type == "max": br = max(br, adj_val)
    elif adj_type == "add": br = min(br + adj_val, 8.0)
    elif adj_type == "cap": br = min(br, adj_val)

    if tier == "founding": br = max(br, 6.5)
    if function == "administrative": br = min(br, 5.0)
    if function in ["revenue_operations", "product_operations"] and "target" in t:
        br = max(br, 4.0)
    if structure_score >= 7.5: br = max(br - 1.5, 2.0)
    if predatory_score >= 6: br = max(br, 7.5)

    return round(min(br, 10.0), 1)

def calculate_sub_scores(red_flags, skills, salary, demand, text,
                          tier, function, has_esop, predatory_score,
                          structure_score, pressure_type, strategic_category):
    t = text.lower()

    # ── Learning Potential ──────────────────────────────────────────────────
    learning = 4.5
    lk = ["mentor", "learn", "growth", "training", "hands-on",
          "prototype", "research", "build", "strategy", "cross-functional",
          "real datasets", "real product", "live product", "structured program"]
    learning += sum(0.45 for k in lk if k in t)

    FUNCTION_LEARNING_BOOST = {
        "ai_ml": 2.0, "ai_policy_governance": 1.7,
        "product_management": 1.5, "research": 1.8,
        "revenue_operations": 1.0, "product_operations": 1.2,
        "founder_zero_to_one": 1.8, "full_stack_engineering": 1.0
    }
    learning += FUNCTION_LEARNING_BOOST.get(function, 0)

    if tier == "founding": learning = min(learning + 1.5, 10.0)
    if strategic_category == "Dead-End Stable": learning = min(learning, 4.5)
    if strategic_category == "Premium Accelerator": learning = min(learning + 1.5, 10.0)
    if predatory_score >= 6: learning = min(learning, 4.5)
    if tier in ["internship", "junior"] and function not in ["ai_ml", "research"]:
        learning = min(learning, 8.5)
    learning = min(learning, 10.0)

    # ── Salary Fairness ─────────────────────────────────────────────────────
    sf = 5.0
    sf -= len(red_flags.get("compensation", [])) * 1.0
    sf -= len(red_flags.get("uncertainty", [])) * 0.5

    if salary:
        curr = salary.get("currency", "USD")
        avg = salary.get("average", 0)
        unit = salary.get("unit", "")

        if curr == "INR":
            if unit == "monthly":
                if avg == 0: sf = 0.5
                elif avg < 3000: sf = 1.0
                elif avg < 8000: sf = 2.0
                elif avg < 15000: sf = 3.5
                elif avg < 25000: sf += 0.5
                elif avg >= 25000: sf += 1.5
                elif avg >= 40000: sf += 2.5
        else:
            if avg > 180000: sf += 3.0
            elif avg > 120000: sf += 2.0
            elif avg > 80000: sf += 1.0
            elif avg > 50000: sf += 0.0
            elif avg < 30000: sf -= 2.5

    if predatory_score >= 7: sf = min(sf, 1.5)
    if strategic_category == "Predatory Scam": sf = 1.0

    upside = sf
    if has_esop and tier in ["founding", "senior"]:
        upside = min(sf + 2.5, 10.0)

    sf = max(1.0, min(10.0, sf))
    upside = max(1.0, min(10.0, upside))

    # ── Resume Signal ───────────────────────────────────────────────────────
    skill_count = len(skills.get("core", []))

    RESUME_BASE = {
        "founding": (7.0, 9.5),
        "senior": (6.0, 9.0),
        "mid": (5.0, 8.5),
        "internship": (4.0, 8.0),
        "junior": (3.5, 7.5),
        "scam_exploitative": (1.0, 3.0)
    }
    base, cap = RESUME_BASE.get(tier, (4.0, 8.0))

    FUNCTION_RS_BOOST = {
        "ai_ml": 1.5, "ai_policy_governance": 1.4,
        "research": 1.5, "product_management": 1.2,
        "founder_zero_to_one": 1.5, "devops_infra": 1.0,
        "administrative": -2.0, "customer_success": 0.2,
        "support_process": -1.0
    }
    rs = min(base + skill_count * 0.25 + FUNCTION_RS_BOOST.get(function, 0), cap)

    if strategic_category == "Premium Accelerator": rs = min(rs + 1.5, 9.5)
    if strategic_category == "Dead-End Stable": rs = min(rs, 4.5)
    if predatory_score >= 6: rs = min(rs, 4.0)

    # ── Burnout ─────────────────────────────────────────────────────────────
    br = calculate_burnout_risk(red_flags, tier, predatory_score,
                                 pressure_type, structure_score, function, text)

    # ── Comp Reliability ────────────────────────────────────────────────────
    if predatory_score >= 7 or tier == "scam_exploitative":
        comp_rel = 1.0
    elif predatory_score >= 4:
        comp_rel = 3.5
    elif salary and salary.get("source") == "stated":
        comp_rel = 8.5
    elif salary and salary.get("market_estimate"):
        comp_rel = 4.5
    else:
        comp_rel = 5.0

    # ── Mentorship Value ────────────────────────────────────────────────────
    mk = ["mentor", "mentorship", "guided by", "senior guidance",
          "1:1", "kpi review", "structured feedback", "learning manager"]
    mv = min(sum(2.5 for k in mk if k in t), 10.0)
    mv = max(mv, 1.0)
    if predatory_score >= 6: mv = min(mv, 2.5)

    # ── Strategic Learning ROI ──────────────────────────────────────────────
    slr = min((learning * 0.4) + (rs * 0.3) + (mv * 0.3), 10.0)
    if predatory_score >= 6: slr = min(slr, 3.5)
    if strategic_category == "Dead-End Stable": slr = min(slr, 4.0)

    return {
        "learning_potential": round(learning, 1),
        "salary_fairness": round(sf, 1),
        "upside_fairness": round(upside, 1),
        "resume_signal": round(rs, 1),
        "burnout_risk": round(br, 1),
        "comp_reliability": round(comp_rel, 1),
        "structure_quality": round(structure_score, 1),
        "mentorship_value": round(mv, 1),
        "strategic_learning_roi": round(slr, 1),
        "pressure_type": pressure_type
    }

def calculate_worth_score(red_flags, skills, salary, demand, sub_scores,
                           tier, function, has_esop, predatory_score,
                           startup_type, strategic_category):
    score = 50.0

    score += sub_scores["learning_potential"] * 1.7
    score += sub_scores["upside_fairness"] * 1.9
    score += sub_scores["resume_signal"] * 1.5
    score += sub_scores["structure_quality"] * 1.2
    score += sub_scores["mentorship_value"] * 0.8
    score += len(skills.get("core", [])) * 0.4

    if demand >= 7: score += 5
    elif demand >= 4: score += 2

    score -= sub_scores["burnout_risk"] * 1.7
    score -= predatory_score * 5.0  # hard predatory penalty
    score -= len(red_flags.get("scam", [])) * 20
    score -= len(red_flags.get("uncertainty", [])) * 2.0
    score -= len(red_flags.get("founding_risk", [])) * 2.5
    score -= len(red_flags.get("exploitation", [])) * 2.0
    score -= len(red_flags.get("compensation", [])) * 2.5

    if has_esop and tier == "founding": score += 8

    CATEGORY_ADJUSTMENTS = {
        "Predatory Scam": -35,
        "Fake Prestige": -10,
        "Dead-End Stable": -8,
        "Conditional Growth": 0,
        "Structured Startup": 8,
        "Premium Accelerator": 15,
        "Founding High Risk / High Upside": 5
    }
    score += CATEGORY_ADJUSTMENTS.get(strategic_category, 0)

    score = max(5, min(90, round(score)))

    pt = sub_scores["pressure_type"]

    if predatory_score >= 8 or strategic_category == "Predatory Scam":
        verdict = "PREDATORY / SCAM"
        context = "Multiple predatory patterns detected — do not engage"
    elif predatory_score >= 5.5:
        verdict = "HIGH RISK"
        context = "Significant exploitation signals — extreme caution advised"
    elif strategic_category == "Dead-End Stable":
        verdict = "CONDITIONAL (Stable but Low Ceiling)"
        context = "Stable income, limited strategic upside or career leverage"
    elif score >= 82:
        if strategic_category == "Premium Accelerator":
            verdict = "APPLY (Elite Growth)"
            context = "Premium accelerator — exceptional career leverage"
        elif pt in ["Founder Intensity"]:
            verdict = "APPLY (High Growth, High Pressure)"
            context = "High upside — expect intensity and volatility"
        else:
            verdict = "APPLY"
            context = "Strong signal across key metrics"
    elif score >= 70:
        if startup_type in ["Structured Startup", "Premium Startup"]:
            verdict = "APPLY (Structured Growth)"
            context = "Legitimate structured opportunity with clear career upside"
        elif pt == "Productive Pressure":
            verdict = "APPLY"
            context = "Manageable pressure with clear learning ROI"
        else:
            verdict = "CONDITIONAL"
            context = "Worth it for the right career stage and risk appetite"
    elif score >= 52:
        if predatory_score >= 3:
            verdict = "CONDITIONAL (Exploitative Trade-Off)"
            context = "Some growth exists but exploitation signals present"
        else:
            func_title = function.replace("_"," ").title()
            verdict = f"CONDITIONAL (Track: {func_title})"
            context = "Evaluate specifically against your career goals"
    elif score >= 35:
        verdict = "SKIP"
        context = "Low strategic upside — not worth your time"
    else:
        verdict = "SKIP"
        context = "Very low value signal — avoid"

    return score, verdict, context

# ══════════════════════════════════════════════════════════════════════════════
# CAREER MOBILITY ENGINE
# ══════════════════════════════════════════════════════════════════════════════

MOBILITY_MAP = {
    "ai_policy_governance": [
        ("AI Policy Analyst", "✅"),
        ("Governance Researcher", "✅"),
        ("Responsible AI Strategist", "✅"),
        ("Public Policy Advisor", "✅"),
        ("Regulatory Consultant", "⚠️"),
        ("GovTech Strategist", "⚠️"),
        ("Institutional AI Lead", "⚠️"),
        ("AI Ethics Specialist", "✅"),
    ],
    "ai_ml": [
        ("Senior ML Engineer", "✅"),
        ("AI Research Scientist", "✅"),
        ("Startup AI Builder / CTO", "⚠️"),
        ("AI Product Manager", "⚠️"),
        ("ML Platform Engineer", "⚠️"),
    ],
    "data_analytics": [
        ("Senior Data Analyst", "✅"),
        ("Data Science", "⚠️"),
        ("Product Analytics", "⚠️"),
        ("RevOps / BizOps", "⚠️"),
        ("Business Intelligence Lead", "✅"),
    ],
    "product_management": [
        ("Senior Product Manager", "✅"),
        ("Head of Product", "⚠️"),
        ("CPO / Startup Founder", "⚠️"),
        ("Product Marketing Manager", "⚠️"),
        ("VC / Strategy", "⚠️"),
    ],
    "revenue_operations": [
        ("RevOps Lead", "✅"),
        ("Product Operations", "✅"),
        ("Product Manager", "⚠️"),
        ("VP of Revenue Operations", "⚠️"),
        ("BizOps / Strategy", "⚠️"),
    ],
    "product_operations": [
        ("Senior Product Ops", "✅"),
        ("Product Manager", "✅"),
        ("Program Manager", "⚠️"),
        ("Head of Operations", "⚠️"),
        ("Startup COO", "⚠️"),
    ],
    "full_stack_engineering": [
        ("Senior Software Engineer", "✅"),
        ("Engineering Lead / Manager", "⚠️"),
        ("Startup CTO", "⚠️"),
        ("Technical PM", "⚠️"),
        ("Freelance / Consultant", "✅"),
    ],
    "devops_infra": [
        ("Senior DevOps / SRE", "✅"),
        ("Platform Lead", "✅"),
        ("VP Engineering", "⚠️"),
        ("Cloud Architect", "⚠️"),
    ],
    "marketing_growth": [
        ("Growth Lead", "✅"),
        ("Head of Marketing", "⚠️"),
        ("Product Marketing Manager", "⚠️"),
        ("CMO", "⚠️"),
    ],
    "sales": [
        ("Account Executive", "✅"),
        ("Sales Manager", "⚠️"),
        ("VP Sales", "⚠️"),
        ("Business Development Lead", "⚠️"),
    ],
    "design": [
        ("Senior UX Designer", "✅"),
        ("Design Lead", "⚠️"),
        ("Head of Design", "⚠️"),
        ("Product Designer → PM", "⚠️"),
    ],
    "administrative": [
        ("Operations Coordinator", "✅"),
        ("Office Manager", "⚠️"),
        ("Admin Lead", "⚠️"),
    ],
    "customer_support": [
        ("Customer Success Manager", "✅"),
        ("Account Manager", "⚠️"),
        ("CX Strategy Lead", "⚠️"),
    ],
    "research": [
        ("Research Scientist", "✅"),
        ("AI Research Lead", "⚠️"),
        ("PhD / Academia", "⚠️"),
        ("Research PM", "⚠️"),
    ],
    "founder_zero_to_one": [
        ("Startup Founder / CEO", "✅"),
        ("CTO", "✅"),
        ("VC-backed Builder", "⚠️"),
        ("Angel Investor", "⚠️"),
    ],
    "consulting": [
        ("Senior Consultant", "✅"),
        ("Manager / Director", "⚠️"),
        ("Partner", "⚠️"),
        ("Startup Operator", "⚠️"),
    ]
}

def get_career_mobility(function):
    paths = MOBILITY_MAP.get(function, [("Senior role in function", "⚠️")])
    return [{"role": r, "fit": f} for r, f in paths]

def get_ambition_match(red_flags, sub_scores, verdict, tier,
                        has_esop, predatory_score, function, strategic_category):
    burnout_high = sub_scores["burnout_risk"] >= 6.5
    uncertain = len(red_flags.get("uncertainty",[])) > 0
    predatory = predatory_score >= 5
    dead_end = strategic_category == "Dead-End Stable"

    func_pm_ops = function in ["product_management","revenue_operations",
                                 "product_operations","data_analytics"]

    return {
        "Money Now":         "❌" if predatory else "✅" if sub_scores["salary_fairness"] >= 6.5 else "❌",
        "Wealth Upside":     "✅" if has_esop else "⚠️" if tier in ["founding","senior"] else "❌",
        "Skill Growth":      "❌" if predatory or dead_end else "✅" if sub_scores["learning_potential"] >= 7 else "⚠️",
        "Career Leverage":   "❌" if predatory or dead_end else "✅" if sub_scores["resume_signal"] >= 7 else "⚠️",
        "PM / Ops Track":    "✅" if func_pm_ops else "⚠️" if "product" in function else "❌",
        "Mentorship":        "❌" if predatory else "✅" if sub_scores["mentorship_value"] >= 5 else "⚠️",
        "Stability":         "⚠️" if uncertain else "❌" if predatory else "✅",
        "Work-Life Balance": "❌" if burnout_high else "⚠️" if sub_scores["burnout_risk"] >= 4.5 else "✅",
        "Legitimacy":        "❌" if predatory_score >= 6 else "⚠️" if predatory_score >= 3 else "✅",
        "Automation Safety": "❌" if function == "administrative" else "⚠️" if function in ["customer_support","sales"] else "✅"
    }

# ══════════════════════════════════════════════════════════════════════════════
# GROQ ANALYSIS
# ══════════════════════════════════════════════════════════════════════════════

def groq_analyze(job_text, red_flags, skills, salary, worth_score, verdict,
                  verdict_context, sub_scores, tier, function, has_esop,
                  predatory_score, predatory_label, startup_type,
                  strategic_category, ceiling_profile, domain_interpretation):

    currency = salary.get("currency","USD") if salary else "USD"
    unit = salary.get("unit","annual") if salary else ""

    if salary:
        sym = "₹" if currency == "INR" else "$"
        if unit == "LPA":
            salary_str = f"₹{salary['low']/100000:.1f}L–₹{salary['high']/100000:.1f}L LPA"
        elif unit == "monthly":
            salary_str = f"₹{salary['low']:,}–₹{salary['high']:,}/month"
        else:
            salary_str = f"{sym}{salary['low']:,}–{sym}{salary['high']:,}"
        if salary.get("market_estimate"):
            salary_str += " (market estimate)"
    else:
        salary_str = "not disclosed"

    flags_flat = [f for flags in red_flags.values() for f in flags]
    func_label = function.replace("_"," ").title()
    ceiling = ceiling_profile.get("ceiling","MEDIUM")
    automation = ceiling_profile.get("automation_risk","MEDIUM")

    prompt = f"""You are JobLens — the world's most trustworthy career decision intelligence system. Your mission: "AI that protects your ambition."

ROLE IDENTITY:
- Tier: {tier.upper()}
- Function: {func_label}
- Strategic Category: {strategic_category}
- Primary Domain: {domain_interpretation.get('primary_domain')}
- Actual Human Function: {domain_interpretation.get('actual_function')}
- AI Context Type: {domain_interpretation.get('ai_context_type')}
- Valid Benchmark Cluster: {domain_interpretation.get('benchmark_cluster')}
- Startup Type: {startup_type}
- Predatory Risk: {predatory_label} ({predatory_score}/10)
- Equity: {"Yes" if has_esop else "No"}
- Career Ceiling: {ceiling}
- Automation Risk: {automation}

Return ONLY valid JSON with these exact keys:

- verdict_reason: 2-3 direct sentences. Be function-aware and tier-aware. For scam roles — say so explicitly. For dead-end — acknowledge stability honestly. Never generic.
- company_read: 1-2 brutally honest sentences about culture and legitimacy. Distinguish structured from exploitative.
- cover_letter_angle: 3-4 punchy tailored sentences for APPLY/CONDITIONAL only. For PREDATORY/HIGH RISK — return "This role does not warrant a cover letter."
- negotiation_tip: Calibrated to tier, function, and pay structure. For predatory — advise getting written contract first.
- market_benchmark: Specific salary comparison with real numbers for this function, tier, and region. Never generic.
- best_for: Concrete person. Include career stage, risk tolerance, and goal alignment.
- avoid_if: Concrete person who should avoid. Be direct and specific.
- roast: Sharp, analytical one-liner. Accurate over funny. For premium roles — be measured. For scams — be savage but factual.

Job Description:
{job_text[:3000]}

Red flags: {', '.join(flags_flat) if flags_flat else 'None'}
Core Skills Required: {', '.join(skills.get('core', [])[:12])}
Salary: {salary_str}
Worth It Score: {worth_score}/100 | Verdict: {verdict}
Learning={sub_scores['learning_potential']}/10 | Salary Fairness={sub_scores['salary_fairness']}/10 | Resume Signal={sub_scores['resume_signal']}/10 | Burnout={sub_scores['burnout_risk']}/10 | Mentorship={sub_scores['mentorship_value']}/10 | Structure={sub_scores['structure_quality']}/10

Return ONLY valid JSON. No markdown. No backticks. No text outside JSON."""

    response = client.chat.completions.create(
        model="llama-3.3-70b-versatile",
        messages=[{"role": "user", "content": prompt}],
        temperature=0.7
    )
    raw = response.choices[0].message.content.strip()
    if raw.startswith("```"):
        raw = raw.split("```")[1]
        if raw.startswith("json"): raw = raw[4:]
    return json.loads(raw.strip())

# ══════════════════════════════════════════════════════════════════════════════
# MAIN ANALYSIS FUNCTION
# ══════════════════════════════════════════════════════════════════════════════

def analyze_job(job_text, df_postings, df_salaries,
                get_dataset_salary_fn, get_real_demand_fn,
                get_market_benchmark_fn, get_skill_gap_fn,
                get_competition_fn):

    currency = detect_currency(job_text)
    has_esop = detect_has_esop(job_text)
    domain_interpretation = interpret_domain(job_text)

    # Layer 1 — Identity
    predatory_score_pre, _, _ = calculate_predatory_risk(job_text, "junior")
    tier = detect_tier(job_text, predatory_score_pre)
    function = detect_function(job_text)
    functional_alignment = calculate_function_confidence(job_text, function)

    # Layer 2 — Predatory
    predatory_score, predatory_label, predatory_hits = calculate_predatory_risk(job_text, tier)
    tier_accuracy_confidence = calculate_tier_confidence(job_text, tier, predatory_score)
    structure_score = calculate_structure_quality(job_text, predatory_score)
    startup_type = classify_startup_type(job_text, predatory_score, structure_score)
    strategic_category = detect_strategic_category(job_text, function, tier,
                                                    predatory_score, structure_score)

    # Layer 5 — Skills (smart extraction)
    skills = extract_skills_smart(job_text, function)

    # Layer 3 — Benchmark
    stated_salary, stated_conf = extract_stated_salary(job_text, currency)

    if stated_salary:
        salary = stated_salary
        salary_confidence = stated_conf
    elif currency == "USD":
        ds_salary, ds_conf, ds_n = get_dataset_salary_fn(df_postings, function, tier)
        if ds_salary and ds_n >= 20:
            salary = ds_salary
            salary_confidence = ds_conf
            salary["from_dataset"] = True
        else:
            salary = None
            salary_confidence = "low"
    else:
        salary = None
        salary_confidence = "low"

    market_benchmark_data = get_market_benchmark(function, tier, currency, stated_salary)
    benchmark_str = build_benchmark_string(market_benchmark_data, function, tier)
    benchmark_confidence = (
        market_benchmark_data.get("confidence", "LOW")
        if market_benchmark_data else "LOW"
    )
    benchmark_cluster_confidence = calculate_benchmark_cluster_confidence(
        function, benchmark_confidence, domain_interpretation
    )
    domain_accuracy = calculate_domain_accuracy(domain_interpretation)
    functional_match_integrity = calculate_functional_match_integrity(
        function, domain_interpretation
    )

    # Dataset intelligence
    demand, demand_details, similar_count = get_real_demand_fn(
        df_postings, skills["all"], function, tier)
    competition = get_competition_fn(df_postings, function, tier)
    skill_gap = get_skill_gap_fn(df_postings, skills["all"], function, tier)

    # Scoring
    red_flags = detect_red_flags(job_text, tier, predatory_score)
    pressure_type = classify_pressure_type(job_text, predatory_score, tier, structure_score)

    sub_scores = calculate_sub_scores(
        red_flags, skills, salary, demand, job_text,
        tier, function, has_esop, predatory_score,
        structure_score, pressure_type, strategic_category
    )

    worth_score, verdict, verdict_context = calculate_worth_score(
        red_flags, skills, salary, demand, sub_scores,
        tier, function, has_esop, predatory_score,
        startup_type, strategic_category
    )

    # Layer 4 — Career ceiling + mobility
    ceiling_profile = get_ceiling_profile(function, strategic_category)
    career_mobility = get_career_mobility(function)
    career_paths = {
        path: "DIRECT" if idx == 0 else "ADJACENT"
        for idx, path in enumerate(ceiling_profile.get("mobility", []))
    }
    ambition_match = get_ambition_match(
        red_flags, sub_scores, verdict, tier,
        has_esop, predatory_score, function, strategic_category
    )

    # Groq
    ai = groq_analyze(
        job_text, red_flags, skills, salary, worth_score, verdict,
        verdict_context, sub_scores, tier, function, has_esop,
        predatory_score, predatory_label, startup_type,
        strategic_category, ceiling_profile, domain_interpretation
    )

    return {
        "worth_score": worth_score,
        "verdict": verdict,
        "verdict_context": verdict_context,
        "verdict_reason": ai.get("verdict_reason"),
        "role_tier": tier,
        "function": function.replace("_"," ").title(),
        "domain_interpretation": {
            k: v for k, v in domain_interpretation.items()
            if k != "function_override"
        },
        "functional_alignment": functional_alignment,
        "tier_accuracy_confidence": tier_accuracy_confidence,
        "startup_type": startup_type,
        "strategic_category": strategic_category,
        "has_esop": has_esop,
        "predatory_score": predatory_score,
        "predatory_label": predatory_label,
        "predatory_hits": predatory_hits,
        "ceiling_profile": ceiling_profile,
        "career_ceiling": ceiling_profile.get("ceiling"),
        "automation_risk": ceiling_profile.get("automation_risk"),
        "prestige_signal": ceiling_profile.get("prestige_signal"),
        "sub_scores": sub_scores,
        "metrics": {
            "predatory_risk": predatory_score,
            "compensation_integrity": sub_scores.get("comp_reliability"),
            "structure_quality": sub_scores.get("structure_quality"),
            "strategic_learning_roi": sub_scores.get("strategic_learning_roi"),
            "career_ceiling": ceiling_profile.get("ceiling"),
            "career_mobility": len(career_mobility),
            "prestige_signal": ceiling_profile.get("prestige_signal"),
            "automation_risk": ceiling_profile.get("automation_risk"),
            "ceiling_risk": "HIGH" if ceiling_profile.get("ceiling") in ["LOW", "LOW-MEDIUM"] else "MEDIUM" if ceiling_profile.get("ceiling") == "MEDIUM" else "LOW",
            "functional_alignment": functional_alignment,
            "tier_accuracy_confidence": tier_accuracy_confidence,
            "benchmark_confidence": benchmark_confidence,
            "semantic_classification_confidence": domain_interpretation.get("semantic_classification_confidence"),
            "domain_accuracy": domain_accuracy,
            "functional_match_integrity": functional_match_integrity,
            "benchmark_cluster_confidence": benchmark_cluster_confidence,
            "strategic_domain_prestige": ceiling_profile.get("prestige_signal"),
            "institutional_leverage": ceiling_profile.get("institutional_leverage", "MEDIUM"),
            "policy_governance_mobility": "HIGH" if function == "ai_policy_governance" else "N/A"
        },
        "red_flags": red_flags,
        "skills_required": skills["core"],
        "skills_adjacent": skills["adjacent"],
        "salary_estimate": salary,
        "salary_confidence": salary_confidence,
        "demand_score": demand,
        "demand_details": demand_details,
        "competition": competition,
        "market_benchmark_data": market_benchmark_data,
        "market_benchmark": benchmark_str,
        "benchmark_confidence": benchmark_confidence,
        "benchmark_cluster_confidence": benchmark_cluster_confidence,
        "skill_gap": skill_gap,
        "similar_postings_count": similar_count,
        "career_paths": career_paths,
        "career_mobility": career_mobility,
        "ambition_match": ambition_match,
        "company_read": ai.get("company_read"),
        "cover_letter_angle": ai.get("cover_letter_angle"),
        "negotiation_tip": ai.get("negotiation_tip"),
        "best_for": ai.get("best_for"),
        "avoid_if": ai.get("avoid_if"),
        "roast": ai.get("roast")
    }
