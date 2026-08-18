const studentForm = document.getElementById("studentForm");
const studentIdInput = document.getElementById("studentId");
const formTitle = document.getElementById("formTitle");
const submitButton = document.getElementById("submitButton");
const cancelButton = document.getElementById("cancelButton");
const refreshButton = document.getElementById("refreshButton");
const studentTableBody = document.getElementById("studentTableBody");
const message = document.getElementById("message");
const apiStatus = document.getElementById("apiStatus");


document.addEventListener("DOMContentLoaded", () => {
    checkApiStatus();
    loadStudents();
});


async function checkApiStatus() {
    try {
        const response = await fetch("/api/health");

        if (!response.ok) {
            throw new Error("API is not available");
        }

        apiStatus.textContent = "API Online";
    } catch (error) {
        apiStatus.textContent = "API Offline";
    }
}


async function loadStudents() {
    studentTableBody.innerHTML = `
        <tr>
            <td colspan="7" class="empty-message">Loading students...</td>
        </tr>
    `;

    try {
        const response = await fetch("/students");
        const students = await response.json();

        if (!response.ok) {
            throw new Error(students.error || "Unable to load students");
        }

        displayStudents(students);
    } catch (error) {
        studentTableBody.innerHTML = `
            <tr>
                <td colspan="7" class="empty-message">
                    ${escapeHtml(error.message)}
                </td>
            </tr>
        `;
    }
}


function displayStudents(students) {
    if (students.length === 0) {
        studentTableBody.innerHTML = `
            <tr>
                <td colspan="7" class="empty-message">
                    No student records found.
                </td>
            </tr>
        `;
        return;
    }

    studentTableBody.innerHTML = students.map((student) => {
        const image = student.image_url
            ? `<img class="student-image" src="${student.image_url}" alt="Student image">`
            : "No image";

        return `
            <tr>
                <td>${image}</td>
                <td>${escapeHtml(student.name)}</td>
                <td>${escapeHtml(student.course)}</td>
                <td>${escapeHtml(student.email)}</td>
                <td>${escapeHtml(student.phone)}</td>
                <td>${student.age}</td>
                <td>
                    <div class="action-buttons">
                        <button class="edit-button" onclick="editStudent(${student.id})">
                            Edit
                        </button>
                        <button class="danger-button" onclick="deleteStudent(${student.id})">
                            Delete
                        </button>
                    </div>
                </td>
            </tr>
        `;
    }).join("");
}


studentForm.addEventListener("submit", async (event) => {
    event.preventDefault();

    const studentId = studentIdInput.value;
    const formData = new FormData(studentForm);

    if (!studentId && !formData.get("image").name) {
        showMessage("Please select a student image.", true);
        return;
    }

    const url = studentId
        ? `/students/${studentId}`
        : "/students";

    const method = studentId ? "PUT" : "POST";

    submitButton.disabled = true;
    submitButton.textContent = studentId ? "Updating..." : "Adding...";

    try {
        const response = await fetch(url, {
            method: method,
            body: formData
        });

        const result = await response.json();

        if (!response.ok) {
            throw new Error(result.error || "Request failed");
        }

        showMessage(result.message, false);
        resetForm();
        await loadStudents();
    } catch (error) {
        showMessage(error.message, true);
    } finally {
        submitButton.disabled = false;
        submitButton.textContent = studentId ? "Update Student" : "Add Student";
    }
});


async function editStudent(studentId) {
    try {
        const response = await fetch(`/students/${studentId}`);
        const student = await response.json();

        if (!response.ok) {
            throw new Error(student.error || "Unable to load student");
        }

        studentIdInput.value = student.id;
        document.getElementById("name").value = student.name;
        document.getElementById("course").value = student.course;
        document.getElementById("email").value = student.email;
        document.getElementById("phone").value = student.phone;
        document.getElementById("age").value = student.age;

        formTitle.textContent = "Update Student";
        submitButton.textContent = "Update Student";
        cancelButton.classList.remove("hidden");

        window.scrollTo({
            top: 0,
            behavior: "smooth"
        });
    } catch (error) {
        showMessage(error.message, true);
    }
}


async function deleteStudent(studentId) {
    const confirmed = confirm(
        "Are you sure you want to delete this student?"
    );

    if (!confirmed) {
        return;
    }

    try {
        const response = await fetch(`/students/${studentId}`, {
            method: "DELETE"
        });

        const result = await response.json();

        if (!response.ok) {
            throw new Error(result.error || "Unable to delete student");
        }

        showMessage(result.message, false);
        await loadStudents();
    } catch (error) {
        showMessage(error.message, true);
    }
}


cancelButton.addEventListener("click", () => {
    resetForm();
});


refreshButton.addEventListener("click", () => {
    loadStudents();
});


function resetForm() {
    studentForm.reset();
    studentIdInput.value = "";
    formTitle.textContent = "Add Student";
    submitButton.textContent = "Add Student";
    cancelButton.classList.add("hidden");
}


function showMessage(text, isError) {
    message.textContent = text;
    message.className = isError
        ? "error-message"
        : "success-message";

    setTimeout(() => {
        message.textContent = "";
        message.className = "";
    }, 4000);
}


function escapeHtml(value) {
    return String(value)
        .replaceAll("&", "&amp;")
        .replaceAll("<", "&lt;")
        .replaceAll(">", "&gt;")
        .replaceAll('"', "&quot;")
        .replaceAll("'", "&#039;");
}