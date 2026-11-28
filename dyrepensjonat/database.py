import mysql.connector


class DatabaseConnection:
    """Wrapper-klasse for MySQL-tilkobling."""

    def __init__(self, host, user, password, database, port=3306):
        self.config = {
            "host": host,
            "port": port,
            "user": user,
            "password": password,
            "database": database,
        }

    def query(self, sql, params=()):
        """Kjører en SELECT-spørring og returnerer alle rader."""
        try:
            with mysql.connector.connect(**self.config) as connection:
                with connection.cursor(dictionary=True) as cursor:
                    cursor.execute(sql, params)
                    return cursor.fetchall()
        except mysql.connector.Error as error:
            print(f"Database error {error}")
            return None

    def command(self, sql, params=()):
        """Kjører INSERT, UPDATE eller DELETE."""
        try:
            with mysql.connector.connect(**self.config) as connection:
                with connection.cursor() as cursor:
                    cursor.execute(sql, params)
                    connection.commit()
                    return cursor.rowcount > 0
        except mysql.connector.Error as error:
            print(f"Database error {error}")
            return False
