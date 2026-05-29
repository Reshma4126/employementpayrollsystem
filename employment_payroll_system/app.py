# ============================================================
# app.py — Main Flask Application
# DBMS Mini Project: Employment Payroll System
# ============================================================
# CORE CONCEPT: MySQL Database Connectivity using Flask
#
# This file demonstrates:
#   1. Connecting Flask to MySQL using flask_mysqldb
#   2. CRUD Operations (Create, Read, Update, Delete)
#   3. Parameterized SQL queries (prevents SQL injection)
#   4. Cursor usage for executing queries
#   5. commit() for data persistence
#   6. Session management for login system
#   7. Database error handling
# ============================================================

from flask import (Flask, render_template, request,
                   redirect, url_for, session, flash, jsonify)
from flask_mysqldb import MySQL
import MySQLdb.cursors
from config import Config
from datetime import date
import re

# ============================================================
# STEP 1: Initialize Flask Application
# ============================================================
app = Flask(__name__)
app.config.from_object(Config)  # Load settings from config.py

# ============================================================
# STEP 2: Initialize MySQL Connection
# ============================================================
# flask_mysqldb creates a MySQL connection using the credentials
# defined in config.py. The 'mysql' object manages the connection.
# ============================================================
mysql = MySQL(app)

# ============================================================
# DATABASE CONNECTIVITY HELPER
# ============================================================
def get_cursor():
    """
    Returns a MySQL DictCursor.
    DictCursor returns rows as Python dictionaries
    (column_name: value) instead of plain tuples.

    Usage:
        cursor = get_cursor()
        cursor.execute("SELECT * FROM employees")
        rows = cursor.fetchall()
    """
    return mysql.connection.cursor(MySQLdb.cursors.DictCursor)


# ============================================================
# AUTHENTICATION ROUTES
# ============================================================

@app.route('/')
def index():
    """Redirect root URL to login page."""
    return redirect(url_for('login'))


@app.route('/login', methods=['GET', 'POST'])
def login():
    """
    LOGIN - Demonstrates SELECT query with WHERE clause.

    DATABASE OPERATION:
        SELECT * FROM admin WHERE username = %s AND password = %s
        Uses parameterized query to prevent SQL injection.
    """
    if 'logged_in' in session:
        return redirect(url_for('dashboard'))

    if request.method == 'POST':
        username = request.form['username']
        password = request.form['password']

        # -------------------------------------------------------
        # DATABASE CONNECTIVITY: Open cursor → Execute query
        # -------------------------------------------------------
        cursor = get_cursor()

        # Parameterized query: %s placeholders prevent SQL injection
        # The tuple (username, password) maps to the %s placeholders
        cursor.execute(
            'SELECT * FROM admin WHERE username = %s AND password = %s',
            (username, password)
        )

        # fetchone() retrieves a single matching row as a dict
        admin = cursor.fetchone()
        cursor.close()  # Always close cursor after use
        # -------------------------------------------------------

        if admin:
            # Store login state in session
            session['logged_in'] = True
            session['username']  = username
            flash('Login successful! Welcome, ' + username, 'success')
            return redirect(url_for('dashboard'))
        else:
            flash('Invalid credentials. Please try again.', 'error')

    return render_template('login.html')


@app.route('/logout')
def logout():
    """Clear session and redirect to login."""
    session.clear()
    flash('Logged out successfully.', 'info')
    return redirect(url_for('login'))


# ============================================================
# DASHBOARD
# ============================================================

@app.route('/dashboard')
def dashboard():
    """
    DASHBOARD - Multiple SELECT queries to show statistics.

    DATABASE OPERATIONS:
        COUNT(*) queries to get totals from multiple tables.
    """
    if 'logged_in' not in session:
        return redirect(url_for('login'))

    cursor = get_cursor()

    # Count total employees
    cursor.execute('SELECT COUNT(*) as total FROM employees')
    total_employees = cursor.fetchone()['total']

    # Count active employees
    cursor.execute("SELECT COUNT(*) as active FROM employees WHERE status='Active'")
    active_employees = cursor.fetchone()['active']

    # Count total departments
    cursor.execute('SELECT COUNT(*) as total FROM departments')
    total_departments = cursor.fetchone()['total']

    # Total payroll paid this month
    cursor.execute("""
        SELECT COALESCE(SUM(net_salary), 0) as total_payroll
        FROM payroll
        WHERE pay_month = 'May 2025'
    """)
    total_payroll = cursor.fetchone()['total_payroll']

    # Recent employees (last 5 added)
    cursor.execute("""
        SELECT e.emp_id, e.emp_name, e.designation, d.dept_name,
               e.status, e.date_of_joining
        FROM employees e
        JOIN departments d ON e.dept_id = d.dept_id
        ORDER BY e.created_at DESC
        LIMIT 5
    """)
    recent_employees = cursor.fetchall()

    # Recent payroll (last 5 records)
    cursor.execute("""
        SELECT p.payroll_id, e.emp_name, p.net_salary, p.pay_month
        FROM payroll p
        JOIN employees e ON p.emp_id = e.emp_id
        ORDER BY p.created_at DESC
        LIMIT 5
    """)
    recent_payroll = cursor.fetchall()

    cursor.close()

    return render_template('dashboard.html',
        total_employees=total_employees,
        active_employees=active_employees,
        total_departments=total_departments,
        total_payroll=total_payroll,
        recent_employees=recent_employees,
        recent_payroll=recent_payroll
    )


# ============================================================
# EMPLOYEE MANAGEMENT — CRUD OPERATIONS
# ============================================================

# ---- REDIRECT: Alias for /employees ----
@app.route('/add_employee')
def add_employee_redirect():
    """Redirect /add_employee to /employees/add for consistency."""
    return redirect(url_for('add_employee'))


# ---- READ: View All Employees ----
@app.route('/employees')
def view_employees():
    """
    READ Operation - SELECT with JOIN.

    DATABASE OPERATION:
        SELECT employees joined with departments.
        Demonstrates: JOIN, ORDER BY, WHERE filter.
    """
    if 'logged_in' not in session:
        return redirect(url_for('login'))

    cursor = get_cursor()

    # JOIN query: fetches employee data with department name
    cursor.execute("""
        SELECT e.emp_id, e.emp_name, e.email, e.phone,
               e.designation, d.dept_name, e.date_of_joining, e.status
        FROM employees e
        INNER JOIN departments d ON e.dept_id = d.dept_id
        ORDER BY e.emp_id DESC
    """)
    employees = cursor.fetchall()   # fetchall() returns list of dicts
    cursor.close()

    return render_template('employees.html', employees=employees)


# ---- CREATE: Add New Employee ----
@app.route('/employees/add', methods=['GET', 'POST'])
def add_employee():
    """
    CREATE Operation - INSERT INTO employees.

    DATABASE OPERATION:
        INSERT INTO employees (columns) VALUES (%s, %s, ...)
        Uses parameterized query.
        commit() saves the transaction to the database.
    """
    if 'logged_in' not in session:
        return redirect(url_for('login'))

    cursor = get_cursor()
    cursor.execute('SELECT dept_id, dept_name FROM departments ORDER BY dept_name')
    departments = cursor.fetchall()

    if request.method == 'POST':
        # Collect form data
        emp_name        = request.form['emp_name'].strip()
        email           = request.form['email'].strip()
        phone           = request.form['phone'].strip()
        designation     = request.form['designation'].strip()
        dept_id         = request.form['dept_id']
        date_of_joining = request.form['date_of_joining']
        status          = request.form.get('status', 'Active')

        # Basic validation
        if not emp_name or not email or not designation or not dept_id:
            flash('All required fields must be filled.', 'error')
            cursor.close()
            return render_template('add_employee.html', departments=departments)

        try:
            # ---------------------------------------------------
            # DATABASE CONNECTIVITY: INSERT Operation
            # ---------------------------------------------------
            # %s placeholders are safely replaced by the tuple values
            # This prevents SQL injection attacks
            cursor.execute("""
                INSERT INTO employees
                    (emp_name, email, phone, designation, dept_id, date_of_joining, status)
                VALUES
                    (%s, %s, %s, %s, %s, %s, %s)
            """, (emp_name, email, phone, designation, dept_id, date_of_joining, status))

            # commit() is CRUCIAL: saves the INSERT to the database
            # Without commit(), the data is only in memory, not persisted.
            mysql.connection.commit()
            # ---------------------------------------------------

            flash(f'Employee "{emp_name}" added successfully!', 'success')
            return redirect(url_for('view_employees'))

        except Exception as e:
            # Rollback on error to maintain data integrity
            mysql.connection.rollback()
            if 'Duplicate entry' in str(e):
                flash('Email already exists. Please use a different email.', 'error')
            else:
                flash(f'Database error: {str(e)}', 'error')
        finally:
            cursor.close()

    cursor.close()
    return render_template('add_employee.html', departments=departments)


# ---- UPDATE: Edit Employee ----
@app.route('/employees/edit/<int:emp_id>', methods=['GET', 'POST'])
def edit_employee(emp_id):
    """
    UPDATE Operation - UPDATE employees SET ... WHERE emp_id = %s

    DATABASE OPERATIONS:
        GET:  SELECT employee by ID (read current values)
        POST: UPDATE employee fields with new form values
    """
    if 'logged_in' not in session:
        return redirect(url_for('login'))

    cursor = get_cursor()

    if request.method == 'POST':
        emp_name        = request.form['emp_name'].strip()
        email           = request.form['email'].strip()
        phone           = request.form['phone'].strip()
        designation     = request.form['designation'].strip()
        dept_id         = request.form['dept_id']
        date_of_joining = request.form['date_of_joining']
        status          = request.form['status']

        try:
            # ---------------------------------------------------
            # DATABASE CONNECTIVITY: UPDATE Operation
            # ---------------------------------------------------
            cursor.execute("""
                UPDATE employees
                SET emp_name        = %s,
                    email           = %s,
                    phone           = %s,
                    designation     = %s,
                    dept_id         = %s,
                    date_of_joining = %s,
                    status          = %s
                WHERE emp_id = %s
            """, (emp_name, email, phone, designation,
                  dept_id, date_of_joining, status, emp_id))

            mysql.connection.commit()  # Persist the update
            # ---------------------------------------------------

            flash(f'Employee updated successfully!', 'success')
            return redirect(url_for('view_employees'))

        except Exception as e:
            mysql.connection.rollback()
            flash(f'Database error: {str(e)}', 'error')
        finally:
            cursor.close()
            return redirect(url_for('view_employees'))

    # GET: Fetch current employee data to pre-fill the form
    cursor.execute("""
        SELECT * FROM employees WHERE emp_id = %s
    """, (emp_id,))
    employee = cursor.fetchone()

    cursor.execute('SELECT dept_id, dept_name FROM departments ORDER BY dept_name')
    departments = cursor.fetchall()
    cursor.close()

    if not employee:
        flash('Employee not found.', 'error')
        return redirect(url_for('view_employees'))

    return render_template('edit_employee.html',
                           employee=employee, departments=departments)


# ---- DELETE: Remove Employee ----
@app.route('/employees/delete/<int:emp_id>', methods=['POST'])
def delete_employee(emp_id):
    """
    DELETE Operation - DELETE FROM employees WHERE emp_id = %s

    DATABASE OPERATION:
        Removes employee record permanently.
        Foreign key constraint (ON DELETE CASCADE) also removes
        related payroll records automatically.
    """
    if 'logged_in' not in session:
        return redirect(url_for('login'))

    cursor = get_cursor()
    try:
        # ---------------------------------------------------
        # DATABASE CONNECTIVITY: DELETE Operation
        # ---------------------------------------------------
        cursor.execute(
            'DELETE FROM employees WHERE emp_id = %s', (emp_id,)
        )
        mysql.connection.commit()  # Persist the deletion
        # ---------------------------------------------------
        flash('Employee deleted successfully.', 'success')
    except Exception as e:
        mysql.connection.rollback()
        flash(f'Cannot delete: {str(e)}', 'error')
    finally:
        cursor.close()

    return redirect(url_for('view_employees'))


# ---- READ: View Single Employee ----
@app.route('/employees/view/<int:emp_id>')
def view_employee(emp_id):
    """View detailed profile of a single employee."""
    if 'logged_in' not in session:
        return redirect(url_for('login'))

    cursor = get_cursor()
    cursor.execute("""
        SELECT e.*, d.dept_name
        FROM employees e
        JOIN departments d ON e.dept_id = d.dept_id
        WHERE e.emp_id = %s
    """, (emp_id,))
    employee = cursor.fetchone()

    # Fetch payroll history for this employee
    cursor.execute("""
        SELECT * FROM payroll
        WHERE emp_id = %s
        ORDER BY pay_date DESC
    """, (emp_id,))
    payroll_history = cursor.fetchall()
    cursor.close()

    if not employee:
        flash('Employee not found.', 'error')
        return redirect(url_for('view_employees'))

    return render_template('view_employee.html',
                           employee=employee,
                           payroll_history=payroll_history)


# ============================================================
# PAYROLL MANAGEMENT — CRUD OPERATIONS
# ============================================================

# ---- READ: View All Payroll Records ----
@app.route('/payroll')
def view_payroll():
    """
    READ Operation - SELECT payroll with JOIN.

    DATABASE OPERATION:
        JOIN payroll with employees and departments.
        Filter by month if provided.
    """
    if 'logged_in' not in session:
        return redirect(url_for('login'))

    filter_month = request.args.get('month', '')
    cursor = get_cursor()

    if filter_month:
        cursor.execute("""
            SELECT p.*, e.emp_name, d.dept_name
            FROM payroll p
            JOIN employees e ON p.emp_id = e.emp_id
            JOIN departments d ON e.dept_id = d.dept_id
            WHERE p.pay_month = %s
            ORDER BY p.payroll_id DESC
        """, (filter_month,))
    else:
        cursor.execute("""
            SELECT p.*, e.emp_name, d.dept_name
            FROM payroll p
            JOIN employees e ON p.emp_id = e.emp_id
            JOIN departments d ON e.dept_id = d.dept_id
            ORDER BY p.payroll_id DESC
        """)

    payroll_records = cursor.fetchall()

    # Get distinct months for filter dropdown
    cursor.execute("""
        SELECT DISTINCT pay_month, MAX(pay_date) AS latest_date FROM payroll GROUP BY pay_month ORDER BY latest_date DESC
    """)
    months = cursor.fetchall()
    cursor.close()

    return render_template('payroll.html',
                           payroll_records=payroll_records,
                           months=months,
                           filter_month=filter_month)


# ---- CREATE: Add Payroll Record ----
@app.route('/payroll/add', methods=['GET', 'POST'])
def add_payroll():
    """
    CREATE Operation - INSERT INTO payroll.

    DATABASE OPERATION:
        Inserts new payroll record.
        gross_salary and net_salary are computed by MySQL
        as GENERATED columns (virtual computation in DB).
    """
    if 'logged_in' not in session:
        return redirect(url_for('login'))

    cursor = get_cursor()
    cursor.execute("""
        SELECT emp_id, emp_name FROM employees
        WHERE status = 'Active' ORDER BY emp_name
    """)
    employees = cursor.fetchall()

    if request.method == 'POST':
        emp_id          = request.form['emp_id']
        basic_salary    = float(request.form['basic_salary'] or 0)
        hra             = float(request.form['hra'] or 0)
        da              = float(request.form['da'] or 0)
        ta              = float(request.form['ta'] or 0)
        pf_deduction    = float(request.form['pf_deduction'] or 0)
        tax_deduction   = float(request.form['tax_deduction'] or 0)
        other_deduction = float(request.form['other_deduction'] or 0)
        pay_month       = request.form['pay_month'].strip()
        pay_date        = request.form['pay_date']
        remarks         = request.form.get('remarks', '').strip()

        try:
            # ---------------------------------------------------
            # DATABASE CONNECTIVITY: INSERT payroll record
            # Note: gross_salary & net_salary are auto-computed
            #       by MySQL as GENERATED columns
            # ---------------------------------------------------
            cursor.execute("""
                INSERT INTO payroll
                    (emp_id, basic_salary, hra, da, ta,
                     pf_deduction, tax_deduction, other_deduction,
                     pay_month, pay_date, remarks)
                VALUES
                    (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
            """, (emp_id, basic_salary, hra, da, ta,
                  pf_deduction, tax_deduction, other_deduction,
                  pay_month, pay_date, remarks))

            mysql.connection.commit()
            # ---------------------------------------------------

            flash('Payroll record added successfully!', 'success')
            return redirect(url_for('view_payroll'))

        except Exception as e:
            mysql.connection.rollback()
            flash(f'Database error: {str(e)}', 'error')
        finally:
            cursor.close()

    cursor.close()
    return render_template('add_payroll.html', employees=employees)


# ---- READ: View Payroll Slip ----
@app.route('/payroll/slip/<int:payroll_id>')
def payroll_slip(payroll_id):
    """Generate a detailed payroll/salary slip."""
    if 'logged_in' not in session:
        return redirect(url_for('login'))

    cursor = get_cursor()
    cursor.execute("""
        SELECT p.*, e.emp_name, e.designation, e.email,
               d.dept_name
        FROM payroll p
        JOIN employees e ON p.emp_id = e.emp_id
        JOIN departments d ON e.dept_id = d.dept_id
        WHERE p.payroll_id = %s
    """, (payroll_id,))
    record = cursor.fetchone()
    cursor.close()

    if not record:
        flash('Payroll record not found.', 'error')
        return redirect(url_for('view_payroll'))

    return render_template('payroll_slip.html', record=record)


# ---- DELETE: Remove Payroll Record ----
@app.route('/payroll/delete/<int:payroll_id>', methods=['POST'])
def delete_payroll(payroll_id):
    """DELETE payroll record by ID."""
    if 'logged_in' not in session:
        return redirect(url_for('login'))

    cursor = get_cursor()
    try:
        cursor.execute(
            'DELETE FROM payroll WHERE payroll_id = %s', (payroll_id,)
        )
        mysql.connection.commit()
        flash('Payroll record deleted.', 'success')
    except Exception as e:
        mysql.connection.rollback()
        flash(f'Error: {str(e)}', 'error')
    finally:
        cursor.close()

    return redirect(url_for('view_payroll'))


# ============================================================
# REPORTS
# ============================================================

@app.route('/reports')
def reports():
    """
    Reports page demonstrating complex SQL queries:
    - GROUP BY, SUM, AVG, MAX
    - Multi-table JOINs
    - Aggregation functions
    """
    if 'logged_in' not in session:
        return redirect(url_for('login'))

    cursor = get_cursor()

    # Department-wise payroll summary
    cursor.execute("""
        SELECT d.dept_id, d.dept_name,
               COUNT(DISTINCT e.emp_id)      AS total_employees,
               COALESCE(SUM(p.net_salary), 0) AS total_payroll,
               COALESCE(AVG(p.net_salary), 0) AS avg_salary,
               COALESCE(MAX(p.net_salary), 0) AS max_salary
        FROM departments d
        LEFT JOIN employees e  ON d.dept_id  = e.dept_id
        LEFT JOIN payroll   p  ON e.emp_id   = p.emp_id
        GROUP BY d.dept_id, d.dept_name
        ORDER BY total_payroll DESC
    """)
    dept_report = cursor.fetchall()

    # Monthly payroll trend
    cursor.execute("""
        SELECT pay_month,
               MAX(pay_date)   AS pay_date,
               COUNT(*)        AS records,
               SUM(net_salary) AS total_net,
               SUM(gross_salary) AS total_gross
        FROM payroll
        GROUP BY pay_month
        ORDER BY pay_date DESC
        LIMIT 12
    """)
    monthly_report = cursor.fetchall()

    cursor.close()
    return render_template('reports.html',
                           dept_report=dept_report,
                           monthly_report=monthly_report)


# ============================================================
# API ENDPOINT: Get employee data for auto-fill (AJAX)
# ============================================================
@app.route('/api/employee/<int:emp_id>')
def api_get_employee(emp_id):
    """
    JSON API endpoint for AJAX auto-fill.
    Returns employee salary history for payroll form.
    """
    if 'logged_in' not in session:
        return jsonify({'error': 'Unauthorized'}), 401

    cursor = get_cursor()
    cursor.execute("""
        SELECT p.basic_salary, p.hra, p.da, p.ta,
               p.pf_deduction, p.tax_deduction
        FROM payroll p
        WHERE p.emp_id = %s
        ORDER BY p.pay_date DESC
        LIMIT 1
    """, (emp_id,))
    last_payroll = cursor.fetchone()
    cursor.close()

    return jsonify(last_payroll or {})


# ============================================================
# RUN THE FLASK SERVER
# ============================================================
if __name__ == '__main__':
    # debug=True: auto-reloads on code changes (development only)
    app.run(debug=True, host='0.0.0.0', port=5000)
