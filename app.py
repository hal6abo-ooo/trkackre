import json
import os
from uuid import uuid4
from flask import Flask, render_template, request, redirect, url_for, jsonify

app = Flask(__name__)
DATA_FILE = "expenses.json"
DEFAULT_DATA = {"budget": 5000.0, "items": []}


def load_data():
    if not os.path.exists(DATA_FILE):
        save_data(DEFAULT_DATA)
        return DEFAULT_DATA.copy()
    with open(DATA_FILE, "r", encoding="utf-8") as f:
        return json.load(f)


def save_data(data):
    with open(DATA_FILE, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)


@app.route("/")
def index():
    data = load_data()
    budget = float(data.get("budget", 0))
    items = data.get("items", [])
    category_filter = request.args.get("category", "الكل")
    filtered_items = (
        [i for i in items if i["category"] == category_filter]
        if category_filter != "الكل"
        else items
    )
    total_spent = sum(float(i["amount"]) for i in items)
    remaining = budget - total_spent
    usage_percent = min((total_spent / budget * 100), 100) if budget > 0 else 0
    categories_totals = {}
    for item in items:
        cat = item["category"]
        categories_totals[cat] = categories_totals.get(cat, 0) + float(item["amount"])
    return render_template(
        "index.html",
        budget=budget,
        items=filtered_items,
        all_items_count=len(items),
        total_spent=total_spent,
        remaining=remaining,
        usage_percent=round(usage_percent, 1),
        categories_totals=categories_totals,
        selected_category=category_filter,
    )


@app.route("/budget", methods=["POST"])
def update_budget():
    data = load_data()
    try:
        budget = max(0.0, float(request.form.get("budget", 0)))
    except ValueError:
        budget = data.get("budget", 0.0)
    data["budget"] = budget
    save_data(data)
    return redirect(url_for("index"))


@app.route("/add", methods=["POST"])
def add_expense():
    data = load_data()
    title = request.form.get("title", "").strip()
    category = request.form.get("category", "أخرى").strip()
    date = request.form.get("date", "").strip()
    note = request.form.get("note", "").strip()
    try:
        amount = float(request.form.get("amount", 0))
    except ValueError:
        amount = 0.0
    if title and amount > 0:
        data["items"].insert(
            0,
            {
                "id": str(uuid4())[:8],
                "title": title,
                "category": category,
                "amount": round(amount, 2),
                "date": date,
                "note": note,
            },
        )
        save_data(data)
    return redirect(url_for("index"))


@app.route("/edit/<item_id>", methods=["POST"])
def edit_expense(item_id):
    data = load_data()
    for item in data["items"]:
        if item["id"] == item_id:
            item["title"] = request.form.get("title", item["title"]).strip() or item["title"]
            item["category"] = request.form.get("category", item["category"]).strip()
            item["date"] = request.form.get("date", item["date"]).strip()
            item["note"] = request.form.get("note", item["note"]).strip()
            try:
                amount = float(request.form.get("amount", item["amount"]))
                if amount > 0:
                    item["amount"] = round(amount, 2)
            except ValueError:
                pass
            break
    save_data(data)
    return redirect(url_for("index"))


@app.route("/delete/<item_id>", methods=["POST"])
def delete_expense(item_id):
    data = load_data()
    data["items"] = [i for i in data["items"] if i["id"] != item_id]
    save_data(data)
    return redirect(url_for("index"))


@app.route("/export")
def export_json():
    return jsonify(load_data())


import os

if __name__ == "__main__":
    port = int(os.environ.get("PORT", 5000))
    app.run(host="0.0.0.0", port=port, debug=False)