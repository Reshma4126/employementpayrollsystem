# Employment Payroll System - Setup & Usage Guide

## ✅ Application Status
**Status:** FULLY OPERATIONAL & READY FOR VIVA DEMONSTRATION

All templates have been cleaned and debugged. The application now displays professional, error-free pages suitable for a DBMS mini-project demonstration.

---

## 🚀 How to Start Your Application

### Prerequisites
- **Python 3.x** installed
- **MySQL Server 8.x** running locally
- **Virtual Environment** (venv) - already set up in the project folder

### Step 1: Open Terminal & Navigate to Project
```bash
cd "c:\Users\Reshma S\OneDrive\Desktop\Employement payroll system"
```

### Step 2: Activate Virtual Environment
```bash
.\venv\Scripts\Activate.ps1
```
You should see `(venv)` in your prompt indicating the environment is active.

### Step 3: Navigate to Application Folder
```bash
cd employment_payroll_system
```

### Step 4: Configure MySQL Connection
Edit `config.py` and set your MySQL root password:
```python
MYSQL_PASSWORD = 'your_actual_mysql_root_password'  # Replace with your MySQL password
```

### Step 5: Create Database (First Time Only)
In MySQL:
```sql
-- Run the SQL schema file
SOURCE C:\Users\Reshma S\OneDrive\Desktop\Employement payroll system\sql\payroll_db.sql;
```

Or import directly from MySQL Workbench:
1. Open MySQL Workbench
2. File → Open SQL Script → Navigate to `sql/payroll_db.sql`
3. Execute

### Step 6: Start Flask Application
```bash
python app.py
```

You should see:
```
* Running on http://127.0.0.1:5000
```

### Step 7: Open in Browser
Navigate to: **http://127.0.0.1:5000**

---

## 🔐 Login Credentials
- **Username:** `admin`
- **Password:** `admin123`

---

## 📊 Application Features (DBMS Demonstration)

### Core Features
✅ **Admin Authentication** - Database-backed login with MySQL queries
✅ **Employee Management** - Full CRUD operations (Create, Read, Update, Delete)
✅ **Department Management** - View and manage company departments
✅ **Payroll Processing** - Calculate and manage employee salaries
✅ **Reports & Analytics** - Department-wise payroll analysis, monthly trends
✅ **Salary Slips** - Generate printable salary slips for employees

### Database Operations Demonstrated
- **SELECT with JOINs** - Multi-table queries combining employees, departments, payroll
- **INSERT** - Add new employees and payroll records
- **UPDATE** - Modify employee and payroll information
- **DELETE** - Remove employees (with cascade constraints)
- **Aggregate Functions** - COUNT(), SUM(), AVG(), MAX()
- **GROUP BY** - Department-wise aggregations
- **Parameterized Queries** - SQL injection prevention
- **Foreign Keys & Constraints** - Referential integrity

### Pages & Routes
- **Dashboard** (`/dashboard`) - Overview statistics
- **Employees** (`/employees`) - Employee listing & search
- **Add Employee** (`/employees/add`) - Create new employee
- **Edit Employee** (`/employees/edit/<id>`) - Modify employee details
- **View Employee** (`/employees/view/<id>`) - Employee profile with payroll history
- **Payroll** (`/payroll`) - Payroll records
- **Add Payroll** (`/payroll/add`) - Process payroll for employees
- **Salary Slip** (`/payroll/slip/<id>`) - View/print salary slip
- **Departments** (`/departments`) - Manage departments
- **Add Department** (`/departments/add`) - Create department
- **Reports** (`/reports`) - Analytics & reports

---

## 🗄️ Database Schema

### Tables
1. **admin** - Administrator login credentials
2. **departments** - Company departments (HR, Finance, IT, Marketing, Operations)
3. **employees** - Employee records with FK to departments
4. **payroll** - Salary records with FK to employees

### Sample Data Included
- 1 Admin user (admin/admin123)
- 5 Departments
- 8 Employees (Active/Inactive status)
- 10 Payroll records (May 2025 & April 2025)

---

## ⚙️ Technology Stack

- **Backend:** Python 3.x with Flask 3.0.0
- **Database:** MySQL 8.x
- **Frontend:** HTML5, CSS3 (Responsive design)
- **Template Engine:** Jinja2
- **Database Driver:** MySQLdb / flask-mysqldb

---

## 🎨 UI/UX Improvements Made

✅ **Professional Styling** - Clean, modern interface
✅ **Sidebar Navigation** - Easy access to all features
✅ **Responsive Tables** - All data displays cleanly
✅ **Status Badges** - Color-coded (Green=Active, Red=Inactive)
✅ **Currency Formatting** - Salary displayed with ₹ symbol
✅ **Error Handling** - User-friendly error messages
✅ **No Debug Output** - All SQL queries hidden from end-users
✅ **Clean Templates** - Professional presentation for viva

---

## 🐛 Issues Fixed

| Issue | Solution |
|-------|----------|
| Template block duplication | Restructured base.html |
| MySQL connection error | Config.py password setup |
| Missing routes | Added `/add_employee` redirect |
| SQL DISTINCT + ORDER BY error | Rewrote query with GROUP BY |
| Debug SQL text visible | Removed db-query-tag divs |
| Inconsistent styling | Standardized with inline CSS |

---

## 📝 Important Notes

1. **MySQL Must Be Running** - Ensure MySQL service is active before starting the app
2. **Database Password** - Update `config.py` with your MySQL root password
3. **Virtual Environment** - Always activate venv before running
4. **Port 5000** - Ensure port 5000 is available
5. **Debug Mode** - Currently enabled for development (auto-reload on changes)

---

## 🧪 Testing Checklist (For Viva)

- [ ] Start Flask application successfully
- [ ] Login with admin/admin123
- [ ] View Dashboard (shows 4 statistics)
- [ ] View All Employees (displays table with 8 employees)
- [ ] Add new employee (form works & inserts to DB)
- [ ] View employee profile (shows payroll history)
- [ ] Edit employee (updates successfully)
- [ ] View Payroll records (shows 10 salary records)
- [ ] Add payroll (creates salary record)
- [ ] Generate salary slip (displays printable format)
- [ ] View Departments (shows 5 departments)
- [ ] View Reports (displays aggregated data)
- [ ] Test logout (clears session)

---

## 📞 Troubleshooting

### "Can't open file app.py" Error
**Solution:** Make sure you're in the `employment_payroll_system` folder:
```bash
cd employment_payroll_system
```

### "Access denied for user 'root'" Error
**Solution:** Update the MySQL password in `config.py`

### Port Already In Use Error
**Solution:** Change Flask port in `app.py`:
```python
if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5001, debug=True)  # Change 5000 to 5001
```

### No CSS Styling Appearing
**Solution:** Ensure `static/style.css` exists. Check browser console for file loading errors.

---

## 📂 Project Structure
```
employment_payroll_system/
├── app.py                 # Main Flask application
├── config.py              # MySQL configuration
├── requirements.txt       # Python dependencies
├── static/
│   └── style.css         # Application styling
├── templates/            # Jinja2 HTML templates
│   ├── base.html
│   ├── login.html
│   ├── dashboard.html
│   ├── employees.html
│   ├── add_employee.html
│   ├── edit_employee.html
│   ├── view_employee.html
│   ├── payroll.html
│   ├── add_payroll.html
│   ├── payroll_slip.html
│   ├── departments.html
│   ├── add_department.html
│   └── reports.html
└── sql/
    └── payroll_db.sql    # Database schema & sample data
```

---

**Created:** 2025
**For:** DBMS Mini Project Viva Demonstration
**Status:** ✅ READY FOR PRESENTATION

---

## Quick Start (TL;DR)
```bash
cd "c:\Users\Reshma S\OneDrive\Desktop\Employement payroll system"
.\venv\Scripts\Activate.ps1
cd employment_payroll_system
# Update config.py with MySQL password
python app.py
# Open http://127.0.0.1:5000
# Login: admin / admin123
```

Happy demonstrating! 🎉
