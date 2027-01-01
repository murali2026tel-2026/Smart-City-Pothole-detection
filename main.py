
from flask import Flask, request, render_template, redirect
import pandas as pd
import pymysql

app = Flask(__name__)

# ==========================================
# DATABASE CONNECTION
# ==========================================

def get_db_connection():
    return pymysql.connect(
        host="localhost",
        user="root",
        password="jnsn@1234",
        database="pothole",
        cursorclass=pymysql.cursors.Cursor,
        connect_timeout=10
    )


# ==========================================
# HOME PAGE
# ==========================================

@app.route("/")
def Dashboard():

    conn = get_db_connection()

    try:
        with conn.cursor() as cursor:
            cursor.execute("""
                SELECT id, length, width, depth,
                       normal_photo, gps_photo
                FROM info
                ORDER BY id
            """)

            potholes = cursor.fetchall()

        return render_template(
            "dashboard.html",
            potholes=potholes
        )

    finally:
        conn.close()


# ==========================================
# ADD PAGE
# ==========================================

@app.route("/Add", methods=["GET"])
def Add():
    return render_template("addfile.html")


# ==========================================
# EXCEL UPLOAD
# ==========================================

@app.route("/upload_excel", methods=["POST"])
def upload_excel():

    file = request.files.get("excel_file")

    if file is None or file.filename == "":
        return "No Excel file selected"

    if not file.filename.lower().endswith((".xlsx", ".xls")):
        return "Please upload an Excel file"

    try:

        df = pd.read_excel(file)

        df.columns = df.columns.astype(str).str.strip()

        conn = get_db_connection()

        try:
            with conn.cursor() as cursor:

                for index, row in df.iterrows():

                    cursor.execute(
                        """
                        INSERT INTO info
                        (length, width, depth,
                         normal_photo, gps_photo)
                        VALUES (%s, %s, %s, %s, %s)
                        """,
                        (
                            row["LENGTH POTHOLE in cms"],
                            row["WIDTH OF POTHOLE in cms"],
                            row["DEPTH OF POTHOLE in cms"],
                            row["PHOTO OF POTHOLE ( make sure the photo is clear otherwise take another photo )"],
                            row["GPS PHOTO OF POTHOLE"]
                        )
                    )

                    print(f"Pothole {index + 1} inserted")

            conn.commit()

        except Exception:
            conn.rollback()
            raise

        finally:
            conn.close()

        return redirect("/")

    except Exception as e:
        return f"Error: {str(e)}"


# ==========================================
# RUN FLASK
# ==========================================

if __name__ == "__main__":
    app.run(
        host="0.0.0.0",
        debug=True,
        port=5002
    )
