import sqlite3
from datetime import datetime, timedelta
from flask import Flask, render_template, request, redirect, flash, g

app = Flask(__name__)
app.secret_key = "change-this-before-deploying"
DB = "food.db"

def db():
    if "db" not in g:
        g.db = sqlite3.connect(DB)
        g.db.row_factory = sqlite3.Row
        g.db.execute("""CREATE TABLE IF NOT EXISTS food(
            id INTEGER PRIMARY KEY, item TEXT, plates INTEGER, area TEXT,
            donor TEXT, phone TEXT, until TEXT, claimed_by TEXT)""")
    return g.db

@app.teardown_appcontext
def close(_):
    if "db" in g:
        g.db.close()

@app.route("/")
def home():
    area = request.args.get("area", "").strip()
    now = datetime.now().isoformat(timespec="minutes")
    food = db().execute(
        "SELECT * FROM food WHERE claimed_by IS NULL AND until > ? AND area LIKE ? ORDER BY until",
        (now, f"%{area}%")).fetchall()
    shared = db().execute(
        "SELECT COALESCE(SUM(plates),0) FROM food WHERE claimed_by IS NOT NULL").fetchone()[0]
    return render_template("home.html", food=food, area=area, shared=shared)

@app.route("/give", methods=["GET", "POST"])
def give():
    if request.method == "POST":
        f = request.form
        item, area, donor = (f[k].strip() for k in ("item", "area", "donor"))
        phone, plates, hours = f["phone"].strip(), f["plates"], f["hours"]
        if not (item and area and donor and phone.isdigit() and len(phone) == 10
                and plates.isdigit() and int(plates) > 0 and hours in ("2", "4", "6")):
            flash("Please fill every box. The phone number needs 10 digits.")
            return render_template("give.html", old=f)
        until = (datetime.now() + timedelta(hours=int(hours))).isoformat(timespec="minutes")
        db().execute("INSERT INTO food(item,plates,area,donor,phone,until) VALUES(?,?,?,?,?,?)",
                     (item, int(plates), area, donor, phone, until))
        db().commit()
        flash("Your food is now on the list.")
        return redirect("/")
    return render_template("give.html", old={})

@app.post("/claim/<int:food_id>")
def claim(food_id):
    name = request.form.get("name", "").strip()
    if not name:
        flash("Tell the donor your name.")
        return redirect("/")
    now = datetime.now().isoformat(timespec="minutes")
    cur = db().execute("UPDATE food SET claimed_by=? WHERE id=? AND claimed_by IS NULL AND until > ?",
                       (name, food_id, now))
    db().commit()
    if cur.rowcount == 0:
        flash("Sorry, that food is no longer available.")
        return redirect("/")
    row = db().execute("SELECT * FROM food WHERE id=?", (food_id,)).fetchone()
    return render_template("claimed.html", f=row)

if __name__ == "__main__":
    app.run(debug=False)
