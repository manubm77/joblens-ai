import pandas as pd
import numpy as np
import re

# ─── LOAD + PREPROCESS AT STARTUP ────────────────────────────────────────────

def load_and_preprocess(postings_path, salaries_path):
    print("Preprocessing datasets...")

    df = pd.read_csv(postings_path, on_bad_lines='skip', low_memory=False, 
                 engine='python', encoding='utf-8', encoding_errors='replace')
    ds = pd.read_csv(salaries_path, on_bad_lines='skip', low_memory=False,
                 engine='python', encoding='utf-8', encoding_errors='replace')

    def normalize(row):
        val = row.get('normalized_salary') or row.get('med_salary')
        if pd.isna(val):
            return np.nan
        period = str(row.get('pay_period', '')).upper()
        if period == 'HOURLY':
            return val * 40 * 52
        elif period == 'MONTHLY':
            return val * 12
        elif period == 'WEEKLY':
            return val * 52
        return val

    df['annual_salary'] = df.apply(normalize, axis=1)

    # Sanity filter — remove absurd outliers
    df = df[
        (df['annual_salary'].isna()) |
        ((df['annual_salary'] >= 15000) & (df['annual_salary'] <= 500000))
    ]

    df['exp_level'] = df['formatted_experience_level'].fillna('mid-senior level').str.lower()
    df['title_lower'] = df['title'].fillna('').str.lower()
    df['desc_lower'] = df['description'].fillna('').str.lower()
    df['skills_lower'] = df['skills_desc'].fillna('').str.lower()
    df['applies'] = pd.to_numeric(df['applies'], errors='coerce').fillna(0)
    df['views'] = pd.to_numeric(df['views'], errors='coerce').fillna(1)
    df['competition_ratio'] = df['applies'] / df['views'].clip(lower=1)

    print(f"Loaded {len(df):,} job postings")
    print(f"Loaded {len(ds):,} salary records")
    return df, ds

# ─── ROLE KEYWORDS ────────────────────────────────────────────────────────────

ROLE_KEYWORDS = {
    "ai_ml": [
        "machine learning", "ml engineer", "ai engineer", "data scientist",
        "nlp engineer", "deep learning", "computer vision", "llm engineer",
        "ml intern", "model training", "pytorch", "tensorflow"
    ],
    "ai_policy_governance": [
        "ai policy", "ai governance", "responsible ai", "ai ethics",
        "ai regulation", "regulatory analysis", "policy brief",
        "governance framework", "compliance framework", "legal research",
        "public policy", "public systems", "institutional strategy",
        "algorithmic accountability", "technology policy"
    ],
    "data_analytics": [
        "data analyst", "data engineer", "business analyst", "analytics",
        "business intelligence", "bi analyst", "reporting analyst",
        "insights analyst", "data visualization"
    ],
    "product_management": [
        "product manager", "product management", "pm intern", "product intern",
        "product owner", "product lead", "product strategy", "product roadmap"
    ],
    "product_operations": [
        "product operations", "product ops", "product coordinator",
        "program manager", "technical program manager", "tpm"
    ],
    "revenue_operations": [
        "revenue operations", "revops", "sales operations", "sales ops",
        "crm analyst", "crm manager", "retention analyst", "customer operations"
    ],
    "sales": [
        "sales intern", "sales representative", "account executive",
        "sales associate", "inside sales", "sales manager"
    ],
    "marketing_growth": [
        "marketing", "growth", "seo", "content", "brand",
        "performance marketing", "digital marketing", "demand generation"
    ],
    "business_development": [
        "business development", "bd intern", "bdm", "partnerships",
        "partnership manager", "strategic partnerships"
    ],
    "administrative": [
        "data entry", "admin", "administrative", "back office", "clerk",
        "office assistant", "virtual assistant", "data processing",
        "form filling"
    ],
    "customer_success": [
        "customer success", "customer success manager", "account management",
        "customer onboarding", "implementation specialist"
    ],
    "research": [
        "research intern", "research analyst", "research assistant",
        "academic research", "literature review", "market research"
    ],
    "full_stack_engineering": [
        "software engineer", "developer", "backend", "frontend",
        "full stack", "swe", "software developer", "web developer",
        "api developer"
    ],
    "devops_infra": [
        "devops", "sre", "platform engineer", "infrastructure",
        "cloud engineer", "kubernetes", "terraform", "ci/cd"
    ],
    "founder_zero_to_one": [
        "founding engineer", "founding member", "co-founder",
        "first engineer", "early employee", "zero to one"
    ],
    "consulting": [
        "consultant", "management consultant", "strategy consultant",
        "advisory", "business consultant"
    ],
    "support_process": [
        "support process", "process associate", "process executive",
        "operations associate", "support intern", "help desk",
        "customer service", "technical support", "call center"
    ],
    "design": [
        "designer", "ui/ux", "product design", "visual design"
    ]
}

EXPERIENCE_MAP = {
    "scam_exploitative": ["unpaid", "volunteer", "certificate only"],
    "internship": ["internship", "intern", "trainee"],
    "junior":   ["entry level", "internship", "associate", "junior", "intern"],
    "mid":      ["mid-senior level", "mid level", "associate"],
    "senior":   ["senior", "lead", "principal", "staff"],
    "founding": ["founding", "first engineer", "early employee", "cto"],
    "executive": ["director", "vp", "head", "executive", "chief", "ceo"]
}

# ─── FUNCTION-SPECIFIC SKILL UNIVERSE ────────────────────────────────────────

FUNCTION_SKILLS = {
    "ai_policy_governance": [
        "policy writing", "governance analysis", "compliance frameworks",
        "policy brief", "policy briefs", "governance framework",
        "compliance framework",
        "structured research", "comparative policy", "documentation",
        "institutional analysis", "legal reading", "public systems",
        "regulatory analysis", "responsible ai", "ai ethics",
        "risk assessment", "stakeholder analysis"
    ],
    "administrative": [
        "excel", "google sheets", "data entry", "ms word", "email management",
        "scheduling", "reporting"
    ],
    "support_process": [
        "excel", "crm", "ticketing", "quality audit", "process improvement",
        "communication", "reporting"
    ],
    "customer_success": [
        "crm", "zendesk", "freshdesk", "communication", "onboarding",
        "retention", "churn", "account management"
    ],
    "revenue_operations": [
        "excel", "sql", "hubspot", "salesforce", "crm", "data analysis",
        "reporting", "tableau", "power bi", "google sheets", "kpi",
        "dashboard", "workflow", "retention", "churn", "onboarding"
    ],
    "product_management": [
        "product roadmap", "user research", "okr", "kpi", "figma",
        "sql", "data analysis", "go-to-market", "a/b testing",
        "stakeholder management", "agile", "jira", "notion"
    ],
    "ai_ml": [
        "python", "tensorflow", "pytorch", "scikit-learn", "nlp",
        "deep learning", "pandas", "numpy", "langchain", "llm",
        "machine learning", "data preprocessing", "model evaluation"
    ],
    "full_stack_engineering": [
        "python", "javascript", "react", "node", "sql", "aws",
        "docker", "git", "postgresql", "mongodb", "typescript",
        "rest api", "system design", "kubernetes", "azure"
    ],
    "devops_infra": [
        "kubernetes", "docker", "terraform", "aws", "gcp", "azure",
        "ci/cd", "linux", "bash", "monitoring"
    ],
    "marketing_growth": [
        "seo", "content marketing", "google analytics", "social media",
        "email marketing", "hubspot", "copywriting", "data analysis"
    ],
    "sales": [
        "salesforce", "hubspot", "crm", "cold outreach",
        "pipeline management", "negotiation", "excel"
    ],
    "business_development": [
        "crm", "partnerships", "lead generation", "negotiation",
        "market research", "pipeline management"
    ],
    "data_analytics": [
        "sql", "python", "tableau", "power bi", "excel", "r",
        "data visualization", "statistics", "pandas", "google analytics"
    ],
    "research": [
        "python", "r", "statistics", "literature review", "data collection",
        "academic writing", "analysis"
    ],
    "founder_zero_to_one": [
        "product thinking", "go-to-market", "fundraising", "system design",
        "customer discovery", "strategy"
    ],
    "consulting": [
        "excel", "powerpoint", "sql", "data analysis",
        "stakeholder management", "project management"
    ],
    "design": [
        "figma", "sketch", "adobe xd", "ui/ux", "prototyping",
        "user research", "wireframing", "design systems"
    ]
}

# ─── TITLE MATCHING ───────────────────────────────────────────────────────────

def match_similar_jobs(df, function, role_tier, n=500):
    func_keys = ROLE_KEYWORDS.get(function, [])
    tier_keys = EXPERIENCE_MAP.get(role_tier, [])
    if not func_keys:
        return df.iloc[0:0]

    title_mask = df['title_lower'].str.contains(
        '|'.join(func_keys), regex=True, na=False)
    exp_mask = (
        df['exp_level'].str.contains('|'.join(tier_keys), regex=True, na=False)
        if tier_keys else True
    )

    matched = df[title_mask & exp_mask]
    if len(matched) < 50:
        matched = df[title_mask]

    return matched.head(n)

# ─── DATASET SALARY (USD ONLY) ────────────────────────────────────────────────

def get_dataset_salary(df, function, role_tier):
    matched = match_similar_jobs(df, function, role_tier)
    sal = matched['annual_salary'].dropna()

    # Hard sanity filter
    sal = sal[(sal >= 15000) & (sal <= 400000)]

    if len(sal) < 20:
        return None, "low", 0

    low = int(sal.quantile(0.25))
    avg = int(sal.median())
    high = int(sal.quantile(0.75))

    # Extra sanity check
    if high > low * 10 or avg < 20000:
        return None, "low", 0

    confidence = "high" if len(sal) > 100 else "medium" if len(sal) > 30 else "low"
    return {
        "low": low,
        "average": avg,
        "high": high,
        "currency": "USD",
        "unit": "annual",
        "sample_size": len(sal)
    }, confidence, len(sal)

# ─── REAL DEMAND SCORE ────────────────────────────────────────────────────────

def get_real_demand_score(df, skills, function, role_tier):
    try:
        matched = match_similar_jobs(df, function, role_tier, n=2000)
        if len(matched) == 0:
            return 5.0, {}, 0

        # Use function-specific skills for relevance
        relevant_skills = FUNCTION_SKILLS.get(function, skills)
        check_skills = list(set(skills) | set(relevant_skills))

        total_postings = len(matched)
        skill_freq = {}
        desc_text = " ".join(matched['desc_lower'].tolist()
                             + matched['skills_lower'].tolist())

        skill_hit_counts = []
        for skill in check_skills:
            count = desc_text.count(skill)
            skill_freq[skill] = count
            hits_pct = matched['desc_lower'].str.contains(
                skill, regex=False, na=False).sum() / max(total_postings, 1)
            skill_hit_counts.append(hits_pct)

        avg_demand = np.mean(skill_hit_counts) if skill_hit_counts else 0
        score = min(avg_demand * 20, 9.5)
        score = max(score, 3.5)

        if role_tier in ["senior", "founding"]:
            score = min(score + 1.0, 9.5)
        if function == "product_management":
            score = min(score + 0.8, 9.5)
        if function == "operations":
            score = min(score + 0.5, 9.5)

        avg_competition = matched['competition_ratio'].mean()
        competition_level = (
            "HIGH" if avg_competition > 0.15
            else "MEDIUM" if avg_competition > 0.07
            else "LOW"
        )

        # Dataset confidence
        if total_postings >= 200:
            data_confidence = "HIGH"
        elif total_postings >= 50:
            data_confidence = "MEDIUM"
        else:
            data_confidence = "LOW — cross-market data used"

        return round(score, 1), {
            "skill_frequency": dict(sorted(
                skill_freq.items(), key=lambda x: x[1], reverse=True)[:8]),
            "total_similar_postings": total_postings,
            "avg_competition_ratio": round(avg_competition, 3),
            "competition_level": competition_level,
            "data_confidence": data_confidence
        }, total_postings

    except Exception as e:
        return 5.0, {}, 0

# ─── MARKET BENCHMARK ────────────────────────────────────────────────────────

def get_market_benchmark(df, function, role_tier, stated_salary, currency):
    """Only benchmark USD roles against dataset. INR roles get text-based benchmark."""

    # For INR roles — don't use dataset salary (it's USD)
    if currency == "INR":
        INR_BENCHMARKS = {
            ("junior", "operations"):        (15000,  25000,  40000),
            ("junior", "product_management"):(15000,  22000,  35000),
            ("junior", "engineering"):        (20000,  35000,  60000),
            ("junior", "ai_ml"):              (20000,  40000,  70000),
            ("junior", "marketing"):          (10000,  18000,  30000),
            ("junior", "data"):               (15000,  25000,  45000),
            ("internship", "ai_policy_governance"): (12000, 22000, 40000),
            ("junior", "ai_policy_governance"): (25000, 45000, 80000),
            ("mid", "ai_policy_governance"): (70000, 120000, 200000),
            ("senior", "ai_policy_governance"): (140000, 220000, 380000),
            ("junior", "design"):             (12000,  20000,  35000),
            ("mid", "operations"):            (40000,  70000, 120000),
            ("mid", "engineering"):           (60000, 100000, 160000),
            ("mid", "ai_ml"):                 (80000, 130000, 200000),
            ("mid", "product_management"):    (60000,  90000, 150000),
            ("senior", "engineering"):        (150000,250000, 400000),
            ("senior", "ai_ml"):              (180000,300000, 500000),
            ("senior", "product_management"): (120000,200000, 320000),
        }
        key = (role_tier, function)
        if key not in INR_BENCHMARKS:
            return {
                "note": "Insufficient benchmark confidence for this role",
                "data_confidence": "LOW"
            }

        lo, av, hi = INR_BENCHMARKS[key]
        benchmark = {
            "market_low": lo,
            "market_avg": av,
            "market_high": hi,
            "currency": "INR",
            "unit": "monthly",
            "sample_size": None,
            "data_source": "India market estimate",
            "data_confidence": "MEDIUM"
        }

        if stated_salary and stated_salary.get("unit") == "monthly":
            stated_avg = stated_salary.get("average", 0)
            if stated_avg > 0 and av > 0:
                diff_pct = round(((stated_avg - av) / av) * 100, 1)
                benchmark["vs_market_pct"] = diff_pct
                if diff_pct >= 15:
                    benchmark["vs_market_label"] = f"Above India market by {abs(diff_pct)}%"
                elif diff_pct <= -15:
                    benchmark["vs_market_label"] = f"Below India market by {abs(diff_pct)}%"
                else:
                    benchmark["vs_market_label"] = "Inline with India market range"

        benchmark["top_skills_in_market"] = FUNCTION_SKILLS.get(function, [])[:6]
        return benchmark

    # USD roles — use actual dataset
    matched = match_similar_jobs(df, function, role_tier)
    sal = matched['annual_salary'].dropna()
    sal = sal[(sal >= 15000) & (sal <= 400000)]

    if len(sal) < 20:
        return None

    low = int(sal.quantile(0.25))
    avg = int(sal.median())
    high = int(sal.quantile(0.75))

    # Sanity check
    if high > low * 8:
        return None

    total = len(sal)
    data_confidence = "HIGH" if total >= 200 else "MEDIUM" if total >= 50 else "LOW"

    benchmark = {
        "market_low": low,
        "market_avg": avg,
        "market_high": high,
        "currency": "USD",
        "unit": "annual",
        "sample_size": total,
        "data_source": f"Dataset ({total:,} similar postings)",
        "data_confidence": data_confidence
    }

    if stated_salary:
        stated_avg = stated_salary.get("average", 0)
        if stated_avg > 0 and avg > 0:
            diff_pct = round(((stated_avg - avg) / avg) * 100, 1)
            benchmark["vs_market_pct"] = diff_pct
            if diff_pct >= 10:
                benchmark["vs_market_label"] = f"Above market by {abs(diff_pct)}%"
            elif diff_pct <= -10:
                benchmark["vs_market_label"] = f"Below market by {abs(diff_pct)}%"
            else:
                benchmark["vs_market_label"] = "Inline with market"

    if 'remote_allowed' in matched.columns:
        remote_pct = matched['remote_allowed'].fillna(0).mean() * 100
        benchmark["remote_percentage"] = round(remote_pct, 1)

    # Use function-specific skills
    benchmark["top_skills_in_market"] = FUNCTION_SKILLS.get(function, [])[:6]
    return benchmark

# ─── SKILL GAP ANALYSIS ──────────────────────────────────────────────────────

def get_skill_gap_analysis(df, jd_skills, function, role_tier):
    matched = match_similar_jobs(df, function, role_tier, n=1000)

    # Use function-specific skill universe
    relevant_skills = FUNCTION_SKILLS.get(function, [])

    if len(matched) == 0:
        return {
            "top_market_skills": relevant_skills[:8],
            "in_demand_not_in_jd": [],
            "jd_rare_skills": [],
            "market_skill_frequencies": {}
        }

    total = len(matched)
    market_skills_freq = {}

    for sk in relevant_skills:
        hits = matched['desc_lower'].str.contains(sk, regex=False, na=False).sum()
        if hits > 0:
            market_skills_freq[sk] = round((hits / total) * 100, 1)

    market_skills_freq = dict(sorted(
        market_skills_freq.items(), key=lambda x: x[1], reverse=True))

    top_market = list(market_skills_freq.keys())[:12]
    jd_skills_lower = [s.lower() for s in jd_skills]

    in_demand_missing = [s for s in top_market if s not in jd_skills_lower][:5]
    jd_rare = [s for s in jd_skills_lower
               if market_skills_freq.get(s, 0) < 10][:4]

    return {
        "top_market_skills": top_market[:8],
        "in_demand_not_in_jd": in_demand_missing,
        "jd_rare_skills": jd_rare,
        "market_skill_frequencies": dict(list(market_skills_freq.items())[:8])
    }

# ─── COMPETITION INTELLIGENCE ─────────────────────────────────────────────────

def get_competition_intelligence(df, function, role_tier):
    matched = match_similar_jobs(df, function, role_tier, n=500)

    if len(matched) == 0:
        return {}

    avg_applies = matched['applies'].mean()
    avg_views = matched['views'].mean()
    ratio = matched['competition_ratio'].mean()

    if ratio > 0.2:
        level = "VERY HIGH"
        advice = "Extremely competitive — tailor your application precisely"
    elif ratio > 0.12:
        level = "HIGH"
        advice = "High competition — strong portfolio essential"
    elif ratio > 0.06:
        level = "MEDIUM"
        advice = "Moderate competition — differentiation matters"
    else:
        level = "LOW"
        advice = "Lower competition — good timing to apply"

    total = len(matched)
    data_confidence = "HIGH" if total >= 200 else "MEDIUM" if total >= 50 else "LOW"

    return {
        "level": level,
        "avg_applies_per_posting": round(avg_applies, 1),
        "avg_views_per_posting": round(avg_views, 1),
        "apply_rate": round(ratio * 100, 1),
        "advice": advice,
        "sample_size": total,
        "data_confidence": data_confidence
    }
