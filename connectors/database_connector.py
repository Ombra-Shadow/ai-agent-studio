import sqlite3


class DatabaseConnector:

    name="database"

    def __init__(self):
        self.db = sqlite3.connect("agent.db")

    def execute(self, query):
        cursor = self.db.cursor()
        cursor.execute(query)
        self.db.commit()
        return "Query completed"