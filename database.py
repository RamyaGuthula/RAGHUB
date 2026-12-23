import pyodbc

def get_connection():

    connection_string = (
        "DRIVER={ODBC Driver 18 for SQL Server};"
        "SERVER=tcp:localhost,1433;"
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


def save_document(filename, total_chunks, user_id):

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

        # Give the uploading user access to this document
        cursor.execute("""
            INSERT INTO dbo.DocumentAccess (DocumentId, UserId)
            VALUES (?, ?)
        """, (document_id, user_id))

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


def get_document_chunks(document_id, user_id):

    connection = get_connection()

    try:
        cursor = connection.cursor()

        cursor.execute("""
            SELECT DC.ChunkText
            FROM dbo.DocumentChunks DC
            INNER JOIN dbo.DocumentAccess DA
                ON DC.DocumentId = DA.DocumentId
            WHERE DC.DocumentId = ?
              AND DA.UserId = ?
            ORDER BY DC.ChunkNumber
        """, (document_id, user_id))

        rows = cursor.fetchall()

        chunks = [row[0] for row in rows]

        return chunks

    finally:
        connection.close()

def get_document(document_id, user_id):

    connection = get_connection()

    try:
        cursor = connection.cursor()

        cursor.execute("""
            SELECT
                D.DocumentId,
                D.FileName,
                D.TotalChunks
            FROM dbo.Documents D
            INNER JOIN dbo.DocumentAccess DA
                ON D.DocumentId = DA.DocumentId
            WHERE D.DocumentId = ?
              AND DA.UserId = ?
        """, (document_id, user_id))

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


def get_latest_document(user_id):

    connection = get_connection()

    try:
        cursor = connection.cursor()

        cursor.execute("""
            SELECT TOP 1
                D.DocumentId,
                D.FileName,
                D.TotalChunks
            FROM dbo.Documents D
            INNER JOIN dbo.DocumentAccess DA
                ON D.DocumentId = DA.DocumentId
            WHERE D.Status = 'Processed'
              AND DA.UserId = ?
            ORDER BY D.DocumentId DESC
        """, (user_id,))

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

def get_user_preferences(user_id):

    connection = get_connection()

    try:
        cursor = connection.cursor()

        cursor.execute("""
            SELECT LLMProvider, ModelName
            FROM dbo.UserPreferences
            WHERE UserId = ?
        """, (user_id,))

        row = cursor.fetchone()

        if row:
            return {
                "LLMProvider": row[0],
                "ModelName": row[1]
            }

        return None

    finally:
        connection.close()

def save_user_preferences(user_id, provider, model):

    connection = get_connection()

    try:
        cursor = connection.cursor()

        cursor.execute("""
            IF EXISTS (
                SELECT 1
                FROM dbo.UserPreferences
                WHERE UserId = ?
            )
            BEGIN
                UPDATE dbo.UserPreferences
                SET LLMProvider = ?,
                    ModelName = ?,
                    UpdatedAt = GETDATE()
                WHERE UserId = ?
            END
            ELSE
            BEGIN
                INSERT INTO dbo.UserPreferences
                    (UserId, LLMProvider, ModelName)
                VALUES (?, ?, ?)
            END
        """, (
            user_id,
            provider, model, user_id,
            user_id, provider, model
        ))

        connection.commit()

        return True

    finally:
        connection.close()