"""
Computer Science Question Bank - Parent Priority Subject
Comprehensive question bank covering all CS fundamentals with quality scoring
"""

from backend.core.state import Question, QuestionType, Difficulty
import uuid

# CS TOPIC STRUCTURE: Data Structures (Priority 1) > Algorithms > OOP > OS > Networks
COMPUTER_SCIENCE_BANK = {
    "data_structures": {
        "mcq": [
            {
                "text": "Which data structure uses LIFO (Last In First Out) principle?",
                "options": ["Queue", "Stack", "Array", "Linked List"],
                "answer": "Stack",
                "difficulty": Difficulty.EASY,
                "quality_score": 9,
                "learning_objective": "Understanding basic data structure principles"
            },
            {
                "text": "What is the time complexity of accessing an element in an array by index?",
                "options": ["O(1)", "O(log n)", "O(n)", "O(n²)"],
                "answer": "O(1)",
                "difficulty": Difficulty.EASY,
                "quality_score": 8,
                "learning_objective": "Time complexity analysis"
            },
            {
                "text": "Which data structure is best for implementing a priority queue?",
                "options": ["Array", "Linked List", "Heap", "Stack"],
                "answer": "Heap",
                "difficulty": Difficulty.MEDIUM,
                "quality_score": 9,
                "learning_objective": "Advanced data structures and their applications"
            },
            {
                "text": "In a binary search tree, what is the worst-case time complexity for search?",
                "options": ["O(1)", "O(log n)", "O(n)", "O(n log n)"],
                "answer": "O(n)",
                "difficulty": Difficulty.MEDIUM,
                "quality_score": 8,
                "learning_objective": "BST analysis and worst-case scenarios"
            },
            {
                "text": "Which operation is NOT typically supported by a stack?",
                "options": ["Push", "Pop", "Peek", "Random Access"],
                "answer": "Random Access",
                "difficulty": Difficulty.EASY,
                "quality_score": 7,
                "learning_objective": "Stack operations and limitations"
            },
            {
                "text": "What is the space complexity of a recursive function with depth n?",
                "options": ["O(1)", "O(log n)", "O(n)", "O(n²)"],
                "answer": "O(n)",
                "difficulty": Difficulty.MEDIUM,
                "quality_score": 8,
                "learning_objective": "Recursion and space complexity"
            },
            {
                "text": "Which data structure allows insertion and deletion at both ends?",
                "options": ["Stack", "Queue", "Deque", "Array"],
                "answer": "Deque",
                "difficulty": Difficulty.MEDIUM,
                "quality_score": 8,
                "learning_objective": "Advanced queue variations"
            },
            {
                "text": "In a hash table, what happens when two keys produce the same hash value?",
                "options": ["Error occurs", "Data is lost", "Collision handling is needed", "Automatic resize"],
                "answer": "Collision handling is needed",
                "difficulty": Difficulty.MEDIUM,
                "quality_score": 9,
                "learning_objective": "Hash table collision management"
            }
        ],
        "subjective": [
            {
                "text": "Explain the difference between arrays and linked lists. Discuss their advantages and disadvantages in terms of memory usage and time complexity for common operations.",
                "difficulty": Difficulty.MEDIUM,
                "quality_score": 9,
                "marks": 10,
                "learning_objective": "Comparative analysis of fundamental data structures",
                "expected_points": [
                    "Memory allocation differences (contiguous vs non-contiguous)",
                    "Time complexity for access, insertion, deletion",
                    "Memory overhead considerations",
                    "Cache performance implications"
                ]
            },
            {
                "text": "Design and implement a stack using arrays. Include all basic operations (push, pop, peek, isEmpty) and discuss the time and space complexity of each operation.",
                "difficulty": Difficulty.MEDIUM,
                "quality_score": 8,
                "marks": 10,
                "learning_objective": "Implementation of basic data structures",
                "expected_points": [
                    "Array-based stack implementation",
                    "Handling stack overflow/underflow",
                    "Time complexity analysis",
                    "Space complexity discussion"
                ]
            },
            {
                "text": "Compare and contrast Binary Search Trees (BST) and AVL trees. When would you choose one over the other?",
                "difficulty": Difficulty.HARD,
                "quality_score": 9,
                "marks": 10,
                "learning_objective": "Advanced tree structures and balancing",
                "expected_points": [
                    "BST properties and operations",
                    "AVL tree balancing mechanism",
                    "Performance comparison",
                    "Use case scenarios"
                ]
            }
        ]
    },
    
    "algorithms": {
        "mcq": [
            {
                "text": "What is the time complexity of the quicksort algorithm in the average case?",
                "options": ["O(n)", "O(n log n)", "O(n²)", "O(log n)"],
                "answer": "O(n log n)",
                "difficulty": Difficulty.MEDIUM,
                "quality_score": 9,
                "learning_objective": "Sorting algorithm complexity analysis"
            },
            {
                "text": "Which algorithm is used to find the shortest path between all pairs of vertices?",
                "options": ["Dijkstra's Algorithm", "Floyd-Warshall Algorithm", "Kruskal's Algorithm", "DFS"],
                "answer": "Floyd-Warshall Algorithm",
                "difficulty": Difficulty.HARD,
                "quality_score": 8,
                "learning_objective": "Graph algorithms for shortest path problems"
            },
            {
                "text": "What is the space complexity of merge sort?",
                "options": ["O(1)", "O(log n)", "O(n)", "O(n log n)"],
                "answer": "O(n)",
                "difficulty": Difficulty.MEDIUM,
                "quality_score": 8,
                "learning_objective": "Space complexity analysis of sorting algorithms"
            },
            {
                "text": "Which searching algorithm requires the data to be sorted?",
                "options": ["Linear Search", "Binary Search", "Hash Search", "Interpolation Search"],
                "answer": "Binary Search",
                "difficulty": Difficulty.EASY,
                "quality_score": 7,
                "learning_objective": "Prerequisites for search algorithms"
            },
            {
                "text": "What is the worst-case time complexity of bubble sort?",
                "options": ["O(n)", "O(n log n)", "O(n²)", "O(2^n)"],
                "answer": "O(n²)",
                "difficulty": Difficulty.EASY,
                "quality_score": 7,
                "learning_objective": "Basic sorting algorithm complexity"
            }
        ],
        "subjective": [
            {
                "text": "Explain the divide and conquer approach using merge sort as an example. Analyze its time and space complexity.",
                "difficulty": Difficulty.MEDIUM,
                "quality_score": 9,
                "marks": 10,
                "learning_objective": "Divide and conquer paradigm understanding",
                "expected_points": [
                    "Divide and conquer principle",
                    "Merge sort algorithm steps",
                    "Recurrence relation analysis",
                    "Time and space complexity derivation"
                ]
            },
            {
                "text": "Compare iterative and recursive approaches for solving problems. Use the example of calculating factorial to illustrate your points.",
                "difficulty": Difficulty.MEDIUM,
                "quality_score": 8,
                "marks": 10,
                "learning_objective": "Algorithmic paradigm comparison",
                "expected_points": [
                    "Iterative vs recursive implementation",
                    "Memory usage comparison",
                    "Performance considerations",
                    "When to choose each approach"
                ]
            }
        ]
    },
    
    "object_oriented_programming": {
        "mcq": [
            {
                "text": "Which principle of OOP allows a class to inherit properties from another class?",
                "options": ["Encapsulation", "Inheritance", "Polymorphism", "Abstraction"],
                "answer": "Inheritance",
                "difficulty": Difficulty.EASY,
                "quality_score": 8,
                "learning_objective": "Basic OOP principles"
            },
            {
                "text": "What is method overloading?",
                "options": ["Same method name, different parameters", "Same method name, same parameters", "Different method name, same parameters", "Inheriting methods from parent class"],
                "answer": "Same method name, different parameters",
                "difficulty": Difficulty.MEDIUM,
                "quality_score": 8,
                "learning_objective": "Polymorphism concepts"
            },
            {
                "text": "Which access modifier makes a member accessible only within the same class?",
                "options": ["public", "private", "protected", "internal"],
                "answer": "private",
                "difficulty": Difficulty.EASY,
                "quality_score": 7,
                "learning_objective": "Encapsulation and access modifiers"
            },
            {
                "text": "What is the purpose of a constructor in a class?",
                "options": ["To destroy objects", "To initialize objects", "To copy objects", "To compare objects"],
                "answer": "To initialize objects",
                "difficulty": Difficulty.EASY,
                "quality_score": 8,
                "learning_objective": "Object lifecycle management"
            }
        ],
        "subjective": [
            {
                "text": "Explain the four fundamental principles of Object-Oriented Programming with real-world examples for each.",
                "difficulty": Difficulty.MEDIUM,
                "quality_score": 9,
                "marks": 10,
                "learning_objective": "Comprehensive OOP understanding",
                "expected_points": [
                    "Encapsulation with examples",
                    "Inheritance with class hierarchies",
                    "Polymorphism with method overriding",
                    "Abstraction with interfaces/abstract classes"
                ]
            }
        ]
    },
    
    "operating_systems": {
        "mcq": [
            {
                "text": "What is the primary function of an operating system?",
                "options": ["Compile programs", "Manage hardware and software resources", "Create databases", "Design user interfaces"],
                "answer": "Manage hardware and software resources",
                "difficulty": Difficulty.EASY,
                "quality_score": 8,
                "learning_objective": "Basic OS concepts"
            },
            {
                "text": "Which scheduling algorithm gives priority to the process with the shortest execution time?",
                "options": ["FCFS", "SJF", "Round Robin", "Priority Scheduling"],
                "answer": "SJF",
                "difficulty": Difficulty.MEDIUM,
                "quality_score": 8,
                "learning_objective": "CPU scheduling algorithms"
            },
            {
                "text": "What is a deadlock in operating systems?",
                "options": ["System crash", "Infinite loop", "Processes waiting indefinitely for resources", "Memory overflow"],
                "answer": "Processes waiting indefinitely for resources",
                "difficulty": Difficulty.MEDIUM,
                "quality_score": 9,
                "learning_objective": "Process synchronization and deadlocks"
            }
        ],
        "subjective": [
            {
                "text": "Explain the concept of virtual memory and its advantages in modern operating systems.",
                "difficulty": Difficulty.MEDIUM,
                "quality_score": 9,
                "marks": 10,
                "learning_objective": "Memory management concepts",
                "expected_points": [
                    "Virtual memory definition and purpose",
                    "Paging mechanism",
                    "Advantages over physical memory",
                    "Memory allocation strategies"
                ]
            }
        ]
    },
    
    "computer_networks": {
        "mcq": [
            {
                "text": "Which layer of the OSI model is responsible for routing?",
                "options": ["Physical", "Data Link", "Network", "Transport"],
                "answer": "Network",
                "difficulty": Difficulty.MEDIUM,
                "quality_score": 8,
                "learning_objective": "OSI model understanding"
            },
            {
                "text": "What is the difference between TCP and UDP?",
                "options": ["TCP is faster", "UDP is connection-oriented", "TCP is reliable, UDP is unreliable", "No difference"],
                "answer": "TCP is reliable, UDP is unreliable",
                "difficulty": Difficulty.MEDIUM,
                "quality_score": 9,
                "learning_objective": "Transport layer protocols"
            }
        ],
        "subjective": [
            {
                "text": "Compare TCP and UDP protocols in detail. Discuss their characteristics, advantages, disadvantages, and appropriate use cases.",
                "difficulty": Difficulty.MEDIUM,
                "quality_score": 9,
                "marks": 10,
                "learning_objective": "Transport layer protocol analysis",
                "expected_points": [
                    "Connection-oriented vs connectionless",
                    "Reliability mechanisms",
                    "Performance characteristics",
                    "Real-world applications"
                ]
            }
        ]
    }
}

def create_cs_question(topic, question_data, q_type):
    """Create a CS Question object from question data"""
    return Question(
        id=f"cs_{uuid.uuid4().hex[:6]}",
        text=question_data["text"],
        type=q_type,
        difficulty=question_data["difficulty"],
        answer=question_data.get("answer", ""),
        marks=question_data.get("marks", 2 if q_type == QuestionType.MULTIPLE_CHOICE else 10),
        options=question_data.get("options"),
        metadata={
            'part': 'A' if q_type == QuestionType.MULTIPLE_CHOICE else 'B',
            'topic': topic,
            'subject': 'computer_science',
            'quality_score': question_data.get("quality_score", 8),
            'learning_objective': question_data.get("learning_objective", ""),
            'expected_points': question_data.get("expected_points", [])
        }
    )

def get_cs_questions_by_topic(topic, q_type, count=5):
    """Get CS questions for a specific topic and type"""
    if topic not in COMPUTER_SCIENCE_BANK:
        return []
    
    type_key = "mcq" if q_type == QuestionType.MULTIPLE_CHOICE else "subjective"
    questions_data = COMPUTER_SCIENCE_BANK[topic].get(type_key, [])
    
    # Return up to 'count' questions
    selected_questions = questions_data[:count]
    
    return [create_cs_question(topic, q_data, q_type) for q_data in selected_questions]

def get_all_cs_topics():
    """Get all available CS topics"""
    return list(COMPUTER_SCIENCE_BANK.keys())
