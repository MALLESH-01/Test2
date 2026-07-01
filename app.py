import errno
import os
import sqlite3
import urllib.parse
import json
from http.server import BaseHTTPRequestHandler, HTTPServer

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DB_PATH = os.path.join(BASE_DIR, "employee_db.sqlite")


class ReusableHTTPServer(HTTPServer):
    allow_reuse_address = True


def ensure_database():
    """Create the SQLite database and seed sample data if needed."""
    os.makedirs(BASE_DIR, exist_ok=True)
    conn = sqlite3.connect(DB_PATH)
    with conn:
        conn.execute(
            """CREATE TABLE IF NOT EXISTS employees (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL,
                position TEXT,
                email TEXT,
                salary REAL
            )"""
        )
        cursor = conn.execute("SELECT COUNT(*) FROM employees")
        count = cursor.fetchone()[0]
        if count == 0:
            conn.execute(
                "INSERT INTO employees (name, position, email, salary) VALUES (?, ?, ?, ?)",
                ("JOHN", "Engineer", "john@example.com", 50000),
            )
            conn.execute(
                "INSERT INTO employees (name, position, email, salary) VALUES (?, ?, ?, ?)",
                ("JANE", "Manager", "jane@example.com", 60000),
            )
    conn.close()


class EmployeeManagementHandler(BaseHTTPRequestHandler):
    def do_GET(self):
        path = urllib.parse.unquote(self.path.split("?", 1)[0])

        if path == "/":
            self.serve_html()
            return

        if path == "/api/employees":
            self.get_all_employees()
            return

        self.send_error_response(404, "Not Found")

    def do_POST(self):
        path = self.path.split("?", 1)[0]

        if path == "/api/employees":
            self.add_employee()
            return

        self.send_error_response(404, "Not Found")

    def do_PUT(self):
        path = self.path.split("?", 1)[0]

        if path.startswith("/api/employees/"):
            emp_id = path.split("/")[-1]
            self.update_employee(emp_id)
            return

        self.send_error_response(404, "Not Found")

    def do_DELETE(self):
        path = self.path.split("?", 1)[0]

        if path.startswith("/api/employees/"):
            emp_id = path.split("/")[-1]
            self.delete_employee(emp_id)
            return

        self.send_error_response(404, "Not Found")

    def serve_html(self):
        html = """<!DOCTYPE html>
<html>
<head>
    <title>Employee Management System</title>
    <style>
        * { margin: 0; padding: 0; box-sizing: border-box; }
        body { font-family: Arial, sans-serif; background: #f5f5f5; padding: 20px; }
        .container { max-width: 1000px; margin: 0 auto; background: white; padding: 30px; border-radius: 8px; box-shadow: 0 2px 10px rgba(0,0,0,0.1); }
        h1 { color: #333; margin-bottom: 30px; }
        .form-section { background: #f9f9f9; padding: 20px; border-radius: 5px; margin-bottom: 30px; border-left: 4px solid #007bff; }
        .form-group { margin-bottom: 15px; }
        label { display: block; margin-bottom: 5px; color: #333; font-weight: bold; }
        input { width: 100%; padding: 10px; border: 1px solid #ddd; border-radius: 4px; font-size: 14px; }
        .form-row { display: grid; grid-template-columns: 1fr 1fr; gap: 15px; }
        button { padding: 10px 20px; background: #007bff; color: white; border: none; border-radius: 4px; cursor: pointer; font-size: 14px; }
        button:hover { background: #0056b3; }
        .delete-btn { background: #dc3545; }
        .delete-btn:hover { background: #c82333; }
        .edit-btn { background: #28a745; margin-right: 5px; }
        .edit-btn:hover { background: #218838; }
        table { width: 100%; border-collapse: collapse; }
        th { background: #007bff; color: white; padding: 12px; text-align: left; }
        td { padding: 12px; border-bottom: 1px solid #ddd; }
        tr:hover { background: #f9f9f9; }
        .actions { display: flex; gap: 5px; }
        .success { color: green; margin-top: 10px; }
        .error { color: red; margin-top: 10px; }
        .hidden { display: none; }
    </style>
</head>
<body>
    <div class="container">
        <h1>👥 Employee Management System</h1>

        <div class="form-section">
            <h2 style="margin-bottom: 20px;">Add New Employee</h2>
            <form id="addForm">
                <div class="form-row">
                    <div class="form-group">
                        <label for="name">Name</label>
                        <input type="text" id="name" placeholder="Full Name" required>
                    </div>
                    <div class="form-group">
                        <label for="position">Position</label>
                        <input type="text" id="position" placeholder="Job Position" required>
                    </div>
                </div>
                <div class="form-row">
                    <div class="form-group">
                        <label for="email">Email</label>
                        <input type="email" id="email" placeholder="Email Address" required>
                    </div>
                    <div class="form-group">
                        <label for="salary">Salary</label>
                        <input type="number" id="salary" placeholder="Annual Salary" required>
                    </div>
                </div>
                <button type="submit">Add Employee</button>
                <div id="message"></div>
            </form>
        </div>

        <h2 style="margin-bottom: 20px;">Employees</h2>
        <table id="employeeTable">
            <thead>
                <tr>
                    <th>ID</th>
                    <th>Name</th>
                    <th>Position</th>
                    <th>Email</th>
                    <th>Salary</th>
                    <th>Actions</th>
                </tr>
            </thead>
            <tbody id="tableBody">
            </tbody>
        </table>
    </div>

    <div id="editModal" class="hidden" style="position: fixed; top: 0; left: 0; width: 100%; height: 100%; background: rgba(0,0,0,0.5); display: flex; align-items: center; justify-content: center; z-index: 1000;">
        <div style="background: white; padding: 30px; border-radius: 8px; width: 90%; max-width: 500px;">
            <h2>Edit Employee</h2>
            <div class="form-group" style="margin-top: 15px;">
                <label>Name</label>
                <input type="text" id="editName">
            </div>
            <div class="form-group">
                <label>Position</label>
                <input type="text" id="editPosition">
            </div>
            <div class="form-group">
                <label>Email</label>
                <input type="email" id="editEmail">
            </div>
            <div class="form-group">
                <label>Salary</label>
                <input type="number" id="editSalary">
            </div>
            <div style="display: flex; gap: 10px; margin-top: 20px;">
                <button onclick="saveEdit()">Save</button>
                <button onclick="closeModal()" style="background: #6c757d;">Cancel</button>
            </div>
        </div>
    </div>

    <script>
        let editingId = null;

        async function loadEmployees() {
            try {
                const response = await fetch('/api/employees');
                const data = await response.json();
                const tbody = document.getElementById('tableBody');
                tbody.innerHTML = '';
                
                data.forEach(emp => {
                    const row = tbody.insertRow();
                    row.innerHTML = `
                        <td>${emp.id}</td>
                        <td>${emp.name}</td>
                        <td>${emp.position}</td>
                        <td>${emp.email}</td>
                        <td>$${emp.salary.toLocaleString()}</td>
                        <td>
                            <div class="actions">
                                <button class="edit-btn" onclick="openEditModal(${emp.id}, '${emp.name}', '${emp.position}', '${emp.email}', ${emp.salary})">Edit</button>
                                <button class="delete-btn" onclick="deleteEmployee(${emp.id})">Delete</button>
                            </div>
                        </td>
                    `;
                });
            } catch (error) {
                console.error('Error loading employees:', error);
            }
        }

        document.getElementById('addForm').addEventListener('submit', async (e) => {
            e.preventDefault();
            const employee = {
                name: document.getElementById('name').value,
                position: document.getElementById('position').value,
                email: document.getElementById('email').value,
                salary: parseFloat(document.getElementById('salary').value)
            };

            try {
                const response = await fetch('/api/employees', {
                    method: 'POST',
                    headers: { 'Content-Type': 'application/json' },
                    body: JSON.stringify(employee)
                });
                
                if (response.ok) {
                    document.getElementById('addForm').reset();
                    document.getElementById('message').innerHTML = '<p class="success">Employee added successfully!</p>';
                    setTimeout(() => document.getElementById('message').innerHTML = '', 3000);
                    loadEmployees();
                }
            } catch (error) {
                console.error('Error:', error);
            }
        });

        function openEditModal(id, name, position, email, salary) {
            editingId = id;
            document.getElementById('editName').value = name;
            document.getElementById('editPosition').value = position;
            document.getElementById('editEmail').value = email;
            document.getElementById('editSalary').value = salary;
            document.getElementById('editModal').style.display = 'flex';
        }

        function closeModal() {
            document.getElementById('editModal').style.display = 'none';
        }

        async function saveEdit() {
            const employee = {
                name: document.getElementById('editName').value,
                position: document.getElementById('editPosition').value,
                email: document.getElementById('editEmail').value,
                salary: parseFloat(document.getElementById('editSalary').value)
            };

            try {
                const response = await fetch(`/api/employees/${editingId}`, {
                    method: 'PUT',
                    headers: { 'Content-Type': 'application/json' },
                    body: JSON.stringify(employee)
                });
                
                if (response.ok) {
                    closeModal();
                    loadEmployees();
                }
            } catch (error) {
                console.error('Error:', error);
            }
        }

        async function deleteEmployee(id) {
            if (confirm('Are you sure you want to delete this employee?')) {
                try {
                    await fetch(`/api/employees/${id}`, { method: 'DELETE' });
                    loadEmployees();
                } catch (error) {
                    console.error('Error:', error);
                }
            }
        }

        loadEmployees();
    </script>
</body>
</html>"""
        self.send_response(200)
        self.send_header("Content-Type", "text/html; charset=utf-8")
        self.end_headers()
        self.wfile.write(html.encode("utf-8"))

    def get_all_employees(self):
        conn = sqlite3.connect(DB_PATH)
        cursor = conn.execute("SELECT id, name, position, email, salary FROM employees")
        employees = [{"id": row[0], "name": row[1], "position": row[2], "email": row[3], "salary": row[4]} for row in cursor.fetchall()]
        conn.close()
        self.send_json_response(employees)

    def add_employee(self):
        content_length = int(self.headers.get("Content-Length", 0))
        body = self.rfile.read(content_length)
        try:
            data = json.loads(body.decode("utf-8"))
            conn = sqlite3.connect(DB_PATH)
            conn.execute("INSERT INTO employees (name, position, email, salary) VALUES (?, ?, ?, ?)",
                        (data["name"], data["position"], data["email"], data["salary"]))
            conn.commit()
            conn.close()
            self.send_json_response({"message": "Employee added"}, 201)
        except Exception as e:
            self.send_error_response(400, str(e))

    def update_employee(self, emp_id):
        content_length = int(self.headers.get("Content-Length", 0))
        body = self.rfile.read(content_length)
        try:
            data = json.loads(body.decode("utf-8"))
            conn = sqlite3.connect(DB_PATH)
            conn.execute("UPDATE employees SET name=?, position=?, email=?, salary=? WHERE id=?",
                        (data["name"], data["position"], data["email"], data["salary"], emp_id))
            conn.commit()
            conn.close()
            self.send_json_response({"message": "Employee updated"})
        except Exception as e:
            self.send_error_response(400, str(e))

    def delete_employee(self, emp_id):
        try:
            conn = sqlite3.connect(DB_PATH)
            conn.execute("DELETE FROM employees WHERE id=?", (emp_id,))
            conn.commit()
            conn.close()
            self.send_json_response({"message": "Employee deleted"})
        except Exception as e:
            self.send_error_response(400, str(e))

    def send_json_response(self, data, status=200):
        encoded = json.dumps(data).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(encoded)))
        self.end_headers()
        self.wfile.write(encoded)

    def send_error_response(self, status, message):
        self.send_json_response({"error": message}, status)

    def log_message(self, format, *args):
        return


def run_server(port=5000, max_attempts=10):
    ensure_database()
    for offset in range(max_attempts):
        try:
            current_port = port + offset
            server = ReusableHTTPServer(("0.0.0.0", current_port), EmployeeManagementHandler)
            print(f"🚀 Employee Management System running on http://localhost:{current_port}", flush=True)
            server.serve_forever()
            return
        except OSError as exc:
            if exc.errno == errno.EADDRINUSE:
                print(f"Port {current_port} busy, trying {current_port + 1}...", flush=True)
                continue
            raise
    raise OSError(f"Unable to bind to ports {port}-{port + max_attempts - 1}")


if __name__ == "__main__":
    import sys
    default_port = int(os.environ.get("PORT", "5000"))
    if len(sys.argv) > 1:
        try:
            default_port = int(sys.argv[1])
        except ValueError:
            raise ValueError("Port must be a number")
    run_server(port=default_port)
