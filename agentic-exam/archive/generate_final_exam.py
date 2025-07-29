#!/usr/bin/env python3
"""
Final Term Exam Generator - Part A (MCQ) + Part B (Subjective)
Generates properly structured exam papers following university format
"""

import os
import sys
import traceback
from datetime import datetime
from pathlib import Path

# Add project root to path
project_root = Path(__file__).parent
sys.path.insert(0, str(project_root))

# Import core modules
from core.state import AgentState, ExamSpec, Question, QuestionType, Difficulty
from core.workflow import WorkflowManager, build_workflow
from university_composer import UniversityExamComposer


def create_cs_final_term_exam():
    """Generate Final Term Computer Science Exam - Part A (MCQ) + Part B (Subjective)"""
    print("🎓 GENERATING FINAL TERM COMPUTER SCIENCE EXAM")
    print("=" * 70)
    print("📋 Format: Part A (20 marks MCQ) + Part B (80 marks Subjective)")
    print("📝 Part A: 10 MCQ questions (2 marks each)")
    print("📝 Part B: 10 Subjective questions (attempt any 8, 10 marks each)")
    print()
    
    try:
        # Part A: MCQ Questions (20 marks total)
        part_a_questions = [
            Question(
                id='A1',
                text='What is the time complexity of binary search in a sorted array?',
                type=QuestionType.MULTIPLE_CHOICE,
                difficulty=Difficulty.MEDIUM,
                answer='O(log n)',
                marks=2,
                options=[
                    'O(n)',
                    'O(log n)',
                    'O(n²)',
                    'O(1)'
                ],
                metadata={'part': 'A', 'explanation': 'Binary search divides search space in half each iteration'}
            ),
            Question(
                id='A2',
                text='Which data structure follows LIFO (Last In First Out) principle?',
                type=QuestionType.MULTIPLE_CHOICE,
                difficulty=Difficulty.EASY,
                answer='Stack',
                marks=2,
                options=[
                    'Queue',
                    'Stack',
                    'Array',
                    'Linked List'
                ],
                metadata={'part': 'A', 'explanation': 'Stack operations: push (add) and pop (remove) from top'}
            ),
            Question(
                id='A3',
                text='What is the primary function of an operating system?',
                type=QuestionType.MULTIPLE_CHOICE,
                difficulty=Difficulty.EASY,
                answer='To manage hardware and software resources',
                marks=2,
                options=[
                    'To manage hardware and software resources',
                    'To compile programs',
                    'To create databases',
                    'To design user interfaces'
                ],
                metadata={'part': 'A', 'explanation': 'OS manages system resources and provides services'}
            ),
            Question(
                id='A4',
                text='In object-oriented programming, what is inheritance?',
                type=QuestionType.MULTIPLE_CHOICE,
                difficulty=Difficulty.MEDIUM,
                answer='A mechanism where a class acquires properties of another class',
                marks=2,
                options=[
                    'A mechanism where a class acquires properties of another class',
                    'A way to hide data from other classes',
                    'A method to create multiple objects',
                    'A technique to overload operators'
                ],
                metadata={'part': 'A', 'explanation': 'Inheritance allows code reuse and establishing relationships'}
            ),
            Question(
                id='A5',
                text='What is the space complexity of merge sort algorithm?',
                type=QuestionType.MULTIPLE_CHOICE,
                difficulty=Difficulty.MEDIUM,
                answer='O(n)',
                marks=2,
                options=[
                    'O(1)',
                    'O(log n)',
                    'O(n)',
                    'O(n log n)'
                ],
                metadata={'part': 'A', 'explanation': 'Merge sort requires additional space for merging'}
            ),
            Question(
                id='A6',
                text='Which of the following is NOT a programming paradigm?',
                type=QuestionType.MULTIPLE_CHOICE,
                difficulty=Difficulty.EASY,
                answer='Compilation',
                marks=2,
                options=[
                    'Object-Oriented',
                    'Functional',
                    'Procedural',
                    'Compilation'
                ],
                metadata={'part': 'A', 'explanation': 'Compilation is a process, not a programming paradigm'}
            ),
            Question(
                id='A7',
                text='What is the main purpose of a hash function in data structures?',
                type=QuestionType.MULTIPLE_CHOICE,
                difficulty=Difficulty.MEDIUM,
                answer='To map keys to array indices efficiently',
                marks=2,
                options=[
                    'To sort data in ascending order',
                    'To map keys to array indices efficiently',
                    'To encrypt sensitive information',
                    'To compress large files'
                ],
                metadata={'part': 'A', 'explanation': 'Hash functions enable fast data retrieval in hash tables'}
            ),
            Question(
                id='A8',
                text='In database systems, what does ACID stand for?',
                type=QuestionType.MULTIPLE_CHOICE,
                difficulty=Difficulty.HARD,
                answer='Atomicity, Consistency, Isolation, Durability',
                marks=2,
                options=[
                    'Atomicity, Consistency, Isolation, Durability',
                    'Authentication, Control, Integration, Data',
                    'Access, Create, Insert, Delete',
                    'Algorithm, Computation, Implementation, Design'
                ],
                metadata={'part': 'A', 'explanation': 'ACID properties ensure database transaction reliability'}
            ),
            Question(
                id='A9',
                text='What is the worst-case time complexity of quicksort?',
                type=QuestionType.MULTIPLE_CHOICE,
                difficulty=Difficulty.MEDIUM,
                answer='O(n²)',
                marks=2,
                options=[
                    'O(n log n)',
                    'O(n²)',
                    'O(n)',
                    'O(log n)'
                ],
                metadata={'part': 'A', 'explanation': 'Worst case occurs when pivot is always smallest/largest element'}
            ),
            Question(
                id='A10',
                text='Which protocol is used for secure communication over the internet?',
                type=QuestionType.MULTIPLE_CHOICE,
                difficulty=Difficulty.EASY,
                answer='HTTPS',
                marks=2,
                options=[
                    'HTTP',
                    'HTTPS',
                    'FTP',
                    'SMTP'
                ],
                metadata={'part': 'A', 'explanation': 'HTTPS provides encrypted communication using SSL/TLS'}
            )
        ]
        
        # Part B: Subjective Questions (80 marks total - attempt any 8 out of 10)
        part_b_questions = [
            Question(
                id='B1',
                text='Explain the concept of polymorphism in object-oriented programming with suitable examples. Discuss both compile-time and runtime polymorphism.',
                type=QuestionType.LONG_ANSWER,
                difficulty=Difficulty.MEDIUM,
                answer='Polymorphism allows objects of different types to be treated as objects of a common base type. Compile-time polymorphism includes method overloading and operator overloading. Runtime polymorphism is achieved through method overriding and virtual functions.',
                marks=10,
                metadata={
                    'part': 'B',
                    'keywords': ['polymorphism', 'overloading', 'overriding', 'virtual functions'],
                    'expected_points': ['Definition', 'Compile-time examples', 'Runtime examples', 'Benefits']
                }
            ),
            Question(
                id='B2',
                text='Compare and contrast different sorting algorithms (Bubble Sort, Selection Sort, Merge Sort, Quick Sort) in terms of time complexity, space complexity, and stability.',
                type=QuestionType.LONG_ANSWER,
                difficulty=Difficulty.HARD,
                answer='Detailed comparison of sorting algorithms including best/average/worst case complexities, space requirements, and stability analysis.',
                marks=10,
                metadata={
                    'part': 'B',
                    'keywords': ['sorting', 'time complexity', 'space complexity', 'stability'],
                    'expected_points': ['Algorithm descriptions', 'Complexity analysis', 'Stability comparison', 'Use cases']
                }
            ),
            Question(
                id='B3',
                text='Design and implement a Binary Search Tree (BST). Write functions for insertion, deletion, and searching. Analyze the time complexity of each operation.',
                type=QuestionType.LONG_ANSWER,
                difficulty=Difficulty.HARD,
                answer='BST implementation with node structure, insertion algorithm, deletion with three cases, search function, and complexity analysis.',
                marks=10,
                metadata={
                    'part': 'B',
                    'keywords': ['BST', 'insertion', 'deletion', 'searching', 'time complexity'],
                    'expected_points': ['Node structure', 'Insertion logic', 'Deletion cases', 'Search algorithm', 'Complexity analysis']
                }
            ),
            Question(
                id='B4',
                text='Explain the concept of deadlock in operating systems. Discuss the four necessary conditions for deadlock and various deadlock prevention strategies.',
                type=QuestionType.LONG_ANSWER,
                difficulty=Difficulty.MEDIUM,
                answer='Deadlock occurs when processes wait indefinitely for resources. Four conditions: mutual exclusion, hold and wait, no preemption, circular wait. Prevention strategies include resource allocation graphs and banker\'s algorithm.',
                marks=10,
                metadata={
                    'part': 'B',
                    'keywords': ['deadlock', 'mutual exclusion', 'prevention', 'banker algorithm'],
                    'expected_points': ['Definition', 'Four conditions', 'Prevention methods', 'Detection algorithms']
                }
            ),
            Question(
                id='B5',
                text='Describe the OSI model in detail. Explain the function of each layer and provide examples of protocols used at each layer.',
                type=QuestionType.LONG_ANSWER,
                difficulty=Difficulty.MEDIUM,
                answer='OSI model has 7 layers: Physical, Data Link, Network, Transport, Session, Presentation, Application. Each layer has specific functions and protocols.',
                marks=10,
                metadata={
                    'part': 'B',
                    'keywords': ['OSI model', 'layers', 'protocols', 'networking'],
                    'expected_points': ['7 layers description', 'Layer functions', 'Protocol examples', 'Data flow']
                }
            ),
            Question(
                id='B6',
                text='Explain database normalization. Discuss the first three normal forms (1NF, 2NF, 3NF) with examples and explain why normalization is important.',
                type=QuestionType.LONG_ANSWER,
                difficulty=Difficulty.MEDIUM,
                answer='Normalization eliminates data redundancy and ensures data integrity. 1NF removes repeating groups, 2NF eliminates partial dependencies, 3NF removes transitive dependencies.',
                marks=10,
                metadata={
                    'part': 'B',
                    'keywords': ['normalization', '1NF', '2NF', '3NF', 'redundancy'],
                    'expected_points': ['Purpose of normalization', '1NF rules', '2NF rules', '3NF rules', 'Benefits']
                }
            ),
            Question(
                id='B7',
                text='Write and explain the implementation of Dijkstra\'s shortest path algorithm. Analyze its time complexity and discuss its applications.',
                type=QuestionType.LONG_ANSWER,
                difficulty=Difficulty.HARD,
                answer='Dijkstra\'s algorithm finds shortest paths from source to all vertices using greedy approach with priority queue. Time complexity O((V+E)logV) with binary heap.',
                marks=10,
                metadata={
                    'part': 'B',
                    'keywords': ['Dijkstra', 'shortest path', 'greedy', 'priority queue'],
                    'expected_points': ['Algorithm steps', 'Implementation', 'Complexity analysis', 'Applications']
                }
            ),
            Question(
                id='B8',
                text='Explain the concept of virtual memory in operating systems. Discuss paging, page replacement algorithms, and the benefits of virtual memory.',
                type=QuestionType.LONG_ANSWER,
                difficulty=Difficulty.MEDIUM,
                answer='Virtual memory allows programs to use more memory than physically available. Paging divides memory into fixed-size pages. Replacement algorithms include FIFO, LRU, Optimal.',
                marks=10,
                metadata={
                    'part': 'B',
                    'keywords': ['virtual memory', 'paging', 'page replacement', 'LRU', 'FIFO'],
                    'expected_points': ['Virtual memory concept', 'Paging mechanism', 'Replacement algorithms', 'Benefits']
                }
            ),
            Question(
                id='B9',
                text='Design and analyze a solution for the Producer-Consumer problem using semaphores. Explain how synchronization is achieved and discuss potential issues.',
                type=QuestionType.LONG_ANSWER,
                difficulty=Difficulty.HARD,
                answer='Producer-Consumer problem solved using binary and counting semaphores. Synchronization prevents race conditions and ensures mutual exclusion on shared buffer.',
                marks=10,
                metadata={
                    'part': 'B',
                    'keywords': ['producer-consumer', 'semaphores', 'synchronization', 'mutual exclusion'],
                    'expected_points': ['Problem description', 'Semaphore solution', 'Synchronization logic', 'Potential issues']
                }
            ),
            Question(
                id='B10',
                text='Explain the concept of Big Data and discuss the challenges and technologies involved. Cover the 5 V\'s of Big Data and popular frameworks like Hadoop and Spark.',
                type=QuestionType.LONG_ANSWER,
                difficulty=Difficulty.MEDIUM,
                answer='Big Data refers to datasets too large for traditional processing. 5 V\'s: Volume, Velocity, Variety, Veracity, Value. Hadoop provides distributed storage and processing, Spark offers in-memory computing.',
                marks=10,
                metadata={
                    'part': 'B',
                    'keywords': ['Big Data', '5 Vs', 'Hadoop', 'Spark', 'distributed systems'],
                    'expected_points': ['Big Data definition', '5 V\'s explanation', 'Hadoop ecosystem', 'Spark features', 'Use cases']
                }
            )
        ]
        
        # Combine all questions
        all_questions = part_a_questions + part_b_questions
        
        # Create composer instance
        composer = UniversityExamComposer()
        
        # Exam parameters following university format
        exam_params = {
            'title': 'Computer Science Final Term Examination',
            'institution': 'University of Engineering and Technology',
            'department': 'Department of Computer Science and Engineering',
            'course_code': 'CS-201',
            'course_title': 'Data Structures and Algorithms',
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
        
        print("🔨 Creating Final Term Exam...")
        print(f"📊 Part A: {len(part_a_questions)} MCQ questions ({len(part_a_questions) * 2} marks)")
        print(f"📊 Part B: {len(part_b_questions)} Subjective questions (attempt {min(8, len(part_b_questions))}, {min(8, len(part_b_questions)) * 10} marks)")
        print(f"📊 Total: {len(part_a_questions) * 2 + min(8, len(part_b_questions)) * 10} marks")
        
        result = composer.compose_university_exam(all_questions, exam_params)
        
        if result and result.get('success'):
            print("\n✅ FINAL TERM EXAM GENERATED SUCCESSFULLY!")
            print(f"📄 PDF file: {result.get('pdf_path', 'N/A')}")
            print(f"📊 JSON file: {result.get('json_path', 'N/A')}")
            print(f"📝 Answer key: {result.get('answer_key_path', 'N/A')}")
            
            # Verify files exist
            for file_type, file_path in [
                ('PDF', result.get('pdf_path')),
                ('JSON', result.get('json_path')),
                ('Answer Key', result.get('answer_key_path'))
            ]:
                if file_path and os.path.exists(file_path):
                    file_size = os.path.getsize(file_path) / 1024  # KB
                    print(f"✅ {file_type} file verified: {os.path.basename(file_path)} ({file_size:.1f} KB)")
                else:
                    print(f"⚠️ {file_type} file not found: {file_path}")
        else:
            print(f"❌ Final Term Exam generation failed: {result}")
        
        return result
        
    except Exception as e:
        print(f"❌ Final Term Exam generation failed: {e}")
        print(f"📝 Error details: {traceback.format_exc()}")
        return None


def main():
    """Main function to generate Final Term exams"""
    print("🎯 FINAL TERM EXAM GENERATOR")
    print("=" * 70)
    print(f"📅 Generation Date: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print()
    
    try:
        # Generate Final Term Computer Science Exam
        create_cs_final_term_exam()
        
        print("\n" + "=" * 70)
        print("🎉 FINAL TERM EXAM GENERATION COMPLETED!")
        print("✅ Computer Science Final Term: GENERATED")
        print("📋 Format: Part A (MCQ) + Part B (Subjective)")
        print("📊 Structure: 20 + 80 = 100 marks")
        print("=" * 70)
        
    except Exception as e:
        print(f"\n❌ CRITICAL ERROR: {e}")
        print(f"📝 Stack trace: {traceback.format_exc()}")
        sys.exit(1)


if __name__ == "__main__":
    main()
