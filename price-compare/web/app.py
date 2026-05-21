import json
import os
import sys
import random
import hashlib
import time

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from flask import Flask, render_template, request, jsonify

from core.engine import SearchEngine
from core.cleaner import clean_and_deduplicate
from core.analyzer import compare_products
from core.visualizer import render_html_chart_data

app = Flask(__name__)


def load_sample_data():
    sample_path = os.path.join(os.path.dirname(__file__), "..", "data", "sample_results.json")
    if os.path.exists(sample_path):
        with open(sample_path, "r", encoding="utf-8") as f:
            return json.load(f)
    return None


@app.route("/")
def index():
    sample = load_sample_data()
    return render_template("index.html", sample_data=json.dumps(sample, ensure_ascii=False) if sample else "null")


@app.route("/api/search", methods=["POST"])
def api_search():
    data = request.get_json()
    keyword = data.get("keyword", "").strip()
    platforms_str = data.get("platforms", "jd,taobao,pdd")
    max_results = data.get("max_results", 20)
    seed = data.get("seed")

    if not keyword:
        return jsonify({"error": "关键词不能为空"}), 400

    if seed is not None:
        random.seed(seed)

    platforms = [p.strip() for p in platforms_str.split(",") if p.strip()]

    engine = SearchEngine(platforms=platforms)
    results = engine.search_all(keyword, max_results_per_platform=max_results)

    cleaned = clean_and_deduplicate(results)
    analyzed = compare_products(cleaned)

    chart_data = render_html_chart_data(analyzed)

    return jsonify(chart_data)


@app.route("/api/sample")
def api_sample():
    sample = load_sample_data()
    if sample:
        return jsonify(sample)
    return jsonify({"error": "示例数据未找到"}), 404


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000, debug=True)