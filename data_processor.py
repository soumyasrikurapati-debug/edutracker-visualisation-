"""
EduTracker - Data Processing and Analysis Module using Python and Pandas.
Handles DataFrame conversions, statistical computations, CSV/JSON operations, and data validation.
"""

import sqlite3
import pandas as pd
import numpy as np
import io
import json
from datetime import datetime

DB_FILE = "edutracker.db"

def get_db_connection(db_path=DB_FILE):
    """Create and return a SQLite database connection with row factory."""
    con = sqlite3.connect(db_path)
    con.row_factory = sqlite3.Row
    return con


def calculate_grade(marks):
    """Assign letter grade based on marks."""
    try:
        m = float(marks)
    except (ValueError, TypeError):
        return "F"
    if m >= 90:
        return "A+"
    elif m >= 80:
        return "A"
    elif m >= 70:
        return "B"
    elif m >= 60:
        return "C"
    elif m >= 50:
        return "D"
    return "F"


def get_students_dataframe(dept=None, subject=None, search=None, db_path=DB_FILE):
    """
    Fetch student records from SQLite and convert to a Pandas DataFrame.
    Filters and fills missing values cleanly.
    """
    con = get_db_connection(db_path)
    try:
        query = """
        SELECT 
            s.id,
            s.roll,
            s.name,
            s.dept,
            s.sem,
            s.email,
            COALESCE(s.subject, 'General Engineering') AS subject,
            COALESCE(s.marks, 75.0) AS marks,
            COALESCE(s.grade, 'B') AS grade,
            COALESCE(s.attendance, 80.0) AS attendance,
            COALESCE(s.assignment_status, 'In Progress') AS assignment_status,
            COALESCE((SELECT AVG(sgpa) FROM semesters WHERE student_id = s.id), 8.0) AS cgpa,
            (SELECT COUNT(*) FROM skills WHERE student_id = s.id) AS skills_count,
            (SELECT name FROM projects WHERE student_id = s.id LIMIT 1) AS project_name,
            (SELECT status FROM projects WHERE student_id = s.id LIMIT 1) AS project_status,
            (SELECT COUNT(*) FROM achievements WHERE student_id = s.id) AS achievements_count
        FROM students s
        ORDER BY s.roll ASC
        """
        df = pd.read_sql_query(query, con)
    finally:
        con.close()

    if df.empty:
        return pd.DataFrame(columns=[
            'id', 'roll', 'name', 'dept', 'sem', 'email', 'subject', 'marks', 
            'grade', 'attendance', 'assignment_status', 'cgpa'
        ])

    # Ensure types
    df['marks'] = pd.to_numeric(df['marks'], errors='coerce').fillna(0.0)
    df['attendance'] = pd.to_numeric(df['attendance'], errors='coerce').fillna(0.0)
    df['cgpa'] = pd.to_numeric(df['cgpa'], errors='coerce').round(2)
    
    # Recalculate/normalize grade
    df['grade'] = df['marks'].apply(calculate_grade)

    # Apply filters in Pandas
    if dept and dept != "All":
        df = df[df['dept'].str.upper() == dept.upper()]
    if subject and subject != "All":
        df = df[df['subject'].str.lower() == subject.lower()]
    if search:
        s = search.lower()
        mask = (
            df['name'].str.lower().str.contains(s, na=False) |
            df['roll'].str.lower().str.contains(s, na=False) |
            df['dept'].str.lower().str.contains(s, na=False) |
            df['subject'].str.lower().str.contains(s, na=False)
        )
        df = df[mask]

    return df


def calculate_kpis(df):
    """
    Perform key statistical calculations using Pandas:
    Total Students, Average Marks, Highest Marks, Lowest Marks,
    Average Attendance, and Completed Assignments.
    """
    if df.empty:
        return {
            "total_students": 0,
            "average_marks": 0.0,
            "highest_marks": 0.0,
            "lowest_marks": 0.0,
            "average_attendance": 0.0,
            "completed_assignments": 0,
            "pending_assignments": 0,
            "in_progress_assignments": 0,
            "completion_rate": 0.0
        }

    total = int(df['id'].count())
    avg_marks = round(float(df['marks'].mean()), 2)
    max_marks = round(float(df['marks'].max()), 2)
    min_marks = round(float(df['marks'].min()), 2)
    avg_att = round(float(df['attendance'].mean()), 2)

    completed = int((df['assignment_status'].str.strip().str.lower() == 'completed').sum())
    pending = int((df['assignment_status'].str.strip().str.lower() == 'pending').sum())
    in_progress = int((df['assignment_status'].str.strip().str.lower() == 'in progress').sum())
    completion_rate = round((completed / total * 100), 1) if total > 0 else 0.0

    return {
        "total_students": total,
        "average_marks": avg_marks,
        "highest_marks": max_marks,
        "lowest_marks": min_marks,
        "average_attendance": avg_att,
        "completed_assignments": completed,
        "pending_assignments": pending,
        "in_progress_assignments": in_progress,
        "completion_rate": completion_rate
    }


def get_subject_wise_summary(df):
    """Calculate subject-wise average, min, max marks, and student count using Pandas."""
    if df.empty:
        return []
    
    summary = df.groupby('subject').agg(
        student_count=('id', 'count'),
        avg_marks=('marks', 'mean'),
        max_marks=('marks', 'max'),
        min_marks=('marks', 'min'),
        avg_attendance=('attendance', 'mean')
    ).reset_index()

    summary['avg_marks'] = summary['avg_marks'].round(2)
    summary['max_marks'] = summary['max_marks'].round(1)
    summary['min_marks'] = summary['min_marks'].round(1)
    summary['avg_attendance'] = summary['avg_attendance'].round(1)
    summary = summary.sort_values(by='avg_marks', ascending=False)
    return summary.to_dict(orient="records")


def get_statistical_report(df):
    """Generate in-depth descriptive statistics using Pandas."""
    if df.empty:
        return {}
    
    marks_desc = df['marks'].describe().round(2).to_dict()
    att_desc = df['attendance'].describe().round(2).to_dict()
    
    # Department breakdown
    dept_summary = df.groupby('dept').agg(
        students=('id', 'count'),
        avg_marks=('marks', 'mean'),
        avg_att=('attendance', 'mean'),
        completed_assignments=('assignment_status', lambda s: (s.str.lower() == 'completed').sum())
    ).reset_index()
    dept_summary['avg_marks'] = dept_summary['avg_marks'].round(2)
    dept_summary['avg_att'] = dept_summary['avg_att'].round(1)

    # Grade breakdown
    grade_order = ['A+', 'A', 'B', 'C', 'D', 'F']
    grade_counts = df['grade'].value_counts().to_dict()
    grade_distribution = [{"grade": g, "count": grade_counts.get(g, 0)} for g in grade_order if grade_counts.get(g, 0) > 0]

    return {
        "marks_stats": marks_desc,
        "attendance_stats": att_desc,
        "department_summary": dept_summary.to_dict(orient="records"),
        "grade_distribution": grade_distribution,
        "top_performers": df.nlargest(5, 'marks')[['roll', 'name', 'dept', 'subject', 'marks', 'grade', 'attendance']].to_dict(orient="records"),
        "attendance_alerts": df[df['attendance'] < 75][['roll', 'name', 'dept', 'attendance', 'marks']].to_dict(orient="records")
    }


def export_dataframe_to_csv(df):
    """Export student records into standard CSV format using Pandas."""
    export_cols = ['roll', 'name', 'dept', 'sem', 'email', 'subject', 'marks', 'grade', 'attendance', 'assignment_status']
    # Map headers to user-friendly titles
    rename_map = {
        'roll': 'Student ID',
        'name': 'Student Name',
        'dept': 'Department',
        'sem': 'Semester',
        'email': 'Email',
        'subject': 'Subject',
        'marks': 'Marks',
        'grade': 'Grade',
        'attendance': 'Attendance %',
        'assignment_status': 'Assignment Status'
    }
    present_cols = [c for c in export_cols if c in df.columns]
    out_df = df[present_cols].rename(columns=rename_map)
    return out_df.to_csv(index=False)


def export_dataframe_to_json(df):
    """Export student academic records into structured JSON format."""
    kpis = calculate_kpis(df)
    records = []
    for _, r in df.iterrows():
        records.append({
            "student_id": str(r.get("roll", "")),
            "student_name": str(r.get("name", "")),
            "department": str(r.get("dept", "")),
            "semester": int(r.get("sem", 1)),
            "email": str(r.get("email", "")),
            "subject": str(r.get("subject", "")),
            "marks": float(r.get("marks", 0.0)),
            "grade": str(r.get("grade", "")),
            "attendance": float(r.get("attendance", 0.0)),
            "assignment_status": str(r.get("assignment_status", "Pending")),
            "cgpa": float(r.get("cgpa", 0.0))
        })
    
    data = {
        "system": "EduTracker - Student Academic & Achievement Tracking System",
        "description": "Complete Data Visualization and Processing (DVP) Academic Records",
        "generated_at": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        "summary": kpis,
        "students": records
    }
    return data


def validate_and_import_csv(file_storage, db_path=DB_FILE):
    """
    Read uploaded CSV with Pandas, validate required fields and constraints,
    and insert or update records into the SQLite database.
    Returns: (success: bool, message: str, details: dict)
    """
    try:
        df_upload = pd.read_csv(file_storage)
    except Exception as e:
        return False, f"Failed to read CSV file: {str(e)}", {}

    # Normalize column names
    col_map = {}
    for col in df_upload.columns:
        norm = col.strip().lower().replace(" ", "_").replace("%", "").strip("_")
        col_map[col] = norm
    df_upload = df_upload.rename(columns=col_map)

    # Map possible synonyms to standard keys
    synonyms = {
        'student_id': 'roll', 'roll_no': 'roll', 'roll_number': 'roll', 'id_number': 'roll',
        'student_name': 'name', 'full_name': 'name',
        'department': 'dept', 'branch': 'dept',
        'semester': 'sem',
        'score': 'marks', 'percentage': 'marks',
        'attendance_percentage': 'attendance', 'att': 'attendance',
        'status': 'assignment_status', 'assignment': 'assignment_status'
    }
    for old, new in synonyms.items():
        if old in df_upload.columns and new not in df_upload.columns:
            df_upload = df_upload.rename(columns={old: new})

    # Validate essential columns
    required = ['roll', 'name']
    missing = [r for r in required if r not in df_upload.columns]
    if missing:
        return False, f"Missing required columns in CSV: {', '.join(missing)}. Required: Student ID (roll), Student Name (name).", {}

    con = get_db_connection(db_path)
    cur = con.cursor()
    
    added_count = 0
    updated_count = 0
    errors = []
    
    # Process each row with Pandas iteration
    for idx, row in df_upload.iterrows():
        row_num = idx + 2
        roll = str(row.get('roll', '')).strip().split('.')[0]
        name = str(row.get('name', '')).strip()

        if not roll or not name:
            errors.append(f"Row {row_num}: Student ID and Name cannot be empty.")
            continue

        dept = str(row.get('dept', 'CSE')).strip().upper() or 'CSE'
        try:
            sem = int(float(row.get('sem', 1)))
        except (ValueError, TypeError):
            sem = 1

        email = str(row.get('email', f"{roll}@college.edu")).strip()
        if not email or email == 'nan':
            email = f"{roll}@college.edu"

        # Validate numeric marks
        try:
            marks = float(row.get('marks', 75.0))
            if marks < 0 or marks > 100:
                errors.append(f"Row {row_num} ({roll}): Marks must be between 0 and 100. Defaulted to 75.0.")
                marks = max(0.0, min(100.0, marks))
        except (ValueError, TypeError):
            marks = 75.0

        # Validate numeric attendance
        try:
            attendance = float(row.get('attendance', 80.0))
            if attendance < 0 or attendance > 100:
                attendance = max(0.0, min(100.0, attendance))
        except (ValueError, TypeError):
            attendance = 80.0

        subject = str(row.get('subject', 'Python Programming')).strip()
        if not subject or subject == 'nan':
            subject = 'Python Programming'

        grade = str(row.get('grade', '')).strip()
        if not grade or grade == 'nan':
            grade = calculate_grade(marks)

        assign_status = str(row.get('assignment_status', 'In Progress')).strip().title()
        if assign_status not in ['Completed', 'Pending', 'In Progress']:
            assign_status = 'In Progress'

        # Check for existing student ID to avoid unwanted duplicate errors
        existing = cur.execute("SELECT id FROM students WHERE roll = ?", (roll,)).fetchone()
        
        try:
            if existing:
                student_id = existing['id']
                cur.execute("""
                    UPDATE students 
                    SET name=?, dept=?, sem=?, email=?, attendance=?, subject=?, marks=?, grade=?, assignment_status=?
                    WHERE id=?
                """, (name, dept, sem, email, attendance, subject, marks, grade, assign_status, student_id))
                updated_count += 1
            else:
                cur.execute("""
                    INSERT INTO students(roll, name, dept, sem, email, attendance, password, subject, marks, grade, assignment_status)
                    VALUES (?, ?, ?, ?, ?, ?, 'student123', ?, ?, ?, ?)
                """, (roll, name, dept, sem, email, attendance, subject, marks, grade, assign_status))
                updated_count_sid = cur.lastrowid
                # Insert a default semester SGPA based on marks
                sgpa_val = round(min(10.0, max(4.0, marks / 10.0)), 2)
                cur.execute("INSERT INTO semesters(student_id, sem, sgpa) VALUES (?, ?, ?)", (updated_count_sid, sem, sgpa_val))
                added_count += 1
        except Exception as ex:
            errors.append(f"Row {row_num} ({roll}): Database error: {str(ex)}")

    con.commit()
    con.close()

    total_processed = added_count + updated_count
    msg = f"Processed {total_processed} student record(s): {added_count} added, {updated_count} updated."
    if errors:
        msg += f" Encountered {len(errors)} warning(s)."

    return True, msg, {
        "added": added_count,
        "updated": updated_count,
        "errors": errors
    }


def get_csv_template():
    """Generate sample CSV template with instructions."""
    template_data = [
        {
            "Student ID": "290",
            "Student Name": "Ananya Sharma",
            "Department": "CSE",
            "Semester": 4,
            "Email": "290@college.edu",
            "Subject": "Python Programming",
            "Marks": 92.5,
            "Grade": "A+",
            "Attendance %": 94.0,
            "Assignment Status": "Completed"
        },
        {
            "Student ID": "291",
            "Student Name": "Vikram Patel",
            "Department": "ECE",
            "Semester": 4,
            "Email": "291@college.edu",
            "Subject": "Signal Processing",
            "Marks": 84.0,
            "Grade": "A",
            "Attendance %": 88.5,
            "Assignment Status": "In Progress"
        },
        {
            "Student ID": "292",
            "Student Name": "Pooja Reddy",
            "Department": "IT",
            "Semester": 4,
            "Email": "292@college.edu",
            "Subject": "Cloud Computing",
            "Marks": 79.0,
            "Grade": "B",
            "Attendance %": 82.0,
            "Assignment Status": "Pending"
        }
    ]
    df = pd.DataFrame(template_data)
    return df.to_csv(index=False)
