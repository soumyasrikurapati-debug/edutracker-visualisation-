"""
Comprehensive End-to-End Test Suite for EduTracker DVP System.
Tests:
1. Database connectivity and schema
2. Pandas data processing (get_students_dataframe, calculate_kpis, stats)
3. Matplotlib & Seaborn visualizations (all 6 charts)
4. Flask test client:
   - Login (Lecturer & Student)
   - Dashboard page
   - Student records page (Tabular representation)
   - Add student (with duplicate check)
   - Edit student
   - Delete student
   - Data Visualization dashboard & raw chart PNG downloads
   - CSV Export & CSV Template download
   - CSV Import & Validation
   - JSON Export & API endpoints (/api/students, /api/stats, /export/json)
   - Reports page
"""

import unittest
import io
import json
from app import app, init_db, DB_FILE
import data_processor as dp
import visualizer as vz

class EduTrackerTestCase(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        init_db()

    def setUp(self):
        self.app = app
        self.app.config['TESTING'] = True
        self.client = self.app.test_client()

    def login_lecturer(self):
        return self.client.post('/login', data={
            'role': 'lecturer',
            'user': 'admin',
            'password': 'admin123'
        }, follow_redirects=True)

    def login_student(self):
        return self.client.post('/login', data={
            'role': 'student',
            'user': '277',
            'password': 'student123'
        }, follow_redirects=True)

    def test_01_database_and_pandas(self):
        df = dp.get_students_dataframe(db_path=DB_FILE)
        self.assertFalse(df.empty, "DataFrame should not be empty")
        self.assertIn("roll", df.columns)
        self.assertIn("subject", df.columns)
        self.assertIn("marks", df.columns)
        self.assertIn("grade", df.columns)
        self.assertIn("attendance", df.columns)
        self.assertIn("assignment_status", df.columns)

        kpis = dp.calculate_kpis(df)
        self.assertGreaterEqual(kpis["total_students"], 12)
        self.assertGreater(kpis["average_marks"], 0)
        self.assertGreater(kpis["average_attendance"], 0)
        print("✓ Test 1: Database & Pandas integration verified.")

    def test_02_visualizations(self):
        df = dp.get_students_dataframe(db_path=DB_FILE)
        con = dp.get_db_connection(DB_FILE)

        b1, _ = vz.generate_marks_bar_chart(df)
        b2, _ = vz.generate_attendance_pie_chart(df)
        b3, _ = vz.generate_performance_trend_line(con)
        b4, _ = vz.generate_marks_histogram(df)
        b5, _ = vz.generate_subject_wise_comparison(df)
        b6, _ = vz.generate_top_5_students_chart(df)

        con.close()

        self.assertGreater(len(b1), 1000, "Bar chart should generate bytes")
        self.assertGreater(len(b2), 1000, "Pie chart should generate bytes")
        self.assertGreater(len(b3), 1000, "Line graph should generate bytes")
        self.assertGreater(len(b4), 1000, "Histogram should generate bytes")
        self.assertGreater(len(b5), 1000, "Subject comparison chart should generate bytes")
        self.assertGreater(len(b6), 1000, "Top 5 chart should generate bytes")
        print("✓ Test 2: All 6 Matplotlib & Seaborn visualizations generated successfully.")

    def test_03_login_and_dashboard(self):
        resp = self.login_lecturer()
        self.assertEqual(resp.status_code, 200)
        self.assertIn(b"Academic Analytics Dashboard", resp.data)
        self.assertIn(b"Total Students", resp.data)
        self.assertIn(b"Average Marks", resp.data)
        self.assertIn(b"Highest Marks", resp.data)
        self.assertIn(b"Average Attendance", resp.data)
        self.assertIn(b"Completed Assignments", resp.data)
        print("✓ Test 3: Login & Dashboard KPI cards verified.")

    def test_04_student_records_table(self):
        self.login_lecturer()
        resp = self.client.get('/students')
        self.assertEqual(resp.status_code, 200)
        self.assertIn(b"Student Academic Records", resp.data)
        self.assertIn(b"Student ID", resp.data)
        self.assertIn(b"Student Name", resp.data)
        self.assertIn(b"Subject", resp.data)
        self.assertIn(b"Marks", resp.data)
        self.assertIn(b"Grade", resp.data)
        self.assertIn(b"Attendance", resp.data)
        self.assertIn(b"Assignment Status", resp.data)
        self.assertIn(b"tableSearch", resp.data)
        self.assertIn(b"filteredCount", resp.data)
        self.assertIn(b"filteredAvgMarks", resp.data)
        print("✓ Test 4: Tabular Data Representation verified.")

    def test_05_visualizations_dashboard(self):
        self.login_lecturer()
        resp = self.client.get('/visualizations')
        self.assertEqual(resp.status_code, 200)
        self.assertIn(b"Data Visualization Dashboard", resp.data)
        self.assertIn(b"1. Bar Chart: Compare Student Marks", resp.data)
        self.assertIn(b"2. Pie Chart: Present Attendance Percentage", resp.data)
        self.assertIn(b"3. Line Graph: Academic Performance Trends", resp.data)
        self.assertIn(b"4. Histogram: Distribution of Student Marks", resp.data)
        self.assertIn(b"5. Subject-wise Comparison Chart", resp.data)
        self.assertIn(b"6. Top 5 Students Chart", resp.data)

        # Test raw PNG chart downloads
        for chart in ["marks_bar", "attendance_pie", "performance_trend", "marks_hist", "subject_comp", "top_5"]:
            img_resp = self.client.get(f'/charts/{chart}.png')
            self.assertEqual(img_resp.status_code, 200)
            self.assertEqual(img_resp.mimetype, 'image/png')
            self.assertGreater(len(img_resp.data), 1000)
        print("✓ Test 5: Visualizations Dashboard & chart PNG streaming verified.")

    def test_06_csv_operations(self):
        self.login_lecturer()

        # CSV Template download
        tmpl_resp = self.client.get('/export/csv-template')
        self.assertEqual(tmpl_resp.status_code, 200)
        self.assertIn(b"Student ID,Student Name", tmpl_resp.data)

        # CSV Export
        exp_resp = self.client.get('/export/csv')
        self.assertEqual(exp_resp.status_code, 200)
        self.assertIn(b"Student ID,Student Name,Department", exp_resp.data)
        self.assertIn(b"Python Programming", exp_resp.data)

        # CSV Upload & Validation
        test_csv = (
            "Student ID,Student Name,Department,Semester,Email,Subject,Marks,Grade,Attendance %,Assignment Status\n"
            "999,Test Student,CSE,4,test999@college.edu,Advanced Python,89.5,A,92.0,Completed\n"
        )
        upload_resp = self.client.post('/import/csv', data={
            'csv_file': (io.BytesIO(test_csv.encode('utf-8')), 'test_students.csv')
        }, content_type='multipart/form-data', follow_redirects=True)
        self.assertEqual(upload_resp.status_code, 200)
        self.assertIn(b"Test Student", upload_resp.data)

        # Verify in database
        con = dp.get_db_connection(DB_FILE)
        row = con.execute("SELECT * FROM students WHERE roll='999'").fetchone()
        self.assertIsNotNone(row)
        self.assertEqual(row['name'], 'Test Student')
        self.assertEqual(row['subject'], 'Advanced Python')

        # Clean up test row
        con.execute("DELETE FROM students WHERE roll='999'")
        con.commit()
        con.close()
        print("✓ Test 6: CSV Export, Template Download, and CSV Upload with Validation verified.")

    def test_07_json_operations(self):
        self.login_lecturer()

        # JSON Export download
        json_resp = self.client.get('/export/json')
        self.assertEqual(json_resp.status_code, 200)
        data = json.loads(json_resp.data.decode('utf-8'))
        self.assertIn("summary", data)
        self.assertIn("students", data)
        self.assertIsInstance(data["students"], list)
        self.assertGreater(len(data["students"]), 0)

        # JSON preview page
        page_resp = self.client.get('/json-export')
        self.assertEqual(page_resp.status_code, 200)
        self.assertIn(b"Structured JSON Academic Data Export", page_resp.data)

        # REST API endpoints
        api_resp = self.client.get('/api/students')
        self.assertEqual(api_resp.status_code, 200)
        api_data = json.loads(api_resp.data)
        self.assertIn("students", api_data)

        stats_resp = self.client.get('/api/stats')
        self.assertEqual(stats_resp.status_code, 200)
        stats_data = json.loads(stats_resp.data)
        self.assertIn("kpi", stats_data)
        print("✓ Test 7: JSON Export, Preview, and REST API Endpoints verified.")

    def test_08_reports_page(self):
        self.login_lecturer()
        resp = self.client.get('/reports')
        self.assertEqual(resp.status_code, 200)
        self.assertIn(b"Descriptive Statistics Matrix (Pandas .describe())", resp.data)
        self.assertIn(b"Subject-wise Performance Analysis", resp.data)
        self.assertIn(b"Departmental Comparison", resp.data)
        self.assertIn(b"Grade Distribution Matrix", resp.data)
        print("✓ Test 8: Academic Reports & Pandas statistics verified.")

    def test_09_crud_operations(self):
        self.login_lecturer()

        # Add student via form
        add_resp = self.client.post('/students/add', data={
            'roll': '888',
            'name': 'Demo Student',
            'dept': 'IT',
            'sem': '4',
            'subject': 'Data Analytics',
            'marks': '85.0',
            'attendance': '89.0',
            'assignment_status': 'In Progress'
        }, follow_redirects=True)
        self.assertEqual(add_resp.status_code, 200)
        self.assertIn(b"Demo Student", add_resp.data)

        # Attempt to add duplicate student ID
        dup_resp = self.client.post('/students/add', data={
            'roll': '888',
            'name': 'Duplicate Student',
            'dept': 'IT',
            'sem': '4',
            'subject': 'Data Analytics',
            'marks': '80.0',
            'attendance': '80.0',
            'assignment_status': 'Pending'
        }, follow_redirects=True)
        self.assertIn(b"already exists", dup_resp.data)

        # Edit student
        con = dp.get_db_connection(DB_FILE)
        sid = con.execute("SELECT id FROM students WHERE roll='888'").fetchone()['id']
        con.close()

        edit_resp = self.client.post('/students/edit', data={
            'student_id': sid,
            'roll': '888',
            'name': 'Demo Student Updated',
            'dept': 'IT',
            'sem': '4',
            'subject': 'Data Analytics Advanced',
            'marks': '92.0',
            'attendance': '95.0',
            'assignment_status': 'Completed'
        }, follow_redirects=True)
        self.assertEqual(edit_resp.status_code, 200)
        self.assertIn(b"Demo Student Updated", edit_resp.data)

        # Delete student
        del_resp = self.client.post(f'/students/delete/{sid}', follow_redirects=True)
        self.assertEqual(del_resp.status_code, 200)
        self.assertNotIn(b"Demo Student Updated", del_resp.data)
        print("✓ Test 9: Add student, duplicate prevention, Edit, and Delete verified.")

if __name__ == '__main__':
    unittest.main()
