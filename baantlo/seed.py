# Adds sample posts so the app is not empty during a demo
from datetime import datetime, timedelta
from app import app, db
with app.app_context():
    until = (datetime.now() + timedelta(hours=4)).isoformat(timespec="minutes")
    for row in [("Veg pulao", 8, "Station Road", "Meena"), ("Roti and dal", 5, "College Gate", "Arif"),
                ("Idli with chutney", 12, "Gandhi Nagar", "Joseph")]:
        db().execute("INSERT INTO food(item,plates,area,donor,phone,until) VALUES(?,?,?,?,?,?)",
                     (*row, "9000000000", until))
    db().commit()
