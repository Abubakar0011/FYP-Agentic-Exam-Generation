#!/usr/bin/env python3
"""
Generate Second Final Term CS Exam - Different topic focus
"""

import sys
from pathlib import Path

# Add project root to path
project_root = Path(__file__).parent
sys.path.insert(0, str(project_root))

from core.state import Question, QuestionType, Difficulty
from university_composer import UniversityExamComposer


def generate_second_final_exam():
    """Generate a second Final Term exam with different focus areas"""
    print("🎓 GENERATING SECOND FINAL TERM COMPUTER SCIENCE EXAM")
    print("=" * 70)
    print("📋 Focus: Database Systems, Networks, and Software Engineering")
    print()
    
    # Part A: MCQ Questions (20 marks total)
    part_a_questions = [
        Question(
            id='A1',
            text='What does SQL stand for?',
            type=QuestionType.MULTIPLE_CHOICE,
            difficulty=Difficulty.EASY,
            answer='Structured Query Language',
            marks=2,
            options=[
                'Simple Query Language',
                'Structured Query Language',
                'Standard Query Language',
                'System Query Language'
            ],
            metadata={'part': 'A', 'topic': 'Database Systems'}
        ),
        Question(
            id='A2',
            text='Which normal form eliminates transitive dependencies?',
            type=QuestionType.MULTIPLE_CHOICE,
            difficulty=Difficulty.MEDIUM,
            answer='Third Normal Form (3NF)',
            marks=2,
            options=[
                'First Normal Form (1NF)',
                'Second Normal Form (2NF)',
                'Third Normal Form (3NF)',
                'Fourth Normal Form (4NF)'
            ],
            metadata={'part': 'A', 'topic': 'Database Systems'}
        ),
        Question(
            id='A3',
            text='Which layer of the OSI model handles routing?',
            type=QuestionType.MULTIPLE_CHOICE,
            difficulty=Difficulty.MEDIUM,
            answer='Network Layer',
            marks=2,
            options=[
                'Physical Layer',
                'Data Link Layer',
                'Network Layer',
                'Transport Layer'
            ],
            metadata={'part': 'A', 'topic': 'Computer Networks'}
        ),
        Question(
            id='A4',
            text='What is the default port number for HTTP?',
            type=QuestionType.MULTIPLE_CHOICE,
            difficulty=Difficulty.EASY,
            answer='80',
            marks=2,
            options=[
                '21',
                '25',
                '80',
                '443'
            ],
            metadata={'part': 'A', 'topic': 'Computer Networks'}
        ),
        Question(
            id='A5',
            text='Which software development model follows a linear sequential approach?',
            type=QuestionType.MULTIPLE_CHOICE,
            difficulty=Difficulty.EASY,
            answer='Waterfall Model',
            marks=2,
            options=[
                'Agile Model',
                'Spiral Model',
                'Waterfall Model',
                'RAD Model'
            ],
            metadata={'part': 'A', 'topic': 'Software Engineering'}
        ),
        Question(
            id='A6',
            text='In database systems, what is a foreign key?',
            type=QuestionType.MULTIPLE_CHOICE,
            difficulty=Difficulty.MEDIUM,
            answer='A field that refers to the primary key of another table',
            marks=2,
            options=[
                'A unique identifier for each record',
                'A field that refers to the primary key of another table',
                'A field that cannot contain null values',
                'A field that automatically increments'
            ],
            metadata={'part': 'A', 'topic': 'Database Systems'}
        ),
        Question(
            id='A7',
            text='Which protocol is used for secure file transfer?',
            type=QuestionType.MULTIPLE_CHOICE,
            difficulty=Difficulty.MEDIUM,
            answer='SFTP',
            marks=2,
            options=[
                'FTP',
                'TFTP',
                'SFTP',
                'HTTP'
            ],
            metadata={'part': 'A', 'topic': 'Computer Networks'}
        ),
        Question(
            id='A8',
            text='What does UML stand for in software engineering?',
            type=QuestionType.MULTIPLE_CHOICE,
            difficulty=Difficulty.EASY,
            answer='Unified Modeling Language',
            marks=2,
            options=[
                'Universal Modeling Language',
                'Unified Modeling Language',
                'Unique Modeling Language',
                'Ultimate Modeling Language'
            ],
            metadata={'part': 'A', 'topic': 'Software Engineering'}
        ),
        Question(
            id='A9',
            text='Which join returns all records when there is a match in either table?',
            type=QuestionType.MULTIPLE_CHOICE,
            difficulty=Difficulty.MEDIUM,
            answer='FULL OUTER JOIN',
            marks=2,
            options=[
                'INNER JOIN',
                'LEFT JOIN',
                'RIGHT JOIN',
                'FULL OUTER JOIN'
            ],
            metadata={'part': 'A', 'topic': 'Database Systems'}
        ),
        Question(
            id='A10',
            text='Which testing technique uses the internal structure of the program?',
            type=QuestionType.MULTIPLE_CHOICE,
            difficulty=Difficulty.MEDIUM,
            answer='White Box Testing',
            marks=2,
            options=[
                'Black Box Testing',
                'White Box Testing',
                'Gray Box Testing',
                'Integration Testing'
            ],
            metadata={'part': 'A', 'topic': 'Software Engineering'}
        )
    ]
    
    # Part B: Subjective Questions (80 marks total)
    part_b_questions = [
        Question(
            id='B1',
            text='Explain the ACID properties in database systems. Provide examples for each property and discuss why they are important for database transactions.',
            type=QuestionType.LONG_ANSWER,
            difficulty=Difficulty.MEDIUM,
            answer='ACID properties ensure database transaction reliability: Atomicity (all-or-nothing), Consistency (valid state), Isolation (concurrent access), Durability (permanent changes).',
            marks=10,
            metadata={
                'part': 'B',
                'topic': 'Database Systems',
                'keywords': ['ACID', 'Atomicity', 'Consistency', 'Isolation', 'Durability'],
                'expected_points': ['Define each property', 'Provide examples', 'Explain importance', 'Transaction scenarios']
            }
        ),
        Question(
            id='B2',
            text='Design a database schema for a Library Management System. Include at least 5 tables with appropriate relationships, primary keys, and foreign keys. Justify your design choices.',
            type=QuestionType.LONG_ANSWER,
            difficulty=Difficulty.HARD,
            answer='Library schema includes: Books, Authors, Members, Borrowings, Categories tables with proper relationships and constraints.',
            marks=10,
            metadata={
                'part': 'B',
                'topic': 'Database Systems',
                'keywords': ['database design', 'schema', 'relationships', 'normalization'],
                'expected_points': ['Table structure', 'Primary keys', 'Foreign keys', 'Relationships', 'Justification']
            }
        ),
        Question(
            id='B3',
            text='Compare TCP and UDP protocols in detail. Discuss their characteristics, advantages, disadvantages, and provide examples of applications that use each protocol.',
            type=QuestionType.LONG_ANSWER,
            difficulty=Difficulty.MEDIUM,
            answer='TCP is connection-oriented and reliable; UDP is connectionless and faster. TCP used for web browsing, UDP for streaming and gaming.',
            marks=10,
            metadata={
                'part': 'B',
                'topic': 'Computer Networks',
                'keywords': ['TCP', 'UDP', 'reliable', 'connectionless', 'protocols'],
                'expected_points': ['TCP characteristics', 'UDP characteristics', 'Comparison', 'Use cases', 'Examples']
            }
        ),
        Question(
            id='B4',
            text='Explain the concept of subnetting in computer networks. Calculate the subnet mask, network address, and broadcast address for a given IP address 192.168.1.0/26.',
            type=QuestionType.LONG_ANSWER,
            difficulty=Difficulty.HARD,
            answer='Subnetting divides networks into smaller subnets. For /26: subnet mask 255.255.255.192, 64 hosts per subnet, calculation examples.',
            marks=10,
            metadata={
                'part': 'B',
                'topic': 'Computer Networks',
                'keywords': ['subnetting', 'subnet mask', 'CIDR', 'IP addressing'],
                'expected_points': ['Subnetting concept', 'Calculation steps', 'Subnet mask', 'Network addresses', 'Examples']
            }
        ),
        Question(
            id='B5',
            text='Describe the Software Development Life Cycle (SDLC). Compare Waterfall and Agile methodologies in terms of phases, advantages, disadvantages, and suitable project types.',
            type=QuestionType.LONG_ANSWER,
            difficulty=Difficulty.MEDIUM,
            answer='SDLC includes planning, analysis, design, implementation, testing, deployment. Waterfall is linear; Agile is iterative.',
            marks=10,
            metadata={
                'part': 'B',
                'topic': 'Software Engineering',
                'keywords': ['SDLC', 'Waterfall', 'Agile', 'methodology', 'phases'],
                'expected_points': ['SDLC phases', 'Waterfall process', 'Agile principles', 'Comparison', 'Project suitability']
            }
        ),
        Question(
            id='B6',
            text='Write SQL queries for the following operations on a Student-Course database: (a) Find students enrolled in more than 3 courses (b) List courses with no enrollments (c) Find the average grade for each course.',
            type=QuestionType.LONG_ANSWER,
            difficulty=Difficulty.HARD,
            answer='SQL queries using GROUP BY, HAVING, LEFT JOIN, aggregate functions for complex database operations.',
            marks=10,
            metadata={
                'part': 'B',
                'topic': 'Database Systems',
                'keywords': ['SQL', 'GROUP BY', 'HAVING', 'JOIN', 'aggregate functions'],
                'expected_points': ['Query (a) solution', 'Query (b) solution', 'Query (c) solution', 'Explanation', 'Optimization']
            }
        ),
        Question(
            id='B7',
            text='Explain network security concepts including firewalls, intrusion detection systems, and encryption. Discuss how these mechanisms protect against different types of cyber threats.',
            type=QuestionType.LONG_ANSWER,
            difficulty=Difficulty.MEDIUM,
            answer='Network security uses multiple layers: firewalls filter traffic, IDS detect intrusions, encryption protects data confidentiality.',
            marks=10,
            metadata={
                'part': 'B',
                'topic': 'Computer Networks',
                'keywords': ['firewall', 'IDS', 'encryption', 'security', 'threats'],
                'expected_points': ['Firewall types', 'IDS mechanisms', 'Encryption methods', 'Threat protection', 'Security layers']
            }
        ),
        Question(
            id='B8',
            text='Design and explain a complete software testing strategy for a web application. Include different types of testing, test case design techniques, and testing tools.',
            type=QuestionType.LONG_ANSWER,
            difficulty=Difficulty.HARD,
            answer='Testing strategy includes unit, integration, system, acceptance testing with black-box and white-box techniques.',
            marks=10,
            metadata={
                'part': 'B',
                'topic': 'Software Engineering',
                'keywords': ['testing strategy', 'test cases', 'testing levels', 'testing techniques'],
                'expected_points': ['Testing levels', 'Test techniques', 'Test case design', 'Testing tools', 'Web-specific testing']
            }
        ),
        Question(
            id='B9',
            text='Explain database indexing in detail. Discuss different types of indexes, their advantages and disadvantages, and when to use each type. Provide examples.',
            type=QuestionType.LONG_ANSWER,
            difficulty=Difficulty.MEDIUM,
            answer='Database indexes improve query performance: B-tree, Hash, Bitmap indexes each suited for different query patterns and data types.',
            marks=10,
            metadata={
                'part': 'B',
                'topic': 'Database Systems',
                'keywords': ['indexing', 'B-tree', 'hash index', 'performance', 'query optimization'],
                'expected_points': ['Index types', 'B-tree structure', 'Hash indexing', 'Performance impact', 'Use cases']
            }
        ),
        Question(
            id='B10',
            text='Discuss the role of version control systems in software development. Compare Git and SVN, explain branching strategies, and describe best practices for collaborative development.',
            type=QuestionType.LONG_ANSWER,
            difficulty=Difficulty.MEDIUM,
            answer='Version control enables collaboration and change tracking. Git is distributed; SVN is centralized. Branching strategies include GitFlow and feature branches.',
            marks=10,
            metadata={
                'part': 'B',
                'topic': 'Software Engineering',
                'keywords': ['version control', 'Git', 'SVN', 'branching', 'collaboration'],
                'expected_points': ['Version control benefits', 'Git vs SVN', 'Branching strategies', 'Best practices', 'Collaboration workflows']
            }
        )
    ]
    
    # Combine all questions
    all_questions = part_a_questions + part_b_questions
    
    # Create composer instance
    composer = UniversityExamComposer()
    
    # Exam parameters
    exam_params = {
        'title': 'Computer Science Final Term Examination',
        'institution': 'University of Engineering and Technology',
        'department': 'Department of Computer Science and Engineering',
        'course_code': 'CS-301',
        'course_title': 'Database Systems and Computer Networks',
        'exam_type': 'Final Term',
        'semester': 'Fall 2024',
        'duration': 180,  # 3 hours
        'total_marks': 100,
        'part_a_marks': 20,
        'part_b_marks': 80,
        'instructions': [
            'Read all questions carefully before answering.',
            'Attempt all questions in Part A (Multiple Choice Questions).',
            'Attempt any EIGHT questions from Part B (Subjective Questions).',
            'Part A carries 20 marks (2 marks each).',
            'Part B carries 80 marks (10 marks each, attempt any 8 out of 10).',
            'Time allowed: 3 hours',
            'Use of calculator is allowed.',
            'Write your answers clearly and legibly.'
        ],
        'special_instructions': {
            'part_a': 'Choose the most appropriate answer for each question. Each question carries 2 marks.',
            'part_b': 'Answer any EIGHT questions. All questions carry equal marks (10 marks each). Write detailed answers with proper explanations and examples where required.'
        }
    }
    
    print("🔨 Creating Second Final Term Exam...")
    result = composer.compose_university_exam(all_questions, exam_params)
    
    if result and result.get('success'):
        print("\n✅ SECOND FINAL TERM EXAM GENERATED SUCCESSFULLY!")
        print(f"📄 PDF file: {result.get('pdf_path', 'N/A')}")
        print(f"📊 JSON file: {result.get('json_path', 'N/A')}")
        print(f"📝 Answer key: {result.get('answer_key_path', 'N/A')}")
    else:
        print(f"❌ Second exam generation failed: {result}")


if __name__ == "__main__":
    generate_second_final_exam()
