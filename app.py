from flask import Flask, request, jsonify, send_from_directory
import sqlite3
import os
from werkzeug.utils import secure_filename

app = Flask(__name__)

UPLOAD_FOLDER = 'uploads'
app.config['UPLOAD_FOLDER'] = UPLOAD_FOLDER

# Create upload folder if not exists
if not os.path.exists(UPLOAD_FOLDER):
    os.makedirs(UPLOAD_FOLDER)

def get_db():
    connection = sqlite3.connect('database.db')
    return connection

@app.route('/uploads/<filename>')
def uploaded_file(filename):
    return send_from_directory(app.config['UPLOAD_FOLDER'], filename)

@app.route('/')
def home():
    return "Welcome to the Student Management System API"

@app.route('/students', methods=['POST'])
def add_student():

    name = request.form.get('name')
    course = request.form.get('course')
    email = request.form.get('email')
    phone = request.form.get('phone')
    age = request.form.get('age')

    image = request.files.get('image')

    if not name or not course or not email or not phone or not age or not image:
        return jsonify({"error": "Missing required fields"}), 400

    filename = None

    if image and image.filename != "":
        filename = secure_filename(image.filename)
        image.save(os.path.join(app.config['UPLOAD_FOLDER'], filename))

    connection = get_db()
    cursor = connection.cursor()

    cursor.execute(
        "INSERT INTO students (name, course, email, phone, age, image) VALUES (?, ?, ?, ?, ?,?)",
        (name, email, course,age, phone, filename)
    )

    connection.commit()
    connection.close()

    return jsonify({"message": "student added successfully"})


@app.route('/students', methods=['GET'])
def get_students():

    connection = get_db()
    cursor = connection.cursor()

    cursor.execute("SELECT * FROM students")
    students = cursor.fetchall()

    connection.close()

    students_list = []

    for row in students:
        student = {
            "id": row[0],
            "name": row[1],
            "course": row[2],
            "email": row[3],
            'phone':row[4],
            "age": row[5],
            "image": row[6],
            "image_url": f"/uploads/{row[6]}" if row[6] else None
        }
        students_list.append(student)

    return jsonify(students_list)

@app.route('/students/<int:student_id>', methods=['GET'])
def get_student(student_id):

    connection = get_db()
    cursor = connection.cursor()

    cursor.execute("SELECT * FROM students WHERE id = ?", (student_id,))
    student = cursor.fetchone()

    connection.close()

    if student:
        return jsonify({
            "id": student[0],
            "name": student[1],
            "course": student[2],
            "email": student[3],
            'phone':student[4],
            "age": student[5],
            "image": student[6],
            "image_url": f"/uploads/{student[6]}" if student[6] else None
        })

    return jsonify({"error": "student not found"}), 404


@app.route('/students/<int:student_id>', methods=['PUT'])
def update_student(student_id):

    name = request.form.get('name')
    email = request.form.get('email')
    course = request.form.get('course')
    phone = request.form.get('phone')
    age = request.form.get('age')

    image = request.files.get('image')

    image_filename = None

    if image and image.filename != "":
        filename = secure_filename(image.filename)
        image.save(os.path.join(app.config['UPLOAD_FOLDER'], filename))
        image_filename = filename

    connection = get_db()
    cursor = connection.cursor()

    update_fields = []
    values = []

    if name:
        update_fields.append("name = ?")
        values.append(name)

    if email:
        update_fields.append("email = ?")
        values.append(email)

    if course:
        update_fields.append("course = ?")
        values.append(course)

    if age:
        update_fields.append(" age= ?")
        values.append(age)

    if phone:
        update_fields.append("phone = ?")
        values.append(phone)

    if image_filename:
        update_fields.append("image = ?")
        values.append(image_filename)

    if not update_fields:
        return jsonify({"error": "No data provided"}), 400

    query = f"UPDATE students SET {', '.join(update_fields)} WHERE id = ?"
    values.append(student_id)

    cursor.execute(query, values)

    connection.commit()
    connection.close()

    if cursor.rowcount > 0:
        return jsonify({"message": "student updated successfully"})

    return jsonify({"error": "student not found"}), 404

@app.route('/students/<int:student_id>', methods=['DELETE'])
def delete_student(student_id):

    connection = get_db()
    cursor = connection.cursor()

    cursor.execute("SELECT image FROM students WHERE id = ?", (student_id,))
    student = cursor.fetchone()

    if student and student[0]:
        image_path = os.path.join(app.config['UPLOAD_FOLDER'], student[0])
        if os.path.exists(image_path):
            os.remove(image_path)

    cursor.execute("DELETE FROM students WHERE id = ?", (student_id,))

    connection.commit()
    connection.close()

    if cursor.rowcount > 0:
        return jsonify({"message": "student deleted successfully"})

    return jsonify({"error": "student not found"}), 404


if __name__ == '__main__':
    app.run(debug=True)