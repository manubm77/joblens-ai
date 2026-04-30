import pandas as pd
import numpy as np
import re

def load_and_preprocess(postings_path, salaries_path):
    print("Preprocessing datasets...")

    df = pd.read_csv(postings_path, on_bad_lines='skip',
                     engine='python', encoding='utf-8', encoding_errors='replace')
    ds = pd.read_csv(salaries_path, on_bad_lines='skip',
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

ROLE_KEYWORDS = {
    "product_management": [
        "product manager", "product management", "pm intern",
        "product owner", "product lead", "product operations"
    ],
    "full_stack_engineering": [
        "software engineer", "developer", "backend", "frontend",
        "full stack", "swe", "software developer"
    ],
    "ai_ml": [
        "machine learning", "ml engineer", "ai engineer",
        "data scientist", "nlp engineer", "deep learning"
    ],
    "marketing_growth": [
        "marketing", "growth", "seo", "content", "brand"
    ],
    "revenue_operations": [
        "operations", "ops", "business operations", "sales operations",
        "customer success", "revenue operations", "revops",
        "customer operations", "sales ops", "crm", "retention"
    ],
    "design": [
        "designer", "ui/ux", "product design", "visual design"
    ],
    "data_analytics": [
        "data analyst", "data engineer", "business analyst",
        "analytics", "business intelligence"
    ],
    "administrative": [
        "data entry", "admin", "administrative", "back office",
        "clerk", "coordinator", "virtual assistant"
    ]
}

EXPERIENCE_MAP = {
    "junior":   ["entry level", "internship", "associate", "junior", "intern"],
    "mid":      ["mid-senior level", "mid level", "associate"],
    "senior":   ["senior", "lead", "principal", "staff"],
    "founding": ["director", "vp", "head", "executive", "cto", "ceo"]
}

FUNCTION_SKILLS = {
    "revenue_operations": [
        "excel", "sql", "hubspot", "salesforce", "crm", "data analysis",
        "reporting", "tableau", "power bi", "google sheets", "kpi",
        "dashboard", "workflow", "jira", "notion", "asana",
        "retention", "churn", "onboarding", "customer success"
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
    "marketing_growth": [
        "seo", "content marketing", "google analytics", "social media",
        "email marketing", "hubspot", "copywriting", "data analysis"
    ],
    "data_analytics": [
        "sql", "python", "tableau", "power bi", "excel", "r",
        "data visualization", "statistics", "pandas", "google analytics"
    ],
    "design": [
        "figma", "sketch", "adobe xd", "ui/ux", "prototyping",
        "user research", "wireframing", "design systems"
    ],
    "administrative": [
        "excel", "google sheets", "data entry", "ms word",
        "email management", "scheduling"
    ]
}

def match_similar_jobs(df, function, role_tier, n=500):
    func_keys = ROLE_KEYWORDS.get(function, ROLE_KEYWORDS["full_stack_engineering"])
    tier_keys = EXPERIENCE_MAP.get(role_tier, EXPERIENCE_MAP["mid"])

    title_mask = df['title_lower'].str.contains(
        '|'.join(func_keys), regex=True, na=False)
    exp_mask = df['exp_level'].str.contains(
        '|'.join(tier_keys), regex=True, na=False)

    matched = df[title_mask & exp_mask]
    if len(matched) < 50:
        matched = df[title_mask]
    if len(matched) < 20:
        matched = df[exp_mask]

    return matched.head(n)

def get_dataset_salary(df, function, role_tier):
    matched = match_similar_jobs(df, function, role_tier)
    sal = matched['annual_salary'].dropna()
    sal = sal[(sal >= 15000) & (sal <= 400000)]

    if len(sal) < 10:
        return None, "low", 0

    low = int(sal.quantile(0.25))
    avg = int(sal.median())
    high = int(sal.quantile(0.75))

    if high > low * 10 or avg < 20000:
        return None, "low", 0

    confidence = "high" if len(sal) > 100 else "medium" if len(sal) > 30 else "low"
    return {
        "low": low, "average": avg, "high": high,
        "currency": "USD", "unit": "annual",
        "sample_size": len(sal)
    }, confidence, len(sal)

def get_real_demand_score(df, skills, function, role_tier):
    try:
        matched = match_similar_jobs(df, function, role_tier, n=2000)
        if len(matched) == 0:
            return 5.0, {}, 0

        relevant_skills = FUNCTION_SKILLS.get(function, skills)
        check_skills = list(set(skills) | set(relevant_skills))
        total_postings = len(matched)

        skill_freq = {}
        desc_text = " ".join(matched['desc_lower'].tolist() + matched['skills_lower'].tolist())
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
        if function == "revenue_operations":
            score = min(score + 0.5, 9.5)

        avg_competition = matched['competition_ratio'].mean()
        competition_level = (
            "HIGH" if avg_competition > 0.15
            else "MEDIUM" if avg_competition > 0.07
            else "LOW"
        )

        total = len(matched)
        data_confidence = "HIGH" if total >= 200 else "MEDIUM" if total >= 50 else "LOW — limited match"

        return round(score, 1), {
            "skill_frequency": dict(sorted(skill_freq.items(), key=lambda x: x[1], reverse=True)[:8]),
            "total_similar_postings": total_postings,
            "avg_competition_ratio": round(avg_competition, 3),
            "competition_level": competition_level,
            "data_confidence": data_confidence
        }, total_postings

    except Exception:
        return 5.0, {}, 0

def get_market_benchmark(df, function, role_tier, stated_salary, currency):
    INR_BENCHMARKS = {
        ("internship", "revenue_operations"):      (12000, 20000,  35000),
        ("internship", "product_management"):      (15000, 25000,  45000),
        ("internship", "full_stack_engineering"):  (12000, 20000,  40000),
        ("internship", "ai_ml"):                   (15000, 30000,  60000),
        ("internship", "marketing_growth"):        (8000,  15000,  28000),
        ("internship", "data_analytics"):          (10000, 18000,  35000),
        ("internship", "design"):                  (10000, 18000,  35000),
        ("internship", "administrative"):          (5000,  8000,   15000),
        ("junior", "revenue_operations"):          (18000, 35000,  60000),
        ("junior", "product_management"):          (20000, 40000,  80000),
        ("junior", "full_stack_engineering"):      (25000, 50000,  90000),
        ("junior", "ai_ml"):                       (40000, 70000, 120000),
        ("junior", "marketing_growth"):            (15000, 28000,  50000),
        ("junior", "data_analytics"):              (20000, 40000,  70000),
        ("junior", "administrative"):              (10000, 15000,  25000),
        ("mid", "full_stack_engineering"):         (60000, 110000, 180000),
        ("mid", "ai_ml"):                          (80000, 140000, 250000),
        ("mid", "product_management"):             (60000, 100000, 170000),
        ("mid", "revenue_operations"):             (45000, 80000,  130000),
        ("senior", "full_stack_engineering"):     (120000, 200000, 350000),
        ("senior", "ai_ml"):                      (150000, 250000, 450000),
        ("senior", "product_management"):         (120000, 180000, 320000),
    }

    if currency == "INR":
        key = (role_tier, function)
        if key not in INR_BENCHMARKS:
            key = (role_tier, "full_stack_engineering")
        if key not in INR_BENCHMARKS:
            key = ("junior", "revenue_operations")

        lo, av, hi = INR_BENCHMARKS[key]
        benchmark = {
            "market_low": lo, "market_avg": av, "market_high": hi,
            "currency": "INR", "unit": "monthly",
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

    # USD — use dataset
    matched = match_similar_jobs(df, function, role_tier)
    sal = matched['annual_salary'].dropna()
    sal = sal[(sal >= 15000) & (sal <= 400000)]

    if len(sal) < 10:
        return None

    low = int(sal.quantile(0.25))
    avg = int(sal.median())
    high = int(sal.quantile(0.75))

    if high > low * 8:
        return None

    total = len(sal)
    data_confidence = "HIGH" if total >= 200 else "MEDIUM" if total >= 50 else "LOW"

    benchmark = {
        "market_low": low, "market_avg": avg, "market_high": high,
        "currency": "USD", "unit": "annual",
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

    benchmark["top_skills_in_market"] = FUNCTION_SKILLS.get(function, [])[:6]
    return benchmark

def get_skill_gap_analysis(df, jd_skills, function, role_tier):
    matched = match_similar_jobs(df, function, role_tier, n=1000)
    relevant_skills = FUNCTION_SKILLS.get(function, [
        "python", "sql", "excel", "data analysis", "communication",
        "agile", "git", "tableau", "power bi", "aws"
    ])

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

    market_skills_freq = dict(sorted(market_skills_freq.items(), key=lambda x: x[1], reverse=True))
    top_market = list(market_skills_freq.keys())[:12]
    jd_skills_lower = [s.lower() for s in jd_skills]

    in_demand_missing = [s for s in top_market if s not in jd_skills_lower][:5]
    jd_rare = [s for s in jd_skills_lower if market_skills_freq.get(s, 0) < 10][:4]

    return {
        "top_market_skills": top_market[:8],
        "in_demand_not_in_jd": in_demand_missing,
        "jd_rare_skills": jd_rare,
        "market_skill_frequencies": dict(list(market_skills_freq.items())[:8])
    }

def get_competition_intelligence(df, function, role_tier):
    matched = match_similar_jobs(df, function, role_tier, n=500)

    if len(matched) == 0:
        return {}

    avg_applies = matched['applies'].mean()
    avg_views = matched['views'].mean()
    ratio = matched['competition_ratio'].mean()

    if ratio > 0.2:
        level, advice = "VERY HIGH", "Extremely competitive — tailor precisely"
    elif ratio > 0.12:
        level, advice = "HIGH", "High competition — strong portfolio essential"
    elif ratio > 0.06:
        level, advice = "MEDIUM", "Moderate competition — differentiation matters"
    else:
        level, advice = "LOW", "Lower competition — good timing to apply"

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
