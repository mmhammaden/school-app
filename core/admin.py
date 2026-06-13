from django.contrib import admin
from .models import SchoolClass, Teacher, TeacherSubject, Student, Grade, ClassSubject

@admin.register(SchoolClass)
class SchoolClassAdmin(admin.ModelAdmin):
    list_display = ('class_name', 'level', 'class_number', 'active')
    list_filter = ('active', 'level')

@admin.register(Teacher)
class TeacherAdmin(admin.ModelAdmin):
    list_display = ('name', 'phone')
    search_fields = ('name', 'phone')

@admin.register(TeacherSubject)
class TeacherSubjectAdmin(admin.ModelAdmin):
    list_display = ('teacher', 'subject', 'school_class')
    list_filter = ('subject', 'school_class')

@admin.register(Student)
class StudentAdmin(admin.ModelAdmin):
    list_display = ('full_name', 'school_class', 'student_number', 'rim_number')
    list_filter = ('school_class',)
    search_fields = ('full_name', 'rim_number')

@admin.register(Grade)
class GradeAdmin(admin.ModelAdmin):
    list_display = ('student', 'subject', 'assessment_type', 'note', 'teacher', 'modified_by_admin')
    list_filter = ('subject', 'assessment_type', 'modified_by_admin')

@admin.register(ClassSubject)
class ClassSubjectAdmin(admin.ModelAdmin):
    list_display = ('class_name', 'subject_key', 'coefficient')
    list_filter = ('class_name',)
