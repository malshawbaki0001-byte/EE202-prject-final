"""Database Layer - طبقة قاعدة البيانات"""

import sqlite3
from typing import List, Tuple, Optional, Dict

__all__ = ['DatabaseLayer']

class DatabaseLayer:
    """طبقة قاعدة البيانات - تبسيط وإدارة قاعدة البيانات"""
    
    DB_NAME = "plans.db"
    ALLOWED_PROGRAMS = ("Computer", "Comm", "Power", "Biomedical")
    
    # ========================================================================
    # إدارة الاتصال بقاعدة البيانات
    # ========================================================================
    
    @staticmethod
    def get_connection() -> sqlite3.Connection:
        """إنشاء اتصال بقاعدة البيانات"""
        conn = sqlite3.connect(DatabaseLayer.DB_NAME)
        conn.execute("PRAGMA foreign_keys = ON;")
        return conn
    
    @staticmethod
    def _execute_query(query: str, params: Tuple = ()) -> List[Tuple]:
        """تنفيذ استعلام SELECT وإرجاع النتائج"""
        conn = DatabaseLayer.get_connection()
        cur = conn.cursor()
        cur.execute(query, params)
        results = cur.fetchall()
        conn.close()
        return results
    
    @staticmethod
    def _execute_update(query: str, params: Tuple = ()):
        """تنفيذ استعلام UPDATE/INSERT/DELETE"""
        conn = DatabaseLayer.get_connection()
        cur = conn.cursor()
        try:
            cur.execute(query, params)
            conn.commit()
        except Exception as e:
            conn.rollback()
            raise e
        finally:
            conn.close()
    
    @staticmethod
    def create_database():
        """إنشاء قاعدة البيانات والجداول"""
        conn = DatabaseLayer.get_connection()
        cur = conn.cursor()
        
        # جدول المقررات
        cur.execute("""CREATE TABLE IF NOT EXISTS courses (
            course_code TEXT PRIMARY KEY,
            name TEXT NOT NULL,
            credits INTEGER NOT NULL CHECK (credits > 0),
            lecture_hours INTEGER NOT NULL CHECK (lecture_hours >= 0),
            lab_hours INTEGER DEFAULT 0 CHECK (lab_hours >= 0),
            level INTEGER DEFAULT 1 CHECK (level >= 1 AND level <= 10));""")
        
        # إضافة الأعمدة إذا لم تكن موجودة
        cur.execute("PRAGMA table_info(courses);")
        columns = [row[1] for row in cur.fetchall()]
        if "lab_hours" not in columns:
            cur.execute("ALTER TABLE courses ADD COLUMN lab_hours INTEGER DEFAULT 0;")
        if "level" not in columns:
            cur.execute("ALTER TABLE courses ADD COLUMN level INTEGER DEFAULT 1;")
        
        # جدول المتطلبات السابقة
        cur.execute("""CREATE TABLE IF NOT EXISTS prerequisites (
            course_code TEXT NOT NULL,
            prereq_code TEXT NOT NULL,
            PRIMARY KEY (course_code, prereq_code),
            FOREIGN KEY (course_code) REFERENCES courses(course_code) ON DELETE CASCADE,
            FOREIGN KEY (prereq_code) REFERENCES courses(course_code) ON DELETE RESTRICT);""")
        
        # جدول الشعب
        cur.execute("""CREATE TABLE IF NOT EXISTS sections (
            section_id TEXT PRIMARY KEY,
            course_code TEXT NOT NULL,
            instructor TEXT NOT NULL,
            start_time INTEGER NOT NULL,
            end_time INTEGER NOT NULL,
            hall TEXT NOT NULL,
            max_capacity INTEGER NOT NULL CHECK (max_capacity > 0),
            current_enrollment INTEGER NOT NULL DEFAULT 0 CHECK (current_enrollment >= 0),
            days TEXT DEFAULT '',
            FOREIGN KEY (course_code) REFERENCES courses(course_code) ON DELETE CASCADE);""")
        
        # إضافة عمود days إذا لم يكن موجوداً
        cur.execute("PRAGMA table_info(sections);")
        columns = [row[1] for row in cur.fetchall()]
        if "days" not in columns:
            cur.execute("ALTER TABLE sections ADD COLUMN days TEXT DEFAULT '';")
        
        # جدول الأطباء
        cur.execute("""CREATE TABLE IF NOT EXISTS doctors (
            doctor_id TEXT PRIMARY KEY,
            name TEXT NOT NULL,
            email TEXT UNIQUE NOT NULL,
            preferred_courses TEXT DEFAULT '',
            time_availability TEXT DEFAULT '');""")
        
        # جدول تعيينات الأطباء
        cur.execute("""CREATE TABLE IF NOT EXISTS doctor_assignments (
            assignment_id INTEGER PRIMARY KEY AUTOINCREMENT,
            doctor_id TEXT NOT NULL,
            course_code TEXT NOT NULL,
            section_id TEXT,
            FOREIGN KEY (doctor_id) REFERENCES doctors(doctor_id) ON DELETE CASCADE,
            FOREIGN KEY (course_code) REFERENCES courses(course_code) ON DELETE CASCADE,
            FOREIGN KEY (section_id) REFERENCES sections(section_id) ON DELETE SET NULL);""")
        
        # جدول الطلاب
        cur.execute("""CREATE TABLE IF NOT EXISTS students (
            student_id TEXT PRIMARY KEY,
            name TEXT NOT NULL,
            email TEXT NOT NULL,
            program TEXT NOT NULL,
            level INTEGER NOT NULL,
            CHECK (program IN ('Computer', 'Comm', 'Power', 'Biomedical')));""")
        
        # جدول السجلات الأكاديمية
        cur.execute("""CREATE TABLE IF NOT EXISTS transcripts (
            student_id TEXT NOT NULL,
            course_code TEXT NOT NULL,
            PRIMARY KEY (student_id, course_code),
            FOREIGN KEY (student_id) REFERENCES students(student_id) ON DELETE CASCADE,
            FOREIGN KEY (course_code) REFERENCES courses(course_code) ON DELETE RESTRICT);""")
        
        # جدول التسجيلات
        cur.execute("""CREATE TABLE IF NOT EXISTS registrations (
            student_id TEXT NOT NULL,
            section_id TEXT NOT NULL,
            registration_time TEXT NOT NULL,
            PRIMARY KEY (student_id, section_id),
            FOREIGN KEY (student_id) REFERENCES students(student_id) ON DELETE CASCADE,
            FOREIGN KEY (section_id) REFERENCES sections(section_id) ON DELETE CASCADE);""")
        
        # جدول المستخدمين
        cur.execute("""CREATE TABLE IF NOT EXISTS users (
            user_id INTEGER PRIMARY KEY AUTOINCREMENT,
            student_id TEXT UNIQUE,
            email TEXT UNIQUE NOT NULL,
            password_hash TEXT NOT NULL,
            role TEXT NOT NULL CHECK (role IN ('student', 'admin')),
            display_name TEXT,
            mobile TEXT);""")
        
        # جدول الجلسات
        cur.execute("""CREATE TABLE IF NOT EXISTS sessions (
            session_id TEXT PRIMARY KEY,
            user_id INTEGER,
            login_time TEXT,
            FOREIGN KEY (user_id) REFERENCES users(user_id));""")
        
        # جدول سجلات الوصول
        cur.execute("""CREATE TABLE IF NOT EXISTS access_logs (
            log_id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id TEXT,
            action TEXT NOT NULL,
            success INTEGER NOT NULL,
            timestamp TEXT NOT NULL,
            ip_address TEXT);""")
        
        conn.commit()
        conn.close()
    
    # ========================================================================
    # CourseRepository - إدارة المقررات
    # ========================================================================
    
    class CourseRepository:
        """إدارة المقررات والشعب"""
        
        @staticmethod
        def fetch_all_courses_with_sections() -> Dict:
            """جلب جميع المقررات مع شعبها ومتطلباتها"""
            conn = DatabaseLayer.get_connection()
            cur = conn.cursor()
            
            # جلب المقررات
            cur.execute("""SELECT course_code, name, credits, lecture_hours, 
                COALESCE(lab_hours, 0), COALESCE(level, 1)
                FROM courses ORDER BY course_code""")
            
            courses = {}
            for row in cur.fetchall():
                courses[row[0]] = {
                    "name": row[1],
                    "credit_hours": row[2],
                    "lecture_hours": row[3],
                    "lab_hours": row[4],
                    "level": row[5],
                    "prerequisites": [],
                    "sections": []
                }
            
            # جلب المتطلبات السابقة
            cur.execute("SELECT course_code, prereq_code FROM prerequisites")
            for course_code, prereq_code in cur.fetchall():
                if course_code in courses:
                    courses[course_code]["prerequisites"].append(prereq_code)
            
            # جلب الشعب
            cur.execute("""SELECT section_id, course_code, instructor, start_time, end_time,
                hall, max_capacity, current_enrollment, COALESCE(days, '')
                FROM sections ORDER BY course_code, section_id""")
            
            for row in cur.fetchall():
                if row[1] in courses:
                    courses[row[1]]["sections"].append({
                        "id": row[0],
                        "instructor": row[2],
                        "start": row[3],
                        "end": row[4],
                        "hall": row[5],
                        "max_capacity": row[6],
                        "current_enrollment": row[7],
                        "days": row[8] or ''
                    })
            
            conn.close()
            return courses
        
        @staticmethod
        def insert_or_update_course(course_code: str, name: str, credits: int, 
                                   lecture_hours: int, lab_hours: int = 0, level: int = 1):
            """إضافة أو تحديث مقرر"""
            query = """INSERT INTO courses (course_code, name, credits, lecture_hours, lab_hours, level)
                VALUES (?, ?, ?, ?, ?, ?) 
                ON CONFLICT(course_code) DO UPDATE SET
                name = excluded.name,
                credits = excluded.credits,
                lecture_hours = excluded.lecture_hours,
                lab_hours = excluded.lab_hours,
                level = excluded.level"""
            DatabaseLayer._execute_update(query, (course_code, name, credits, lecture_hours, lab_hours or 0, level))
        
        @staticmethod
        def course_exists(course_code: str) -> bool:
            """التحقق من وجود مقرر"""
            results = DatabaseLayer._execute_query("SELECT 1 FROM courses WHERE course_code = ?", (course_code,))
            return len(results) > 0
        
        @staticmethod
        def delete_course(course_code: str):
            """حذف مقرر"""
            DatabaseLayer._execute_update("DELETE FROM courses WHERE course_code = ?", (course_code,))
        
        @staticmethod
        def set_prerequisites(course_code: str, prereq_codes: List[str]):
            """تعيين المتطلبات السابقة لمقرر"""
            conn = DatabaseLayer.get_connection()
            cur = conn.cursor()
            try:
                # حذف المتطلبات القديمة
                cur.execute("DELETE FROM prerequisites WHERE course_code = ?", (course_code,))
                # إضافة المتطلبات الجديدة
                for prereq_code in prereq_codes:
                    cur.execute("INSERT INTO prerequisites (course_code, prereq_code) VALUES (?, ?)",
                               (course_code, prereq_code))
                conn.commit()
            except Exception as e:
                conn.rollback()
                raise e
            finally:
                conn.close()
        
        @staticmethod
        def insert_or_update_section(section_id: str, course_code: str, instructor: str,
                                   start_time: int, end_time: int, hall: str,
                                   max_capacity: int, current_enrollment: int = 0, days: str = ''):
            """إضافة أو تحديث شعبة"""
            query = """INSERT INTO sections (section_id, course_code, instructor, start_time,
                end_time, hall, max_capacity, current_enrollment, days)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?) 
                ON CONFLICT(section_id) DO UPDATE SET
                course_code = excluded.course_code,
                instructor = excluded.instructor,
                start_time = excluded.start_time,
                end_time = excluded.end_time,
                hall = excluded.hall,
                max_capacity = excluded.max_capacity,
                current_enrollment = excluded.current_enrollment,
                days = excluded.days"""
            DatabaseLayer._execute_update(query, (section_id, course_code, instructor, start_time, 
                                                 end_time, hall, max_capacity, current_enrollment, days or ''))
        
        @staticmethod
        def delete_section(section_id: str):
            """حذف شعبة"""
            DatabaseLayer._execute_update("DELETE FROM sections WHERE section_id = ?", (section_id,))
        
        @staticmethod
        def update_section_enrollment(section_id: str, increment: bool) -> Tuple[bool, Optional[str]]:
            """تحديث عدد المسجلين في شعبة"""
            conn = DatabaseLayer.get_connection()
            cur = conn.cursor()
            
            try:
                if increment:
                    # التحقق من وجود الشعبة والتحقق من السعة
                    cur.execute("SELECT current_enrollment, max_capacity FROM sections WHERE section_id = ?", (section_id,))
                    row = cur.fetchone()
                    if not row:
                        return False, "Section not found"
                    if row[0] >= row[1]:
                        return False, "Section is already full"
                    cur.execute("UPDATE sections SET current_enrollment = current_enrollment + 1 WHERE section_id = ?", (section_id,))
                else:
                    # التحقق من وجود الشعبة
                    cur.execute("SELECT current_enrollment FROM sections WHERE section_id = ?", (section_id,))
                    row = cur.fetchone()
                    if not row:
                        return False, "Section not found"
                    if row[0] <= 0:
                        return False, "Section enrollment cannot go below zero"
                    cur.execute("UPDATE sections SET current_enrollment = current_enrollment - 1 WHERE section_id = ?", (section_id,))
                
                conn.commit()
                return True, None
            finally:
                conn.close()
        
        @staticmethod
        def get_all_course_codes() -> List[str]:
            """جلب جميع رموز المقررات"""
            results = DatabaseLayer._execute_query("SELECT course_code FROM courses ORDER BY course_code")
            return [row[0] for row in results]
    
    # ========================================================================
    # StudentRepository - إدارة الطلاب
    # ========================================================================
    
    class StudentRepository:
        """إدارة الطلاب والسجلات الأكاديمية"""
        
        @staticmethod
        def insert_student(student_id: str, name: str, email: str, program: str, level: int):
            """إضافة طالب جديد"""
            query = "INSERT INTO students (student_id, name, email, program, level) VALUES (?, ?, ?, ?, ?)"
            DatabaseLayer._execute_update(query, (student_id, name, email, program, level))
        
        @staticmethod
        def student_exists(student_id: str) -> bool:
            """التحقق من وجود طالب"""
            results = DatabaseLayer._execute_query("SELECT student_id FROM students WHERE student_id = ?", (student_id,))
            return len(results) > 0
        
        @staticmethod
        def get_student_data(student_id: str) -> Optional[Tuple]:
            """جلب بيانات طالب"""
            results = DatabaseLayer._execute_query(
                "SELECT student_id, name, email, program, level FROM students WHERE student_id = ?", 
                (student_id,))
            return results[0] if results else None
        
        @staticmethod
        def get_all_students() -> List[Tuple]:
            """جلب جميع الطلاب"""
            return DatabaseLayer._execute_query(
                "SELECT student_id, name, email, program, level FROM students ORDER BY student_id")
        
        @staticmethod
        def delete_student(student_id: str):
            """حذف طالب"""
            conn = DatabaseLayer.get_connection()
            cur = conn.cursor()
            try:
                # حذف من جميع الجداول المرتبطة
                for table in ['registrations', 'transcripts', 'students', 'users']:
                    cur.execute(f"DELETE FROM {table} WHERE student_id = ?", (student_id,))
                conn.commit()
            finally:
                conn.close()
        
        @staticmethod
        def get_transcript(student_id: str) -> List[Tuple]:
            """جلب السجل الأكاديمي لطالب"""
            return DatabaseLayer._execute_query("SELECT course_code FROM transcripts WHERE student_id = ?", (student_id,))
        
        @staticmethod
        def add_course_to_transcript(student_id: str, course_code: str):
            """إضافة مقرر للسجل الأكاديمي"""
            DatabaseLayer._execute_update(
                "INSERT OR IGNORE INTO transcripts (student_id, course_code) VALUES (?, ?)",
                (student_id, course_code))
    
    # ========================================================================
    # RegistrationRepository - إدارة التسجيلات
    # ========================================================================
    
    class RegistrationRepository:
        """إدارة تسجيلات الطلاب"""
        
        @staticmethod
        def insert_registration(student_id: str, section_id: str, registration_time: str):
            """إضافة تسجيل جديد"""
            try:
                DatabaseLayer._execute_update(
                    "INSERT INTO registrations (student_id, section_id, registration_time) VALUES (?, ?, ?)",
                    (student_id, section_id, registration_time))
            except sqlite3.IntegrityError as e:
                raise ValueError(f"Registration already exists: {e}")
        
        @staticmethod
        def delete_registration(student_id: str, section_id: str):
            """حذف تسجيل"""
            DatabaseLayer._execute_update(
                "DELETE FROM registrations WHERE student_id = ? AND section_id = ?",
                (student_id, section_id))
        
        @staticmethod
        def get_student_registrations(student_id: str) -> List[Tuple]:
            """جلب تسجيلات طالب"""
            return DatabaseLayer._execute_query(
                "SELECT section_id, registration_time FROM registrations WHERE student_id = ? ORDER BY registration_time",
                (student_id,))
    
    # ========================================================================
    # UserRepository - إدارة المستخدمين
    # ========================================================================
    
    class UserRepository:
        """إدارة المستخدمين"""
        
        @staticmethod
        def get_user_by_identifier(identifier: str) -> Optional[Tuple]:
            """جلب مستخدم بواسطة المعرف"""
            results = DatabaseLayer._execute_query(
                """SELECT user_id, student_id, email, password_hash, role, display_name, mobile
                FROM users WHERE student_id = ? OR email = ? OR CAST(user_id AS TEXT) = ?""",
                (identifier, identifier, identifier))
            return results[0] if results else None
        
        @staticmethod
        def insert_user(student_id: Optional[str], email: str, password_hash: str, 
                       role: str, display_name: str = "", mobile: str = ""):
            """إضافة مستخدم جديد"""
            query = """INSERT INTO users (student_id, email, password_hash, role, display_name, mobile) 
                VALUES (?, ?, ?, ?, ?, ?)"""
            DatabaseLayer._execute_update(query, (student_id, email, password_hash, role, display_name, mobile))
        
        @staticmethod
        def admin_exists() -> bool:
            """التحقق من وجود مدير"""
            results = DatabaseLayer._execute_query("SELECT 1 FROM users WHERE role = 'admin' LIMIT 1")
            return len(results) > 0
    
    # ========================================================================
    # DoctorRepository - إدارة الأطباء
    # ========================================================================
    
    class DoctorRepository:
        """إدارة الأطباء وتعييناتهم"""
        
        @staticmethod
        def insert_or_update_doctor(doctor_id: str, name: str, email: str, 
                                   preferred_courses: str = '', time_availability: str = ''):
            """إضافة أو تحديث طبيب"""
            query = """INSERT INTO doctors (doctor_id, name, email, preferred_courses, time_availability)
                VALUES (?, ?, ?, ?, ?) 
                ON CONFLICT(doctor_id) DO UPDATE SET
                name = excluded.name,
                email = excluded.email,
                preferred_courses = excluded.preferred_courses,
                time_availability = excluded.time_availability"""
            DatabaseLayer._execute_update(query, (doctor_id, name, email, preferred_courses, time_availability))
        
        @staticmethod
        def get_doctor(doctor_id: Optional[str] = None) -> Optional[Tuple] | List[Tuple]:
            """جلب طبيب أو جميع الأطباء"""
            if doctor_id:
                results = DatabaseLayer._execute_query(
                    "SELECT doctor_id, name, email, preferred_courses, time_availability FROM doctors WHERE doctor_id = ?",
                    (doctor_id,))
                return results[0] if results else None
            else:
                return DatabaseLayer._execute_query(
                    "SELECT doctor_id, name, email, preferred_courses, time_availability FROM doctors ORDER BY name")
        
        @staticmethod
        def delete_doctor(doctor_id: str):
            """حذف طبيب"""
            DatabaseLayer._execute_update("DELETE FROM doctors WHERE doctor_id = ?", (doctor_id,))
        
        @staticmethod
        def insert_assignment(doctor_id: str, course_code: str, section_id: Optional[str] = None) -> int:
            """إضافة تعيين طبيب لمقرر"""
            conn = DatabaseLayer.get_connection()
            cur = conn.cursor()
            try:
                cur.execute("INSERT INTO doctor_assignments (doctor_id, course_code, section_id) VALUES (?, ?, ?)",
                           (doctor_id, course_code, section_id))
                assignment_id = cur.lastrowid
                conn.commit()
                return assignment_id
            except Exception as e:
                conn.rollback()
                raise e
            finally:
                conn.close()
        
        @staticmethod
        def get_assignments(doctor_id: str) -> List[Tuple]:
            """جلب تعيينات طبيب"""
            return DatabaseLayer._execute_query(
                """SELECT assignment_id, doctor_id, course_code, section_id FROM doctor_assignments
                WHERE doctor_id = ? ORDER BY course_code""",
                (doctor_id,))
        
        @staticmethod
        def delete_assignment(assignment_id: int):
            """حذف تعيين"""
            DatabaseLayer._execute_update("DELETE FROM doctor_assignments WHERE assignment_id = ?", (assignment_id,))
        
        @staticmethod
        def get_doctor_schedule(doctor_id: str) -> List[Dict]:
            """جلب جدول طبيب"""
            conn = DatabaseLayer.get_connection()
            cur = conn.cursor()
            cur.execute("""SELECT s.section_id, s.course_code, s.start_time, s.end_time, s.hall, s.days,
                c.name as course_name, da.assignment_id 
                FROM doctor_assignments da
                JOIN sections s ON da.section_id = s.section_id
                JOIN courses c ON s.course_code = c.course_code
                WHERE da.doctor_id = ? ORDER BY s.start_time""", (doctor_id,))
            
            columns = [description[0] for description in cur.description]
            rows = cur.fetchall()
            conn.close()
            return [dict(zip(columns, row)) for row in rows]
        
        @staticmethod
        def check_time_conflict(doctor_id: str, start_time: int, end_time: int, 
                               exclude_section_id: Optional[str] = None) -> bool:
            """التحقق من تعارض الوقت"""
            if exclude_section_id:
                results = DatabaseLayer._execute_query(
                    """SELECT COUNT(*) FROM doctor_assignments da 
                    JOIN sections s ON da.section_id = s.section_id
                    WHERE da.doctor_id = ? AND s.section_id != ? 
                    AND NOT (s.end_time <= ? OR s.start_time >= ?)""",
                    (doctor_id, exclude_section_id, start_time, end_time))
            else:
                results = DatabaseLayer._execute_query(
                    """SELECT COUNT(*) FROM doctor_assignments da 
                    JOIN sections s ON da.section_id = s.section_id
                    WHERE da.doctor_id = ? AND NOT (s.end_time <= ? OR s.start_time >= ?)""",
                    (doctor_id, start_time, end_time))
            
            return results[0][0] > 0

# تهيئة قاعدة البيانات عند تحميل الملف
DatabaseLayer.create_database()
