"""
EduTracker – CSV-Based Student Academic & Achievement Tracking System
Permanent storage powered completely by CSV files in data/ directory.
Zero database dependencies (no SQLite, no MySQL).
Developed with Python, Flask, CSV handling, HTML5, CSS3, JavaScript, Pandas, and Matplotlib.
"""

import os
import io
from functools import wraps
from flask import (
    Flask, render_template, request, redirect, session,
    url_for, flash, send_file, Response, jsonify
)

import csv_manager as cm
import visualizer as vz

app = Flask(__name__)
app.secret_key = os.environ.get("SECRET_KEY", "edutracker-csv-system-key-2026")


def login_required(f):
    @wraps(f)
    def wrap(*a, **k):
        if "user" not in session:
            flash("Please sign in to access this page.", "info")
            return redirect(url_for("student_login"))
        return f(*a, **k)
    return wrap


def lecturer_required(f):
    @wraps(f)
    def wrap(*a, **k):
        if session.get("role") != "lecturer":
            flash("Access restricted to faculty / administrator accounts.", "error")
            return redirect(url_for("student_dashboard"))
        return f(*a, **k)
    return wrap


# ===========================================================================
# 1. Landing Page & Authentication
# ===========================================================================
@app.route("/")
def index():
    if "user" in session:
        if session.get("role") == "lecturer":
            return redirect(url_for("lecturer_dashboard"))
        return redirect(url_for("student_dashboard"))
    return render_template("index.html", active_page="index")


@app.route("/login/student", methods=["GET", "POST"])
def student_login():
    if request.method == "POST":
        roll = request.form.get("roll_number", "").strip()
        pwd = request.form.get("password", "")

        student = cm.get_student_by_roll(roll)
        if student and student.get("password") == pwd:
            session.update(
                user=student["name"],
                role="student",
                student_id=student["student_id"],
                roll=student["roll_number"]
            )
            flash(f"Welcome back, {student['name']}!", "success")
            return redirect(url_for("student_dashboard"))

        flash("Invalid roll number or password.", "error")
    return render_template("student_login.html", active_page="student_login")


@app.route("/login/lecturer", methods=["GET", "POST"])
def lecturer_login():
    if request.method == "POST":
        user = request.form.get("username", "").strip()
        pwd = request.form.get("password", "")

        if user == "admin" and pwd == "admin123":
            session.update(
                user="Faculty Admin",
                role="lecturer",
                student_id=None,
                roll="admin"
            )
            flash("Signed in successfully as Administrator.", "success")
            return redirect(url_for("lecturer_dashboard"))

        flash("Invalid lecturer credentials.", "error")
    return render_template("lecturer_login.html", active_page="lecturer_login")


@app.route("/logout")
def logout():
    session.clear()
    flash("You have been signed out.", "info")
    return redirect(url_for("index"))


# ===========================================================================
# 2. Dashboards (Student & Lecturer)
# ===========================================================================
@app.route("/student/dashboard")
@login_required
def student_dashboard():
    sid = session.get("student_id")
    student = cm.get_student_by_id(sid) if sid else None
    if not student:
        flash("Student profile not found.", "error")
        return redirect(url_for("logout"))

    academics = cm.get_academics_by_student(sid)
    skills = cm.get_skills_by_student(sid)
    projects = cm.get_projects_by_student(sid)
    achievements = cm.get_achievements_by_student(sid)

    # Average attendance
    att_vals = [float(a["attendance"]) for a in academics if a.get("attendance")]
    avg_att = round(sum(att_vals) / len(att_vals), 1) if att_vals else 0.0

    # Trend chart
    _, trend_chart_b64 = vz.generate_semester_sgpa_trend()

    return render_template(
        "student_dashboard.html",
        active_page="student_dashboard",
        student=student,
        academics=academics,
        skills=skills,
        projects=projects,
        achievements=achievements,
        avg_attendance=avg_att,
        trend_chart_b64=trend_chart_b64
    )


@app.route("/lecturer/dashboard")
@login_required
@lecturer_required
def lecturer_dashboard():
    search = request.args.get("search", "").strip()
    dept = request.args.get("dept", "All")
    min_cgpa = request.args.get("min_cgpa", "").strip()

    students = cm.get_all_students(search=search, dept=dept, min_cgpa=min_cgpa)
    summary = cm.get_analytics_summary()

    return render_template(
        "lecturer_dashboard.html",
        active_page="lecturer_dashboard",
        students=students,
        summary=summary,
        search_query=search,
        selected_dept=dept,
        min_cgpa=min_cgpa
    )


# ===========================================================================
# 3. Student Profile View
# ===========================================================================
@app.route("/student/profile")
@login_required
def student_profile():
    sid = session.get("student_id")
    student = cm.get_student_by_id(sid) if sid else None
    if not student:
        flash("Student record not found.", "error")
        return redirect(url_for("index"))

    academics = cm.get_academics_by_student(sid)
    skills = cm.get_skills_by_student(sid)
    projects = cm.get_projects_by_student(sid)
    achievements = cm.get_achievements_by_student(sid)

    return render_template(
        "student_profile.html",
        active_page="student_profile",
        student=student,
        academics=academics,
        skills=skills,
        projects=projects,
        achievements=achievements
    )


@app.route("/student/profile/<student_id>")
@login_required
@lecturer_required
def view_student_profile(student_id):
    student = cm.get_student_by_id(student_id)
    if not student:
        flash("Student not found.", "error")
        return redirect(url_for("lecturer_dashboard"))

    academics = cm.get_academics_by_student(student_id)
    skills = cm.get_skills_by_student(student_id)
    projects = cm.get_projects_by_student(student_id)
    achievements = cm.get_achievements_by_student(student_id)

    return render_template(
        "student_profile.html",
        active_page="lecturer_dashboard",
        student=student,
        academics=academics,
        skills=skills,
        projects=projects,
        achievements=achievements
    )


# ===========================================================================
# 4. Student Management (CRUD for Lecturer)
# ===========================================================================
@app.route("/students/add", methods=["POST"])
@login_required
@lecturer_required
def add_student():
    name = request.form.get("name", "").strip()
    roll = request.form.get("roll_number", "").strip()
    dept = request.form.get("department", "CSE").strip()
    email = request.form.get("email", "").strip()
    phone = request.form.get("phone", "").strip()

    if not name or not roll:
        flash("Student Name and Roll Number are required.", "error")
        return redirect(url_for("lecturer_dashboard"))

    success, msg = cm.add_student(name, roll, dept, email, phone)
    if success:
        flash(f"Student '{name}' ({roll}) successfully added to students.csv!", "success")
    else:
        flash(msg, "error")

    return redirect(url_for("lecturer_dashboard"))


@app.route("/students/edit", methods=["POST"])
@login_required
@lecturer_required
def edit_student():
    sid = request.form.get("student_id")
    name = request.form.get("name", "").strip()
    dept = request.form.get("department", "").strip()
    email = request.form.get("email", "").strip()
    phone = request.form.get("phone", "").strip()

    success, msg = cm.update_student(sid, name, dept, email, phone)
    if success:
        flash("Student record updated in students.csv.", "success")
    else:
        flash(msg, "error")

    return redirect(url_for("lecturer_dashboard"))


@app.route("/students/delete/<student_id>", methods=["POST"])
@login_required
@lecturer_required
def delete_student(student_id):
    success, msg = cm.delete_student(student_id)
    if success:
        flash("Student and associated CSV records removed permanently.", "info")
    else:
        flash(msg, "error")

    return redirect(url_for("lecturer_dashboard"))


# ===========================================================================
# 5. Academic Performance (CRUD)
# ===========================================================================
@app.route("/academics")
@login_required
def academics():
    students = cm.get_all_students()
    student_map = {s["student_id"]: s for s in students}

    if session.get("role") == "student":
        sid = session.get("student_id")
        raw_academics = cm.get_academics_by_student(sid)
    else:
        raw_academics = cm.get_all_academics()

    academics_list = []
    for a in raw_academics:
        st = student_map.get(a["student_id"], {})
        academics_list.append({
            **a,
            "student_name": st.get("name", "Unknown"),
            "student_roll": st.get("roll_number", "N/A")
        })

    return render_template(
        "academics.html",
        active_page="academics",
        academics=academics_list,
        students=students
    )


@app.route("/academics/add", methods=["POST"])
@login_required
@lecturer_required
def add_academic():
    sid = request.form.get("student_id")
    sem = request.form.get("semester", "1")
    subj = request.form.get("subject", "").strip()
    internal = request.form.get("internal_marks", "0")
    external = request.form.get("external_marks", "0")
    att = request.form.get("attendance", "0")

    success, msg = cm.add_academic_record(sid, sem, subj, internal, external, att)
    if success:
        flash("Academic course marks added to academics.csv and CGPA updated!", "success")
    else:
        flash(msg, "error")

    return redirect(url_for("academics"))


@app.route("/academics/delete/<academic_id>", methods=["POST"])
@login_required
@lecturer_required
def delete_academic(academic_id):
    cm.delete_academic_record(academic_id)
    flash("Course record removed from academics.csv and CGPA recalculated.", "info")
    return redirect(url_for("academics"))


# ===========================================================================
# 6. Skills Management (CRUD)
# ===========================================================================
@app.route("/skills")
@login_required
def skills():
    students = cm.get_all_students()
    student_map = {s["student_id"]: s for s in students}

    if session.get("role") == "student":
        sid = session.get("student_id")
        raw_skills = cm.get_skills_by_student(sid)
    else:
        raw_skills = cm._read_csv(cm.SKILLS_FILE) if os.path.exists(cm.SKILLS_FILE) else []

    skills_list = []
    for s in raw_skills:
        st = student_map.get(s["student_id"], {})
        skills_list.append({
            **s,
            "student_name": st.get("name", "Unknown"),
            "student_roll": st.get("roll_number", "N/A")
        })

    return render_template(
        "skills.html",
        active_page="skills",
        skills=skills_list,
        students=students
    )


@app.route("/skills/add", methods=["POST"])
@login_required
@lecturer_required
def add_skill():
    sid = request.form.get("student_id")
    name = request.form.get("skill_name", "").strip()
    lvl = request.form.get("proficiency_level", "80")

    cm.add_skill(sid, name, lvl)
    flash(f"Skill '{name}' added to skills.csv!", "success")
    return redirect(url_for("skills"))


@app.route("/skills/delete/<skill_id>", methods=["POST"])
@login_required
@lecturer_required
def delete_skill(skill_id):
    cm.delete_skill(skill_id)
    flash("Skill removed from skills.csv.", "info")
    return redirect(url_for("skills"))


# ===========================================================================
# 7. Projects (CRUD)
# ===========================================================================
@app.route("/projects")
@login_required
def projects():
    students = cm.get_all_students()
    student_map = {s["student_id"]: s for s in students}

    if session.get("role") == "student":
        sid = session.get("student_id")
        raw_projects = cm.get_projects_by_student(sid)
    else:
        raw_projects = cm._read_csv(cm.PROJECTS_FILE) if os.path.exists(cm.PROJECTS_FILE) else []

    projects_list = []
    for p in raw_projects:
        st = student_map.get(p["student_id"], {})
        projects_list.append({
            **p,
            "student_name": st.get("name", "Unknown"),
            "student_roll": st.get("roll_number", "N/A")
        })

    return render_template(
        "projects.html",
        active_page="projects",
        projects=projects_list,
        students=students
    )


@app.route("/projects/add", methods=["POST"])
@login_required
@lecturer_required
def add_project():
    sid = request.form.get("student_id")
    name = request.form.get("project_name", "").strip()
    desc = request.form.get("description", "").strip()
    tech = request.form.get("technologies", "").strip()
    status = request.form.get("status", "In Progress")

    cm.add_project(sid, name, desc, tech, status)
    flash(f"Project '{name}' recorded in projects.csv!", "success")
    return redirect(url_for("projects"))


@app.route("/projects/delete/<project_id>", methods=["POST"])
@login_required
@lecturer_required
def delete_project(project_id):
    cm.delete_project(project_id)
    flash("Project removed from projects.csv.", "info")
    return redirect(url_for("projects"))


# ===========================================================================
# 8. Achievements (CRUD)
# ===========================================================================
@app.route("/achievements")
@login_required
def achievements():
    students = cm.get_all_students()
    student_map = {s["student_id"]: s for s in students}

    if session.get("role") == "student":
        sid = session.get("student_id")
        raw_achs = cm.get_achievements_by_student(sid)
    else:
        raw_achs = cm._read_csv(cm.ACHIEVEMENTS_FILE) if os.path.exists(cm.ACHIEVEMENTS_FILE) else []

    achievements_list = []
    for a in raw_achs:
        st = student_map.get(a["student_id"], {})
        achievements_list.append({
            **a,
            "student_name": st.get("name", "Unknown"),
            "student_roll": st.get("roll_number", "N/A")
        })

    return render_template(
        "achievements.html",
        active_page="achievements",
        achievements=achievements_list,
        students=students
    )


@app.route("/achievements/add", methods=["POST"])
@login_required
@lecturer_required
def add_achievement():
    sid = request.form.get("student_id")
    name = request.form.get("achievement_name", "").strip()
    cat = request.form.get("category", "Certificate")
    desc = request.form.get("description", "").strip()
    date_val = request.form.get("date")

    cm.add_achievement(sid, name, cat, desc, date_val)
    flash(f"Achievement '{name}' saved to achievements.csv!", "success")
    return redirect(url_for("achievements"))


@app.route("/achievements/delete/<achievement_id>", methods=["POST"])
@login_required
@lecturer_required
def delete_achievement(achievement_id):
    cm.delete_achievement(achievement_id)
    flash("Achievement removed from achievements.csv.", "info")
    return redirect(url_for("achievements"))


# ===========================================================================
# 9. Python Data Visualization Dashboard (8 Charts from CSV)
# ===========================================================================
@app.route("/analytics")
def analytics():
    # Generate all 8 charts directly from CSV records
    _, cgpa_bar = vz.generate_cgpa_bar_chart()
    _, dept_dist = vz.generate_dept_distribution_chart()
    _, cgpa_comp = vz.generate_cgpa_comparison_chart()
    _, sgpa_trend = vz.generate_semester_sgpa_trend()
    _, skills_dist = vz.generate_skills_distribution_chart()
    _, proj_status = vz.generate_projects_status_chart()
    _, ach_cat = vz.generate_achievement_category_chart()
    _, top_perf = vz.generate_top_performers_chart()

    charts = {
        "cgpa_bar": cgpa_bar,
        "dept_dist": dept_dist,
        "cgpa_comp": cgpa_comp,
        "sgpa_trend": sgpa_trend,
        "skills_dist": skills_dist,
        "proj_status": proj_status,
        "ach_cat": ach_cat,
        "top_perf": top_perf
    }

    students = cm.get_all_students()
    return render_template(
        "analytics.html",
        active_page="analytics",
        charts=charts,
        total_students=len(students)
    )


@app.route("/charts/<chart_name>.png")
def get_chart_image(chart_name):
    """Raw PNG image endpoint for standalone downloads."""
    generators = {
        "cgpa_bar": lambda: vz.generate_cgpa_bar_chart()[0],
        "dept_dist": lambda: vz.generate_dept_distribution_chart()[0],
        "cgpa_comp": lambda: vz.generate_cgpa_comparison_chart()[0],
        "sgpa_trend": lambda: vz.generate_semester_sgpa_trend()[0],
        "skills_dist": lambda: vz.generate_skills_distribution_chart()[0],
        "proj_status": lambda: vz.generate_projects_status_chart()[0],
        "ach_cat": lambda: vz.generate_achievement_category_chart()[0],
        "top_perf": lambda: vz.generate_top_performers_chart()[0],
    }

    if chart_name not in generators:
        return "Chart not found", 404

    png_bytes = generators[chart_name]()
    return send_file(io.BytesIO(png_bytes), mimetype="image/png")


# ===========================================================================
# 10. Direct CSV Export / Download
# ===========================================================================
@app.route("/export/csv")
@login_required
def export_csv():
    """Download students.csv directly."""
    if os.path.exists(cm.STUDENTS_FILE):
        return send_file(
            cm.STUDENTS_FILE,
            mimetype="text/csv",
            as_attachment=True,
            download_name="students.csv"
        )
    flash("CSV file not found.", "error")
    return redirect(url_for("index"))


# ===========================================================================
# Startup
# ===========================================================================
if __name__ == "__main__":
    cm.init_csv_files()
    print("==================================================================")
    print("🎓 EduTracker – CSV-Based Student Academic & Tracking System")
    print("Permanent Storage: data/*.csv")
    print("URL: http://127.0.0.1:5000")
    print("Lecturer Login: admin / admin123")
    print("Student Login:  277 / student123  (or 275 / student123)")
    print("==================================================================")
    from waitress import serve

if __name__ == "__main__":
    app.run(debug=True)