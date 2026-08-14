import sqlite3


class Database:
    """
    Handles SQLite database connection.
    """

    def __init__(self, db_file="database.db"):

        self.db_file = db_file

        self.connection = sqlite3.connect(
            db_file
        )

        self.connection.row_factory = sqlite3.Row

        self.cursor = self.connection.cursor()



    def execute(self, query, data=()):

        """
        Execute SQL commands.
        """

        self.cursor.execute(
            query,
            data
        )

        self.connection.commit()



    def script(self, sql):

        """
        Execute a multi-statement SQL script.
        """

        self.connection.executescript(sql)

        self.connection.commit()



    def fetch(self, query, data=()):

        """
        Retrieve records.
        """

        self.cursor.execute(
            query,
            data
        )

        return self.cursor.fetchall()



    def fetchone(self, query, data=()):

        """
        Retrieve a single record.
        """

        self.cursor.execute(
            query,
            data
        )

        return self.cursor.fetchone()



    def last_id(self):

        """
        Return the last inserted row id.
        """

        return self.cursor.lastrowid



    def close(self):

        """
        Close the database connection.
        """

        self.connection.close()