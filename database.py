import pyodbc

def get_connection():

    connection_string = (
        "DRIVER={ODBC Driver 18 for SQL Server};"
        "SERVER=localhost;"
        "DATABASE=GenAIKnowledgeAssistant;"
        "Trusted_Connection=yes;"
        "Encrypt=yes;"
        "TrustServerCertificate=yes;"
    )

    connection = pyodbc.connect(connection_string)

    return connection

def get_users():

    connection = get_connection()

    try:
        cursor = connection.cursor()

        cursor.execute("""
            SELECT UserId, FullName, Email, IsActive
            FROM dbo.Users
            ORDER BY UserId
        """)

        columns = [column[0] for column in cursor.description]
        rows = cursor.fetchall()

        users = [
            dict(zip(columns, row))
            for row in rows
        ]

        return users

    finally:
        connection.close()

def add_user(full_name, email):

    connection = get_connection()

    try:
        cursor = connection.cursor()

        cursor.execute("""
            INSERT INTO dbo.Users (FullName, Email, IsActive)
            VALUES (?, ?, ?)
        """, (full_name, email, True))

        connection.commit()

        return True

    finally:
        connection.close()
