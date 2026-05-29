-- ============================================================
-- EMPLOYMENT PAYROLL SYSTEM - MySQL Database Schema
-- DBMS Mini Project
-- ============================================================
-- This SQL file demonstrates:
--   1. CREATE DATABASE
--   2. CREATE TABLE with relationships
--   3. Foreign Key constraints
--   4. INSERT sample records
--   5. Indexes for performance
-- ============================================================

-- Step 1: Create and select the database
CREATE DATABASE IF NOT EXISTS payroll_db;
USE payroll_db;

-- ============================================================
-- TABLE 1: admin
-- Stores administrator login credentials
-- Demonstrates: User authentication table
-- ============================================================
CREATE TABLE IF NOT EXISTS admin (
    id          INT AUTO_INCREMENT PRIMARY KEY,
    username    VARCHAR(50)  NOT NULL UNIQUE,
    password    VARCHAR(255) NOT NULL,       -- In production: store hashed password
    created_at  DATETIME DEFAULT CURRENT_TIMESTAMP
);

-- ============================================================
-- TABLE 2: departments
-- Stores department information
-- ============================================================
CREATE TABLE IF NOT EXISTS departments (
    dept_id     INT AUTO_INCREMENT PRIMARY KEY,
    dept_name   VARCHAR(100) NOT NULL UNIQUE,
    dept_head   VARCHAR(100),
    created_at  DATETIME DEFAULT CURRENT_TIMESTAMP
);

-- ============================================================
-- TABLE 3: employees
-- Stores employee personal and job details
-- References: departments (FOREIGN KEY)
-- ============================================================
CREATE TABLE IF NOT EXISTS employees (
    emp_id          INT AUTO_INCREMENT PRIMARY KEY,
    emp_name        VARCHAR(100) NOT NULL,
    email           VARCHAR(100) NOT NULL UNIQUE,
    phone           VARCHAR(15),
    designation     VARCHAR(100) NOT NULL,
    dept_id         INT NOT NULL,
    date_of_joining DATE NOT NULL,
    status          ENUM('Active', 'Inactive') DEFAULT 'Active',
    created_at      DATETIME DEFAULT CURRENT_TIMESTAMP,

    -- FOREIGN KEY: Links employee to a department
    CONSTRAINT fk_employee_dept
        FOREIGN KEY (dept_id) REFERENCES departments(dept_id)
        ON DELETE RESTRICT
        ON UPDATE CASCADE
);

-- Index for faster employee search by department
CREATE INDEX idx_emp_dept ON employees(dept_id);
CREATE INDEX idx_emp_status ON employees(status);

-- ============================================================
-- TABLE 4: payroll
-- Stores salary and payroll details for each employee
-- References: employees (FOREIGN KEY)
-- ============================================================
CREATE TABLE IF NOT EXISTS payroll (
    payroll_id      INT AUTO_INCREMENT PRIMARY KEY,
    emp_id          INT NOT NULL,
    basic_salary    DECIMAL(10, 2) NOT NULL DEFAULT 0.00,
    hra             DECIMAL(10, 2) NOT NULL DEFAULT 0.00,   -- House Rent Allowance
    da              DECIMAL(10, 2) NOT NULL DEFAULT 0.00,   -- Dearness Allowance
    ta              DECIMAL(10, 2) NOT NULL DEFAULT 0.00,   -- Travel Allowance
    pf_deduction    DECIMAL(10, 2) NOT NULL DEFAULT 0.00,   -- Provident Fund
    tax_deduction   DECIMAL(10, 2) NOT NULL DEFAULT 0.00,   -- Income Tax
    other_deduction DECIMAL(10, 2) NOT NULL DEFAULT 0.00,
    gross_salary    DECIMAL(10, 2) GENERATED ALWAYS AS
                    (basic_salary + hra + da + ta) STORED,
    net_salary      DECIMAL(10, 2) GENERATED ALWAYS AS
                    (basic_salary + hra + da + ta - pf_deduction - tax_deduction - other_deduction) STORED,
    pay_month       VARCHAR(20) NOT NULL,                   -- e.g., "June 2025"
    pay_date        DATE NOT NULL,
    remarks         TEXT,
    created_at      DATETIME DEFAULT CURRENT_TIMESTAMP,

    -- FOREIGN KEY: Links payroll record to an employee
    CONSTRAINT fk_payroll_emp
        FOREIGN KEY (emp_id) REFERENCES employees(emp_id)
        ON DELETE CASCADE
        ON UPDATE CASCADE
);

-- Index for payroll queries by employee and month
CREATE INDEX idx_payroll_emp   ON payroll(emp_id);
CREATE INDEX idx_payroll_month ON payroll(pay_month);

-- ============================================================
-- INSERT SAMPLE DATA
-- ============================================================

-- Admin credentials (username: admin, password: admin123)
INSERT INTO admin (username, password) VALUES
('admin', 'admin123');

-- Sample Departments
INSERT INTO departments (dept_name, dept_head) VALUES
('Human Resources',    'Ramesh Kumar'),
('Information Technology', 'Priya Sharma'),
('Finance',            'Anil Mehta'),
('Operations',         'Sunita Rao'),
('Marketing',          'Vikram Singh');

-- Sample Employees
INSERT INTO employees (emp_name, email, phone, designation, dept_id, date_of_joining, status) VALUES
('Arjun Nair',        'arjun.nair@company.com',    '9876543210', 'Software Engineer',     2, '2022-03-15', 'Active'),
('Divya Menon',       'divya.menon@company.com',   '9876543211', 'HR Manager',            1, '2021-07-01', 'Active'),
('Karthik Rajan',     'karthik.rajan@company.com', '9876543212', 'Finance Analyst',       3, '2020-11-20', 'Active'),
('Sneha Pillai',      'sneha.pillai@company.com',  '9876543213', 'Operations Lead',       4, '2023-01-10', 'Active'),
('Rahul Verma',       'rahul.verma@company.com',   '9876543214', 'Senior Developer',      2, '2019-06-05', 'Active'),
('Anitha Krishnan',   'anitha.k@company.com',      '9876543215', 'Marketing Executive',   5, '2022-09-12', 'Active'),
('Mohammed Farhan',   'farhan@company.com',         '9876543216', 'Database Administrator',2, '2021-04-18', 'Active'),
('Lakshmi Devi',      'lakshmi.d@company.com',     '9876543217', 'Accountant',            3, '2020-08-30', 'Inactive');

-- Sample Payroll Records
INSERT INTO payroll (emp_id, basic_salary, hra, da, ta, pf_deduction, tax_deduction, other_deduction, pay_month, pay_date) VALUES
(1, 50000, 20000, 5000, 3000, 6000, 5000, 500,  'May 2025', '2025-05-31'),
(2, 60000, 24000, 6000, 3500, 7200, 7000, 600,  'May 2025', '2025-05-31'),
(3, 55000, 22000, 5500, 3000, 6600, 6000, 550,  'May 2025', '2025-05-31'),
(4, 45000, 18000, 4500, 2500, 5400, 4000, 450,  'May 2025', '2025-05-31'),
(5, 75000, 30000, 7500, 4000, 9000, 9500, 750,  'May 2025', '2025-05-31'),
(6, 40000, 16000, 4000, 2000, 4800, 3500, 400,  'May 2025', '2025-05-31'),
(7, 65000, 26000, 6500, 3500, 7800, 8000, 650,  'May 2025', '2025-05-31'),
(1, 50000, 20000, 5000, 3000, 6000, 5000, 500,  'April 2025','2025-04-30'),
(2, 60000, 24000, 6000, 3500, 7200, 7000, 600,  'April 2025','2025-04-30'),
(5, 75000, 30000, 7500, 4000, 9000, 9500, 750,  'April 2025','2025-04-30');

-- ============================================================
-- USEFUL VIEWS (optional, for viva demonstration)
-- ============================================================

-- View: Employee details with department name
CREATE OR REPLACE VIEW v_employee_details AS
SELECT
    e.emp_id,
    e.emp_name,
    e.email,
    e.phone,
    e.designation,
    d.dept_name,
    e.date_of_joining,
    e.status
FROM employees e
JOIN departments d ON e.dept_id = d.dept_id;

-- View: Payroll summary with employee name
CREATE OR REPLACE VIEW v_payroll_summary AS
SELECT
    p.payroll_id,
    e.emp_name,
    d.dept_name,
    p.basic_salary,
    p.gross_salary,
    p.net_salary,
    p.pay_month,
    p.pay_date
FROM payroll p
JOIN employees e ON p.emp_id = e.emp_id
JOIN departments d ON e.dept_id = d.dept_id;

-- ============================================================
-- VERIFICATION QUERIES (run these to verify setup)
-- ============================================================
-- SELECT * FROM admin;
-- SELECT * FROM departments;
-- SELECT * FROM employees;
-- SELECT * FROM payroll;
-- SELECT * FROM v_employee_details;
-- SELECT * FROM v_payroll_summary;
