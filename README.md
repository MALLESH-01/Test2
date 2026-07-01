# Simple Employee Management System

A lightweight web-based employee management system built with Python's built-in HTTP server and SQLite database.

## Features

- 👥 **View Employees** - Display all employees in a table
- ➕ **Add Employees** - Add new employees with name, position, email, and salary
- ✏️ **Edit Employees** - Update employee information
- 🗑️ **Delete Employees** - Remove employees from the system
- 📱 **Responsive Web Interface** - Clean, modern UI built with HTML/CSS/JavaScript

## Requirements

- Python 3.6+
- No external dependencies (uses only Python standard library)

## Installation

1. Clone or download the project
2. No additional dependencies needed - everything is built-in!

## Running the Application

```bash
python3 app.py
```

The application will start on `http://localhost:5000` (or the next available port if 5000 is in use).

### Using a Custom Port

```bash
python3 app.py 8080
```

## Database

The application uses SQLite (`employee_db.sqlite`) which is automatically created on first run with sample data:
- JOHN - Engineer
- JANE - Manager

## API Endpoints

- `GET /` - Serves the web interface
- `GET /api/employees` - Get all employees (JSON)
- `POST /api/employees` - Add new employee
- `PUT /api/employees/<id>` - Update employee
- `DELETE /api/employees/<id>` - Delete employee

## Usage

1. Open your browser and navigate to `http://localhost:5000`
2. Fill in the employee details in the form
3. Click "Add Employee" to add to the database
4. Edit or delete employees using the action buttons in the table

- Copy app.py or download it from source repository
- Configure database credentials and parameters 

## 5. Start Web Server

Start web server

    FLASK_APP=app.py flask run --host=0.0.0.0
    
## 6. Test

Open a browser and go to URL

    http://<IP>:5000                            => Welcome
    http://<IP>:5000/how%20are%20you            => I am good, how about you?
    http://<IP>:5000/read%20from%20database     => JOHN
