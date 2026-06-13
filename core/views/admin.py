import json
import secrets
from functools import wraps
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib import messages
from django.http import HttpResponse
from django.db import IntegrityError
from ..models import Student, Teacher, TeacherSubject, Grade, SchoolClass, ClassSubject
from ..config import ALL_SUBJECTS, DEFAULT_CLASS_SUBJECTS
from ..utils import export_excel, generate_word_report, calculate_student_average


def admin_required(view_func):
    @wraps(view_func)
    def wrapper(request, *args, **kwargs):
        if not request.session.get('admin_logged'):
            return redirect('login')
        return view_func(request, *args, **kwargs)
    return wrapper


# ---------------------------------------------------------------------------
# Dashboard
# ---------------------------------------------------------------------------

@admin_required
def dashboard(request):
    context = {
        'students_count': Student.objects.count(),
        'teachers_count': Teacher.objects.count(),
        'grades_count':   Grade.objects.count(),
    }
    return render(request, 'admin/dashboard.html', context)


# ---------------------------------------------------------------------------
# Students
# ---------------------------------------------------------------------------

@admin_required
def add_student(request):
    classes = SchoolClass.objects.filter(active=True)
    if request.method == 'POST':
        full_name = request.POST.get('full_name', '').strip()
        school_class = request.POST.get('school_class', '').strip()
        rim_number = request.POST.get('rim_number', '').strip() or None

        if not full_name or not school_class:
            messages.error(request, 'يرجى ملء جميع الحقول المطلوبة.')
        elif Student.objects.filter(full_name=full_name, school_class=school_class).exists():
            messages.error(request, 'طالب بهذا الاسم موجود بالفعل في نفس الصف.')
        elif rim_number and Student.objects.filter(rim_number=rim_number).exists():
            messages.error(request, 'رقم الريم هذا موجود بالفعل.')
        else:
            next_num = (Student.objects.filter(school_class=school_class).order_by('-student_number').first())
            next_num = (next_num.student_number + 1) if next_num else 1
            Student.objects.create(full_name=full_name, school_class=school_class,
                                   student_number=next_num, rim_number=rim_number)
            messages.success(request, f'تم إضافة الطالب بنجاح! (رقم {next_num} في الصف)')

    return render(request, 'admin/add_student.html', {'classes': classes})


@admin_required
def view_students(request):
    school_class = request.GET.get('class', '')
    search_query = request.GET.get('q', '').strip()
    page_str = request.GET.get('page', '1')

    students = Student.objects.all()
    if school_class:
        students = students.filter(school_class=school_class)
    if search_query:
        students = students.filter(full_name__icontains=search_query)

    students = students.order_by('school_class', 'student_number')

    # Pagination: 50 per page
    from django.core.paginator import Paginator
    paginator = Paginator(students, 50)
    try:
        page = int(page_str)
        if page < 1:
            page = 1
        elif page > paginator.num_pages:
            page = paginator.num_pages
    except (ValueError, TypeError):
        page = 1

    page_obj = paginator.page(page)
    total_count = paginator.count

    classes = SchoolClass.objects.filter(active=True)
    return render(request, 'admin/view_students.html', {
        'students': page_obj.object_list,
        'classes': classes,
        'selected_class': school_class,
        'search_query': search_query,
        'page': page,
        'total_pages': paginator.num_pages,
        'total_count': total_count,
    })


@admin_required
def edit_student(request, student_id):
    student = get_object_or_404(Student, id=student_id)
    classes = SchoolClass.objects.filter(active=True)
    if request.method == 'POST':
        full_name = request.POST.get('full_name', '').strip()
        school_class = request.POST.get('school_class', '').strip()
        rim_number = request.POST.get('rim_number', '').strip() or None
        student_number = request.POST.get('student_number', '').strip()

        if not full_name or not school_class:
            messages.error(request, 'يرجى ملء جميع الحقول المطلوبة.')
        else:
            dup = Student.objects.filter(full_name=full_name, school_class=school_class).exclude(id=student.id)
            if dup.exists():
                messages.error(request, 'طالب بهذا الاسم موجود بالفعل في نفس الصف.')
            elif rim_number and Student.objects.filter(rim_number=rim_number).exclude(id=student.id).exists():
                messages.error(request, 'رقم الريم هذا موجود بالفعل.')
            else:
                student.full_name = full_name
                student.school_class = school_class
                student.rim_number = rim_number
                if student_number.isdigit():
                    student.student_number = int(student_number)
                student.save()
                messages.success(request, 'تم تعديل بيانات الطالب بنجاح.')
                return redirect('view_students')

    return render(request, 'admin/edit_student.html', {
        'student': student, 'classes': classes,
    })


@admin_required
def delete_student(request, student_id):
    if request.method == 'POST':
        get_object_or_404(Student, id=student_id).delete()
        messages.success(request, 'تم حذف الطالب بنجاح.')
    return redirect('view_students')


@admin_required
def import_students(request):
    if request.method == 'POST' and request.FILES.get('excel_file'):
        uploaded_file = request.FILES['excel_file']

        # Validate file type
        if not uploaded_file.name.endswith('.xlsx'):
            messages.error(request, 'يرجى رفع ملف Excel بصيغة .xlsx فقط.')
            classes = SchoolClass.objects.filter(active=True)
            return render(request, 'admin/import_students.html', {'classes': classes})

        import openpyxl
        try:
            wb = openpyxl.load_workbook(uploaded_file)
        except Exception:
            messages.error(request, 'تعذر فتح الملف. تأكد من أنه ملف Excel صالح.')
            classes = SchoolClass.objects.filter(active=True)
            return render(request, 'admin/import_students.html', {'classes': classes})

        ws = wb.active
        school_class = request.POST.get('school_class', '').strip()
        count = 0
        errors = []
        for row_num, row in enumerate(ws.iter_rows(min_row=2, values_only=True), start=2):
            full_name = str(row[0]).strip() if row[0] else ''
            rim = str(row[1]).strip() if len(row) > 1 and row[1] else None
            if not full_name:
                continue
            if Student.objects.filter(full_name=full_name, school_class=school_class).exists():
                continue
            if rim and Student.objects.filter(rim_number=rim).exists():
                errors.append(f'السطر {row_num}: رقم الريم {rim} موجود بالفعل (تم تخطي {full_name})')
                continue
            next_num = (Student.objects.filter(school_class=school_class).order_by('-student_number').first())
            next_num = (next_num.student_number + 1) if next_num else 1
            try:
                Student.objects.create(full_name=full_name, school_class=school_class,
                                       student_number=next_num, rim_number=rim)
                count += 1
            except IntegrityError:
                errors.append(f'السطر {row_num}: تعذر إضافة {full_name} (خطأ في قاعدة البيانات)')

        msg = f'تم استيراد {count} طالب بنجاح.'
        if errors:
            msg += ' | ' + ' | '.join(errors[:5])
            if len(errors) > 5:
                msg += f' | و{len(errors) - 5} أخطاء أخرى'
        messages.success(request, msg)

    classes = SchoolClass.objects.filter(active=True)
    return render(request, 'admin/import_students.html', {'classes': classes})


# ---------------------------------------------------------------------------
# Teachers
# ---------------------------------------------------------------------------

@admin_required
def manage_teachers(request):
    if request.method == 'POST':
        action = request.POST.get('action')

        if action == 'add_teacher':
            name = request.POST.get('name', '').strip()
            phone = request.POST.get('phone', '').strip()
            password = request.POST.get('password', '')
            if not name or not phone or not password:
                messages.error(request, 'يرجى ملء جميع الحقول.')
            elif Teacher.objects.filter(phone=phone).exists():
                messages.error(request, 'رقم الهاتف هذا مستخدم بالفعل.')
            else:
                t = Teacher(name=name, phone=phone)
                t.set_password(password)
                t.save()
                messages.success(request, 'تم إضافة المدرس بنجاح.')

        elif action == 'update_teacher':
            t = get_object_or_404(Teacher, id=request.POST.get('teacher_id'))
            name = request.POST.get('name', '').strip()
            phone = request.POST.get('phone', '').strip()
            if Teacher.objects.filter(phone=phone).exclude(id=t.id).exists():
                messages.error(request, 'رقم الهاتف هذا مستخدم بالفعل.')
            else:
                t.name, t.phone = name, phone
                t.save()
                messages.success(request, 'تم تعديل المدرس بنجاح.')

        elif action == 'delete_teacher':
            get_object_or_404(Teacher, id=request.POST.get('teacher_id')).delete()
            messages.success(request, 'تم حذف المدرس بنجاح.')

        elif action == 'reset_password':
            t = get_object_or_404(Teacher, id=request.POST.get('teacher_id'))
            new_password = secrets.token_hex(4)  # 8-char random hex
            t.set_password(new_password)
            t.save()
            messages.success(request, f"تم إعادة تعيين كلمة المرور. كلمة المرور الجديدة: {new_password}")

        elif action == 'assign_subjects':
            t = get_object_or_404(Teacher, id=request.POST.get('teacher_id'))
            t.assignments.all().delete()
            for assignment in request.POST.getlist('assignments'):
                subject, school_class = assignment.split('|')
                TeacherSubject.objects.create(teacher=t, subject=subject, school_class=school_class)
            messages.success(request, 'تم تخصيص المواد بنجاح.')

        elif action == 'delete_subject':
            t = get_object_or_404(Teacher, id=request.POST.get('teacher_id'))
            TeacherSubject.objects.filter(
                teacher=t,
                subject=request.POST.get('subject'),
                school_class=request.POST.get('school_class')
            ).delete()
            messages.success(request, 'تم حذف المادة بنجاح.')

        return redirect('manage_teachers')

    teachers = Teacher.objects.prefetch_related('assignments').all()
    all_assignments = list(TeacherSubject.objects.values('teacher_id', 'subject', 'school_class'))
    teacher_assignments = {}
    for a in all_assignments:
        teacher_assignments.setdefault(a['teacher_id'], []).append(
            {'subject': a['subject'], 'class': a['school_class']}
        )

    # Build subject→classes map from DEFAULT_CLASS_SUBJECTS
    subject_classes = {}
    for cls, subjects in DEFAULT_CLASS_SUBJECTS.items():
        for subj in subjects:
            subject_classes.setdefault(subj, []).append(cls)

    return render(request, 'admin/manage_teachers.html', {
        'teachers': teachers,
        'all_subjects': ALL_SUBJECTS,
        'subject_classes': subject_classes,
        'teacher_assignments_json': json.dumps(teacher_assignments),
        'all_assignments': all_assignments,
    })


# ---------------------------------------------------------------------------
# Classes
# ---------------------------------------------------------------------------

@admin_required
def manage_classes(request):
    if request.method == 'POST':
        action = request.POST.get('action')
        if action == 'add_class':
            class_name = request.POST.get('class_name', '').strip().upper()
            level = request.POST.get('level', '').strip()
            class_number = request.POST.get('class_number', '').strip()
            if not SchoolClass.objects.filter(class_name=class_name).exists():
                SchoolClass.objects.create(class_name=class_name, level=level, class_number=class_number)
                messages.success(request, f'تم إضافة الصف {class_name} بنجاح.')
            else:
                messages.error(request, 'هذا الصف موجود بالفعل.')
        elif action == 'toggle_class':
            cls = get_object_or_404(SchoolClass, id=request.POST.get('class_id'))
            cls.active = not cls.active
            cls.save()
        elif action == 'delete_class':
            get_object_or_404(SchoolClass, id=request.POST.get('class_id')).delete()
            messages.success(request, 'تم حذف الصف بنجاح.')
        return redirect('manage_classes')

    return render(request, 'admin/manage_classes.html', {'classes': SchoolClass.objects.all()})


# ---------------------------------------------------------------------------
# Coefficients
# ---------------------------------------------------------------------------

@admin_required
def manage_coefficients(request):
    if request.method == 'POST':
        class_name = request.POST.get('class_name')
        for key, val in request.POST.items():
            if key.startswith('coef_'):
                subject_key = key[5:]
                try:
                    coef = int(val)
                    ClassSubject.objects.update_or_create(
                        class_name=class_name, subject_key=subject_key,
                        defaults={'coefficient': coef}
                    )
                except (ValueError, TypeError):
                    pass
        messages.success(request, 'تم حفظ الضوارب بنجاح.')
        return redirect('manage_coefficients')

    selected_class = request.GET.get('class', '')
    current_coefs = {}
    if selected_class:
        for cs in ClassSubject.objects.filter(class_name=selected_class):
            current_coefs[cs.subject_key] = cs.coefficient
        if not current_coefs:
            current_coefs = DEFAULT_CLASS_SUBJECTS.get(selected_class, {})

    return render(request, 'admin/manage_coefficients.html', {
        'classes': SchoolClass.objects.filter(active=True),
        'all_subjects': ALL_SUBJECTS,
        'selected_class': selected_class,
        'current_coefs': current_coefs,
        'default_subjects': DEFAULT_CLASS_SUBJECTS.get(selected_class, {}),
    })


# ---------------------------------------------------------------------------
# Admin grade entry
# ---------------------------------------------------------------------------

@admin_required
def admin_grade_entry(request):
    if request.method == 'POST':
        student_id = request.POST.get('student_id')
        subject = request.POST.get('subject')
        assessment_type = request.POST.get('assessment_type')
        note = request.POST.get('note')
        try:
            note = float(note)
            if not (0 <= note <= 20):
                raise ValueError
            student = get_object_or_404(Student, id=student_id)
            Grade.objects.update_or_create(
                student=student, subject=subject, assessment_type=assessment_type,
                defaults={'note': note, 'modified_by_admin': True}
            )
            messages.success(request, 'تم حفظ الدرجة بنجاح.')
        except ValueError:
            messages.error(request, 'درجة غير صالحة (0-20).')
        return redirect('admin_grade_entry')

    selected_class = request.GET.get('class', '')
    students = Student.objects.filter(school_class=selected_class) if selected_class else []
    classes = SchoolClass.objects.filter(active=True)
    return render(request, 'admin/grade_entry.html', {
        'classes': classes, 'students': students,
        'selected_class': selected_class, 'all_subjects': ALL_SUBJECTS,
    })


# ---------------------------------------------------------------------------
# Trimestre dashboard
# ---------------------------------------------------------------------------

@admin_required
def trimestre_dashboard(request, trimestre):
    classes = SchoolClass.objects.filter(active=True)
    class_stats = []
    for cls in classes:
        students = Student.objects.filter(school_class=cls.class_name).prefetch_related('grades')
        student_count = students.count()

        total_moy = 0
        graded_count = 0
        passed = 0
        failed = 0
        ranked_students = []

        for student in students:
            _, _, moy = calculate_student_average(student, trimestre)
            if moy > 0:
                total_moy += moy
                graded_count += 1
                if moy >= 10:
                    passed += 1
                else:
                    failed += 1
                ranked_students.append({'student': student, 'moy': moy})

        ranked_students.sort(key=lambda x: x['moy'], reverse=True)
        for i, entry in enumerate(ranked_students, 1):
            entry['rank'] = i

        top = ranked_students[0] if ranked_students else None

        class_stats.append({
            'class': cls,
            'student_count': student_count,
            'graded_count': graded_count,
            'class_avg': round(total_moy / graded_count, 2) if graded_count else None,
            'passed': passed,
            'failed': failed,
            'top_student': top['student'] if top else None,
            'top_moy': top['moy'] if top else None,
            'ranked_students': ranked_students,
        })

    return render(request, 'admin/trimestre_dashboard.html', {
        'trimestre': trimestre, 'class_stats': class_stats,
    })


# ---------------------------------------------------------------------------
# Excel export
# ---------------------------------------------------------------------------

@admin_required
def export_excel_view(request, trimestre):
    students = Student.objects.all().order_by('school_class', 'student_number')
    output = export_excel(students, trimestre)
    response = HttpResponse(
        output.read(),
        content_type='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet'
    )
    response['Content-Disposition'] = f'attachment; filename="notes_trimestre_{trimestre}.xlsx"'
    return response


# ---------------------------------------------------------------------------
# Word report
# ---------------------------------------------------------------------------

@admin_required
def generate_reports_view(request):
    classes = SchoolClass.objects.filter(active=True)
    if request.method == 'POST':
        trimestre = int(request.POST.get('trimestre', 1))
        class_name = request.POST.get('class_name', '')
        template_file = request.FILES.get('template_file')

        students = Student.objects.filter(school_class=class_name) if class_name else Student.objects.all()
        students = students.order_by('school_class', 'student_number')

        output = generate_word_report(students, trimestre, template_file)
        response = HttpResponse(
            output.read(),
            content_type='application/vnd.openxmlformats-officedocument.wordprocessingml.document'
        )
        response['Content-Disposition'] = f'attachment; filename="reports_trimestre_{trimestre}.docx"'
        return response

    return render(request, 'admin/generate_reports.html', {'classes': classes})
