from flask import Flask, render_template, request, redirect, url_for
import os
from dotenv import load_dotenv
from database import DatabaseConnection

from models import Stay
from validation import validate_stay, get_form_values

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
    # Bruker GET til å åpne siden med inntastingsfeltet:
    pets = stay_model.get_pets()
    rooms = stay_model.get_rooms()

    if pets is None or rooms is None:
        return "Unable to load pets or rooms.", 500

    if request.method == "GET":
        return render_template("add_stay.html", pets=pets, rooms=rooms)

    # Bruker POST til å lagre data i databasen:

    form = request.form
    form_values = get_form_values(form)
    data, errors = validate_stay(form, stay_model, pets, rooms)

    if errors:
        return (
            render_template(
                "add_stay.html",
                pets=pets,
                rooms=rooms,
                errors=errors,
                **form_values
            ),
            400,
        )

    if stay_model.add_stay(**data):
        return redirect(url_for("index"), code=303)

    errors["database"] = "Unable to add stay."

    return (
        render_template(
            "add_stay.html",
            pets=pets,
            rooms=rooms,
            errors=errors,
            **form_values
        ),
        500,
    )


@app.route("/stays/edit/<int:stay_id>", methods=["GET", "POST"])
def edit_stay(stay_id):
    # Bruker GET til å åpne siden med inntastingsfeltet:
    stays = stay_model.get_stay_by_id(stay_id)
    pets = stay_model.get_pets()
    rooms = stay_model.get_rooms()

    if stays is None:
        return "Unable to load stay.", 500

    if not stays:
        return "Stay not found.", 404

    if pets is None or rooms is None:
        return "Unable to load pets or rooms.", 500

    stay = stays[0]
    if request.method == "GET":
        return render_template(
            "edit_stay.html", pets=pets, rooms=rooms, **stay
        )

    # Bruker POST til å lagre data i databasen:

    form = request.form
    form_values = get_form_values(form)
    data, errors = validate_stay(form, stay_model, pets, rooms, stay_id)

    if errors:
        return (
            render_template(
                "edit_stay.html",
                pets=pets,
                rooms=rooms,
                stay_id=stay_id,
                errors=errors,
                **form_values
            ),
            400,
        )

    has_changes = False

    for key in data:
        if stay[key] != data[key]:
            has_changes = True
            break

    if not has_changes:
        return redirect(url_for("index"), code=303)

    if stay_model.update_stay(stay_id, **data):
        return redirect(url_for("index"), code=303)

    errors["database"] = "Unable to update stay."

    return (
        render_template(
            "edit_stay.html",
            pets=pets,
            rooms=rooms,
            stay_id=stay_id,
            errors=errors,
            **form_values
        ),
        500,
    )


@app.route("/stays/delete/<int:stay_id>", methods=["POST"])
def stay_delete(stay_id):
    # Sletter oppholdet fra databasen
    if stay_model.delete_stay(stay_id):
        return redirect(url_for("index"), code=303)

    return "Unable to delete stay.", 500


# Starter Flask-applikasjonen ved direkte kjøring av app.py
if __name__ == "__main__":
    app.run()
