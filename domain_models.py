"""
================================================================================
Domain Models - طبقة الكائنات والمنطق
================================================================================

هذه الطبقة تحتوي على:
- الكلاسات الأساسية التي تمثل الكيانات (Course, Student, Section, User)
- المنطق والقوانين (التحقق من المتطلبات، التعارضات، السعة)
- لا تحتوي على استعلامات SQL مباشرة

المسؤوليات:
- تمثيل الكيانات الأساسية للنظام
- تطبيق القوانين والقيود
- التحقق من صحة البيانات
"""

from typing import List, Tuple, Optional, Dict
from dataclasses import dataclass, field
from datetime import datetime

__all__ = ['DomainModels']

class DomainModels:
    """كلاس الكائنات الأساسية والمنطق"""
    
    # ========================================================================
    # VALIDATORS
    # ========================================================================
    
    class LevelValidator:
        """مدقق المستوى"""
        MIN_LEVEL = 1
        MAX_LEVEL = 10
        
        @staticmethod
        def validate(level: int) -> Tuple[bool, str]:
            """التحقق من صحة المستوى"""
            if not isinstance(level, int):
                return False, "Level must be an integer"
            if level < DomainModels.LevelValidator.MIN_LEVEL:
                return False, f"Level must be at least {DomainModels.LevelValidator.MIN_LEVEL}"
            if level > DomainModels.LevelValidator.MAX_LEVEL:
                return False, f"Level must be at most {DomainModels.LevelValidator.MAX_LEVEL}"
            return True, "Level is valid"
    
    # ========================================================================
    # DOMAIN MODELS
    # ========================================================================
    
    @dataclass
    class Course:
        """كلاس المقرر"""
        course_code: str
        name: str
        credits: int
        lecture_hours: int
        lab_hours: int
        level: int = 1
        prerequisites: List[str] = field(default_factory=list)
        
        def __post_init__(self):
            """التحقق من صحة البيانات"""
            if self.credits <= 0:
                raise ValueError("Credit hours must be positive")
            if self.lecture_hours < 0 or self.lab_hours < 0:
                raise ValueError("Hours cannot be negative")
        
        def check_prerequisites(self, student_transcript: List[str]) -> Tuple[bool, List[str]]:
            """
            التحقق من استيفاء المتطلبات السابقة
            
            Args:
                student_transcript: قائمة المقررات المجتازة للطالب
                
            Returns:
                tuple: (نجح/فشل, قائمة المتطلبات المفقودة)
            """
            missing = [prereq for prereq in self.prerequisites if prereq not in student_transcript]
            return len(missing) == 0, missing
        
        def is_already_completed(self, student_transcript: List[str]) -> bool:
            """التحقق من أن المقرر لم يتم اجتيازه مسبقاً"""
            return self.course_code in student_transcript
    
    @dataclass
    class Section:
        """كلاس الشعبة"""
        section_id: str
        course_code: str
        instructor: str
        start_time: int
        end_time: int
        hall: str
        max_capacity: int
        current_enrollment: int = 0
        days: str = ''
        
        def is_full(self) -> bool:
            """التحقق من أن الشعبة ممتلئة"""
            return self.current_enrollment >= self.max_capacity
        
        def has_time_conflict(self, other: 'DomainModels.Section') -> bool:
            """
            التحقق من تعارض زمني مع شعبة أخرى
            
            Args:
                other: الشعبة الأخرى للتحقق من التعارض
                
            Returns:
                True إذا كان هناك تعارض
            """
            return not (self.end_time <= other.start_time or self.start_time >= other.end_time)
    
    @dataclass
    class Student:
        """كلاس الطالب"""
        student_id: str
        name: str
        email: str
        program: str
        level: int
        transcript: List[str] = field(default_factory=list)
        schedule: List[Dict] = field(default_factory=list)
        
        def __post_init__(self):
            """التحقق من صحة البيانات"""
            allowed_programs = ['Computer', 'Comm', 'Communications', 'Power', 'Biomedical']
            if self.program not in allowed_programs:
                raise ValueError(f"Invalid program: {self.program}")
            validator = DomainModels.LevelValidator()
            is_valid, error_msg = validator.validate(self.level)
            if not is_valid:
                raise ValueError(error_msg)
        
        def get_completed_credits(self, course_registry: Dict[str, 'DomainModels.Course']) -> int:
            """
            حساب الساعات المعتمدة المجتازة
            
            Args:
                course_registry: سجل المقررات
                
            Returns:
                عدد الساعات المعتمدة
            """
            total = 0
            for course_code in self.transcript:
                course = course_registry.get(course_code)
                if course:
                    total += course.credits
            return total
        
        def add_to_transcript(self, course_code: str):
            """إضافة مقرر إلى السجل الأكاديمي"""
            if course_code not in self.transcript:
                self.transcript.append(course_code)
        
        def is_registered_in_course(self, course_code: str, section_registry: Dict[str, 'DomainModels.Section']) -> bool:
            """
            التحقق من أن الطالب مسجل في مقرر معين
            
            Args:
                course_code: رمز المقرر
                section_registry: سجل الشعب
                
            Returns:
                True إذا كان مسجلاً
            """
            for registration in self.schedule:
                section_id = registration.get('id')
                section = section_registry.get(section_id)
                if section and section.course_code == course_code:
                    return True
            return False
    
    @dataclass
    class User:
        """كلاس المستخدم"""
        user_id: str
        email: str
        password_hash: str
        role: str
        display_name: str = ""
        mobile: str = ""
        
        def is_admin(self) -> bool:
            """التحقق من أن المستخدم مدير"""
            return self.role == 'admin'
        
        def is_student(self) -> bool:
            """التحقق من أن المستخدم طالب"""
            return self.role == 'student'
    
    # ========================================================================
    # BUSINESS LOGIC
    # ========================================================================
    
    class RegistrationValidator:
        """مدقق التسجيل - يطبق قوانين التسجيل"""
        
        MIN_CREDITS = 12
        MAX_CREDITS = 18
        
        @staticmethod
        def validate_registration(
            student: 'DomainModels.Student',
            section: 'DomainModels.Section',
            course: 'DomainModels.Course',
            course_registry: Dict[str, 'DomainModels.Course'],
            section_registry: Dict[str, 'DomainModels.Section'],
            current_registered_credits: int
        ) -> Tuple[bool, str]:
            """
            التحقق من صحة التسجيل في مقرر
            
            Args:
                student: الطالب
                course: المقرر
                section: الشعبة
                course_registry: سجل المقررات
                section_registry: سجل الشعب
                current_registered_credits: الساعات المسجلة حالياً
                
            Returns:
                tuple: (نجح/فشل, رسالة الخطأ)
            """
            # 1. التحقق من أن المقرر لم يتم اجتيازه
            if course.is_already_completed(student.transcript):
                return False, f"المقرر {course.course_code} موجود في السجل الأكاديمي (تم اجتيازه مسبقاً)"
            
            # 2. التحقق من المتطلبات السابقة
            prereqs_met, missing = course.check_prerequisites(student.transcript)
            if not prereqs_met:
                return False, f"متطلبات سابقة غير مستوفاة: {', '.join(missing)}"
            
            # 3. التحقق من عدم التسجيل في نفس المقرر مرتين
            if student.is_registered_in_course(course.course_code, section_registry):
                return False, f"مسجل بالفعل في المقرر {course.course_code}"
            
            # 4. التحقق من حدود الساعات المعتمدة
            new_total = current_registered_credits + course.credits
            if new_total > DomainModels.RegistrationValidator.MAX_CREDITS:
                return False, f"تجاوز الحد الأقصى: إضافة هذه المادة ({course.credits} ساعة) ستجعل مجموع الساعات ({new_total}) يتجاوز الحد الأقصى ({DomainModels.RegistrationValidator.MAX_CREDITS} ساعة)"
            
            # 5. التحقق من تعارض الأوقات
            for reg in student.schedule:
                existing_section_id = reg.get('id')
                existing_section = section_registry.get(existing_section_id)
                if existing_section and section.has_time_conflict(existing_section):
                    return False, f"تعارض في الوقت مع {existing_section.section_id}"
            
            # 6. التحقق من السعة
            if section.is_full():
                return False, f"الشعبة {section.section_id} ممتلئة"
            
            return True, "التسجيل صحيح"
        
        @staticmethod
        def validate_credit_hours(registered_credits: int) -> Tuple[bool, str]:
            """
            التحقق من الساعات المسجلة
            
            Args:
                registered_credits: عدد الساعات المسجلة
                
            Returns:
                tuple: (صحيح/غير صحيح, رسالة)
            """
            if registered_credits < DomainModels.RegistrationValidator.MIN_CREDITS:
                return False, f"عدد الساعات المسجلة ({registered_credits}) أقل من الحد الأدنى المطلوب ({DomainModels.RegistrationValidator.MIN_CREDITS} ساعة)"
            if registered_credits > DomainModels.RegistrationValidator.MAX_CREDITS:
                return False, f"عدد الساعات المسجلة ({registered_credits}) يتجاوز الحد الأقصى ({DomainModels.RegistrationValidator.MAX_CREDITS} ساعة)"
            return True, "الساعات ضمن الحدود المسموحة"

