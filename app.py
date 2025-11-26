from flask import Flask, render_template, request, jsonify
import pandas as pd
import os

app = Flask(__name__)

# File path to donor data
DONOR_FILE = r"C:\Users\shdiv\PythonProject1\blood donor\karnataka_donors.csv"

# Load or initialize donors DataFrame
if os.path.exists(DONOR_FILE):
    donors = pd.read_csv(DONOR_FILE)
else:
    donors = pd.DataFrame(columns=["name", "blood_group", "contact_number", "city", "availability"])

# 🔍 Find matching donors
def find_donors(blood_group, city):
    results = []
    blood_group = blood_group.strip().upper()
    city = city.strip().lower()

    for _, donor in donors.iterrows():
        if (
            str(donor['blood_group']).strip().upper() == blood_group and
            str(donor['city']).strip().lower() == city and
            str(donor['availability']).strip().lower() == 'yes'
        ):
            results.append({
                "Name": donor['name'],
                "Contact": donor['contact_number'],
                "City": donor['city'],
                "Blood Group": donor['blood_group']
            })
    return results

# 🏠 Home page – search donors
@app.route("/", methods=["GET", "POST"])
def home():
    message = ""
    results = []
    if request.method == "POST":
        blood_group = request.form["blood_group"]
        city = request.form["city"]
        results = find_donors(blood_group, city)
        if not results:
            message = "No donors found."
    return render_template("index.html", results=results, message=message)

# ➕ Add donor to DataFrame and CSV
def add_donor_to_csv(name, blood_group, contact, city):
    global donors
    new_donor = pd.DataFrame([{
        "name": name,
        "blood_group": blood_group,
        "contact_number": contact,
        "city": city,
        "availability": "yes"
    }])
    donors = pd.concat([donors, new_donor], ignore_index=True)
    donors.to_csv(DONOR_FILE, index=False)

# 📝 Register donor page
@app.route("/register", methods=["GET", "POST"])
def register():
    message = ""
    if request.method == "POST":
        name = request.form["name"]
        blood_group = request.form["blood_group"]
        contact = request.form["contact"]
        city = request.form["city"]

        add_donor_to_csv(name, blood_group, contact, city)
        message = "✅ Donor registered successfully!"
    return render_template("register.html", message=message)

# 📥 JSON API to add donor
@app.route("/add_donor", methods=["POST"])
def add_donor():
    data = request.get_json()
    if not data:
        return jsonify({'status': 'error', 'message': 'No data received'}), 400

    # Validate fields
    required_fields = ['name', 'age', 'bloodGroup', 'city', 'phone']
    missing = [field for field in required_fields if field not in data or not data[field]]
    if missing:
        return jsonify({'status': 'error', 'message': f'Missing fields: {", ".join(missing)}'}), 400

    try:
        # Add to DataFrame and save
        add_donor_to_csv(
            name=data['name'],
            blood_group=data['bloodGroup'],
            contact=data['phone'],
            city=data['city']
        )
        return jsonify({'status': 'success', 'message': 'Donor added successfully!'})
    except Exception as e:
        return jsonify({'status': 'error', 'message': str(e)}), 500

if __name__ == "__main__":
    app.run(debug=True)
