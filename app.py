from flask import Flask, request, jsonify, render_template
from analyzer import analyze_job
from data_engine import (
    load_and_preprocess,
    get_dataset_salary,
    get_real_demand_score,
    get_market_benchmark,
    get_skill_gap_analysis,
    get_competition_intelligence
)

app = Flask(__name__)

print("Loading datasets...")
df_postings, df_salaries = load_and_preprocess("job_postings.csv", "salaries.csv")
print("Datasets loaded ✅")

@app.route("/", methods=["GET"])
def home():
    return render_template("index.html")

@app.route("/analyze", methods=["POST"])
def analyze():
    data = request.get_json()
    if not data or "job_description" not in data:
        return jsonify({"error": "No job description provided"}), 400

    job_text = data["job_description"].strip()
    if len(job_text) < 50:
        return jsonify({"error": "Job description too short"}), 400

    try:
        result = analyze_job(
            job_text,
            df_postings,
            df_salaries,
            get_dataset_salary,
            get_real_demand_score,
            get_market_benchmark,
            get_skill_gap_analysis,
            get_competition_intelligence
        )
        return jsonify({"status": "success", **result})
    except Exception as e:
        import traceback
        traceback.print_exc()
        return jsonify({"error": str(e)}), 500

if __name__ == "__main__":
    app.run(debug=True, port=5000)