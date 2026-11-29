from datetime import date


def id_exists(items, key, selected_id):
    """Sjekker om valgt ID finnes i listen."""
    for item in items:
        if item[key] == selected_id:
            return True

    return False


def get_form_values(form):
    """Henter kun forventede felt fra skjemaet."""
    return {
        "pet_id": form.get("pet_id", ""),
        "room_id": form.get("room_id", ""),
        "check_in": form.get("check_in", ""),
        "check_out": form.get("check_out", ""),
    }


def validate_stay(form, stay_model, pets, rooms, stay_id=None):
    """Validerer data fra skjemaet for opphold."""

    errors = {}
    data = {
        "pet_id": form.get("pet_id", type=int),
        "room_id": form.get("room_id", type=int),
    }

    if data["pet_id"] is None:
        errors["pet_id"] = "Please select a pet."

    elif not id_exists(pets, "pet_id", data["pet_id"]):
        errors["pet_id"] = "Selected pet does not exist."

    if data["room_id"] is None:
        errors["room_id"] = "Please select a room."

    elif not id_exists(rooms, "room_id", data["room_id"]):
        errors["room_id"] = "Selected room does not exist."

    try:
        data["check_in"] = date.fromisoformat(form.get("check_in", ""))

    except ValueError:
        errors["check_in"] = "Please enter a valid check-in date."

    try:
        data["check_out"] = date.fromisoformat(form.get("check_out", ""))
    except ValueError:
        errors["check_out"] = "Please enter a valid check-out date."

    if not errors:
        if data["check_in"] >= data["check_out"]:
            errors["check_out"] = "Check-out must be after check-in."

        elif not stay_model.is_room_available(
            data["room_id"], data["check_in"], data["check_out"], stay_id
        ):

            errors["unavailable_date"] = "Unable to confirm room availability."

    return data, errors
