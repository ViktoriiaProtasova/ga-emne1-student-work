class Stay:
    """Håndterer databaseoperasjoner for opphold."""

    def __init__(self, db):
        # Lagrer en referanse til databaseobjektet
        self.db = db

    def get_stays(self):
        """Henter alle opphold med informasjon om dyr, eier og rom."""
        sql = (
            "SELECT pets.name AS pet_name, "
            "species, "
            "owners.name AS owner_name, "
            "rooms.room_number, "
            "rooms.daily_rate, "
            "stays.stay_id, "
            "stays.check_in, "
            "stays.check_out, "
            "rooms.daily_rate * DATEDIFF(stays.check_out, stays.check_in) AS total_cost "
            "FROM pets "
            "JOIN stays ON pets.pet_id = stays.pet_id "
            "JOIN owners ON pets.owner_id = owners.owner_id "
            "JOIN rooms ON stays.room_id = rooms.room_id "
            "ORDER BY stays.check_in, stays.check_out;"
        )

        return self.db.query(sql)

    def get_pets(self):
        """Henter alle kjæledyr med informasjon om eier."""
        sql = (
            "SELECT pets.pet_id, "
            "pets.name AS pet_name, "
            "species, "
            "owners.name AS owner_name "
            "FROM pets "
            "JOIN owners ON pets.owner_id = owners.owner_id "
            "ORDER BY pets.name;"
        )

        return self.db.query(sql)

    def get_rooms(self):
        """Henter alle rom."""
        sql = (
            "SELECT room_id, room_number, room_type, daily_rate "
            "FROM rooms "
            "ORDER BY room_number;"
        )

        return self.db.query(sql)

    def add_stay(self, pet_id, room_id, check_in, check_out):
        """Registrerer et nytt opphold i databasen."""
        sql = (
            "INSERT INTO stays "
            "(pet_id, room_id, check_in, check_out) "
            "VALUES (%s, %s, %s, %s);"
        )

        params = (pet_id, room_id, check_in, check_out)

        return self.db.command(sql, params)

    def get_stay_by_id(self, stay_id):
        """Henter et bestemt opphold basert på ID."""
        sql = (
            "SELECT stay_id, pet_id, room_id, "
            "check_in, check_out "
            "FROM stays "
            "WHERE stay_id = %s;"
        )

        return self.db.query(sql, (stay_id,))

    def update_stay(self, stay_id, pet_id, room_id, check_in, check_out):
        """Oppdaterer et eksisterende opphold."""
        sql = (
            "UPDATE stays "
            "SET pet_id = %s, room_id=%s, check_in=%s, check_out=%s "
            "WHERE stay_id = %s"
        )

        params = (pet_id, room_id, check_in, check_out, stay_id)
        return self.db.command(sql, params)

    def delete_stay(self, stay_id):
        """Sletter et opphold basert på ID."""
        sql = "DELETE FROM stays WHERE stay_id = %s"

        return self.db.command(sql, (stay_id,))

    def is_room_available(self, room_id, check_in, check_out, stay_id=None):
        """Sjekker om rommet er ledig i den valgte perioden."""
        sql = "SELECT stay_id, check_in, check_out FROM stays WHERE room_id = %s;"

        stays = self.db.query(sql, (room_id,))

        if stays is None:
            return False

        for stay in stays:
            # Hopper over oppholdet som redigeres
            if stay["stay_id"] == stay_id:
                continue

            if check_in < stay["check_out"] and check_out > stay["check_in"]:
                return False

        return True
