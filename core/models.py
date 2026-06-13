from django.db import models
from django.contrib.auth.hashers import make_password, check_password


class SchoolClass(models.Model):
    class_name = models.CharField(max_length=20, unique=True)
    level = models.CharField(max_length=10)       # e.g. AS, SN, MS
    class_number = models.CharField(max_length=5) # e.g. 1, 2, A, C
    active = models.BooleanField(default=True)

    def __str__(self):
        return self.class_name

    class Meta:
        ordering = ['class_name']


class Teacher(models.Model):
    name = models.CharField(max_length=100)
    phone = models.CharField(max_length=20, unique=True)
    password_hash = models.CharField(max_length=255)

    def set_password(self, raw_password):
        self.password_hash = make_password(raw_password)

    def check_password(self, raw_password):
        return check_password(raw_password, self.password_hash)

    def __str__(self):
        return self.name

    class Meta:
        ordering = ['name']


class TeacherSubject(models.Model):
    teacher = models.ForeignKey(Teacher, on_delete=models.CASCADE, related_name='assignments')
    subject = models.CharField(max_length=50)
    school_class = models.CharField(max_length=20)

    class Meta:
        unique_together = ('teacher', 'subject', 'school_class')

    def __str__(self):
        return f"{self.teacher.name} - {self.subject} ({self.school_class})"


class Student(models.Model):
    full_name = models.CharField(max_length=150)
    school_class = models.CharField(max_length=20)
    student_number = models.IntegerField()
    rim_number = models.CharField(max_length=50, blank=True, null=True, unique=True)

    class Meta:
        unique_together = ('full_name', 'school_class')
        ordering = ['school_class', 'student_number']

    def __str__(self):
        return f"{self.full_name} ({self.school_class})"


class Grade(models.Model):
    ASSESSMENT_CHOICES = [
        ('comp1', 'Composition 1'),
        ('comp2', 'Composition 2'),
        ('comp3', 'Composition 3'),
        ('int1', 'Interrogation 1'),
        ('int2', 'Interrogation 2'),
        ('int3', 'Interrogation 3'),
    ]

    student = models.ForeignKey(Student, on_delete=models.CASCADE, related_name='grades')
    subject = models.CharField(max_length=50)
    assessment_type = models.CharField(max_length=10, choices=ASSESSMENT_CHOICES)
    note = models.DecimalField(max_digits=4, decimal_places=2)
    teacher = models.ForeignKey(Teacher, on_delete=models.SET_NULL, null=True, blank=True)
    modified_by_admin = models.BooleanField(default=False)
    date_created = models.DateTimeField(auto_now=True)

    class Meta:
        unique_together = ('student', 'subject', 'assessment_type')

    def __str__(self):
        return f"{self.student} - {self.subject} {self.assessment_type}: {self.note}"


class ClassSubject(models.Model):
    class_name = models.CharField(max_length=20)
    subject_key = models.CharField(max_length=50)
    coefficient = models.IntegerField(default=1)

    class Meta:
        unique_together = ('class_name', 'subject_key')

    def __str__(self):
        return f"{self.class_name} - {self.subject_key} (coef {self.coefficient})"
