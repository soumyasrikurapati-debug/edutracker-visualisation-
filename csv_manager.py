"""
EduTracker - CSV Data Management Module.
Handles permanent data storage in CSV files:
- data/students.csv
- data/academics.csv
- data/skills.csv
- data/projects.csv
- data/achievements.csv
Zero database dependencies (no SQLite, no MySQL). CSV files are the permanent single source of truth.
"""

import os
import csv
import pandas as pd
from datetime import datetime

DATA_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "data")
STUDENTS_FILE = os.path.join(DATA_DIR, "students.csv")
ACADEMICS_FILE = os.path.join(DATA_DIR, "academics.csv")
SKILLS_FILE = os.path.join(DATA_DIR, "skills.csv")
PROJECTS_FILE = os.path.join(DATA_DIR, "projects.csv")
ACHIEVEMENTS_FILE = os.path.join(DATA_DIR, "achievements.csv")

STUDENTS_HEADERS = ["student_id", "name", "roll_number", "department", "email", "phone", "cgpa", "password"]
ACADEMICS_HEADERS = ["academic_id", "student_id", "semester", "subject", "internal_marks", "external_marks", "total_marks", "sgpa", "attendance"]
SKILLS_HEADERS = ["skill_id", "student_id", "skill_name", "proficiency_level"]
PROJECTS_HEADERS = ["project_id", "student_id", "project_name", "description", "technologies", "status"]
ACHIEVEMENTS_HEADERS = ["achievement_id", "student_id", "achievement_name", "category", "description", "date"]


def _ensure_data_dir():
    """Ensure data directory exists."""
    if not os.path.exists(DATA_DIR):
        os.makedirs(DATA_DIR, exist_ok=True)


def _read_csv(filepath):
    """Read a CSV file into a list of dictionaries."""
    _ensure_data_dir()
    if not os.path.exists(filepath):
        return []
    with open(filepath, mode="r", newline="", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        return list(reader)


def _write_csv(filepath, headers, rows):
    """Write rows (list of dicts) atomically to a CSV file."""
    _ensure_data_dir()
    temp_filepath = filepath + ".tmp"
    with open(temp_filepath, mode="w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=headers)
        writer.writeheader()
        writer.writerows(rows)
    # Atomic replace
    if os.path.exists(filepath):
        os.replace(temp_filepath, filepath)
    else:
        os.rename(temp_filepath, filepath)


def _get_next_id(rows, id_key):
    """Get the next integer ID in a list of dicts."""
    max_id = 0
    for r in rows:
        try:
            val = int(r.get(id_key, 0))
            if val > max_id:
                max_id = val
        except (ValueError, TypeError):
            continue
    return str(max_id + 1)


# ===========================================================================
# Initial Data Seeding
# ===========================================================================
def init_csv_files():
    """Create CSV files with rich sample records if they do not already exist."""
    _ensure_data_dir()

    if not os.path.exists(STUDENTS_FILE) or os.stat(STUDENTS_FILE).st_size == 0:
        sample_students = [
            {"student_id": "1", "name": "K. Soumya Sri", "roll_number": "277", "department": "CSE", "email": "soumya@college.edu", "phone": "9876543210", "cgpa": "9.43", "password": "student123"},
            {"student_id": "2", "name": "T. Poojitha", "roll_number": "275", "department": "CSE", "email": "poojitha@college.edu", "phone": "9876543211", "cgpa": "9.10", "password": "student123"},
            {"student_id": "3", "name": "G. Nandini", "roll_number": "276", "department": "CSE", "email": "nandini@college.edu", "phone": "9876543212", "cgpa": "8.45", "password": "student123"},
            {"student_id": "4", "name": "A. Ravi", "roll_number": "278", "department": "ECE", "email": "ravi@college.edu", "phone": "9876543213", "cgpa": "7.70", "password": "student123"},
            {"student_id": "5", "name": "B. Meena", "roll_number": "279", "department": "ECE", "email": "meena@college.edu", "phone": "9876543214", "cgpa": "8.25", "password": "student123"},
            {"student_id": "6", "name": "C. Kiran", "roll_number": "280", "department": "IT", "email": "kiran@college.edu", "phone": "9876543215", "cgpa": "8.83", "password": "student123"},
            {"student_id": "7", "name": "D. Sneha", "roll_number": "281", "department": "IT", "email": "sneha@college.edu", "phone": "9876543216", "cgpa": "8.05", "password": "student123"},
            {"student_id": "8", "name": "E. Arjun", "roll_number": "282", "department": "EEE", "email": "arjun@college.edu", "phone": "9876543217", "cgpa": "7.23", "password": "student123"},
            {"student_id": "9", "name": "F. Lavanya", "roll_number": "283", "department": "EEE", "email": "lavanya@college.edu", "phone": "9876543218", "cgpa": "8.58", "password": "student123"},
            {"student_id": "10", "name": "G. Harsha", "roll_number": "284", "department": "MECH", "email": "harsha@college.edu", "phone": "9876543219", "cgpa": "7.75", "password": "student123"},
            {"student_id": "11", "name": "H. Divya", "roll_number": "285", "department": "CIVIL", "email": "divya@college.edu", "phone": "9876543220", "cgpa": "8.23", "password": "student123"},
            {"student_id": "12", "name": "I. Mohan", "roll_number": "286", "department": "CSE", "email": "mohan@college.edu", "phone": "9876543221", "cgpa": "7.35", "password": "student123"}
        ]
        _write_csv(STUDENTS_FILE, STUDENTS_HEADERS, sample_students)

    if not os.path.exists(ACADEMICS_FILE) or os.stat(ACADEMICS_FILE).st_size == 0:
        sample_academics = [
            # Soumya Sri (id=1)
            {"academic_id": "1", "student_id": "1", "semester": "1", "subject": "Python Programming", "internal_marks": "28", "external_marks": "64", "total_marks": "92", "sgpa": "9.20", "attendance": "96.0"},
            {"academic_id": "2", "student_id": "1", "semester": "2", "subject": "Data Structures", "internal_marks": "29", "external_marks": "65", "total_marks": "94", "sgpa": "9.40", "attendance": "95.5"},
            {"academic_id": "3", "student_id": "1", "semester": "3", "subject": "Database Management", "internal_marks": "29", "external_marks": "66", "total_marks": "95", "sgpa": "9.50", "attendance": "94.0"},
            {"academic_id": "4", "student_id": "1", "semester": "4", "subject": "Machine Learning", "internal_marks": "30", "external_marks": "66", "total_marks": "96", "sgpa": "9.60", "attendance": "95.0"},
            # Poojitha (id=2)
            {"academic_id": "5", "student_id": "2", "semester": "1", "subject": "Python Programming", "internal_marks": "27", "external_marks": "62", "total_marks": "89", "sgpa": "8.90", "attendance": "92.0"},
            {"academic_id": "6", "student_id": "2", "semester": "2", "subject": "Data Structures", "internal_marks": "28", "external_marks": "63", "total_marks": "91", "sgpa": "9.10", "attendance": "93.0"},
            {"academic_id": "7", "student_id": "2", "semester": "3", "subject": "Database Management", "internal_marks": "28", "external_marks": "65", "total_marks": "93", "sgpa": "9.30", "attendance": "91.0"},
            {"academic_id": "8", "student_id": "2", "semester": "4", "subject": "Web Technologies", "internal_marks": "28", "external_marks": "62", "total_marks": "90", "sgpa": "9.00", "attendance": "92.0"},
            # Nandini (id=3)
            {"academic_id": "9", "student_id": "3", "semester": "1", "subject": "Python Programming", "internal_marks": "25", "external_marks": "57", "total_marks": "82", "sgpa": "8.20", "attendance": "88.0"},
            {"academic_id": "10", "student_id": "3", "semester": "2", "subject": "Data Structures", "internal_marks": "26", "external_marks": "59", "total_marks": "85", "sgpa": "8.50", "attendance": "89.0"},
            {"academic_id": "11", "student_id": "3", "semester": "3", "subject": "Web Development", "internal_marks": "27", "external_marks": "60", "total_marks": "87", "sgpa": "8.70", "attendance": "87.0"},
            {"academic_id": "12", "student_id": "3", "semester": "4", "subject": "Cloud Computing", "internal_marks": "26", "external_marks": "58", "total_marks": "84", "sgpa": "8.40", "attendance": "88.0"},
            # Ravi (id=4)
            {"academic_id": "13", "student_id": "4", "semester": "1", "subject": "Basic Electrical", "internal_marks": "22", "external_marks": "52", "total_marks": "74", "sgpa": "7.40", "attendance": "80.0"},
            {"academic_id": "14", "student_id": "4", "semester": "2", "subject": "Electronic Circuits", "internal_marks": "24", "external_marks": "54", "total_marks": "78", "sgpa": "7.80", "attendance": "81.0"},
            {"academic_id": "15", "student_id": "4", "semester": "3", "subject": "Signals & Systems", "internal_marks": "23", "external_marks": "53", "total_marks": "76", "sgpa": "7.60", "attendance": "82.0"},
            {"academic_id": "16", "student_id": "4", "semester": "4", "subject": "Embedded Systems", "internal_marks": "25", "external_marks": "55", "total_marks": "80", "sgpa": "8.00", "attendance": "81.0"},
            # Meena (id=5)
            {"academic_id": "17", "student_id": "5", "semester": "1", "subject": "Electronic Circuits", "internal_marks": "24", "external_marks": "56", "total_marks": "80", "sgpa": "8.00", "attendance": "85.0"},
            {"academic_id": "18", "student_id": "5", "semester": "2", "subject": "Signals & Systems", "internal_marks": "25", "external_marks": "58", "total_marks": "83", "sgpa": "8.30", "attendance": "86.0"},
            {"academic_id": "19", "student_id": "5", "semester": "3", "subject": "Digital Signal Processing", "internal_marks": "24", "external_marks": "57", "total_marks": "81", "sgpa": "8.10", "attendance": "87.0"},
            {"academic_id": "20", "student_id": "5", "semester": "4", "subject": "VLSI Design", "internal_marks": "26", "external_marks": "60", "total_marks": "86", "sgpa": "8.60", "attendance": "86.0"},
            # Kiran (id=6)
            {"academic_id": "21", "student_id": "6", "semester": "1", "subject": "Computer Networks", "internal_marks": "26", "external_marks": "60", "total_marks": "86", "sgpa": "8.60", "attendance": "90.0"},
            {"academic_id": "22", "student_id": "6", "semester": "2", "subject": "Web Development", "internal_marks": "27", "external_marks": "61", "total_marks": "88", "sgpa": "8.80", "attendance": "91.0"},
            {"academic_id": "23", "student_id": "6", "semester": "3", "subject": "Cybersecurity", "internal_marks": "28", "external_marks": "62", "total_marks": "90", "sgpa": "9.00", "attendance": "89.0"},
            {"academic_id": "24", "student_id": "6", "semester": "4", "subject": "Cloud Computing", "internal_marks": "27", "external_marks": "62", "total_marks": "89", "sgpa": "8.90", "attendance": "90.0"},
            # Sneha (id=7)
            {"academic_id": "25", "student_id": "7", "semester": "1", "subject": "Programming in C", "internal_marks": "24", "external_marks": "55", "total_marks": "79", "sgpa": "7.90", "attendance": "84.0"},
            {"academic_id": "26", "student_id": "7", "semester": "2", "subject": "Data Structures", "internal_marks": "25", "external_marks": "56", "total_marks": "81", "sgpa": "8.10", "attendance": "85.0"},
            {"academic_id": "27", "student_id": "7", "semester": "3", "subject": "Database Systems", "internal_marks": "25", "external_marks": "55", "total_marks": "80", "sgpa": "8.00", "attendance": "83.0"},
            {"academic_id": "28", "student_id": "7", "semester": "4", "subject": "Web Development", "internal_marks": "26", "external_marks": "56", "total_marks": "82", "sgpa": "8.20", "attendance": "84.0"},
            # Arjun (id=8)
            {"academic_id": "29", "student_id": "8", "semester": "1", "subject": "Electrical Machines", "internal_marks": "21", "external_marks": "50", "total_marks": "71", "sgpa": "7.10", "attendance": "76.0"},
            {"academic_id": "30", "student_id": "8", "semester": "2", "subject": "Power Systems", "internal_marks": "22", "external_marks": "51", "total_marks": "73", "sgpa": "7.30", "attendance": "75.0"},
            {"academic_id": "31", "student_id": "8", "semester": "3", "subject": "Control Systems", "internal_marks": "21", "external_marks": "49", "total_marks": "70", "sgpa": "7.00", "attendance": "76.0"},
            {"academic_id": "32", "student_id": "8", "semester": "4", "subject": "Power Electronics", "internal_marks": "23", "external_marks": "52", "total_marks": "75", "sgpa": "7.50", "attendance": "77.0"},
            # Lavanya (id=9)
            {"academic_id": "33", "student_id": "9", "semester": "1", "subject": "Electrical Circuits", "internal_marks": "26", "external_marks": "58", "total_marks": "84", "sgpa": "8.40", "attendance": "89.0"},
            {"academic_id": "34", "student_id": "9", "semester": "2", "subject": "Control Systems", "internal_marks": "27", "external_marks": "59", "total_marks": "86", "sgpa": "8.60", "attendance": "90.0"},
            {"academic_id": "35", "student_id": "9", "semester": "3", "subject": "Power Systems", "internal_marks": "26", "external_marks": "59", "total_marks": "85", "sgpa": "8.50", "attendance": "88.0"},
            {"academic_id": "36", "student_id": "9", "semester": "4", "subject": "Smart Grid", "internal_marks": "27", "external_marks": "61", "total_marks": "88", "sgpa": "8.80", "attendance": "89.0"},
            # Harsha (id=10)
            {"academic_id": "37", "student_id": "10", "semester": "1", "subject": "Thermodynamics", "internal_marks": "23", "external_marks": "53", "total_marks": "76", "sgpa": "7.60", "attendance": "80.0"},
            {"academic_id": "38", "student_id": "10", "semester": "2", "subject": "Fluid Mechanics", "internal_marks": "24", "external_marks": "53", "total_marks": "77", "sgpa": "7.70", "attendance": "81.0"},
            {"academic_id": "39", "student_id": "10", "semester": "3", "subject": "Machine Design", "internal_marks": "24", "external_marks": "55", "total_marks": "79", "sgpa": "7.90", "attendance": "79.0"},
            {"academic_id": "40", "student_id": "10", "semester": "4", "subject": "Heat Transfer", "internal_marks": "24", "external_marks": "54", "total_marks": "78", "sgpa": "7.80", "attendance": "80.0"},
            # Divya (id=11)
            {"academic_id": "41", "student_id": "11", "semester": "1", "subject": "Strength of Materials", "internal_marks": "25", "external_marks": "56", "total_marks": "81", "sgpa": "8.10", "attendance": "87.0"},
            {"academic_id": "42", "student_id": "11", "semester": "2", "subject": "Structural Analysis", "internal_marks": "25", "external_marks": "55", "total_marks": "80", "sgpa": "8.00", "attendance": "86.0"},
            {"academic_id": "43", "student_id": "11", "semester": "3", "subject": "Concrete Technology", "internal_marks": "26", "external_marks": "57", "total_marks": "83", "sgpa": "8.30", "attendance": "88.0"},
            {"academic_id": "44", "student_id": "11", "semester": "4", "subject": "Geotechnical Engg", "internal_marks": "26", "external_marks": "59", "total_marks": "85", "sgpa": "8.50", "attendance": "87.0"},
            # Mohan (id=12)
            {"academic_id": "45", "student_id": "12", "semester": "1", "subject": "Python Basics", "internal_marks": "21", "external_marks": "47", "total_marks": "68", "sgpa": "6.80", "attendance": "72.0"},
            {"academic_id": "46", "student_id": "12", "semester": "2", "subject": "Data Structures", "internal_marks": "22", "external_marks": "50", "total_marks": "72", "sgpa": "7.20", "attendance": "73.0"},
            {"academic_id": "47", "student_id": "12", "semester": "3", "subject": "Database Systems", "internal_marks": "23", "external_marks": "52", "total_marks": "75", "sgpa": "7.50", "attendance": "71.0"},
            {"academic_id": "48", "student_id": "12", "semester": "4", "subject": "Operating Systems", "internal_marks": "24", "external_marks": "55", "total_marks": "79", "sgpa": "7.90", "attendance": "72.0"}
        ]
        _write_csv(ACADEMICS_FILE, ACADEMICS_HEADERS, sample_academics)

    if not os.path.exists(SKILLS_FILE) or os.stat(SKILLS_FILE).st_size == 0:
        sample_skills = [
            {"skill_id": "1", "student_id": "1", "skill_name": "Python", "proficiency_level": "95"},
            {"skill_id": "2", "student_id": "1", "skill_name": "Java", "proficiency_level": "90"},
            {"skill_id": "3", "student_id": "1", "skill_name": "SQL", "proficiency_level": "92"},
            {"skill_id": "4", "student_id": "1", "skill_name": "Data Structures", "proficiency_level": "90"},
            {"skill_id": "5", "student_id": "2", "skill_name": "Java", "proficiency_level": "92"},
            {"skill_id": "6", "student_id": "2", "skill_name": "Python", "proficiency_level": "85"},
            {"skill_id": "7", "student_id": "2", "skill_name": "SQL", "proficiency_level": "80"},
            {"skill_id": "8", "student_id": "3", "skill_name": "JavaScript", "proficiency_level": "85"},
            {"skill_id": "9", "student_id": "3", "skill_name": "Web Development", "proficiency_level": "88"},
            {"skill_id": "10", "student_id": "3", "skill_name": "Python", "proficiency_level": "75"},
            {"skill_id": "11", "student_id": "6", "skill_name": "JavaScript", "proficiency_level": "92"},
            {"skill_id": "12", "student_id": "6", "skill_name": "Web Development", "proficiency_level": "90"},
            {"skill_id": "13", "student_id": "6", "skill_name": "Cybersecurity", "proficiency_level": "80"},
            {"skill_id": "14", "student_id": "4", "skill_name": "Cybersecurity", "proficiency_level": "70"},
            {"skill_id": "15", "student_id": "5", "skill_name": "Python", "proficiency_level": "82"}
        ]
        _write_csv(SKILLS_FILE, SKILLS_HEADERS, sample_skills)

    if not os.path.exists(PROJECTS_FILE) or os.stat(PROJECTS_FILE).st_size == 0:
        sample_projects = [
            {"project_id": "1", "student_id": "1", "project_name": "EduTracker System", "description": "Academic tracking system using Python and Flask", "technologies": "Python, Flask, CSV, Pandas, Matplotlib", "status": "Completed"},
            {"project_id": "2", "student_id": "1", "project_name": "AI Medical Classifier", "description": "Healthcare diagnostic imaging using CNN", "technologies": "Python, TensorFlow, Scikit-learn", "status": "Completed"},
            {"project_id": "3", "student_id": "2", "project_name": "Online Library Portal", "description": "Digital book catalog and issue tracking", "technologies": "Java, Spring Boot, MySQL", "status": "In Progress"},
            {"project_id": "4", "student_id": "3", "project_name": "Student Attendance App", "description": "QR-code based digital attendance tracker", "technologies": "React, Node.js, Express", "status": "Completed"},
            {"project_id": "5", "student_id": "4", "project_name": "Smart Temperature Sensor", "description": "IoT embedded environment monitor", "technologies": "Embedded C, Arduino, ESP8266", "status": "In Progress"},
            {"project_id": "6", "student_id": "5", "project_name": "DSP Signal Filter", "description": "Audio noise filtering laboratory simulation", "technologies": "Python, MATLAB, NumPy", "status": "Completed"},
            {"project_id": "7", "student_id": "6", "project_name": "Cyber Vulnerability Scanner", "description": "Network endpoint security analysis tool", "technologies": "Python, Nmap, WebSockets", "status": "Completed"}
        ]
        _write_csv(PROJECTS_FILE, PROJECTS_HEADERS, sample_projects)

    if not os.path.exists(ACHIEVEMENTS_FILE) or os.stat(ACHIEVEMENTS_FILE).st_size == 0:
        sample_achievements = [
            {"achievement_id": "1", "student_id": "1", "achievement_name": "First Prize in Smart College Hackathon", "category": "Hackathon", "description": "Awarded 1st place among 40 participating teams", "date": "2026-03-15"},
            {"achievement_id": "2", "student_id": "1", "achievement_name": "Python Data Science Specialization", "category": "Certificate", "description": "Completed online professional certification with honours", "date": "2026-02-10"},
            {"achievement_id": "3", "student_id": "1", "achievement_name": "Best Academic Performance Award", "category": "Award", "description": "Recognized for highest department CGPA in Semester 4", "date": "2026-05-20"},
            {"achievement_id": "4", "student_id": "2", "achievement_name": "National Coding Competition Finalist", "category": "Competition", "description": "Ranked in top 5% nationally", "date": "2026-04-12"},
            {"achievement_id": "5", "student_id": "3", "achievement_name": "Web Dev Workshop Presenter", "category": "Workshop", "description": "Conducted a peer-learning workshop on modern CSS & JS", "date": "2026-01-22"},
            {"achievement_id": "6", "student_id": "6", "achievement_name": "Cyber Defense Challenge 2nd Place", "category": "Competition", "description": "Secured 2nd rank in inter-college capture the flag", "date": "2026-03-30"}
        ]
        _write_csv(ACHIEVEMENTS_FILE, ACHIEVEMENTS_HEADERS, sample_achievements)


# ===========================================================================
# Students CSV CRUD
# ===========================================================================
def get_all_students(search=None, dept=None, min_cgpa=None):
    """Retrieve all students from students.csv with optional search & filter."""
    rows = _read_csv(STUDENTS_FILE)
    filtered = []
    for r in rows:
        # Search filter
        if search:
            s = search.lower().strip()
            if s not in r["name"].lower() and s not in r["roll_number"].lower() and s not in r["department"].lower():
                continue
        # Department filter
        if dept and dept != "All":
            if r["department"].upper() != dept.upper():
                continue
        # Min CGPA filter
        if min_cgpa:
            try:
                cgpa_val = float(r.get("cgpa", 0))
                if cgpa_val < float(min_cgpa):
                    continue
            except ValueError:
                pass
        filtered.append(r)
    return filtered


def get_student_by_id(student_id):
    """Get a single student dictionary by student_id."""
    for r in _read_csv(STUDENTS_FILE):
        if str(r.get("student_id")) == str(student_id):
            return r
    return None


def get_student_by_roll(roll_number):
    """Get a single student dictionary by roll_number."""
    for r in _read_csv(STUDENTS_FILE):
        if str(r.get("roll_number")).strip() == str(roll_number).strip():
            return r
    return None


def add_student(name, roll_number, department, email, phone, password="student123", initial_cgpa="0.00"):
    """
    Add a new student to students.csv.
    Validates roll_number uniqueness to prevent duplicates.
    """
    rows = _read_csv(STUDENTS_FILE)
    roll_clean = str(roll_number).strip()
    
    # Check duplicate
    for r in rows:
        if r.get("roll_number", "").strip().lower() == roll_clean.lower():
            return False, f"Student with Roll Number '{roll_clean}' already exists."

    new_id = _get_next_id(rows, "student_id")
    new_student = {
        "student_id": new_id,
        "name": name.strip(),
        "roll_number": roll_clean,
        "department": department.strip().upper(),
        "email": email.strip() or f"{roll_clean}@college.edu",
        "phone": phone.strip() or "N/A",
        "cgpa": str(initial_cgpa),
        "password": password.strip() or "student123"
    }
    rows.append(new_student)
    _write_csv(STUDENTS_FILE, STUDENTS_HEADERS, rows)
    return True, new_id


def update_student(student_id, name, department, email, phone):
    """Update student basic information in students.csv."""
    rows = _read_csv(STUDENTS_FILE)
    updated = False
    for r in rows:
        if str(r.get("student_id")) == str(student_id):
            r["name"] = name.strip()
            r["department"] = department.strip().upper()
            r["email"] = email.strip()
            r["phone"] = phone.strip()
            updated = True
            break
    if updated:
        _write_csv(STUDENTS_FILE, STUDENTS_HEADERS, rows)
        return True, "Student updated successfully."
    return False, "Student not found."


def delete_student(student_id):
    """
    Delete student from students.csv and cascade delete their
    academics, skills, projects, and achievements from other CSV files.
    """
    sid = str(student_id)
    # 1. Delete from students.csv
    students = [r for r in _read_csv(STUDENTS_FILE) if str(r.get("student_id")) != sid]
    _write_csv(STUDENTS_FILE, STUDENTS_HEADERS, students)

    # 2. Delete from academics.csv
    academics = [r for r in _read_csv(ACADEMICS_FILE) if str(r.get("student_id")) != sid]
    _write_csv(ACADEMICS_FILE, ACADEMICS_HEADERS, academics)

    # 3. Delete from skills.csv
    skills = [r for r in _read_csv(SKILLS_FILE) if str(r.get("student_id")) != sid]
    _write_csv(SKILLS_FILE, SKILLS_HEADERS, skills)

    # 4. Delete from projects.csv
    projects = [r for r in _read_csv(PROJECTS_FILE) if str(r.get("student_id")) != sid]
    _write_csv(PROJECTS_FILE, PROJECTS_HEADERS, projects)

    # 5. Delete from achievements.csv
    achievements = [r for r in _read_csv(ACHIEVEMENTS_FILE) if str(r.get("student_id")) != sid]
    _write_csv(ACHIEVEMENTS_FILE, ACHIEVEMENTS_HEADERS, achievements)

    return True, "Student and all associated records deleted successfully."


# ===========================================================================
# Academics CSV CRUD & CGPA Calculation
# ===========================================================================
def get_academics_by_student(student_id):
    """Get all academic records for a student sorted by semester."""
    sid = str(student_id)
    rows = [r for r in _read_csv(ACADEMICS_FILE) if str(r.get("student_id")) == sid]
    try:
        rows.sort(key=lambda x: int(x.get("semester", 1)))
    except ValueError:
        pass
    return rows


def get_all_academics():
    """Retrieve all academic records across all students."""
    return _read_csv(ACADEMICS_FILE)


def add_academic_record(student_id, semester, subject, internal_marks, external_marks, attendance):
    """
    Add a new academic subject record.
    Calculates total marks (internal + external) and SGPA.
    Recalculates the student's overall CGPA in students.csv.
    """
    rows = _read_csv(ACADEMICS_FILE)
    new_id = _get_next_id(rows, "academic_id")

    try:
        i_marks = float(internal_marks)
        e_marks = float(external_marks)
        total = round(i_marks + e_marks, 1)
        # SGPA: scale of 10 based on total marks out of 100
        sgpa_val = round(min(10.0, max(0.0, total / 10.0)), 2)
        att_val = round(float(attendance), 1)
    except (ValueError, TypeError):
        return False, "Marks and attendance must be valid numeric values."

    record = {
        "academic_id": new_id,
        "student_id": str(student_id),
        "semester": str(semester),
        "subject": subject.strip(),
        "internal_marks": str(i_marks),
        "external_marks": str(e_marks),
        "total_marks": str(total),
        "sgpa": str(sgpa_val),
        "attendance": str(att_val)
    }
    rows.append(record)
    _write_csv(ACADEMICS_FILE, ACADEMICS_HEADERS, rows)

    # Recalculate CGPA in students.csv
    recalculate_student_cgpa(student_id)
    return True, new_id


def delete_academic_record(academic_id):
    """Delete an academic record and recalculate student CGPA."""
    rows = _read_csv(ACADEMICS_FILE)
    target_student_id = None
    remaining = []
    for r in rows:
        if str(r.get("academic_id")) == str(academic_id):
            target_student_id = r.get("student_id")
        else:
            remaining.append(r)
    _write_csv(ACADEMICS_FILE, ACADEMICS_HEADERS, remaining)

    if target_student_id:
        recalculate_student_cgpa(target_student_id)
    return True, "Academic record removed."


def recalculate_student_cgpa(student_id):
    """
    Documented Calculation Method:
    CGPA is calculated as the arithmetic mean of all semester SGPAs:
    CGPA = (Sum of all subject SGPAs) / (Total subject records count)
    The updated CGPA is permanently written back to students.csv.
    """
    sid = str(student_id)
    records = [r for r in _read_csv(ACADEMICS_FILE) if str(r.get("student_id")) == sid]
    if not records:
        return "0.00"

    sgpas = []
    for r in records:
        try:
            sgpas.append(float(r.get("sgpa", 0)))
        except ValueError:
            pass

    cgpa = round(sum(sgpas) / len(sgpas), 2) if sgpas else 0.00
    cgpa_str = f"{cgpa:.2f}"

    # Update in students.csv
    students = _read_csv(STUDENTS_FILE)
    for s in students:
        if str(s.get("student_id")) == sid:
            s["cgpa"] = cgpa_str
            break
    _write_csv(STUDENTS_FILE, STUDENTS_HEADERS, students)
    return cgpa_str


# ===========================================================================
# Skills CSV CRUD
# ===========================================================================
def get_skills_by_student(student_id):
    """Retrieve skills for a student."""
    sid = str(student_id)
    return [r for r in _read_csv(SKILLS_FILE) if str(r.get("student_id")) == sid]


def add_skill(student_id, skill_name, proficiency_level):
    """Add a skill entry to skills.csv."""
    rows = _read_csv(SKILLS_FILE)
    new_id = _get_next_id(rows, "skill_id")
    try:
        level = int(proficiency_level)
        level = max(0, min(100, level))
    except (ValueError, TypeError):
        level = 80

    record = {
        "skill_id": new_id,
        "student_id": str(student_id),
        "skill_name": skill_name.strip(),
        "proficiency_level": str(level)
    }
    rows.append(record)
    _write_csv(SKILLS_FILE, SKILLS_HEADERS, rows)
    return True, new_id


def delete_skill(skill_id):
    """Delete a skill from skills.csv."""
    rows = [r for r in _read_csv(SKILLS_FILE) if str(r.get("skill_id")) != str(skill_id)]
    _write_csv(SKILLS_FILE, SKILLS_HEADERS, rows)
    return True, "Skill deleted."


# ===========================================================================
# Projects CSV CRUD
# ===========================================================================
def get_projects_by_student(student_id):
    """Retrieve all projects for a student."""
    sid = str(student_id)
    return [r for r in _read_csv(PROJECTS_FILE) if str(r.get("student_id")) == sid]


def add_project(student_id, project_name, description, technologies, status="In Progress"):
    """Add a project to projects.csv."""
    rows = _read_csv(PROJECTS_FILE)
    new_id = _get_next_id(rows, "project_id")
    record = {
        "project_id": new_id,
        "student_id": str(student_id),
        "project_name": project_name.strip(),
        "description": description.strip(),
        "technologies": technologies.strip(),
        "status": status.strip()
    }
    rows.append(record)
    _write_csv(PROJECTS_FILE, PROJECTS_HEADERS, rows)
    return True, new_id


def delete_project(project_id):
    """Delete a project from projects.csv."""
    rows = [r for r in _read_csv(PROJECTS_FILE) if str(r.get("project_id")) != str(project_id)]
    _write_csv(PROJECTS_FILE, PROJECTS_HEADERS, rows)
    return True, "Project deleted."


# ===========================================================================
# Achievements CSV CRUD
# ===========================================================================
def get_achievements_by_student(student_id):
    """Retrieve achievements for a student."""
    sid = str(student_id)
    return [r for r in _read_csv(ACHIEVEMENTS_FILE) if str(r.get("student_id")) == sid]


def add_achievement(student_id, achievement_name, category, description, date=None):
    """Add an achievement to achievements.csv."""
    rows = _read_csv(ACHIEVEMENTS_FILE)
    new_id = _get_next_id(rows, "achievement_id")
    if not date:
        date = datetime.now().strftime("%Y-%m-%d")

    record = {
        "achievement_id": new_id,
        "student_id": str(student_id),
        "achievement_name": achievement_name.strip(),
        "category": category.strip(),
        "description": description.strip(),
        "date": date
    }
    rows.append(record)
    _write_csv(ACHIEVEMENTS_FILE, ACHIEVEMENTS_HEADERS, rows)
    return True, new_id


def delete_achievement(achievement_id):
    """Delete an achievement from achievements.csv."""
    rows = [r for r in _read_csv(ACHIEVEMENTS_FILE) if str(r.get("achievement_id")) != str(achievement_id)]
    _write_csv(ACHIEVEMENTS_FILE, ACHIEVEMENTS_HEADERS, rows)
    return True, "Achievement deleted."


# ===========================================================================
# Analytics Summary using Pandas (Reads CSV files)
# ===========================================================================
def get_analytics_summary():
    """Compute overall student analytics using Pandas DataFrames directly from CSVs."""
    _ensure_data_dir()
    df_students = pd.read_csv(STUDENTS_FILE) if os.path.exists(STUDENTS_FILE) else pd.DataFrame()
    df_academics = pd.read_csv(ACADEMICS_FILE) if os.path.exists(ACADEMICS_FILE) else pd.DataFrame()
    df_projects = pd.read_csv(PROJECTS_FILE) if os.path.exists(PROJECTS_FILE) else pd.DataFrame()
    df_skills = pd.read_csv(SKILLS_FILE) if os.path.exists(SKILLS_FILE) else pd.DataFrame()
    df_achievements = pd.read_csv(ACHIEVEMENTS_FILE) if os.path.exists(ACHIEVEMENTS_FILE) else pd.DataFrame()

    total_students = len(df_students)
    avg_cgpa = round(float(df_students['cgpa'].astype(float).mean()), 2) if not df_students.empty else 0.0
    highest_cgpa = round(float(df_students['cgpa'].astype(float).max()), 2) if not df_students.empty else 0.0
    lowest_cgpa = round(float(df_students['cgpa'].astype(float).min()), 2) if not df_students.empty else 0.0
    avg_attendance = round(float(df_academics['attendance'].astype(float).mean()), 1) if not df_academics.empty else 0.0
    completed_projects = int((df_projects['status'].str.lower() == 'completed').sum()) if not df_projects.empty else 0

    return {
        "total_students": total_students,
        "avg_cgpa": avg_cgpa,
        "highest_cgpa": highest_cgpa,
        "lowest_cgpa": lowest_cgpa,
        "avg_attendance": avg_attendance,
        "completed_projects": completed_projects,
        "total_skills": len(df_skills),
        "total_achievements": len(df_achievements)
    }
