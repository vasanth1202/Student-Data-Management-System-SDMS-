from flask import Flask, request, jsonify, send_from_directory, render_template
import sqlite3
import os
import re
import uuid
from werkzeug.utils import secure_filename


app = Flask(__name__)

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DATABASE_PATH = os.path.join(BASE_DIR, "database.db")
UPLOAD_FOLDER = os.path.join(BASE_DIR, "uploads")

app.config["UPLOAD_FOLDER"] = UPLOAD_FOLDER
app.config["MAX_CONTENT_LENGTH"] = 5 * 1024 * 1024

ALLOWED_EXTENSIONS = {"png", "jpg", "jpeg", "gif"}

os.makedirs(UPLOAD_FOLDER, exist_ok=True)


def get_db():
    connection = sqlite3.connect(DATABASE_PATH)
    connection.row_factory = sqlite3.Row
    return connection


def allowed_file(filename):
    return (
        "." in filename
        and filename.rsplit(".", 1)[1].lower() in ALLOWED_EXTENSIONS
    )


def valid_email(email):
    pattern = r"^[^@\s]+@[^@\s]+\.[^@\s]+$"
    return re.match(pattern, email) is not None


def student_to_dict(student):
    return {
        "id": student["id"],
        "name": student["name"],
        "course": student["course"],
        "email": student["email"],
        "phone": student["phone"],
        "age": student["age"],
        "image": student["image"],
        "image_url": (
            f"/uploads/{student['image']}"
            if student["image"]
            else None
        ),
    }


def save_image(image):
    if not image or image.filename == "":
        return None, "Image is required"

    if not allowed_file(image.filename):
        return None, "Only PNG, JPG, JPEG, and GIF images are allowed"

    original_filename = secure_filename(image.filename)

    if not original_filename:
        return None, "Invalid image filename"

    extension = original_filename.rsplit(".", 1)[1].lower()
    unique_filename = f"{uuid.uuid4().hex}.{extension}"

    image_path = os.path.join(UPLOAD_FOLDER, unique_filename)
    image.save(image_path)

    return unique_filename, None


def delete_image(filename):
    if not filename:
        return

    image_path = os.path.join(UPLOAD_FOLDER, filename)

    if os.path.isfile(image_path):
        os.remove(image_path)


@app.errorhandler(413)
def file_too_large(error):
    return jsonify({
        "error": "Image file is too large. Maximum size is 5 MB."
    }), 413


@app.route("/uploads/<filename>", methods=["GET"])
def uploaded_file(filename):
    return send_from_directory(UPLOAD_FOLDER, filename)


@app.route("/", methods=["GET"])
def home():
    return render_template("index.html")


@app.route("/api/health", methods=["GET"])
def health_check():
    return jsonify({
        "status": "success",
        "message": "Student Management System API is running"
    })


@app.route("/students", methods=["POST"])
def add_student():
    name = request.form.get("name", "").strip()
    course = request.form.get("course", "").strip()
    email = request.form.get("email", "").strip()
    phone = request.form.get("phone", "").strip()
    age = request.form.get("age", "").strip()
    image = request.files.get("image")

    if not name or not course or not email or not phone or not age:
        return jsonify({
            "error": "Name, course, email, phone, and age are required"
        }), 400

    if not valid_email(email):
        return jsonify({
            "error": "Please provide a valid email address"
        }), 400

    try:
        age = int(age)
    except ValueError:
        return jsonify({
            "error": "Age must be a number"
        }), 400

    if age < 1 or age > 120:
        return jsonify({
            "error": "Age must be between 1 and 120"
        }), 400

    image_filename, image_error = save_image(image)

    if image_error:
        return jsonify({"error": image_error}), 400

    connection = get_db()

    try:
        cursor = connection.cursor()

        cursor.execute(
            """
            INSERT INTO students
            (name, course, email, phone, age, image)
            VALUES (?, ?, ?, ?, ?, ?)
            """,
            (name, course, email, phone, age, image_filename),
        )

        connection.commit()
        student_id = cursor.lastrowid

    except sqlite3.Error as error:
        connection.rollback()
        delete_image(image_filename)

        return jsonify({
            "error": "Database error",
            "details": str(error)
        }), 500

    finally:
        connection.close()

    return jsonify({
        "message": "Student added successfully",
        "student_id": student_id
    }), 201


@app.route("/students", methods=["GET"])
def get_students():
    connection = get_db()

    try:
        cursor = connection.cursor()

        cursor.execute(
            """
            SELECT id, name, course, email, phone, age, image
            FROM students
            ORDER BY id DESC
            """
        )

        students = cursor.fetchall()

        return jsonify([
            student_to_dict(student)
            for student in students
        ])

    except sqlite3.Error as error:
        return jsonify({
            "error": "Database error",
            "details": str(error)
        }), 500

    finally:
        connection.close()


@app.route("/students/<int:student_id>", methods=["GET"])
def get_student(student_id):
    connection = get_db()

    try:
        cursor = connection.cursor()

        cursor.execute(
            """
            SELECT id, name, course, email, phone, age, image
            FROM students
            WHERE id = ?
            """,
            (student_id,),
        )

        student = cursor.fetchone()

        if not student:
            return jsonify({
                "error": "Student not found"
            }), 404

        return jsonify(student_to_dict(student))

    except sqlite3.Error as error:
        return jsonify({
            "error": "Database error",
            "details": str(error)
        }), 500

    finally:
        connection.close()


@app.route("/students/<int:student_id>", methods=["PUT"])
def update_student(student_id):
    name = request.form.get("name")
    course = request.form.get("course")
    email = request.form.get("email")
    phone = request.form.get("phone")
    age = request.form.get("age")
    image = request.files.get("image")

    name = name.strip() if name is not None else None
    course = course.strip() if course is not None else None
    email = email.strip() if email is not None else None
    phone = phone.strip() if phone is not None else None
    age = age.strip() if age is not None else None

    fields_with_empty_values = [
        value for value in [name, course, email, phone, age]
        if value == ""
    ]

    if fields_with_empty_values:
        return jsonify({
            "error": "Provided fields cannot be empty"
        }), 400

    if email is not None and not valid_email(email):
        return jsonify({
            "error": "Please provide a valid email address"
        }), 400

    if age is not None:
        try:
            age = int(age)
        except ValueError:
            return jsonify({
                "error": "Age must be a number"
            }), 400

        if age < 1 or age > 120:
            return jsonify({
                "error": "Age must be between 1 and 120"
            }), 400

    connection = get_db()
    new_image_filename = None
    old_image_filename = None

    try:
        cursor = connection.cursor()

        cursor.execute(
            """
            SELECT id, image
            FROM students
            WHERE id = ?
            """,
            (student_id,),
        )

        existing_student = cursor.fetchone()

        if not existing_student:
            return jsonify({
                "error": "Student not found"
            }), 404

        update_fields = []
        values = []

        if name is not None:
            update_fields.append("name = ?")
            values.append(name)

        if course is not None:
            update_fields.append("course = ?")
            values.append(course)

        if email is not None:
            update_fields.append("email = ?")
            values.append(email)

        if phone is not None:
            update_fields.append("phone = ?")
            values.append(phone)

        if age is not None:
            update_fields.append("age = ?")
            values.append(age)

        if image and image.filename != "":
            new_image_filename, image_error = save_image(image)

            if image_error:
                return jsonify({"error": image_error}), 400

            update_fields.append("image = ?")
            values.append(new_image_filename)
            old_image_filename = existing_student["image"]

        if not update_fields:
            return jsonify({
                "error": "No data provided for update"
            }), 400

        values.append(student_id)

        query = f"""
            UPDATE students
            SET {", ".join(update_fields)}
            WHERE id = ?
        """

        cursor.execute(query, values)
        connection.commit()

        if old_image_filename:
            delete_image(old_image_filename)

        return jsonify({
            "message": "Student updated successfully"
        })

    except sqlite3.Error as error:
        connection.rollback()
        delete_image(new_image_filename)

        return jsonify({
            "error": "Database error",
            "details": str(error)
        }), 500

    finally:
        connection.close()


@app.route("/students/<int:student_id>", methods=["DELETE"])
def delete_student(student_id):
    connection = get_db()

    try:
        cursor = connection.cursor()

        cursor.execute(
            """
            SELECT image
            FROM students
            WHERE id = ?
            """,
            (student_id,),
        )

        student = cursor.fetchone()

        if not student:
            return jsonify({
                "error": "Student not found"
            }), 404

        cursor.execute(
            """
            DELETE FROM students
            WHERE id = ?
            """,
            (student_id,),
        )

        connection.commit()
        delete_image(student["image"])

        return jsonify({
            "message": "Student deleted successfully"
        })

    except sqlite3.Error as error:
        connection.rollback()

        return jsonify({
            "error": "Database error",
            "details": str(error)
        }), 500

    finally:
        connection.close()


if __name__ == "__main__":
    port = int(os.environ.get("PORT", 5000))

    app.run(
        host="0.0.0.0",
        port=port,
        debug=True
    )