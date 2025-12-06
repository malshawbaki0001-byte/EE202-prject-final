"""
================================================================================
App Module - التطبيق الرئيسي + الأنماط
================================================================================

يحتوي على:
- الأنماط (LIGHT_MODE_QSS, DARK_MODE_QSS)
- دالة apply_shadow
- MainApp (التطبيق الرئيسي)
- MainWindow (النافذة الرئيسية)
"""

import sys
from typing import Optional
from PyQt6.QtWidgets import QApplication, QMainWindow, QGraphicsDropShadowEffect, QWidget, QDialog, QMessageBox
from PyQt6.QtGui import QColor
from PyQt6.QtCore import Qt

import domain_models

__all__ = ['AppModule']

def _generate_qss(colors: dict) -> str:
    """توليد QSS ديناميكياً من قواميس الألوان"""
    return f"""
QDialog, QWidget, QMainWindow {{ background-color: {colors['bg']}; font-family: "Arial", sans-serif; color: {colors['text']}; }}
QFrame[class="card"], QWidget[class="card"] {{ background-color: {colors['card']}; border-radius: 10px; }}
QLabel {{ font-size: 14px; font-weight: bold; color: {colors['text']}; }}
QLabel#TitleLabel {{ font-size: 24px; font-weight: bold; color: {colors['title']}; }}
QLineEdit, QComboBox {{
    font-size: 14px; padding: 10px 15px; border: 1px solid {colors['border']};
    border-radius: 5px; background-color: {colors['input']}; color: {colors['input_text']};
}}
QLineEdit:focus, QComboBox:focus {{ border: 1px solid #007bff; }}
QPushButton {{
    font-size: 14px; font-weight: bold; color: white;
    padding: 12px; border-radius: 5px; border: none; margin-top: 5px;
    background-color: #007bff;
}}
QPushButton:hover {{ background-color: #0056b3; }}
QPushButton[class="secondary"] {{ background-color: #6c757d; }}
QPushButton[class="secondary"]:hover {{ background-color: #5a6268; }}
QPushButton[class="danger"] {{ background-color: #dc3545; }}
QPushButton[class="danger"]:hover {{ background-color: #c82333; }}
QTableWidget {{
    background-color: {colors['card']}; border: 1px solid {colors['border']};
    border-radius: 5px; font-size: 13px;
    selection-background-color: #007bff; selection-color: white;
}}
QHeaderView::section {{
    background-color: {colors['header']}; padding: 8px; border: none;
    border-bottom: 1px solid {colors['border']}; font-weight: bold; color: {colors.get('header_text', colors['text'])};
}}
QListWidget {{
    background-color: {colors['card']}; border: 1px solid {colors['border']};
    border-radius: 5px; font-size: 14px;
}}
QListWidget::item {{ padding: 10px; }}
QListWidget::item:selected {{ background-color: #007bff; color: white; }}
QStatusBar {{ color: {colors['text']}; font-weight: bold; }}
QPushButton[class="theme_button"] {{
    background-color: {colors['theme_btn']}; color: {colors['text']};
    font-size: 16px; font-weight: bold;
    min-width: 30px; max-width: 30px;
    min-height: 30px; max-height: 30px;
    border-radius: 15px;
    {colors.get('theme_btn_margin', '')}
}}
"""

class AppModule:
    """
    كلاس التطبيق الرئيسي + الأنماط
    
    التبعيات:
    - ❌ لا يعتمد على أي طبقة أخرى (فقط PyQt6)
    - ✅ يستخدمه: AuthModule, StudentModule, AdminModule
    
    المسؤوليات:
    - إدارة الأنماط (Light/Dark Mode)
    - أدوات مساعدة للواجهة الرسومية
    - النافذة الرئيسية والتطبيق
    """
    
    # ========================================================================
    # STYLES
    # ========================================================================
    
    # تعريف الألوان لكل نمط
    _LIGHT_COLORS = {
        'bg': '#f0f2f5', 'card': '#ffffff', 'text': '#333', 'title': '#003366',
        'border': '#d0d0d0', 'input': '#fafafa', 'input_text': 'black',
        'header': '#f8f9fa', 'theme_btn': '#e0e0e0'
    }
    
    _DARK_COLORS = {
        'bg': '#2b2b2b', 'card': '#3c3c3c', 'text': '#f0f0f0', 'title': '#aaccff',
        'border': '#555', 'input': '#444', 'input_text': '#f0f0f0',
        'header': '#444', 'header_text': '#f0f0f0', 'theme_btn': '#555',
        'theme_btn_margin': 'margin-left: 10px;'
    }
    
    # توليد الأنماط
    LIGHT_MODE_QSS = _generate_qss(_LIGHT_COLORS)
    DARK_MODE_QSS = _generate_qss(_DARK_COLORS)
    
    @staticmethod
    def apply_shadow(widget: QWidget) -> None:
        """
        تطبيق تأثير الظل على الويدجت
        
        Args:
            widget: الويدجت المراد تطبيق الظل عليه
        """
        shadow = QGraphicsDropShadowEffect()
        shadow.setBlurRadius(25)
        shadow.setColor(QColor(0, 0, 0, 80))
        shadow.setOffset(0, 5)
        widget.setGraphicsEffect(shadow)
    
    # ========================================================================
    # MAIN WINDOW
    # ========================================================================
    
    class MainWindow(QMainWindow):
        """
        النافذة الرئيسية - تدير الواجهة الرسومية الشاملة
        
        التبعيات:
        - ✅ يعتمد على: AuthModule (UserManager, StudentManager, LoginDialog)
        - ✅ يعتمد على: StudentModule (Dashboard)
        - ✅ يعتمد على: AdminModule (AdminDashboard)
        - ✅ يعتمد على: DomainModels (User)
        
        المسؤوليات:
        - إدارة دورة حياة التطبيق
        - عرض شاشة تسجيل الدخول
        - توجيه المستخدم للوحة التحكم المناسبة
        """
        def __init__(self, parent: Optional[QWidget] = None) -> None:
            """
            تهيئة النافذة الرئيسية
            
            Args:
                parent: الويدجت الأب (اختياري)
            """
            super().__init__(parent)
            self.setWindowTitle('نظام التسجيل الجامعي - ODUS')
            self.setGeometry(100, 100, 1200, 800)
            self.setLayoutDirection(Qt.LayoutDirection.RightToLeft)
            
            # Import here to avoid circular imports
            import auth_module
            
            self.user_manager = auth_module.AuthModule.UserManager()
            self.student_manager = auth_module.AuthModule.StudentManager()
            
            # إنشاء حساب مدير افتراضي إذا لم يكن موجوداً
            self.user_manager.create_default_admin()
            
            # Current dashboard
            self.current_dashboard: Optional[QWidget] = None
            self.is_dark_mode: bool = False
            
            # إخفاء النافذة الرئيسية حتى يتم تسجيل الدخول
            self.hide()
        
        def Show_login(self) -> None:
            """
            عرض شاشة تسجيل الدخول
            
            يعرض نافذة تسجيل الدخول ويوجه المستخدم إلى لوحة التحكم المناسبة
            بناءً على نوع المستخدم (طالب أو مدير)
            """
            import auth_module
            
            # إنشاء نافذة تسجيل الدخول كنافذة مستقلة (بدون parent)
            login = auth_module.AuthModule.LoginDialog(self.user_manager, parent=None)
            result = login.exec()
            
            # إذا ألغى المستخدم تسجيل الدخول، أغلق التطبيق
            if result != QDialog.DialogCode.Accepted:
                QApplication.instance().quit()
                return
            
            # تسجيل الدخول نجح
            import domain_models
            user: Optional[domain_models.DomainModels.User] = login.current_user
            if not user:
                QApplication.instance().quit()
                return
                
            self.is_dark_mode = login.is_dark_mode
            
            # Apply theme
            app = QApplication.instance()
            if app:
                if self.is_dark_mode:
                    app.setStyleSheet(AppModule.DARK_MODE_QSS)
                else:
                    app.setStyleSheet(AppModule.LIGHT_MODE_QSS)
            
            # Show main window and appropriate dashboard
            self.show()
            try:
                if user.is_student():
                    self.Show_student_dashboard(user)
                elif user.is_admin():
                    self.Show_admin_dashboard(user)
            except Exception as e:
                QMessageBox.critical(self, "خطأ", f"حدث خطأ: {str(e)}")
        
        def Show_student_dashboard(self, user: 'domain_models.DomainModels.User') -> None:
            """
            عرض لوحة تحكم الطالب
            
            Args:
                user: كائن المستخدم (طالب)
            """
            import student_module
            
            student = self.student_manager.get_student(user.user_id)
            if not student:
                QMessageBox.critical(self, "خطأ", "تعذر تحميل بيانات الطالب")
                return
            
            # Remove previous dashboard
            if self.current_dashboard:
                self.setCentralWidget(None)
                self.current_dashboard.deleteLater()
            
            # Create and show student dashboard
            dashboard = student_module.StudentModule.Dashboard(student)
            dashboard.is_dark_mode = self.is_dark_mode
            if self.is_dark_mode and hasattr(dashboard, 'theme_button'):
                dashboard.theme_button.setText("☀️")
            
            self.setCentralWidget(dashboard)
            self.current_dashboard = dashboard
        
        def Show_admin_dashboard(self, user: 'domain_models.DomainModels.User') -> None:
            """
            عرض لوحة تحكم المدير
            
            Args:
                user: كائن المستخدم (مدير)
            """
            import admin_module
            
            # Remove previous dashboard
            if self.current_dashboard:
                self.setCentralWidget(None)
                self.current_dashboard.deleteLater()
            
            # Create and show admin dashboard
            dashboard = admin_module.AdminDashboard(user)
            dashboard.is_dark_mode = self.is_dark_mode
            if self.is_dark_mode and hasattr(dashboard, 'theme_button'):
                dashboard.theme_button.setText("☀️")
            
            self.setCentralWidget(dashboard)
            self.current_dashboard = dashboard
    
    # ========================================================================
    # MAIN APP
    # ========================================================================
    
    class MainApp(QApplication):
        """
        التطبيق الرئيسي - نقطة الدخول للتطبيق
        
        التبعيات:
        - ✅ يعتمد على: AppModule.MainWindow
        
        المسؤوليات:
        - تهيئة التطبيق
        - تشغيل حلقة الأحداث الرئيسية
        """
        def __init__(self, argv: list) -> None:
            """
            تهيئة التطبيق الرئيسي
            
            Args:
                argv: قائمة معاملات سطر الأوامر
            """
            super().__init__(argv)
            self.setStyleSheet(AppModule.LIGHT_MODE_QSS)
        
        def Run(self) -> int:
            """تشغيل حلقة التطبيق الرئيسية"""
            try:
                main_window = AppModule.MainWindow()
                main_window.Show_login()
                return self.exec()
            except Exception as e:
                print(f"Error running application: {e}")
                return 1


if __name__ == '__main__':
    try:
        app = AppModule.MainApp(sys.argv)
        sys.exit(app.Run())
    except Exception as e:
        print(f"Fatal error: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)

