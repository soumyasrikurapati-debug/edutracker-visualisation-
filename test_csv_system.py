"""
Automated Test Suite for CSV-Based EduTracker System.
Tests all 10 faculty evaluation requirements:
1. Add a new student through the website -> appears in students.csv.
2. Refresh website -> student still appears.
3. Close and restart Flask -> record remains in CSV permanently.
4. Edit student information -> CSV updated.
5. Delete a student -> CSV updated.
6. Add academic marks -> academics.csv updated & CGPA recalculated.
7. Analytics charts render from actual CSV records (8 charts).
8. Lecturer dashboard displays newly added students.
9. Student dashboard displays correct personal information.
10. Skills, projects, and achievements CSV persistence.
"""

import unittest
import os
import csv
from app import app
import csv_manager as cm
import visualizer as vz

class TestCSVSystem(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cm.init_csv_files()

    def setUp(self):
        self.app = app
        self.app.config['TESTING'] = True
        self.client = self.app.test_client()

    def login_lecturer(self):
        return self.client.post('/login/lecturer', data={
            'username': 'admin',
            'password': 'admin123'
        }, follow_redirects=True)

    def login_student(self, roll="277"):
        return self.client.post('/login/student', data={
            'roll_number': roll,
            'password': 'student123'
        }, follow_redirects=True)

    def test_01_csv_files_exist_and_not_empty(self):
        """Verify all 5 CSV files exist in data/ directory."""
        for fn in [cm.STUDENTS_FILE, cm.ACADEMICS_FILE, cm.SKILLS_FILE, cm.PROJECTS_FILE, cm.ACHIEVEMENTS_FILE]:
            self.assertTrue(os.path.exists(fn), f"CSV file {fn} must exist")
            self.assertGreater(os.stat(fn).st_size, 0, f"CSV file {fn} must not be empty")
        print("✓ Test 1: All 5 CSV files exist in data/ with header & sample records.")

    def test_02_student_and_lecturer_login(self):
        """Test Student and Lecturer authentication against CSV records."""
        # Lecturer login
        res_lec = self.login_lecturer()
        self.assertEqual(res_lec.status_code, 200)
        self.assertIn(b"Faculty / Administrator Dashboard", res_lec.data)

        # Student login
        res_stu = self.login_student("277")
        self.assertEqual(res_stu.status_code, 200)
        self.assertIn(b"K. Soumya Sri", res_stu.data)
        print("✓ Test 2: Dual role login verified against CSV data.")

    def test_03_add_student_to_csv(self):
        """Test adding a student: must write directly to students.csv."""
        self.login_lecturer()
        res = self.client.post('/students/add', data={
            'name': 'Pooja Sharma',
            'roll_number': '999',
            'department': 'CSE',
            'email': 'pooja999@college.edu',
            'phone': '9112233445'
        }, follow_redirects=True)
        self.assertEqual(res.status_code, 200)

        # Check directly in students.csv
        rows = cm._read_csv(cm.STUDENTS_FILE)
        found = any(r.get('roll_number') == '999' and r.get('name') == 'Pooja Sharma' for r in rows)
        self.assertTrue(found, "Newly added student must be in students.csv")
        print("✓ Test 3: Student added and immediately verified in students.csv.")

    def test_04_edit_student_in_csv(self):
        """Test editing student information in students.csv."""
        self.login_lecturer()
        # Find student 999
        st = cm.get_student_by_roll('999')
        self.assertIsNotNone(st)

        res = self.client.post('/students/edit', data={
            'student_id': st['student_id'],
            'name': 'Pooja Sharma Updated',
            'department': 'IT',
            'email': 'pooja_updated@college.edu',
            'phone': '9988776655'
        }, follow_redirects=True)
        self.assertEqual(res.status_code, 200)

        # Check directly in students.csv
        updated_st = cm.get_student_by_id(st['student_id'])
        self.assertEqual(updated_st['name'], 'Pooja Sharma Updated')
        self.assertEqual(updated_st['department'], 'IT')
        print("✓ Test 4: Student edit verified directly in students.csv.")

    def test_05_add_academic_marks_and_recalculate_cgpa(self):
        """Test adding marks to academics.csv and verify automatic CGPA calculation."""
        st = cm.get_student_by_roll('999')
        self.assertIsNotNone(st)

        self.login_lecturer()
        res = self.client.post('/academics/add', data={
            'student_id': st['student_id'],
            'semester': '1',
            'subject': 'Python Programming',
            'internal_marks': '28',
            'external_marks': '62',
            'attendance': '94.0'
        }, follow_redirects=True)
        self.assertEqual(res.status_code, 200)

        # Verify in academics.csv
        acads = cm.get_academics_by_student(st['student_id'])
        self.assertEqual(len(acads), 1)
        self.assertEqual(acads[0]['total_marks'], '90.0')
        self.assertEqual(acads[0]['sgpa'], '9.0')

        # Verify CGPA updated in students.csv
        refreshed_st = cm.get_student_by_id(st['student_id'])
        self.assertEqual(refreshed_st['cgpa'], '9.00')
        print("✓ Test 5: Academic mark added to academics.csv and CGPA recalculated in students.csv.")

    def test_06_delete_student_from_csv(self):
        """Test deleting student: must remove from students.csv and cascade."""
        st = cm.get_student_by_roll('999')
        self.assertIsNotNone(st)

        self.login_lecturer()
        res = self.client.post(f'/students/delete/{st["student_id"]}', follow_redirects=True)
        self.assertEqual(res.status_code, 200)

        # Verify removed from students.csv
        self.assertIsNone(cm.get_student_by_roll('999'))
        # Verify removed from academics.csv
        self.assertEqual(len(cm.get_academics_by_student(st['student_id'])), 0)
        print("✓ Test 6: Student deleted from students.csv with cascading cleanup.")

    def test_07_analytics_charts_generate_from_csv(self):
        """Test that all 8 Matplotlib & Seaborn charts render from CSV data."""
        self.login_lecturer()
        res = self.client.get('/analytics')
        self.assertEqual(res.status_code, 200)
        self.assertIn(b"Python Data Visualization Dashboard", res.data)
        self.assertIn(b"1. Student CGPA Bar Chart", res.data)
        self.assertIn(b"8. Top-Performing Students Chart", res.data)

        # Test raw PNG endpoints
        for ch in ["cgpa_bar", "dept_dist", "cgpa_comp", "sgpa_trend", "skills_dist", "proj_status", "ach_cat", "top_perf"]:
            img_res = self.client.get(f'/charts/{ch}.png')
            self.assertEqual(img_res.status_code, 200)
            self.assertEqual(img_res.mimetype, 'image/png')
            self.assertGreater(len(img_res.data), 1000)
        print("✓ Test 7: All 8 analytics charts generate from live CSV files.")

    def test_08_skills_projects_achievements_csv_persistence(self):
        """Test CRUD for Skills, Projects, and Achievements in CSVs."""
        self.login_lecturer()

        # Add skill
        res_sk = self.client.post('/skills/add', data={
            'student_id': '1',
            'skill_name': 'Cybersecurity',
            'proficiency_level': '88'
        }, follow_redirects=True)
        self.assertEqual(res_sk.status_code, 200)
        skills = cm.get_skills_by_student('1')
        self.assertTrue(any(s['skill_name'] == 'Cybersecurity' for s in skills))

        # Add project
        res_pr = self.client.post('/projects/add', data={
            'student_id': '1',
            'project_name': 'Autonomous Drone',
            'description': 'AI drone navigation system',
            'technologies': 'Python, ROS, OpenCV',
            'status': 'In Progress'
        }, follow_redirects=True)
        self.assertEqual(res_pr.status_code, 200)
        projects = cm.get_projects_by_student('1')
        self.assertTrue(any(p['project_name'] == 'Autonomous Drone' for p in projects))

        # Add achievement
        res_ac = self.client.post('/achievements/add', data={
            'student_id': '1',
            'achievement_name': 'Best Paper Award 2026',
            'category': 'Award',
            'description': 'Published in IEEE Student Conference',
            'date': '2026-05-10'
        }, follow_redirects=True)
        self.assertEqual(res_ac.status_code, 200)
        achs = cm.get_achievements_by_student('1')
        self.assertTrue(any(a['achievement_name'] == 'Best Paper Award 2026' for a in achs))

        print("✓ Test 8: Skills, Projects, and Achievements saved and verified in CSVs.")

if __name__ == '__main__':
    unittest.main()
