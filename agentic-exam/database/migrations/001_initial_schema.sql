-- Migration 001: Initial Database Schema
-- Description: Create the complete database structure for the Agentic Exam System
-- Version: 1.0.0
-- Date: 2025-07-30

-- Execute the main schema
\i schema.sql

-- Insert initial system data
INSERT INTO institutions (name, code, email, website) VALUES
('University of Peshawar', 'UOP', 'admin@uop.edu.pk', 'https://uop.edu.pk');

-- Get the institution ID for reference
DO $$
DECLARE
    inst_id INTEGER;
BEGIN
    SELECT id INTO inst_id FROM institutions WHERE code = 'UOP';
    
    -- Insert default departments
    INSERT INTO departments (name, code, institution_id, description) VALUES
    ('Computer Science', 'CS', inst_id, 'Department of Computer Science and Engineering'),
    ('Information Technology', 'IT', inst_id, 'Department of Information Technology'),
    ('Software Engineering', 'SE', inst_id, 'Department of Software Engineering'),
    ('Data Science', 'DS', inst_id, 'Department of Data Science and Analytics'),
    ('Cybersecurity', 'CYB', inst_id, 'Department of Cybersecurity'),
    ('Mathematics', 'MATH', inst_id, 'Department of Mathematics');
END $$;

-- Insert system settings
INSERT INTO system_settings (setting_key, setting_value, description, data_type, is_public) VALUES
('exam_duration_default', '120', 'Default exam duration in minutes', 'integer', true),
('max_questions_per_exam', '50', 'Maximum questions allowed per exam', 'integer', true),
('min_questions_per_exam', '5', 'Minimum questions required per exam', 'integer', true),
('passing_percentage', '60', 'Minimum percentage to pass an exam', 'integer', true),
('allow_question_shuffling', 'true', 'Allow randomizing question order', 'boolean', true),
('allow_option_shuffling', 'true', 'Allow randomizing MCQ option order', 'boolean', true),
('auto_submit_on_timeout', 'true', 'Automatically submit exam when time expires', 'boolean', true),
('show_results_immediately', 'false', 'Show exam results immediately after submission', 'boolean', false),
('maintenance_mode', 'false', 'Enable maintenance mode (students cannot access)', 'boolean', false);

-- Insert default question categories
DO $$
DECLARE
    cs_dept_id INTEGER;
    it_dept_id INTEGER;
    se_dept_id INTEGER;
    ds_dept_id INTEGER;
    cyb_dept_id INTEGER;
    math_dept_id INTEGER;
BEGIN
    -- Get department IDs
    SELECT id INTO cs_dept_id FROM departments WHERE code = 'CS';
    SELECT id INTO it_dept_id FROM departments WHERE code = 'IT';
    SELECT id INTO se_dept_id FROM departments WHERE code = 'SE';
    SELECT id INTO ds_dept_id FROM departments WHERE code = 'DS';
    SELECT id INTO cyb_dept_id FROM departments WHERE code = 'CYB';
    SELECT id INTO math_dept_id FROM departments WHERE code = 'MATH';
    
    -- Insert subjects for each department
    INSERT INTO subjects (name, code, department_id, description, credit_hours) VALUES
    -- Computer Science
    ('Data Structures and Algorithms', 'CS101', cs_dept_id, 'Fundamental data structures and algorithm analysis', 4),
    ('Object-Oriented Programming', 'CS102', cs_dept_id, 'Object-oriented programming principles and design patterns', 3),
    ('Database Systems', 'CS201', cs_dept_id, 'Database design, SQL, and database management systems', 3),
    ('Computer Networks', 'CS202', cs_dept_id, 'Network protocols, architecture, and communication', 3),
    ('Operating Systems', 'CS301', cs_dept_id, 'Operating system concepts and implementation', 4),
    
    -- Artificial Intelligence & Data Science
    ('Machine Learning', 'DS101', ds_dept_id, 'Introduction to machine learning algorithms and techniques', 4),
    ('Artificial Intelligence', 'DS201', ds_dept_id, 'AI concepts, search algorithms, and knowledge representation', 3),
    ('Data Mining', 'DS301', ds_dept_id, 'Data mining techniques and knowledge discovery', 3),
    ('Statistical Analysis', 'DS102', ds_dept_id, 'Statistical methods for data analysis', 3),
    
    -- Software Engineering
    ('Software Engineering Principles', 'SE101', se_dept_id, 'Software development lifecycle and methodologies', 3),
    ('Software Testing', 'SE201', se_dept_id, 'Testing strategies, techniques, and quality assurance', 3),
    ('Software Architecture', 'SE301', se_dept_id, 'Software design patterns and architectural principles', 4),
    
    -- Cybersecurity
    ('Network Security', 'CYB101', cyb_dept_id, 'Network security protocols and threat analysis', 3),
    ('Cryptography', 'CYB201', cyb_dept_id, 'Cryptographic algorithms and security protocols', 4),
    ('Ethical Hacking', 'CYB301', cyb_dept_id, 'Penetration testing and vulnerability assessment', 3),
    
    -- Mathematics
    ('Discrete Mathematics', 'MATH101', math_dept_id, 'Mathematical foundations for computer science', 4),
    ('Linear Algebra', 'MATH201', math_dept_id, 'Vector spaces, matrices, and linear transformations', 3),
    ('Statistics and Probability', 'MATH301', math_dept_id, 'Probability theory and statistical inference', 3);
END $$;

-- Create a default admin user (password: admin123 - should be changed in production)
INSERT INTO users (email, password_hash, first_name, last_name, role, employee_id, is_active, email_verified) VALUES
('admin@uop.edu.pk', '$2b$12$LQv3c1yqBWVHxkd0LHAkCOYz6TtxMQJqhN8/LewKyNiOX6.k9.kOy', 'System', 'Administrator', 'admin', 'ADM001', true, true);

-- Insert question categories for better organization
DO $$
DECLARE
    subject_record RECORD;
    category_id INTEGER;
BEGIN
    -- For each subject, create basic categories
    FOR subject_record IN SELECT id, name, code FROM subjects LOOP
        CASE 
            WHEN subject_record.code LIKE 'CS%' THEN
                INSERT INTO question_categories (name, subject_id, description) VALUES
                ('Basic Concepts', subject_record.id, 'Fundamental concepts and definitions'),
                ('Problem Solving', subject_record.id, 'Problem-solving and analytical questions'),
                ('Implementation', subject_record.id, 'Coding and implementation questions'),
                ('Theory', subject_record.id, 'Theoretical concepts and proofs');
            
            WHEN subject_record.code LIKE 'DS%' THEN
                INSERT INTO question_categories (name, subject_id, description) VALUES
                ('Algorithms', subject_record.id, 'Algorithm-based questions'),
                ('Mathematical Concepts', subject_record.id, 'Mathematical foundations'),
                ('Practical Applications', subject_record.id, 'Real-world applications'),
                ('Analysis', subject_record.id, 'Data analysis and interpretation');
            
            WHEN subject_record.code LIKE 'SE%' THEN
                INSERT INTO question_categories (name, subject_id, description) VALUES
                ('Methodologies', subject_record.id, 'Software development methodologies'),
                ('Design Patterns', subject_record.id, 'Software design and patterns'),
                ('Testing', subject_record.id, 'Software testing and quality assurance'),
                ('Project Management', subject_record.id, 'Project management concepts');
            
            WHEN subject_record.code LIKE 'CYB%' THEN
                INSERT INTO question_categories (name, subject_id, description) VALUES
                ('Security Threats', subject_record.id, 'Types of security threats'),
                ('Defense Mechanisms', subject_record.id, 'Security defense strategies'),
                ('Tools and Techniques', subject_record.id, 'Security tools and methodologies'),
                ('Compliance', subject_record.id, 'Security standards and compliance');
            
            WHEN subject_record.code LIKE 'MATH%' THEN
                INSERT INTO question_categories (name, subject_id, description) VALUES
                ('Definitions', subject_record.id, 'Mathematical definitions and concepts'),
                ('Proofs', subject_record.id, 'Mathematical proofs and derivations'),
                ('Applications', subject_record.id, 'Practical applications of concepts'),
                ('Problem Solving', subject_record.id, 'Mathematical problem solving');
        END CASE;
    END LOOP;
END $$;

-- Create indexes for better performance on large datasets
CREATE INDEX IF NOT EXISTS idx_exam_sessions_performance ON exam_sessions(exam_id, student_id, status, submitted_at);
CREATE INDEX IF NOT EXISTS idx_exam_results_performance ON exam_results(session_id, question_type, is_correct);
CREATE INDEX IF NOT EXISTS idx_question_metadata_search ON question_metadata(subject_id, difficulty_level, question_type, is_active);

-- Migration completed successfully
SELECT 'Migration 001 completed successfully' as status;
