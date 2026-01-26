"""
Seed Data Script for UniSphere AI

Creates sample courses, chapters, sections, quizzes, and a demo user
for testing and development purposes.

Run with: python -m app.seed_data
"""

from sqlalchemy.orm import Session
from datetime import datetime

from app.database import SessionLocal, engine, Base
from app.models.user import User, UserRole
from app.models.course import Course, Chapter, Section, CourseStatus, ContentType
from app.models.assessment import Quiz, Question, QuizType, QuestionType, DifficultyLevel


def seed_database():
    """Populate database with sample data"""
    db = SessionLocal()
    
    try:
        # Create tables if they don't exist
        Base.metadata.create_all(bind=engine)
        
        # Check if data already exists
        existing_user = db.query(User).filter(User.email == "student@unisphere.ai").first()
        if existing_user:
            print("Seed data already exists. Skipping...")
            return
        
        print("Seeding database with sample data...")
        
        # ==================== Create Users ====================
        
        # Demo Student
        student = User(
            email="student@unisphere.ai",
            hashed_password="$2b$12$LQv3c1yqBWVHxkd0LHAkCOYz6TtxMQJqhN8/X4.5W3QJQG5g5g5g5",  # password: demo123
            is_active=True,
            is_verified=True,
            first_name="Alex",
            last_name="Student",
            role=UserRole.STUDENT,
            institution_id="UNISPHERE-001"
        )
        db.add(student)
        
        # Demo Lecturer
        lecturer = User(
            email="lecturer@unisphere.ai",
            hashed_password="$2b$12$LQv3c1yqBWVHxkd0LHAkCOYz6TtxMQJqhN8/X4.5W3QJQG5g5g5g5",
            is_active=True,
            is_verified=True,
            first_name="Dr. Sarah",
            last_name="Professor",
            role=UserRole.LECTURER,
            institution_id="UNISPHERE-001"
        )
        db.add(lecturer)
        
        # Demo Admin
        admin = User(
            email="admin@unisphere.ai",
            hashed_password="$2b$12$LQv3c1yqBWVHxkd0LHAkCOYz6TtxMQJqhN8/X4.5W3QJQG5g5g5g5",
            is_active=True,
            is_verified=True,
            is_superuser=True,
            first_name="System",
            last_name="Admin",
            role=UserRole.ADMIN,
            institution_id="UNISPHERE-001"
        )
        db.add(admin)
        
        db.flush()  # Get user IDs
        
        print(f"  Created users: student, lecturer, admin")
        
        # ==================== Create Courses ====================
        
        # Course 1: Introduction to AI
        ai_course = Course(
            title="Introduction to Artificial Intelligence",
            description="A comprehensive introduction to AI concepts, machine learning fundamentals, and practical applications. Perfect for beginners looking to understand the AI landscape.",
            instructor_id=lecturer.id,
            status=CourseStatus.PUBLISHED,
            category="Computer Science",
            level="Beginner",
            estimated_duration=480,  # 8 hours
            published_at=datetime.utcnow()
        )
        db.add(ai_course)
        db.flush()
        
        # AI Course Chapters
        ch1 = Chapter(course_id=ai_course.id, title="What is Artificial Intelligence?", description="Understanding the fundamentals of AI", order=1)
        ch2 = Chapter(course_id=ai_course.id, title="Machine Learning Basics", description="Core ML concepts and algorithms", order=2)
        ch3 = Chapter(course_id=ai_course.id, title="Neural Networks", description="Deep learning fundamentals", order=3)
        ch4 = Chapter(course_id=ai_course.id, title="AI Applications", description="Real-world AI use cases", order=4)
        
        db.add_all([ch1, ch2, ch3, ch4])
        db.flush()
        
        # Chapter 1 Sections
        sections = [
            Section(chapter_id=ch1.id, title="History of AI", content_type=ContentType.TEXT, order=1,
                    content_text="""# History of Artificial Intelligence

## The Birth of AI (1950s)

The field of Artificial Intelligence was formally founded in 1956 at the Dartmouth Conference, where John McCarthy coined the term "Artificial Intelligence." The early pioneers believed that machine intelligence was achievable within a generation.

### Key Milestones:
- **1950**: Alan Turing proposes the Turing Test
- **1956**: Dartmouth Conference - AI is born
- **1957**: Frank Rosenblatt creates the Perceptron
- **1966**: ELIZA, the first chatbot, is created

## The AI Winters (1970s-1990s)

The field experienced periods of reduced funding and interest known as "AI Winters" when early promises failed to materialize.

## The Modern Era (2010s-Present)

Deep learning breakthroughs, massive datasets, and powerful GPUs have led to an AI renaissance with practical applications in:
- Computer Vision
- Natural Language Processing
- Autonomous Vehicles
- Healthcare Diagnostics
""",
                    ai_summary="Overview of AI history from 1950s Dartmouth Conference to modern deep learning era.",
                    estimated_duration=15),
            
            Section(chapter_id=ch1.id, title="Types of AI Systems", content_type=ContentType.TEXT, order=2,
                    content_text="""# Types of AI Systems

## Narrow AI (Weak AI)
AI systems designed for specific tasks. This is what we have today.
- Voice assistants (Siri, Alexa)
- Image recognition systems
- Recommendation engines

## General AI (Strong AI)
Hypothetical AI with human-level intelligence across all domains. Not yet achieved.

## Superintelligent AI
AI that surpasses human intelligence. Theoretical and debated.

## By Learning Approach:
1. **Supervised Learning**: Learning from labeled data
2. **Unsupervised Learning**: Finding patterns in unlabeled data
3. **Reinforcement Learning**: Learning through trial and error
""",
                    ai_summary="Classification of AI systems: Narrow AI, General AI, Superintelligent AI, and learning approaches.",
                    estimated_duration=20),
            
            Section(chapter_id=ch1.id, title="AI Ethics and Responsibility", content_type=ContentType.TEXT, order=3,
                    content_text="""# AI Ethics and Responsibility

## Key Ethical Concerns

### Bias and Fairness
AI systems can perpetuate or amplify existing biases in training data, leading to unfair outcomes in hiring, lending, and criminal justice.

### Privacy
AI systems often require large amounts of personal data, raising concerns about surveillance and data protection.

### Transparency
"Black box" AI systems make decisions that are difficult to explain or understand.

### Job Displacement
Automation may eliminate certain jobs while creating others, requiring workforce adaptation.

## Principles for Responsible AI
1. **Transparency**: Explain how AI makes decisions
2. **Fairness**: Ensure equitable outcomes across groups
3. **Privacy**: Protect personal data
4. **Accountability**: Clear responsibility for AI decisions
5. **Human oversight**: Keep humans in the loop
""",
                    ai_summary="Ethical considerations in AI: bias, privacy, transparency, job displacement, and responsible AI principles.",
                    estimated_duration=25),
        ]
        db.add_all(sections)
        
        # Chapter 2 Sections
        ch2_sections = [
            Section(chapter_id=ch2.id, title="What is Machine Learning?", content_type=ContentType.TEXT, order=1,
                    content_text="""# What is Machine Learning?

Machine Learning is a subset of AI that enables computers to learn from data without being explicitly programmed.

## The ML Process
1. **Data Collection**: Gather relevant data
2. **Data Preprocessing**: Clean and prepare data
3. **Model Selection**: Choose appropriate algorithm
4. **Training**: Learn patterns from data
5. **Evaluation**: Test model performance
6. **Deployment**: Use model in production

## Types of Machine Learning

### Supervised Learning
- Classification (spam detection)
- Regression (price prediction)

### Unsupervised Learning
- Clustering (customer segmentation)
- Dimensionality reduction

### Reinforcement Learning
- Game playing (AlphaGo)
- Robotics control
""",
                    ai_summary="Introduction to machine learning: process, types (supervised, unsupervised, reinforcement).",
                    estimated_duration=20),
            
            Section(chapter_id=ch2.id, title="Common ML Algorithms", content_type=ContentType.TEXT, order=2,
                    content_text="""# Common Machine Learning Algorithms

## Linear Regression
Predicts continuous values by fitting a linear equation.
- Use case: House price prediction

## Logistic Regression
Classification algorithm for binary outcomes.
- Use case: Email spam detection

## Decision Trees
Tree-like model of decisions.
- Use case: Customer churn prediction

## Random Forest
Ensemble of decision trees for improved accuracy.
- Use case: Fraud detection

## K-Nearest Neighbors (KNN)
Classifies based on closest training examples.
- Use case: Recommendation systems

## Support Vector Machines (SVM)
Finds optimal hyperplane for classification.
- Use case: Image classification
""",
                    ai_summary="Overview of common ML algorithms: Linear/Logistic Regression, Decision Trees, Random Forest, KNN, SVM.",
                    estimated_duration=30),
        ]
        db.add_all(ch2_sections)
        
        # Chapter 3 Sections
        ch3_sections = [
            Section(chapter_id=ch3.id, title="Introduction to Neural Networks", content_type=ContentType.TEXT, order=1,
                    content_text="""# Introduction to Neural Networks

Neural networks are computing systems inspired by biological neural networks in the brain.

## Basic Structure

### Neurons (Nodes)
Basic processing units that receive inputs, apply weights, and produce outputs.

### Layers
- **Input Layer**: Receives raw data
- **Hidden Layers**: Process information
- **Output Layer**: Produces final result

### Connections (Weights)
Parameters that are learned during training.

## How Neural Networks Learn

1. **Forward Propagation**: Input flows through network
2. **Loss Calculation**: Measure prediction error
3. **Backpropagation**: Calculate gradients
4. **Weight Update**: Adjust weights to reduce error

## Activation Functions
- ReLU (Rectified Linear Unit)
- Sigmoid
- Tanh
- Softmax
""",
                    ai_summary="Neural network fundamentals: neurons, layers, weights, forward/backpropagation, activation functions.",
                    estimated_duration=25),
        ]
        db.add_all(ch3_sections)
        
        db.flush()
        print(f"  Created course: {ai_course.title} with {4} chapters")
        
        # ==================== Create Course 2: Python Programming ====================
        
        python_course = Course(
            title="Python Programming Fundamentals",
            description="Learn Python from scratch. This course covers basic syntax, data structures, functions, and object-oriented programming with hands-on exercises.",
            instructor_id=lecturer.id,
            status=CourseStatus.PUBLISHED,
            category="Programming",
            level="Beginner",
            estimated_duration=600,
            published_at=datetime.utcnow()
        )
        db.add(python_course)
        db.flush()
        
        py_ch1 = Chapter(course_id=python_course.id, title="Getting Started with Python", order=1)
        py_ch2 = Chapter(course_id=python_course.id, title="Data Types and Variables", order=2)
        py_ch3 = Chapter(course_id=python_course.id, title="Control Flow", order=3)
        
        db.add_all([py_ch1, py_ch2, py_ch3])
        db.flush()
        
        py_sections = [
            Section(chapter_id=py_ch1.id, title="Installing Python", content_type=ContentType.TEXT, order=1,
                    content_text="# Installing Python\n\nDownload Python from python.org and follow installation instructions for your OS.",
                    estimated_duration=10),
            Section(chapter_id=py_ch1.id, title="Your First Python Program", content_type=ContentType.TEXT, order=2,
                    content_text='# Your First Program\n\n```python\nprint("Hello, World!")\n```\n\nThis simple program outputs text to the console.',
                    estimated_duration=15),
            Section(chapter_id=py_ch2.id, title="Numbers and Strings", content_type=ContentType.TEXT, order=1,
                    content_text="# Numbers and Strings\n\nPython supports integers, floats, and strings as basic data types.",
                    estimated_duration=20),
        ]
        db.add_all(py_sections)
        db.flush()
        
        print(f"  Created course: {python_course.title}")
        
        # ==================== Create Quizzes ====================
        
        # Quiz for AI Course - Chapter 1
        ai_quiz = Quiz(
            section_id=sections[0].id,  # History of AI section
            title="AI History Quiz",
            description="Test your knowledge of AI history",
            quiz_type=QuizType.PRACTICE,
            passing_score=70,
            time_limit_minutes=10,
            max_attempts=3,
            shuffle_questions=True,
            show_correct_answers=True
        )
        db.add(ai_quiz)
        db.flush()
        
        # Quiz Questions
        questions = [
            Question(
                quiz_id=ai_quiz.id,
                question_text="In what year was the term 'Artificial Intelligence' coined?",
                question_type=QuestionType.MULTIPLE_CHOICE,
                difficulty=DifficultyLevel.EASY,
                options=[
                    {"id": "a", "text": "1943"},
                    {"id": "b", "text": "1950"},
                    {"id": "c", "text": "1956"},
                    {"id": "d", "text": "1965"}
                ],
                correct_answer="c",
                explanation="The term 'Artificial Intelligence' was coined by John McCarthy at the Dartmouth Conference in 1956.",
                points=1,
                order=1
            ),
            Question(
                quiz_id=ai_quiz.id,
                question_text="Who proposed the Turing Test?",
                question_type=QuestionType.MULTIPLE_CHOICE,
                difficulty=DifficultyLevel.EASY,
                options=[
                    {"id": "a", "text": "John McCarthy"},
                    {"id": "b", "text": "Alan Turing"},
                    {"id": "c", "text": "Marvin Minsky"},
                    {"id": "d", "text": "Herbert Simon"}
                ],
                correct_answer="b",
                explanation="Alan Turing proposed the Turing Test in his 1950 paper 'Computing Machinery and Intelligence'.",
                points=1,
                order=2
            ),
            Question(
                quiz_id=ai_quiz.id,
                question_text="What was ELIZA?",
                question_type=QuestionType.MULTIPLE_CHOICE,
                difficulty=DifficultyLevel.MEDIUM,
                options=[
                    {"id": "a", "text": "The first chess-playing computer"},
                    {"id": "b", "text": "An early chatbot program"},
                    {"id": "c", "text": "A neural network"},
                    {"id": "d", "text": "A robotics platform"}
                ],
                correct_answer="b",
                explanation="ELIZA was one of the first chatbots, created by Joseph Weizenbaum at MIT in 1966.",
                points=1,
                order=3
            ),
            Question(
                quiz_id=ai_quiz.id,
                question_text="Which of the following are types of Machine Learning? (Select all that apply)",
                question_type=QuestionType.MULTIPLE_SELECT,
                difficulty=DifficultyLevel.MEDIUM,
                options=[
                    {"id": "a", "text": "Supervised Learning"},
                    {"id": "b", "text": "Unsupervised Learning"},
                    {"id": "c", "text": "Deterministic Learning"},
                    {"id": "d", "text": "Reinforcement Learning"}
                ],
                correct_answer=["a", "b", "d"],
                explanation="The three main types of ML are Supervised, Unsupervised, and Reinforcement Learning.",
                points=2,
                order=4
            ),
            Question(
                quiz_id=ai_quiz.id,
                question_text="The periods of reduced AI funding and interest are called 'AI Winters'.",
                question_type=QuestionType.TRUE_FALSE,
                difficulty=DifficultyLevel.EASY,
                options=[
                    {"id": "true", "text": "True"},
                    {"id": "false", "text": "False"}
                ],
                correct_answer="true",
                explanation="AI Winters refer to periods (1970s and late 1980s) when AI research funding and interest declined significantly.",
                points=1,
                order=5
            ),
        ]
        db.add_all(questions)
        
        print(f"  Created quiz: {ai_quiz.title} with {len(questions)} questions")
        
        # Commit all changes
        db.commit()
        
        print("\nSeed data created successfully!")
        print(f"  - 3 users (student, lecturer, admin)")
        print(f"  - 2 courses with chapters and sections")
        print(f"  - 1 quiz with {len(questions)} questions")
        print("\nDemo credentials:")
        print("  Student: student@unisphere.ai")
        print("  Lecturer: lecturer@unisphere.ai")
        print("  Admin: admin@unisphere.ai")
        print("  Password (all): demo123")
        
    except Exception as e:
        db.rollback()
        print(f"Error seeding database: {e}")
        raise
    finally:
        db.close()


if __name__ == "__main__":
    seed_database()
