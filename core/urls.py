from django.urls import path
from .views.auth import login_view, logout_view
from .views import admin as admin_views
from .views import teacher as teacher_views

urlpatterns = [
    # Auth
    path('', login_view, name='login'),
    path('logout/', logout_view, name='logout'),

    # Admin
    path('admin-dashboard/', admin_views.dashboard, name='admin_dashboard'),
    path('students/add/', admin_views.add_student, name='add_student'),
    path('students/', admin_views.view_students, name='view_students'),
    path('students/<int:student_id>/edit/', admin_views.edit_student, name='edit_student'),
    path('students/<int:student_id>/delete/', admin_views.delete_student, name='delete_student'),
    path('students/import/', admin_views.import_students, name='import_students'),
    path('teachers/', admin_views.manage_teachers, name='manage_teachers'),
    path('classes/', admin_views.manage_classes, name='manage_classes'),
    path('coefficients/', admin_views.manage_coefficients, name='manage_coefficients'),
    path('grades/admin/', admin_views.admin_grade_entry, name='admin_grade_entry'),
    path('trimestre/<int:trimestre>/', admin_views.trimestre_dashboard, name='trimestre_dashboard'),
    path('export/<int:trimestre>/', admin_views.export_excel_view, name='export_excel'),
    path('reports/', admin_views.generate_reports_view, name='generate_reports'),

    # Teacher
    path('teacher/', teacher_views.dashboard, name='teacher_dashboard'),
    path('teacher/grades/', teacher_views.grade_entry, name='grade_entry'),
]
