from flask import Flask, render_template, request, redirect
import os
from dotenv import load_dotenv
from database import DatabaseConnection

from models import Stay

# Oppretter Flask-applikasjonen
app = Flask(__name__)

# Tillater URL-er både med og uten avsluttende skråstrek
app.url_map.strict_slashes = False

# Laster inn miljøvariabler fra .env
load_dotenv()

# Oppretter et databaseobjekt med tilkoblingsinnstillinger fra .env
db = DatabaseConnection(
    host=os.getenv("DB_HOST"),
    user=os.getenv("DB_USER"),
    password=os.getenv("DB_PASSWORD"),
    database=os.getenv("DB_NAME"),
    port=int(os.getenv("DB_PORT") or 3306),
)

# Oppretter et objekt for håndtering av opphold
stay_model = Stay(db)


@app.route("/")
def index():
    stays = stay_model.get_stays()
    if stays is None:
        return "Unable to load stays.", 500
    return render_template("index.html", stays=stays)


@app.route("/stays/add", methods=["GET", "POST"])
def add_stay():
    return "This is a new stay!"


@app.route("/stays/edit/<int:stay_id>", methods=["GET", "POST"])
def edit_stay(stay_id):
    return "This is edited stay!"


@app.route("/stays/delete/<int:stay_id>", methods=["POST"])
def stay_delete(stay_id):
    return redirect("/", code=303)
