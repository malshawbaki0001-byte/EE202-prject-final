"""Admin Module - لوحة تحكم المدير"""

from PyQt6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QPushButton, QLabel, QFrame,
    QMessageBox, QTableWidget, QTableWidgetItem, QHeaderView,
    QTabWidget, QLineEdit, QFormLayout, QComboBox, QApplication
)
from PyQt6.QtCore import Qt
from PyQt6.QtGui import QColor, QBrush
from controllers import Controllers
from domain_models import DomainModels
from student_module import StudentModule
from app_module import AppModule

__all__ = ['AdminModule', 'AdminDashboard']

class AdminModule:
    pass

class AdminDashboard(StudentModule.DashboardBase):
    def __init__(self, user: DomainModels.User):
        super().__init__()
        self.user = user
        self.course_controller = Controllers.CourseController()
        self.student_controller = Controllers.StudentController(self.course_controller)
        self.doctor_controller = Controllers.DoctorController(self.course_controller)
        self.setWindowTitle(f'لوحة تحكم المدير - {user.display_name}')
        self.setGeometry(100, 100, 1100, 700)
        self.setLayoutDirection(Qt.LayoutDirection.RightToLeft)
        self.init_ui()
        self.load_data()
    
    def init_ui(self):
        layout = QVBoxLayout(self)
        top_bar = QHBoxLayout()
        self.theme_button = QPushButton("🌙")
        self.theme_button.setProperty("class", "theme_button")
        self.theme_button.clicked.connect(self.toggle_theme)
        self.signout_button = QPushButton("تسجيل الخروج")
        self.signout_button.setProperty("class", "secondary")
        self.signout_button.clicked.connect(self.handle_signout)
        top_bar.addWidget(self.theme_button)
        top_bar.addWidget(self.signout_button)
        top_bar.addStretch()
        layout.addLayout(top_bar)
        self.tab_widget = QTabWidget()
        self.tab_widget.addTab(self.create_courses_tab(), "المقررات")
        self.tab_widget.addTab(self.create_sections_tab(), "الشعب")
        self.tab_widget.addTab(self.create_doctors_tab(), "الدكاترة")
        self.tab_widget.addTab(self.create_users_tab(), "المستخدمون")
        layout.addWidget(self.tab_widget)
    
    def create_courses_tab(self) -> QWidget:
        container = QWidget()
        layout = QHBoxLayout(container)
        list_frame = self._create_card_frame()
        list_layout = QVBoxLayout(list_frame)
        list_layout.addWidget(QLabel("قائمة المقررات"))
        self.courses_table = QTableWidget()
        self.courses_table.setColumnCount(6)
        self.courses_table.setHorizontalHeaderLabels(['الرمز', 'الاسم', 'الساعات', 'ساعات المحاضرة', 'ساعات المعمل', 'المستوى'])
        self.courses_table.setSelectionBehavior(QTableWidget.SelectionBehavior.SelectRows)
        self.courses_table.itemSelectionChanged.connect(self.on_course_selected)
        list_layout.addWidget(self.courses_table)
        delete_btn = QPushButton("حذف المقرر المحدد")
        delete_btn.setProperty("class", "danger")
        delete_btn.clicked.connect(self.handle_delete_course)
        list_layout.addWidget(delete_btn)
        layout.addWidget(list_frame, 2)
        form_frame = self._create_card_frame()
        form_layout = QVBoxLayout(form_frame)
        form_layout.addWidget(QLabel("إضافة / تعديل مقرر"))
        form = QFormLayout()
        self.course_code_input = QLineEdit()
        self.course_name_input = QLineEdit()
        self.course_credits_input = QLineEdit()
        self.course_lecture_hours_input = QLineEdit()
        self.course_lab_hours_input = QLineEdit()
        self.course_level_input = QComboBox()
        self.course_level_input.addItems([str(i) for i in range(1, 11)])
        self.course_prerequisites_input = QLineEdit()
        self.course_prerequisites_input.setPlaceholderText('مثال: COE200, MATH201 (مفصولة بفواصل)')
        form.addRow("رمز المقرر:", self.course_code_input)
        form.addRow("اسم المقرر:", self.course_name_input)
        form.addRow("الساعات المعتمدة:", self.course_credits_input)
        form.addRow("ساعات المحاضرة:", self.course_lecture_hours_input)
        form.addRow("ساعات المعمل:", self.course_lab_hours_input)
        form.addRow("المستوى:", self.course_level_input)
        form.addRow("المتطلبات السابقة:", self.course_prerequisites_input)
        form_layout.addLayout(form)
        for text, handler, prop in [("حفظ المقرر", self.handle_save_course, None),
                                     ("حذف المقرر", self.handle_delete_course, "danger"),
                                     ("تفريغ الحقول", self.clear_course_form, "secondary")]:
            btn = QPushButton(text)
            if prop: btn.setProperty("class", prop)
            btn.clicked.connect(handler)
            form_layout.addWidget(btn)
        form_layout.addStretch()
        layout.addWidget(form_frame, 1)
        return container
    
    def create_sections_tab(self) -> QWidget:
        container = QWidget()
        layout = QHBoxLayout(container)
        list_frame = self._create_card_frame()
        list_layout = QVBoxLayout(list_frame)
        list_layout.addWidget(QLabel("اختر مادة لعرض شعبها"))
        self.sections_course_combo = QComboBox()
        self.sections_course_combo.currentTextChanged.connect(self.on_sections_course_changed)
        list_layout.addWidget(self.sections_course_combo)
        self.sections_table = QTableWidget()
        self.sections_table.setColumnCount(7)
        self.sections_table.setHorizontalHeaderLabels(['المعرف', 'المدرس', 'البدء', 'الانتهاء', 'القاعة', 'السعة', 'المسجلين'])
        self.sections_table.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.Stretch)
        self.sections_table.setSelectionBehavior(QTableWidget.SelectionBehavior.SelectRows)
        self.sections_table.itemSelectionChanged.connect(self.on_section_selected)
        list_layout.addWidget(self.sections_table)
        delete_btn = QPushButton("حذف الشعبة المحددة")
        delete_btn.setProperty("class", "danger")
        delete_btn.clicked.connect(self.handle_delete_section)
        list_layout.addWidget(delete_btn)
        layout.addWidget(list_frame, 2)
        form_frame = self._create_card_frame()
        form_layout = QVBoxLayout(form_frame)
        form_layout.addWidget(QLabel("إضافة / تعديل شعبة"))
        form = QFormLayout()
        self.section_id_input = QLineEdit()
        self.section_instructor_input = QLineEdit()
        self.section_time_combo = QComboBox()
        self.section_time_combo.addItem("اختر الوقت...", None)
        for text, time_data in [("الأحد والثلاثاء والخميس من 8 إلى 9", (8, 9)),
                                 ("الأحد والثلاثاء والخميس من 10 إلى 11", (10, 11)),
                                 ("الإثنين والأربعاء من 10 إلى 11", (10, 11)),
                                 ("الإثنين والأربعاء من 2 إلى 4", (2, 4)),
                                 ("الإثنين والأربعاء من 12 إلى 1", (12, 1))]:
            self.section_time_combo.addItem(text, time_data)
        self.section_time_combo.currentIndexChanged.connect(self.on_time_selected)
        self.section_start_input = QLineEdit()
        self.section_start_input.setVisible(False)
        self.section_end_input = QLineEdit()
        self.section_end_input.setVisible(False)
        self.section_hall_input = QLineEdit()
        self.section_capacity_input = QLineEdit()
        form.addRow("معرف الشعبة:", self.section_id_input)
        form.addRow("المدرس:", self.section_instructor_input)
        form.addRow("الوقت:", self.section_time_combo)
        form.addRow("القاعة:", self.section_hall_input)
        form.addRow("السعة القصوى:", self.section_capacity_input)
        form_layout.addLayout(form)
        for text, handler, prop in [("حفظ الشعبة", self.handle_save_section, None),
                                     ("حذف الشعبة", self.handle_delete_section, "danger"),
                                     ("تفريغ الحقول", self.clear_section_form, "secondary")]:
            btn = QPushButton(text)
            if prop: btn.setProperty("class", prop)
            btn.clicked.connect(handler)
            form_layout.addWidget(btn)
        form_layout.addStretch()
        layout.addWidget(form_frame, 1)
        return container
    
    def create_users_tab(self) -> QWidget:
        container = QWidget()
        layout = QVBoxLayout(container)
        students_frame = self._create_card_frame()
        students_layout = QVBoxLayout(students_frame)
        students_layout.addWidget(QLabel("الطلاب"))
        self.students_table = QTableWidget()
        self.students_table.setColumnCount(5)
        self.students_table.setHorizontalHeaderLabels(['المعرف', 'الاسم', 'البريد', 'البرنامج', 'المستوى'])
        self.students_table.setSelectionBehavior(QTableWidget.SelectionBehavior.SelectRows)
        students_layout.addWidget(self.students_table)
        delete_btn = QPushButton("حذف الطالب المحدد")
        delete_btn.setProperty("class", "danger")
        delete_btn.clicked.connect(self.handle_delete_student)
        students_layout.addWidget(delete_btn)
        layout.addWidget(students_frame)
        return container
    
    def _create_card_frame(self) -> QFrame:
        frame = QFrame()
        frame.setProperty("class", "card")
        AppModule.apply_shadow(frame)
        return frame
    
    def load_data(self):
        self.load_courses()
        self.load_sections_courses()
        self.load_students()
        self.load_doctors()
    
    def load_courses(self):
        self.course_controller.refresh_cache()
        self.courses_table.setRowCount(0)
        for i, course in enumerate(self.course_controller._course_cache.values()):
            self.courses_table.insertRow(i)
            self.courses_table.setItem(i, 0, QTableWidgetItem(course.course_code))
            self.courses_table.setItem(i, 1, QTableWidgetItem(course.name))
            self.courses_table.setItem(i, 2, QTableWidgetItem(str(course.credits)))
            self.courses_table.setItem(i, 3, QTableWidgetItem(str(course.lecture_hours)))
            self.courses_table.setItem(i, 4, QTableWidgetItem(str(course.lab_hours)))
            self.courses_table.setItem(i, 5, QTableWidgetItem(str(course.level)))
    
    def load_students(self):
        self.students_table.setRowCount(0)
        for i, student in enumerate(self.student_controller.get_all_students()):
            self.students_table.insertRow(i)
            for j, value in enumerate(student):
                self.students_table.setItem(i, j, QTableWidgetItem(str(value)))
    
    def handle_save_course(self):
        course_code = self.course_code_input.text().strip()
        name = self.course_name_input.text().strip()
        credits_text = self.course_credits_input.text().strip()
        lecture_hours_text = self.course_lecture_hours_input.text().strip()
        for field, msg in [(course_code, 'رمز المقرر مطلوب'), (name, 'اسم المقرر مطلوب'),
                           (credits_text, 'الساعات المعتمدة مطلوبة'), (lecture_hours_text, 'ساعات المحاضرة مطلوبة')]:
            if not field:
                QMessageBox.warning(self, 'خطأ', msg)
                return
        prereq_text = self.course_prerequisites_input.text().strip()
        prerequisites = [p.strip() for p in prereq_text.split(',') if p.strip()] if prereq_text else []
        try:
            course = DomainModels.Course(
                course_code=course_code, name=name, credits=int(credits_text),
                lecture_hours=int(lecture_hours_text), lab_hours=int(self.course_lab_hours_input.text().strip() or 0),
                level=int(self.course_level_input.currentText()), prerequisites=prerequisites
            )
            if prerequisites:
                all_valid, invalid_codes = self.course_controller.validate_prerequisites(prerequisites)
                if not all_valid:
                    QMessageBox.warning(self, 'خطأ', f"المتطلب السابق '{invalid_codes[0]}' غير موجود في النظام.")
                    return
            success, message = self.course_controller.add_course(course, prerequisites)
            if not success:
                QMessageBox.warning(self, 'خطأ', message)
                return
            self.load_courses()
            self.load_sections_courses()
            QMessageBox.information(self, 'نجاح', 'تم حفظ المقرر بنجاح')
            self.clear_course_form()
        except ValueError as e:
            error_msg = str(e)
            if 'already exists' in error_msg.lower() or 'unique' in error_msg.lower():
                QMessageBox.warning(self, 'خطأ', f"رمز المقرر '{course_code}' موجود بالفعل")
            else:
                QMessageBox.warning(self, 'خطأ', error_msg)
        except Exception as e:
            QMessageBox.critical(self, 'خطأ', f'فشل حفظ المقرر: {str(e)}')
    
    def clear_course_form(self):
        for widget in [self.course_code_input, self.course_name_input, self.course_credits_input,
                       self.course_lecture_hours_input, self.course_lab_hours_input, self.course_prerequisites_input]:
            widget.clear()
        self.course_level_input.setCurrentIndex(0)
    
    def on_course_selected(self):
        row = self.courses_table.currentRow()
        if row >= 0:
            self.course_code_input.setText(self.courses_table.item(row, 0).text())
            self.course_name_input.setText(self.courses_table.item(row, 1).text())
            self.course_credits_input.setText(self.courses_table.item(row, 2).text())
            self.course_lecture_hours_input.setText(self.courses_table.item(row, 3).text())
            self.course_lab_hours_input.setText(self.courses_table.item(row, 4).text())
            level_text = self.courses_table.item(row, 5).text() if self.courses_table.item(row, 5) else "1"
            self.course_level_input.setCurrentText(level_text)
            course = self.course_controller.get_course(self.courses_table.item(row, 0).text())
            self.course_prerequisites_input.setText(', '.join(course.prerequisites) if course and course.prerequisites else '')
    
    def handle_delete_course(self):
        row = self.courses_table.currentRow()
        if row == -1:
            QMessageBox.warning(self, "تحذير", "الرجاء اختيار مقرر أولاً")
            return
        course_code = self.courses_table.item(row, 0).text()
        reply = QMessageBox.question(self, 'تأكيد الحذف', f'هل أنت متأكد من حذف المقرر {course_code}؟\nسيتم حذف جميع الشعب المرتبطة به.',
                                     QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No)
        if reply == QMessageBox.StandardButton.Yes:
            success, message = self.course_controller.delete_course(course_code)
            if not success:
                QMessageBox.warning(self, 'خطأ', message)
                return
            self.course_controller.refresh_cache()
            self.load_courses()
            self.load_sections_courses()
            self.clear_course_form()
            QMessageBox.information(self, "نجاح", "تم حذف المقرر بنجاح")
    
    def load_sections_courses(self):
        self.sections_course_combo.clear()
        for code in sorted(self.course_controller._course_cache.keys()):
            self.sections_course_combo.addItem(code)
    
    def load_sections(self, course_code: str = None):
        if not course_code:
            course_code = self.sections_course_combo.currentText()
        if not course_code:
            self.sections_table.setRowCount(0)
            return
        self.sections_table.setRowCount(0)
        sections = [s for s in self.course_controller._section_cache.values() if s.course_code == course_code]
        for i, section in enumerate(sections):
            self.sections_table.insertRow(i)
            for col, val in enumerate([section.section_id, section.instructor, str(section.start_time),
                                       str(section.end_time), section.hall, str(section.max_capacity),
                                       str(section.current_enrollment)]):
                self.sections_table.setItem(i, col, QTableWidgetItem(val))
    
    def on_sections_course_changed(self, course_code: str):
        if course_code:
            self.load_sections(course_code)
    
    def on_section_selected(self):
        row = self.sections_table.currentRow()
        if row >= 0:
            section_id = self.sections_table.item(row, 0).text()
            self.section_id_input.setText(section_id)
            self.section_instructor_input.setText(self.sections_table.item(row, 1).text())
            start_time, end_time = int(self.sections_table.item(row, 2).text()), int(self.sections_table.item(row, 3).text())
            section = self.course_controller.get_section(section_id)
            days_str = section.days if section else ''
            time_data = (start_time, end_time)
            found_index = 0
            for i in range(1, self.section_time_combo.count()):
                combo_text = self.section_time_combo.itemText(i)
                combo_data = self.section_time_combo.itemData(i)
                if combo_data == time_data:
                    combo_days = self.extract_days_from_time_text(combo_text)
                    if combo_days == days_str or (not days_str and i <= 2):
                        found_index = i
                        break
            self.section_time_combo.setCurrentIndex(found_index)
            self.section_start_input.setText(str(start_time))
            self.section_end_input.setText(str(end_time))
            self.section_hall_input.setText(self.sections_table.item(row, 4).text())
            self.section_capacity_input.setText(self.sections_table.item(row, 5).text())
    
    def on_time_selected(self, index):
        time_data = self.section_time_combo.itemData(index)
        if time_data:
            start_time, end_time = time_data
            self.section_start_input.setText(str(start_time))
            self.section_end_input.setText(str(end_time))
        else:
            self.section_start_input.clear()
            self.section_end_input.clear()
    
    def extract_days_from_time_text(self, time_text: str) -> str:
        days_map = {'الأحد': 'الأحد', 'الإثنين': 'الإثنين', 'الثلاثاء': 'الثلاثاء',
                    'الأربعاء': 'الأربعاء', 'الخميس': 'الخميس', 'السبت': 'السبت'}
        return ','.join([day for day in days_map.keys() if day in time_text])
    
    def handle_save_section(self):
        try:
            course_code = self.sections_course_combo.currentText()
            if not course_code:
                QMessageBox.warning(self, 'خطأ', 'الرجاء اختيار مادة أولاً')
                return
            if not self.section_start_input.text().strip() or not self.section_end_input.text().strip():
                QMessageBox.warning(self, 'خطأ', 'الرجاء اختيار الوقت من القائمة')
                return
            time_text = self.section_time_combo.currentText()
            days = self.extract_days_from_time_text(time_text)
            section = DomainModels.Section(
                section_id=self.section_id_input.text().strip(), course_code=course_code,
                instructor=self.section_instructor_input.text().strip(),
                start_time=int(self.section_start_input.text().strip()),
                end_time=int(self.section_end_input.text().strip()),
                hall=self.section_hall_input.text().strip(),
                max_capacity=int(self.section_capacity_input.text().strip()), days=days
            )
            success, message = self.course_controller.add_section(section)
            if not success:
                QMessageBox.warning(self, 'خطأ', message)
                return
            self.load_sections(course_code)
            QMessageBox.information(self, 'نجاح', 'تم حفظ الشعبة بنجاح')
            self.clear_section_form()
        except ValueError as e:
            QMessageBox.warning(self, 'خطأ', str(e))
    
    def clear_section_form(self):
        self.section_id_input.clear()
        self.section_instructor_input.clear()
        self.section_time_combo.setCurrentIndex(0)
        for widget in [self.section_start_input, self.section_end_input, self.section_hall_input, self.section_capacity_input]:
            widget.clear()
    
    def handle_delete_section(self):
        section_id = self.section_id_input.text().strip()
        if not section_id:
            QMessageBox.warning(self, 'خطأ', 'الرجاء اختيار شعبة أولاً')
            return
        reply = QMessageBox.question(self, 'تأكيد الحذف', f'هل أنت متأكد من حذف الشعبة {section_id}؟',
                                     QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No)
        if reply == QMessageBox.StandardButton.Yes:
            try:
                success, message = self.course_controller.delete_section(section_id)
                if not success:
                    QMessageBox.warning(self, 'خطأ', message)
                    return
                self.load_sections(self.sections_course_combo.currentText())
                self.clear_section_form()
                QMessageBox.information(self, 'نجاح', 'تم حذف الشعبة بنجاح')
            except Exception as e:
                QMessageBox.critical(self, 'خطأ', f'فشل الحذف: {str(e)}')
    
    def handle_delete_student(self):
        row = self.students_table.currentRow()
        if row == -1:
            QMessageBox.warning(self, "تحذير", "الرجاء اختيار طالب أولاً")
            return
        student_id = self.students_table.item(row, 0).text()
        reply = QMessageBox.question(self, 'تأكيد الحذف', f'هل أنت متأكد من حذف الطالب {student_id}؟\nسيتم حذف جميع بياناته.',
                                     QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No)
        if reply == QMessageBox.StandardButton.Yes:
            success, message = self.student_controller.delete_student(student_id)
            if not success:
                QMessageBox.warning(self, 'خطأ', message)
                return
            self.load_students()
            QMessageBox.information(self, "نجاح", "تم حذف الطالب بنجاح")
    
    def create_doctors_tab(self) -> QWidget:
        container = QWidget()
        layout = QHBoxLayout(container)
        left_frame = self._create_card_frame()
        left_layout = QVBoxLayout(left_frame)
        left_layout.addWidget(QLabel("قائمة Doctor"))
        self.doctors_table = QTableWidget()
        self.doctors_table.setColumnCount(3)
        self.doctors_table.setHorizontalHeaderLabels(['المعرف', 'الاسم', 'البريد'])
        self.doctors_table.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.Stretch)
        self.doctors_table.setSelectionBehavior(QTableWidget.SelectionBehavior.SelectRows)
        self.doctors_table.itemSelectionChanged.connect(self.on_doctor_selected)
        left_layout.addWidget(self.doctors_table)
        doctor_form_frame = QFrame()
        doctor_form_layout = QVBoxLayout(doctor_form_frame)
        doctor_form_layout.addWidget(QLabel("إضافة / تعديل Doctor"))
        form = QFormLayout()
        self.doctor_id_input = QLineEdit()
        self.doctor_name_input = QLineEdit()
        self.doctor_email_input = QLineEdit()
        self.doctor_preferred_courses_input = QLineEdit()
        self.doctor_preferred_courses_input.setPlaceholderText('مثال: COE200, MATH201 (مفصولة بفواصل)')
        self.doctor_time_availability_input = QLineEdit()
        self.doctor_time_availability_input.setPlaceholderText('مثال: Sunday-Tuesday 8-10, Wednesday-Thursday 14-16')
        form.addRow("معرف Doctor:", self.doctor_id_input)
        form.addRow("الاسم:", self.doctor_name_input)
        form.addRow("البريد:", self.doctor_email_input)
        form.addRow("المقررات المفضلة:", self.doctor_preferred_courses_input)
        form.addRow("التوفر الزمني:", self.doctor_time_availability_input)
        doctor_form_layout.addLayout(form)
        buttons_layout = QHBoxLayout()
        for text, handler, prop in [("حفظ Doctor", self.handle_save_doctor, None),
                                     ("حذف Doctor", self.handle_delete_doctor, "danger")]:
            btn = QPushButton(text)
            if prop: btn.setProperty("class", prop)
            btn.clicked.connect(handler)
            buttons_layout.addWidget(btn)
        doctor_form_layout.addLayout(buttons_layout)
        left_layout.addWidget(doctor_form_frame)
        left_layout.addWidget(QLabel("التعيينات الحالية:"))
        self.assignments_table = QTableWidget()
        self.assignments_table.setColumnCount(3)
        self.assignments_table.setHorizontalHeaderLabels(['المقرر', 'الشعبة', 'الإجراء'])
        self.assignments_table.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.Stretch)
        left_layout.addWidget(self.assignments_table)
        layout.addWidget(left_frame, 1)
        right_frame = self._create_card_frame()
        right_layout = QVBoxLayout(right_frame)
        right_layout.addWidget(QLabel("تعيين مقرر للـ Doctor"))
        assign_form = QFormLayout()
        self.assign_course_combo = QComboBox()
        self.assign_course_combo.currentTextChanged.connect(self.update_sections_combo)
        self.assign_section_combo = QComboBox()
        assign_form.addRow("المقرر:", self.assign_course_combo)
        assign_form.addRow("الشعبة:", self.assign_section_combo)
        right_layout.addLayout(assign_form)
        assign_btn = QPushButton("تعيين")
        assign_btn.clicked.connect(self.handle_assign_course)
        right_layout.addWidget(assign_btn)
        remove_btn = QPushButton("إزالة التعيين المحدد")
        remove_btn.setProperty("class", "danger")
        remove_btn.clicked.connect(self.handle_remove_assignment)
        right_layout.addWidget(remove_btn)
        schedule_tabs = QTabWidget()
        list_tab = QWidget()
        list_layout = QVBoxLayout(list_tab)
        self.doctor_schedule_table = QTableWidget()
        self.doctor_schedule_table.setColumnCount(5)
        self.doctor_schedule_table.setHorizontalHeaderLabels(['المقرر', 'الوقت', 'الأيام', 'القاعة', 'الحالة'])
        self.doctor_schedule_table.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.Stretch)
        list_layout.addWidget(self.doctor_schedule_table)
        schedule_tabs.addTab(list_tab, "القائمة")
        timetable_tab = QWidget()
        timetable_layout = QVBoxLayout(timetable_tab)
        self.doctor_weekly_timetable = QTableWidget()
        self.doctor_weekly_timetable.setColumnCount(6)
        self.doctor_weekly_timetable.setRowCount(14)
        self.doctor_weekly_timetable.setHorizontalHeaderLabels(['الأحد', 'الإثنين', 'الثلاثاء', 'الأربعاء', 'الخميس', 'السبت'])
        time_labels = [f"{hour}:00 - {hour+1}:00" for hour in range(8, 22)]
        self.doctor_weekly_timetable.setVerticalHeaderLabels(time_labels)
        self.doctor_weekly_timetable.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.Stretch)
        self.doctor_weekly_timetable.verticalHeader().setSectionResizeMode(QHeaderView.ResizeMode.Stretch)
        self.doctor_weekly_timetable.setEditTriggers(QTableWidget.EditTrigger.NoEditTriggers)
        self.doctor_weekly_timetable.setSelectionBehavior(QTableWidget.SelectionBehavior.SelectItems)
        timetable_layout.addWidget(QLabel('الجدول الأسبوعي البصري'))
        timetable_layout.addWidget(self.doctor_weekly_timetable)
        schedule_tabs.addTab(timetable_tab, "الجدول الأسبوعي")
        right_layout.addWidget(QLabel("الجدول الزمني للـ Doctor"))
        right_layout.addWidget(schedule_tabs)
        layout.addWidget(right_frame, 1)
        return container
    
    def load_doctors(self):
        self.doctors_table.setRowCount(0)
        for i, (doctor_id, name, email, preferred_courses, time_availability) in enumerate(self.doctor_controller.get_all_doctors()):
            self.doctors_table.insertRow(i)
            self.doctors_table.setItem(i, 0, QTableWidgetItem(doctor_id))
            self.doctors_table.setItem(i, 1, QTableWidgetItem(name))
            self.doctors_table.setItem(i, 2, QTableWidgetItem(email))
        self.assign_course_combo.clear()
        for code in sorted(self.course_controller._course_cache.keys()):
            self.assign_course_combo.addItem(code)
    
    def on_doctor_selected(self):
        row = self.doctors_table.currentRow()
        if row >= 0:
            doctor_id = self.doctors_table.item(row, 0).text()
            doctor = self.doctor_controller.get_doctor(doctor_id)
            if doctor:
                self.doctor_id_input.setText(doctor[0])
                self.doctor_name_input.setText(doctor[1])
                self.doctor_email_input.setText(doctor[2])
                self.doctor_preferred_courses_input.setText(doctor[3] or '')
                self.doctor_time_availability_input.setText(doctor[4] or '')
                self.load_doctor_assignments(doctor_id)
                self.load_doctor_schedule(doctor_id)
    
    def handle_save_doctor(self):
        doctor_id = self.doctor_id_input.text().strip()
        name = self.doctor_name_input.text().strip()
        email = self.doctor_email_input.text().strip()
        for field, msg in [(doctor_id, 'معرف Doctor مطلوب'), (name, 'اسم Doctor مطلوب'), (email, 'البريد الإلكتروني مطلوب')]:
            if not field:
                QMessageBox.warning(self, 'خطأ', msg)
                return
        try:
            preferred_courses = self.doctor_preferred_courses_input.text().strip()
            time_availability = self.doctor_time_availability_input.text().strip()
            success, message = self.doctor_controller.add_doctor(doctor_id, name, email, preferred_courses, time_availability)
            if not success:
                QMessageBox.critical(self, 'خطأ', message)
                return
            self.load_doctors()
            QMessageBox.information(self, 'نجاح', 'تم حفظ Doctor بنجاح')
            self.clear_doctor_form()
        except Exception as e:
            QMessageBox.critical(self, 'خطأ', f'فشل حفظ Doctor: {str(e)}')
    
    def handle_delete_doctor(self):
        doctor_id = self.doctor_id_input.text().strip()
        if not doctor_id:
            QMessageBox.warning(self, 'خطأ', 'الرجاء اختيار Doctor أولاً')
            return
        reply = QMessageBox.question(self, 'تأكيد الحذف', f'هل أنت متأكد من حذف Doctor {doctor_id}؟',
                                     QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No)
        if reply == QMessageBox.StandardButton.Yes:
            try:
                success, message = self.doctor_controller.delete_doctor(doctor_id)
                if not success:
                    QMessageBox.warning(self, 'خطأ', message)
                    return
                self.load_doctors()
                self.clear_doctor_form()
                QMessageBox.information(self, 'نجاح', 'تم حذف Doctor بنجاح')
            except Exception as e:
                QMessageBox.critical(self, 'خطأ', f'فشل الحذف: {str(e)}')
    
    def update_sections_combo(self, course_code: str):
        self.assign_section_combo.clear()
        if course_code:
            for section in [s for s in self.course_controller._section_cache.values() if s.course_code == course_code]:
                self.assign_section_combo.addItem(section.section_id)
    
    def handle_assign_course(self):
        row = self.doctors_table.currentRow()
        if row < 0:
            QMessageBox.warning(self, 'خطأ', 'الرجاء اختيار Doctor أولاً')
            return
        doctor_id = self.doctors_table.item(row, 0).text()
        course_code = self.assign_course_combo.currentText()
        section_id = self.assign_section_combo.currentText()
        for field, msg in [(course_code, 'الرجاء اختيار مقرر'), (section_id, 'الرجاء اختيار شعبة')]:
            if not field:
                QMessageBox.warning(self, 'خطأ', msg)
                return
        try:
            doctor = self.doctor_controller.get_doctor(doctor_id)
            if not doctor:
                QMessageBox.warning(self, 'خطأ', 'Doctor غير موجود')
                return
            preferred_courses = [c.strip() for c in (doctor[3] or '').split(',') if c.strip()]
            section = self.course_controller.get_section(section_id)
            if not section:
                QMessageBox.warning(self, 'خطأ', 'الشعبة المحددة غير موجودة')
                return
            if section.course_code != course_code:
                QMessageBox.warning(self, 'خطأ', 'الشعبة المحددة لا تنتمي لهذا المقرر')
                return
            warning_messages = []
            if preferred_courses and course_code not in preferred_courses:
                warning_messages.append(f"⚠️ تحذير: المقرر {course_code} غير موجود في قائمة المقررات المفضلة للـ Doctor")
            if self.doctor_controller.check_time_conflict(doctor_id, section.start_time, section.end_time):
                warning_messages.append("⚠️ تحذير: يوجد تعارض زمني مع التعيينات الموجودة")
            if warning_messages:
                reply = QMessageBox.question(self, 'تحذيرات', f'{chr(10).join(warning_messages)}\n\nهل تريد المتابعة مع التعيين؟',
                                             QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No)
                if reply == QMessageBox.StandardButton.No:
                    return
            success, message, assignment_id = self.doctor_controller.assign_course(doctor_id, course_code, section_id)
            if not success:
                QMessageBox.warning(self, 'خطأ', message)
                return
            self.load_doctor_assignments(doctor_id)
            self.load_doctor_schedule(doctor_id)
            QMessageBox.information(self, 'نجاح', 'تم تعيين المقرر بنجاح')
        except Exception as e:
            QMessageBox.critical(self, 'خطأ', f'فشل التعيين: {str(e)}')
    
    def handle_remove_assignment(self):
        row = self.assignments_table.currentRow()
        if row < 0:
            QMessageBox.warning(self, 'خطأ', 'الرجاء اختيار تعيين أولاً')
            return
        assignment_id_item = self.assignments_table.item(row, 3)
        if not assignment_id_item:
            QMessageBox.warning(self, 'خطأ', 'تعيين غير صحيح')
            return
        try:
            success, message = self.doctor_controller.remove_assignment(int(assignment_id_item.text()))
            if not success:
                QMessageBox.warning(self, 'خطأ', message)
                return
            doctor_row = self.doctors_table.currentRow()
            if doctor_row >= 0:
                doctor_id = self.doctors_table.item(doctor_row, 0).text()
                self.load_doctor_assignments(doctor_id)
                self.load_doctor_schedule(doctor_id)
            QMessageBox.information(self, 'نجاح', 'تم إزالة التعيين بنجاح')
        except Exception as e:
            QMessageBox.critical(self, 'خطأ', f'فشل الإزالة: {str(e)}')
    
    def load_doctor_assignments(self, doctor_id: str):
        self.assignments_table.setRowCount(0)
        for i, (assignment_id, doc_id, course_code, section_id) in enumerate(self.doctor_controller.get_assignments(doctor_id)):
            self.assignments_table.insertRow(i)
            self.assignments_table.setItem(i, 0, QTableWidgetItem(course_code))
            self.assignments_table.setItem(i, 1, QTableWidgetItem(section_id or 'N/A'))
            remove_btn = QPushButton("حذف")
            remove_btn.setProperty("class", "danger")
            remove_btn.clicked.connect(lambda checked, aid=assignment_id: self.remove_assignment_by_id(aid))
            self.assignments_table.setCellWidget(i, 2, remove_btn)
            self.assignments_table.setItem(i, 3, QTableWidgetItem(str(assignment_id)))
            self.assignments_table.setColumnHidden(3, True)
    
    def remove_assignment_by_id(self, assignment_id: int):
        try:
            success, message = self.doctor_controller.remove_assignment(assignment_id)
            if not success:
                QMessageBox.warning(self, 'خطأ', message)
                return
            doctor_row = self.doctors_table.currentRow()
            if doctor_row >= 0:
                doctor_id = self.doctors_table.item(doctor_row, 0).text()
                self.load_doctor_assignments(doctor_id)
                self.load_doctor_schedule(doctor_id)
            QMessageBox.information(self, 'نجاح', 'تم إزالة التعيين بنجاح')
        except Exception as e:
            QMessageBox.critical(self, 'خطأ', f'فشل الإزالة: {str(e)}')
    
    def load_doctor_schedule(self, doctor_id: str):
        self.doctor_schedule_table.setRowCount(0)
        schedule = self.doctor_controller.get_schedule(doctor_id)
        for row in range(self.doctor_weekly_timetable.rowCount()):
            for col in range(self.doctor_weekly_timetable.columnCount()):
                self.doctor_weekly_timetable.setItem(row, col, None)
        colors = [QColor(173, 216, 230), QColor(144, 238, 144), QColor(255, 182, 193),
                  QColor(221, 160, 221), QColor(255, 218, 185), QColor(176, 224, 230), QColor(255, 228, 196)]
        course_colors = {}
        color_index = 0
        for i, item in enumerate(schedule):
            section_id = item.get('section_id', '')
            section = self.course_controller.get_section(section_id) if section_id else None
            self.doctor_schedule_table.insertRow(i)
            course_code = item.get('course_code', '')
            course_name = item.get('course_name', '')
            self.doctor_schedule_table.setItem(i, 0, QTableWidgetItem(f"{course_code} - {course_name}"))
            start_time, end_time = item.get('start_time', 0), item.get('end_time', 0)
            self.doctor_schedule_table.setItem(i, 1, QTableWidgetItem(f"{start_time}:00 - {end_time}:00"))
            days_str = section.days if section and section.days else ''
            self.doctor_schedule_table.setItem(i, 2, QTableWidgetItem(days_str if days_str else 'غير محدد'))
            self.doctor_schedule_table.setItem(i, 3, QTableWidgetItem(item.get('hall', '')))
            has_conflict = self.doctor_controller.check_time_conflict(doctor_id, start_time, end_time, section_id)
            self.doctor_schedule_table.setItem(i, 4, QTableWidgetItem("⚠️ تعارض" if has_conflict else "✅ جيد"))
            if section:
                if course_code not in course_colors:
                    course_colors[course_code] = colors[color_index % len(colors)]
                    color_index += 1
                color = course_colors[course_code]
                start_row, end_row = start_time - 8, end_time - 8
                days_to_use = item.get('days', '') if item.get('days', '') else days_str
                if days_to_use:
                    day_to_column = {'الأحد': 0, 'الإثنين': 1, 'الثلاثاء': 2, 'الأربعاء': 3, 'الخميس': 4, 'السبت': 5}
                    days_list = [day.strip() for day in days_to_use.split(',') if day.strip()]
                    for day_name in days_list:
                        if day_name in day_to_column:
                            day_column = day_to_column[day_name]
                            for row in range(start_row, end_row):
                                if 0 <= row < self.doctor_weekly_timetable.rowCount():
                                    item_text = f"{course_code}\n{section.instructor if section else ''}\n{item.get('hall', '')}"
                                    timetable_item = QTableWidgetItem(item_text)
                                    timetable_item.setBackground(QBrush(color))
                                    timetable_item.setTextAlignment(Qt.AlignmentFlag.AlignCenter)
                                    self.doctor_weekly_timetable.setItem(row, day_column, timetable_item)
    
    def clear_doctor_form(self):
        for widget in [self.doctor_id_input, self.doctor_name_input, self.doctor_email_input,
                       self.doctor_preferred_courses_input, self.doctor_time_availability_input]:
            widget.clear()
        self.assignments_table.setRowCount(0)
        self.doctor_schedule_table.setRowCount(0)
        for row in range(self.doctor_weekly_timetable.rowCount()):
            for col in range(self.doctor_weekly_timetable.columnCount()):
                self.doctor_weekly_timetable.setItem(row, col, None)
