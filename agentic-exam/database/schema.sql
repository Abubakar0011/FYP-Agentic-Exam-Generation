-- Agentic Exam System Database Schema
-- Initial schema for university exam management system
-- Version: 1.0
-- Date: July 30, 2025

-- =====================================================
-- INSTITUTION & ORGANIZATIONAL STRUCTURE
-- =====================================================

-- Institution table (single institution for this implementation)
CREATE TABLE institutions (
    id SERIAL PRIMARY KEY,
    name VARCHAR(255) NOT NULL,
    code VARCHAR(50) UNIQUE NOT NULL,
    address TEXT,
    email VARCHAR(255),
    phone VARCHAR(50),
    website VARCHAR(255),
    logo_url VARCHAR(500),
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Departments within the institution
CREATE TABLE departments (
    id SERIAL PRIMARY KEY,
    name VARCHAR(255) NOT NULL,
    code VARCHAR(50) NOT NULL,
    description TEXT,
    institution_id INTEGER REFERENCES institutions(id) ON DELETE CASCADE,
    head_of_department INTEGER, -- Will reference users.id (added later)
    is_active BOOLEAN DEFAULT TRUE,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    UNIQUE(institution_id, code)
);

-- =====================================================
-- USER MANAGEMENT & AUTHENTICATION
-- =====================================================

-- User roles enum
CREATE TYPE user_role AS ENUM ('admin', 'teacher', 'student', 'department_head');

-- Users table (teachers, students, admins)
CREATE TABLE users (
    id SERIAL PRIMARY KEY,
    email VARCHAR(255) UNIQUE NOT NULL,
    password_hash VARCHAR(255) NOT NULL,
    first_name VARCHAR(100) NOT NULL,
    last_name VARCHAR(100) NOT NULL,
    role user_role NOT NULL,
    department_id INTEGER REFERENCES departments(id) ON DELETE SET NULL,
    employee_id VARCHAR(50), -- For teachers/staff
    student_id VARCHAR(50),  -- For students
    profile_picture_url VARCHAR(500),
    phone VARCHAR(50),
    address TEXT,
    date_of_birth DATE,
    is_active BOOLEAN DEFAULT TRUE,
    email_verified BOOLEAN DEFAULT FALSE,
    last_login TIMESTAMP,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    CONSTRAINT unique_employee_id UNIQUE(employee_id),
    CONSTRAINT unique_student_id UNIQUE(student_id)
);

-- User sessions for JWT token management
CREATE TABLE user_sessions (
    id SERIAL PRIMARY KEY,
    user_id INTEGER REFERENCES users(id) ON DELETE CASCADE,
    token_hash VARCHAR(255) NOT NULL,
    device_info TEXT,
    ip_address INET,
    expires_at TIMESTAMP NOT NULL,
    is_active BOOLEAN DEFAULT TRUE,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- =====================================================
-- ACADEMIC STRUCTURE
-- =====================================================

-- Subjects/Courses
CREATE TABLE subjects (
    id SERIAL PRIMARY KEY,
    name VARCHAR(255) NOT NULL,
    code VARCHAR(50) NOT NULL,
    description TEXT,
    credit_hours INTEGER DEFAULT 3,
    department_id INTEGER REFERENCES departments(id) ON DELETE CASCADE,
    created_by INTEGER REFERENCES users(id) ON DELETE SET NULL,
    is_active BOOLEAN DEFAULT TRUE,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    UNIQUE(department_id, code)
);

-- Course enrollment (which students are taking which subjects)
CREATE TABLE enrollments (
    id SERIAL PRIMARY KEY,
    student_id INTEGER REFERENCES users(id) ON DELETE CASCADE,
    subject_id INTEGER REFERENCES subjects(id) ON DELETE CASCADE,
    academic_year VARCHAR(20) NOT NULL, -- e.g., "2024-2025"
    semester VARCHAR(20) NOT NULL,      -- e.g., "Fall", "Spring"
    enrollment_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    status VARCHAR(20) DEFAULT 'active', -- active, completed, dropped
    final_grade VARCHAR(5),             -- A, B, C, D, F
    UNIQUE(student_id, subject_id, academic_year, semester)
);

-- =====================================================
-- EXAM MANAGEMENT
-- =====================================================

-- Exam types
CREATE TYPE exam_type AS ENUM ('midterm', 'final', 'quiz', 'assignment', 'practice');
CREATE TYPE difficulty_level AS ENUM ('easy', 'medium', 'hard');

-- Exams metadata
CREATE TABLE exams (
    id SERIAL PRIMARY KEY,
    title VARCHAR(255) NOT NULL,
    description TEXT,
    subject_id INTEGER REFERENCES subjects(id) ON DELETE CASCADE,
    created_by INTEGER REFERENCES users(id) ON DELETE SET NULL,
    exam_type exam_type NOT NULL,
    total_marks INTEGER DEFAULT 100,
    duration_minutes INTEGER DEFAULT 120,
    difficulty_level difficulty_level DEFAULT 'medium',
    instructions TEXT,
    is_published BOOLEAN DEFAULT FALSE,
    is_active BOOLEAN DEFAULT TRUE,
    scheduled_start TIMESTAMP,
    scheduled_end TIMESTAMP,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Individual exam sessions (student attempts)
CREATE TABLE exam_sessions (
    id SERIAL PRIMARY KEY,
    exam_id INTEGER REFERENCES exams(id) ON DELETE CASCADE,
    student_id INTEGER REFERENCES users(id) ON DELETE CASCADE,
    started_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    submitted_at TIMESTAMP,
    duration_taken INTEGER, -- in minutes
    total_score DECIMAL(5,2),
    max_score INTEGER,
    percentage DECIMAL(5,2),
    status VARCHAR(20) DEFAULT 'in_progress', -- in_progress, submitted, graded, expired
    session_data JSONB, -- Store exam state, answers, etc.
    ip_address INET,
    browser_info TEXT,
    UNIQUE(exam_id, student_id)
);

-- Exam results and detailed scoring
CREATE TABLE exam_results (
    id SERIAL PRIMARY KEY,
    session_id INTEGER REFERENCES exam_sessions(id) ON DELETE CASCADE,
    question_id VARCHAR(100) NOT NULL, -- Reference to ChromaDB question
    question_type VARCHAR(50) NOT NULL, -- mcq, short_answer, essay
    student_answer TEXT,
    correct_answer TEXT,
    marks_awarded DECIMAL(4,2),
    max_marks DECIMAL(4,2),
    is_correct BOOLEAN,
    feedback TEXT,
    graded_by INTEGER REFERENCES users(id) ON DELETE SET NULL,
    graded_at TIMESTAMP,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- =====================================================
-- QUESTION BANK INTEGRATION
-- =====================================================

-- Question categories/topics for better organization
CREATE TABLE question_categories (
    id SERIAL PRIMARY KEY,
    name VARCHAR(255) NOT NULL,
    subject_id INTEGER REFERENCES subjects(id) ON DELETE CASCADE,
    parent_category_id INTEGER REFERENCES question_categories(id) ON DELETE CASCADE,
    description TEXT,
    is_active BOOLEAN DEFAULT TRUE,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    UNIQUE(subject_id, name)
);

-- Question metadata (actual questions stored in ChromaDB)
CREATE TABLE question_metadata (
    id SERIAL PRIMARY KEY,
    chroma_id VARCHAR(255) UNIQUE NOT NULL, -- ChromaDB document ID
    subject_id INTEGER REFERENCES subjects(id) ON DELETE CASCADE,
    category_id INTEGER REFERENCES question_categories(id) ON DELETE SET NULL,
    created_by INTEGER REFERENCES users(id) ON DELETE SET NULL,
    question_type VARCHAR(50) NOT NULL,
    difficulty_level difficulty_level DEFAULT 'medium',
    marks INTEGER DEFAULT 1,
    estimated_time_minutes INTEGER DEFAULT 2,
    tags TEXT[], -- Array of tags for filtering
    usage_count INTEGER DEFAULT 0,
    success_rate DECIMAL(4,2), -- Percentage of students who got it right
    is_active BOOLEAN DEFAULT TRUE,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- =====================================================
-- SYSTEM SETTINGS & CONFIGURATION
-- =====================================================

-- System-wide settings
CREATE TABLE system_settings (
    id SERIAL PRIMARY KEY,
    setting_key VARCHAR(100) UNIQUE NOT NULL,
    setting_value TEXT NOT NULL,
    description TEXT,
    data_type VARCHAR(20) DEFAULT 'string', -- string, integer, boolean, json
    is_public BOOLEAN DEFAULT FALSE, -- Can students see this setting?
    updated_by INTEGER REFERENCES users(id) ON DELETE SET NULL,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- =====================================================
-- INDEXES FOR PERFORMANCE
-- =====================================================

-- User indexes
CREATE INDEX idx_users_email ON users(email);
CREATE INDEX idx_users_role ON users(role);
CREATE INDEX idx_users_department ON users(department_id);
CREATE INDEX idx_users_active ON users(is_active);

-- Session indexes
CREATE INDEX idx_sessions_user ON user_sessions(user_id);
CREATE INDEX idx_sessions_token ON user_sessions(token_hash);
CREATE INDEX idx_sessions_expires ON user_sessions(expires_at);

-- Exam indexes
CREATE INDEX idx_exams_subject ON exams(subject_id);
CREATE INDEX idx_exams_creator ON exams(created_by);
CREATE INDEX idx_exams_type ON exams(exam_type);
CREATE INDEX idx_exams_published ON exams(is_published);

-- Exam session indexes
CREATE INDEX idx_exam_sessions_exam ON exam_sessions(exam_id);
CREATE INDEX idx_exam_sessions_student ON exam_sessions(student_id);
CREATE INDEX idx_exam_sessions_status ON exam_sessions(status);

-- Question metadata indexes
CREATE INDEX idx_question_meta_subject ON question_metadata(subject_id);
CREATE INDEX idx_question_meta_category ON question_metadata(category_id);
CREATE INDEX idx_question_meta_type ON question_metadata(question_type);
CREATE INDEX idx_question_meta_difficulty ON question_metadata(difficulty_level);

-- =====================================================
-- INITIAL DATA CONSTRAINTS
-- =====================================================

-- Add foreign key constraint for department head
ALTER TABLE departments ADD CONSTRAINT fk_department_head 
    FOREIGN KEY (head_of_department) REFERENCES users(id) ON DELETE SET NULL;

-- Update timestamp triggers
CREATE OR REPLACE FUNCTION update_updated_at_column()
RETURNS TRIGGER AS $$
BEGIN
    NEW.updated_at = CURRENT_TIMESTAMP;
    RETURN NEW;
END;
$$ language 'plpgsql';

-- Apply update triggers to tables with updated_at columns
CREATE TRIGGER update_institutions_updated_at BEFORE UPDATE ON institutions
    FOR EACH ROW EXECUTE FUNCTION update_updated_at_column();

CREATE TRIGGER update_departments_updated_at BEFORE UPDATE ON departments
    FOR EACH ROW EXECUTE FUNCTION update_updated_at_column();

CREATE TRIGGER update_users_updated_at BEFORE UPDATE ON users
    FOR EACH ROW EXECUTE FUNCTION update_updated_at_column();

CREATE TRIGGER update_subjects_updated_at BEFORE UPDATE ON subjects
    FOR EACH ROW EXECUTE FUNCTION update_updated_at_column();

CREATE TRIGGER update_exams_updated_at BEFORE UPDATE ON exams
    FOR EACH ROW EXECUTE FUNCTION update_updated_at_column();

CREATE TRIGGER update_question_metadata_updated_at BEFORE UPDATE ON question_metadata
    FOR EACH ROW EXECUTE FUNCTION update_updated_at_column();

-- =====================================================
-- VIEWS FOR COMMON QUERIES
-- =====================================================

-- View for user details with department info
CREATE VIEW user_details AS
SELECT 
    u.id,
    u.email,
    u.first_name,
    u.last_name,
    u.role,
    u.employee_id,
    u.student_id,
    u.is_active,
    d.name as department_name,
    d.code as department_code,
    i.name as institution_name
FROM users u
LEFT JOIN departments d ON u.department_id = d.id
LEFT JOIN institutions i ON d.institution_id = i.id;

-- View for exam statistics
CREATE VIEW exam_statistics AS
SELECT 
    e.id as exam_id,
    e.title,
    e.exam_type,
    COUNT(es.id) as total_attempts,
    COUNT(CASE WHEN es.status = 'submitted' THEN 1 END) as submitted_attempts,
    AVG(es.percentage) as average_score,
    MAX(es.percentage) as highest_score,
    MIN(es.percentage) as lowest_score
FROM exams e
LEFT JOIN exam_sessions es ON e.id = es.exam_id
GROUP BY e.id, e.title, e.exam_type;
