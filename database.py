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

def update_user(user_id, full_name, email):

    connection = get_connection()

    try:
        cursor = connection.cursor()

        cursor.execute("""
            UPDATE dbo.Users
            SET FullName = ?, Email = ?
            WHERE UserId = ?
        """, (full_name, email, user_id))

        connection.commit()

        return cursor.rowcount

    finally:
        connection.close()

def deactivate_user(user_id):

    connection = get_connection()

    try:
        cursor = connection.cursor()

        cursor.execute("""
            UPDATE dbo.Users
            SET IsActive = 0
            WHERE UserId = ?
        """, (user_id,))

        connection.commit()

        return cursor.rowcount

    finally:
        connection.close()

def activate_user(user_id):

    connection = get_connection()

    try:
        cursor = connection.cursor()

        cursor.execute("""
            UPDATE dbo.Users
            SET IsActive = 1
            WHERE UserId = ? AND IsActive = 0
        """, (user_id,))

        connection.commit()

        return cursor.rowcount

    finally:
        connection.close()


def set_user_password(user_id, password_hash):

    connection = get_connection()

    try:
        cursor = connection.cursor()

        cursor.execute("""
            UPDATE dbo.Users
            SET PasswordHash = ?
            WHERE UserId = ?
        """, (password_hash, user_id))

        connection.commit()

        return cursor.rowcount

    finally:
        connection.close()


def get_user_by_email(email):

    connection = get_connection()

    try:
        cursor = connection.cursor()

        cursor.execute("""
            SELECT
                u.UserId,
                u.FullName,
                u.Email,
                u.PasswordHash,
                u.IsActive,
                r.RoleName
            FROM dbo.Users u
            LEFT JOIN dbo.UserRoles ur
                ON u.UserId = ur.UserId
            LEFT JOIN dbo.Roles r
                ON ur.RoleId = r.RoleId
            WHERE u.Email = ?
        """, (email,))

        row = cursor.fetchone()

        if row:
            return {
                "UserId": row[0],
                "FullName": row[1],
                "Email": row[2],
                "PasswordHash": row[3],
                "IsActive": row[4],
                "RoleName": row[5]
            }

        return None

    finally:
        connection.close()

def save_document(filename, total_chunks):

    connection = get_connection()

    try:
        cursor = connection.cursor()

        cursor.execute("""
            INSERT INTO dbo.Documents
                (FileName, TotalChunks, Status)
            OUTPUT INSERTED.DocumentId
            VALUES (?, ?, ?)
        """, (filename, total_chunks, "Processed"))

        document_id = cursor.fetchone()[0]

        connection.commit()

        return document_id

    finally:
        connection.close()

def save_document_chunks(document_id, chunks):

    connection = get_connection()

    try:
        cursor = connection.cursor()

        for chunk_number, chunk_text in enumerate(chunks, start=1):

            cursor.execute("""
                INSERT INTO dbo.DocumentChunks
                    (DocumentId, ChunkNumber, ChunkText)
                VALUES (?, ?, ?)
            """, (document_id, chunk_number, chunk_text))

        connection.commit()

        return len(chunks)

    finally:
        connection.close()

def get_document_chunks(document_id):

    connection = get_connection()

    try:
        cursor = connection.cursor()

        cursor.execute("""
            SELECT ChunkText
            FROM dbo.DocumentChunks
            WHERE DocumentId = ?
            ORDER BY ChunkNumber
        """, (document_id,))

        rows = cursor.fetchall()

        chunks = [row[0] for row in rows]

        return chunks

    finally:
        connection.close()

def get_document(document_id):

    connection = get_connection()

    try:
        cursor = connection.cursor()

        cursor.execute("""
            SELECT DocumentId, FileName, TotalChunks
            FROM dbo.Documents
            WHERE DocumentId = ?
        """, (document_id,))

        row = cursor.fetchone()

        if row:
            return {
                "DocumentId": row[0],
                "FileName": row[1],
                "TotalChunks": row[2]
            }

        return None

    finally:
        connection.close()

def get_latest_document():

    connection = get_connection()

    try:
        cursor = connection.cursor()

        cursor.execute("""
            SELECT TOP 1 DocumentId, FileName, TotalChunks
            FROM dbo.Documents
            WHERE Status = 'Processed'
            ORDER BY DocumentId DESC
        """)

        row = cursor.fetchone()

        if row:
            return {
                "DocumentId": row[0],
                "FileName": row[1],
                "TotalChunks": row[2]
            }

        return None

    finally:
        connection.close()