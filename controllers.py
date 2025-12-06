"""
================================================================================
Controllers - طبقة التحكم
================================================================================

هذه الطبقة تعمل كجسر بين الواجهة الرسومية (GUI) وطبقة الكائنات (OOP).

المسؤوليات:
- استقبال طلبات من GUI
- استدعاء Domain Models و Database Layer
- إرجاع النتائج إلى GUI
- لا تحتوي على منطق معقد أو استعلامات SQL

التدفق: GUI → Controller → Domain Models → Database Layer
"""

from typing import List, Tuple, Optional, Dict
from datetime import datetime

from database_layer import DatabaseLayer
from domain_models import DomainModels

__all__ = ['Controllers']

class Controllers:
    """طبقة التحكم - جسر بين GUI و OOP"""
    
    # ========================================================================
    # COURSE CONTROLLER
    # ========================================================================
    
    class CourseController:
        """Controller للمقررات"""
        
        def __init__(self):
            self._course_cache: Dict[str, DomainModels.Course] = {}
            self._section_cache: Dict[str, DomainModels.Section] = {}
            self.refresh_cache()
        
        def refresh_cache(self):
            """تحديث التخزين المؤقت للمقررات والشعب"""
            data = DatabaseLayer.CourseRepository.fetch_all_courses_with_sections()
            self._course_cache.clear()
            self._section_cache.clear()
            
            for course_code, course_data in data.items():
                course = DomainModels.Course(
                    course_code=course_code,
                    name=course_data['name'],
                    credits=course_data['credit_hours'],
                    lecture_hours=course_data['lecture_hours'],
                    lab_hours=course_data.get('lab_hours', 0),
                    level=course_data.get('level', 1),
                    prerequisites=course_data.get('prerequisites', [])
                )
                self._course_cache[course_code] = course
                
                for section_data in course_data.get('sections', []):
                    section = DomainModels.Section(
                        section_id=section_data['id'],
                        course_code=course_code,
                        instructor=section_data['instructor'],
                        start_time=section_data['start'],
                        end_time=section_data['end'],
                        hall=section_data['hall'],
                        max_capacity=section_data['max_capacity'],
                        current_enrollment=section_data.get('current_enrollment', 0),
                        days=section_data.get('days', '')
                    )
                    self._section_cache[section_data['id']] = section
        
        def get_course(self, course_code: str) -> Optional[DomainModels.Course]:
            """جلب مقرر"""
            return self._course_cache.get(course_code)
        
        def get_section(self, section_id: str) -> Optional[DomainModels.Section]:
            """جلب شعبة"""
            return self._section_cache.get(section_id)
        
        def get_all_courses(self) -> List[DomainModels.Course]:
            """جلب جميع المقررات"""
            return list(self._course_cache.values())
        
        def get_available_courses(self, program: str, level: int) -> List[DomainModels.Course]:
            """جلب المقررات المتاحة لبرنامج ومستوى معين"""
            if program == 'Communications':
                program = 'Comm'
            filtered_courses = []
            for course in self._course_cache.values():
                if course.level == level:
                    filtered_courses.append(course)
            return sorted(filtered_courses, key=lambda c: c.course_code)
        
        def add_course(self, course: DomainModels.Course, prerequisites: List[str]) -> Tuple[bool, str]:
            """
            إضافة مقرر جديد
            
            Args:
                course: كائن المقرر
                prerequisites: قائمة المتطلبات السابقة
                
            Returns:
                tuple: (نجح/فشل, رسالة)
            """
            try:
                # التحقق من المتطلبات السابقة
                if prerequisites:
                    all_valid, invalid_codes = self.validate_prerequisites(prerequisites)
                    if not all_valid:
                        return False, f"المتطلب السابق '{invalid_codes[0]}' غير موجود في النظام."
                
                # حفظ في قاعدة البيانات
                DatabaseLayer.CourseRepository.insert_or_update_course(
                    course.course_code, course.name, course.credits,
                    course.lecture_hours, course.lab_hours, course.level
                )
                
                # حفظ المتطلبات السابقة
                if prerequisites:
                    DatabaseLayer.CourseRepository.set_prerequisites(course.course_code, prerequisites)
                
                # تحديث التخزين المؤقت
                self.refresh_cache()
                return True, "تم حفظ المقرر بنجاح"
            except Exception as e:
                return False, f"فشل حفظ المقرر: {str(e)}"
        
        def delete_course(self, course_code: str) -> Tuple[bool, str]:
            """حذف مقرر"""
            try:
                DatabaseLayer.CourseRepository.delete_course(course_code)
                self.refresh_cache()
                return True, "تم حذف المقرر بنجاح"
            except Exception as e:
                return False, f"فشل حذف المقرر: {str(e)}"
        
        def validate_prerequisites(self, prereq_codes: List[str]) -> Tuple[bool, List[str]]:
            """التحقق من صحة المتطلبات السابقة"""
            missing_prereqs = []
            for prereq_code in prereq_codes:
                if not DatabaseLayer.CourseRepository.course_exists(prereq_code):
                    missing_prereqs.append(prereq_code)
            return (True, []) if not missing_prereqs else (False, missing_prereqs)
        
        def add_section(self, section: DomainModels.Section) -> Tuple[bool, str]:
            """إضافة شعبة"""
            try:
                DatabaseLayer.CourseRepository.insert_or_update_section(
                    section.section_id, section.course_code, section.instructor,
                    section.start_time, section.end_time, section.hall,
                    section.max_capacity, section.current_enrollment, section.days
                )
                self.refresh_cache()
                return True, "تم حفظ الشعبة بنجاح"
            except Exception as e:
                return False, f"فشل حفظ الشعبة: {str(e)}"
        
        def delete_section(self, section_id: str) -> Tuple[bool, str]:
            """حذف شعبة"""
            try:
                DatabaseLayer.CourseRepository.delete_section(section_id)
                self.refresh_cache()
                return True, "تم حذف الشعبة بنجاح"
            except Exception as e:
                return False, f"فشل حذف الشعبة: {str(e)}"
    
    # ========================================================================
    # STUDENT CONTROLLER
    # ========================================================================
    
    class StudentController:
        """Controller للطلاب"""
        
        def __init__(self, course_controller: 'Controllers.CourseController'):
            self.course_controller = course_controller
        
        def get_student(self, student_id: str) -> Optional[DomainModels.Student]:
            """جلب بيانات طالب"""
            student_data = DatabaseLayer.StudentRepository.get_student_data(student_id)
            if not student_data:
                return None
            
            student_id, name, email, program, level = student_data
            
            # جلب السجل الأكاديمي
            transcript_data = DatabaseLayer.StudentRepository.get_transcript(student_id)
            transcript = [row[0] for row in transcript_data]
            
            # إضافة المواد من المستويات السابقة
            if level > 1:
                program_for_query = program
                for prev_level in range(1, level):
                    courses_for_level = DatabaseLayer.CourseRepository.get_all_course_codes()
                    for course_code in courses_for_level:
                        if course_code not in transcript:
                            DatabaseLayer.StudentRepository.add_course_to_transcript(student_id, course_code)
                            transcript.append(course_code)
            
            # جلب التسجيلات
            registrations = DatabaseLayer.RegistrationRepository.get_student_registrations(student_id)
            schedule = [{"id": row[0], "registration_time": row[1]} for row in registrations]
            
            # تحويل 'Comm' إلى 'Communications'
            if program == 'Comm':
                program = 'Communications'
            
            return DomainModels.Student(
                student_id=student_id,
                name=name,
                email=email,
                program=program,
                level=level,
                transcript=transcript,
                schedule=schedule
            )
        
        def add_student(self, student_id: str, name: str, email: str, program: str, level: int) -> Tuple[bool, str]:
            """إضافة طالب جديد"""
            if program == 'Communications':
                program = 'Comm'
            if program not in DatabaseLayer.ALLOWED_PROGRAMS:
                return False, "❌ Please select a valid program."
            
            if DatabaseLayer.StudentRepository.student_exists(student_id):
                return False, "❌ Student ID already exists."
            
            try:
                DatabaseLayer.StudentRepository.insert_student(student_id, name, email, program, level)
                return True, "✅ Student registered successfully!"
            except Exception as e:
                return False, f"❌ Error: {str(e)}"
        
        def delete_student(self, student_id: str) -> Tuple[bool, str]:
            """حذف طالب"""
            try:
                DatabaseLayer.StudentRepository.delete_student(student_id)
                return True, "تم حذف الطالب بنجاح"
            except Exception as e:
                return False, f"فشل حذف الطالب: {str(e)}"
        
        def get_all_students(self) -> List[Tuple]:
            """جلب جميع الطلاب"""
            return DatabaseLayer.StudentRepository.get_all_students()
        
        def register_student(self, student: DomainModels.Student, section_id: str) -> Tuple[bool, str]:
            """
            تسجيل طالب في شعبة
            
            Args:
                student: كائن الطالب
                section_id: معرف الشعبة
                
            Returns:
                tuple: (نجح/فشل, رسالة)
            """
            section = self.course_controller.get_section(section_id)
            if not section:
                return False, f"Section {section_id} not found"
            
            course = self.course_controller.get_course(section.course_code)
            if not course:
                return False, f"Course {section.course_code} not found"
            
            # حساب الساعات المسجلة حالياً
            current_registered_credits = 0
            for reg in student.schedule:
                reg_section = self.course_controller.get_section(reg.get('id'))
                if reg_section:
                    reg_course = self.course_controller.get_course(reg_section.course_code)
                    if reg_course:
                        current_registered_credits += reg_course.credits
            
            # التحقق من صحة التسجيل
            is_valid, error_msg = DomainModels.RegistrationValidator.validate_registration(
                student, section, course,
                self.course_controller._course_cache,
                self.course_controller._section_cache,
                current_registered_credits
            )
            
            if not is_valid:
                return False, error_msg
            
            # تنفيذ التسجيل
            try:
                # تحديث عدد المسجلين
                success, error = DatabaseLayer.CourseRepository.update_section_enrollment(section_id, increment=True)
                if not success:
                    return False, error
                
                # إضافة التسجيل
                registration_time = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
                DatabaseLayer.RegistrationRepository.insert_registration(
                    student.student_id, section_id, registration_time
                )
                
                # تحديث كائن الطالب
                student.schedule.append({"id": section_id, "registration_time": registration_time})
                
                return True, "تم التسجيل بنجاح"
            except Exception as e:
                return False, f"فشل التسجيل: {str(e)}"
        
        def unregister_student(self, student: DomainModels.Student, section_id: str) -> Tuple[bool, str]:
            """إلغاء تسجيل طالب من شعبة"""
            try:
                DatabaseLayer.RegistrationRepository.delete_registration(student.student_id, section_id)
                DatabaseLayer.CourseRepository.update_section_enrollment(section_id, increment=False)
                student.schedule = [reg for reg in student.schedule if reg.get('id') != section_id]
                return True, "تم إلغاء التسجيل بنجاح"
            except Exception as e:
                return False, f"فشل إلغاء التسجيل: {str(e)}"
    
    # ========================================================================
    # USER CONTROLLER
    # ========================================================================
    
    class UserController:
        """Controller للمستخدمين"""
        
        def authenticate(self, identifier: str, password: str) -> Optional[DomainModels.User]:
            """
            المصادقة - التحقق من بيانات المستخدم
            
            Args:
                identifier: المعرف (user_id, student_id, أو email)
                password: كلمة المرور
                
            Returns:
                كائن المستخدم إذا نجحت المصادقة، None إذا فشلت
            """
            import bcrypt
            import hashlib
            
            user_data = DatabaseLayer.UserRepository.get_user_by_identifier(identifier)
            if not user_data:
                return None
            
            user_id, student_id, email, password_hash, role, display_name, mobile = user_data
            
            if not password_hash:
                return None
            
            # التحقق من كلمة المرور
            try:
                password_match = False
                
                # التحقق من bcrypt
                if isinstance(password_hash, str) and password_hash.startswith('$2b$'):
                    if bcrypt.checkpw(password.encode('utf-8'), password_hash.encode('utf-8')):
                        password_match = True
                
                # دعم التنسيقات القديمة
                elif isinstance(password_hash, str):
                    if password_hash == password:
                        password_match = True
                    else:
                        sha256_hash = hashlib.sha256(password.encode('utf-8')).hexdigest()
                        if password_hash == sha256_hash:
                            password_match = True
                
                if password_match:
                    final_user_id = str(student_id) if student_id else str(user_id)
                    return DomainModels.User(
                        user_id=final_user_id,
                        email=email,
                        password_hash=password_hash,
                        role=role or 'student',
                        display_name=display_name or '',
                        mobile=mobile or ''
                    )
            except (ValueError, TypeError) as e:
                print(f"Error checking password: {e}")
                return None
            
            return None
        
        def create_user(self, user_id: str, email: str, password: str, role: str,
                       display_name: str = "", mobile: str = "") -> Tuple[bool, str]:
            """إنشاء مستخدم جديد"""
            import bcrypt
            
            if len(password) < 8:
                return False, "Password must be at least 8 characters"
            
            password_hash = bcrypt.hashpw(password.encode('utf-8'), bcrypt.gensalt()).decode('utf-8')
            
            try:
                student_id_value = None if role == 'admin' else user_id
                DatabaseLayer.UserRepository.insert_user(
                    student_id_value, email, password_hash, role, display_name, mobile
                )
                return True, "User created successfully"
            except Exception as e:
                return False, str(e)
        
        def create_default_admin(self) -> Tuple[bool, str]:
            """إنشاء حساب مدير افتراضي"""
            if DatabaseLayer.UserRepository.admin_exists():
                return False, "Admin already exists"
            
            import bcrypt
            admin_email = "admin@system.com"
            admin_password = "Admin1234"
            password_hash = bcrypt.hashpw(admin_password.encode('utf-8'), bcrypt.gensalt()).decode('utf-8')
            
            try:
                DatabaseLayer.UserRepository.insert_user(
                    None, admin_email, password_hash, 'admin', 'System Admin', ''
                )
                return True, f"Default admin created. Email: {admin_email}, Password: {admin_password}"
            except Exception as e:
                return False, str(e)
    
    # ========================================================================
    # DOCTOR CONTROLLER
    # ========================================================================
    
    class DoctorController:
        """Controller لأعضاء هيئة التدريس"""
        
        def __init__(self, course_controller: 'Controllers.CourseController'):
            self.course_controller = course_controller
        
        def get_all_doctors(self) -> List[Tuple]:
            """جلب جميع أعضاء هيئة التدريس"""
            return DatabaseLayer.DoctorRepository.get_doctor()
        
        def get_doctor(self, doctor_id: str) -> Optional[Tuple]:
            """جلب عضو هيئة تدريس"""
            return DatabaseLayer.DoctorRepository.get_doctor(doctor_id)
        
        def add_doctor(self, doctor_id: str, name: str, email: str,
                      preferred_courses: str = '', time_availability: str = '') -> Tuple[bool, str]:
            """إضافة عضو هيئة تدريس"""
            try:
                DatabaseLayer.DoctorRepository.insert_or_update_doctor(
                    doctor_id, name, email, preferred_courses, time_availability
                )
                return True, "تم حفظ Doctor بنجاح"
            except Exception as e:
                return False, f"فشل حفظ Doctor: {str(e)}"
        
        def delete_doctor(self, doctor_id: str) -> Tuple[bool, str]:
            """حذف عضو هيئة تدريس"""
            try:
                DatabaseLayer.DoctorRepository.delete_doctor(doctor_id)
                return True, "تم حذف Doctor بنجاح"
            except Exception as e:
                return False, f"فشل حذف Doctor: {str(e)}"
        
        def assign_course(self, doctor_id: str, course_code: str, section_id: Optional[str] = None) -> Tuple[bool, str, Optional[int]]:
            """
            تعيين مقرر لعضو هيئة تدريس
            
            Returns:
                tuple: (نجح/فشل, رسالة, assignment_id)
            """
            try:
                section = self.course_controller.get_section(section_id) if section_id else None
                
                # التحقق من التعارضات الزمنية
                if section:
                    has_conflict = DatabaseLayer.DoctorRepository.check_time_conflict(
                        doctor_id, section.start_time, section.end_time
                    )
                    if has_conflict:
                        # إرجاع تحذير لكن السماح بالتعيين
                        assignment_id = DatabaseLayer.DoctorRepository.insert_assignment(doctor_id, course_code, section_id)
                        return True, "تم التعيين بنجاح (مع تحذير: يوجد تعارض زمني)", assignment_id
                
                assignment_id = DatabaseLayer.DoctorRepository.insert_assignment(doctor_id, course_code, section_id)
                return True, "تم تعيين المقرر بنجاح", assignment_id
            except Exception as e:
                return False, f"فشل التعيين: {str(e)}", None
        
        def remove_assignment(self, assignment_id: int) -> Tuple[bool, str]:
            """إزالة تعيين"""
            try:
                DatabaseLayer.DoctorRepository.delete_assignment(assignment_id)
                return True, "تم إزالة التعيين بنجاح"
            except Exception as e:
                return False, f"فشل الإزالة: {str(e)}"
        
        def get_assignments(self, doctor_id: str) -> List[Tuple]:
            """جلب تعيينات عضو هيئة تدريس"""
            return DatabaseLayer.DoctorRepository.get_assignments(doctor_id)
        
        def get_schedule(self, doctor_id: str) -> List[Dict]:
            """جلب الجدول الزمني لعضو هيئة تدريس"""
            return DatabaseLayer.DoctorRepository.get_doctor_schedule(doctor_id)
        
        def check_time_conflict(self, doctor_id: str, start_time: int, end_time: int,
                               exclude_section_id: Optional[str] = None) -> bool:
            """التحقق من تعارض زمني"""
            return DatabaseLayer.DoctorRepository.check_time_conflict(
                doctor_id, start_time, end_time, exclude_section_id
            )

