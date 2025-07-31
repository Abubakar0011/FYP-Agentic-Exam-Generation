-- SQLite-compatible initialization script for Agentic Exam System
-- Basic tables for Day 1-2 foundation testing

-- Drop tables if they exist (for clean initialization)
DROP TABLE IF EXISTS exam_results;
DROP TABLE IF EXISTS exam_sessions;
DROP TABLE IF EXISTS question_metadata;
DROP TABLE IF EXISTS question_categories;
DROP TABLE IF EXISTS subjects;
DROP TABLE IF EXISTS users;
DROP TABLE IF EXISTS departments;
DROP TABLE IF EXISTS institutions;
DROP TABLE IF EXISTS system_settings;

-- Institutions table
CREATE TABLE institutions (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name VARCHAR(255) NOT NULL,
    code VARCHAR(50) UNIQUE NOT NULL,
    address TEXT,
    contact_info TEXT,
    established_date DATE,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Departments table
CREATE TABLE departments (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name VARCHAR(255) NOT NULL,
    code VARCHAR(50) NOT NULL,
    description TEXT,
    institution_id INTEGER NOT NULL,
    head_of_department INTEGER,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (institution_id) REFERENCES institutions(id) ON DELETE CASCADE,
    UNIQUE (institution_id, code)
);

-- Users table
CREATE TABLE users (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    username VARCHAR(255) UNIQUE NOT NULL,
    email VARCHAR(255) UNIQUE NOT NULL,
    password_hash VARCHAR(255) NOT NULL,
    first_name VARCHAR(255) NOT NULL,
    last_name VARCHAR(255) NOT NULL,
    role VARCHAR(50) NOT NULL CHECK (role IN ('admin', 'teacher', 'student', 'department_head')),
    employee_id VARCHAR(50),
    student_id VARCHAR(50),
    department_id INTEGER,
    is_active BOOLEAN DEFAULT 1,
    last_login TIMESTAMP,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (department_id) REFERENCES departments(id) ON DELETE SET NULL
);

-- Subjects table
CREATE TABLE subjects (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name VARCHAR(255) NOT NULL,
    code VARCHAR(50) NOT NULL,
    description TEXT,
    credit_hours INTEGER DEFAULT 3,
    department_id INTEGER NOT NULL,
    created_by INTEGER NOT NULL,
    is_active BOOLEAN DEFAULT 1,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (department_id) REFERENCES departments(id) ON DELETE CASCADE,
    FOREIGN KEY (created_by) REFERENCES users(id) ON DELETE RESTRICT,
    UNIQUE (department_id, code)
);

-- Question Categories table
CREATE TABLE question_categories (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name VARCHAR(255) NOT NULL,
    description TEXT,
    subject_id INTEGER NOT NULL,
    parent_category_id INTEGER,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (subject_id) REFERENCES subjects(id) ON DELETE CASCADE,
    FOREIGN KEY (parent_category_id) REFERENCES question_categories(id) ON DELETE SET NULL,
    UNIQUE (subject_id, name)
);

-- System Settings table
CREATE TABLE system_settings (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    key VARCHAR(255) UNIQUE NOT NULL,
    value TEXT,
    description TEXT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Insert basic institution data
INSERT INTO institutions (name, code, address, established_date) VALUES 
('University of Peshawar', 'UOP', 'University Road, Peshawar, KPK, Pakistan', '1950-10-01');

-- Insert basic department data
INSERT INTO departments (name, code, institution_id) VALUES
('Computer Science', 'CS', 1),
('Information Technology', 'IT', 1),
('Software Engineering', 'SE', 1),
('Data Science', 'DS', 1),
('Cybersecurity', 'CYB', 1),
('Mathematics', 'MATH', 1);

-- Insert basic system settings
INSERT INTO system_settings (key, value, description) VALUES
('system_name', 'Agentic Exam System', 'Name of the examination system'),
('version', '1.0.0', 'Current system version'),
('max_question_difficulty', '10', 'Maximum difficulty level for questions'),
('default_exam_duration', '180', 'Default exam duration in minutes'),
('enable_ai_generation', 'true', 'Enable AI-powered question generation'),
('enable_adaptive_testing', 'true', 'Enable adaptive testing features');

-- Add admin user
INSERT INTO users (username, email, password_hash, first_name, last_name, role, employee_id, department_id) VALUES
('admin', 'admin@uop.edu.pk', 'hashed_password_here', 'System', 'Administrator', 'admin', 'EMP001', 1);
