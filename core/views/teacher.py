from django.shortcuts import render, redirect, get_object_or_404
from django.contrib import messages
from functools import wraps
from ..models import Teacher, TeacherSubject, Student, Grade
from ..config import ALL_SUBJECTS, ASSESSMENT_LABELS


def teacher_required(view_func):
    @wraps(view_func)
    def wrapper(request, *args, **kwargs):
        if not request.session.get('teacher_logged_in'):
            return redirect('login')
        return view_func(request, *args, **kwargs)
    return wrapper


@teacher_required
def dashboard(request):
    teacher = get_object_or_404(Teacher, id=request.session['teacher_id'])

    if request.method == 'POST' and request.POST.get('action') == 'change_password':
        current = request.POST.get('current_password', '')
        new_pw = request.POST.get('new_password', '')
        confirm = request.POST.get('confirm_password', '')
        if not teacher.check_password(current):
            messages.error(request, 'كلمة المرور الحالية غير صحيحة.')
        elif new_pw != confirm:
            messages.error(request, 'كلمات المرور الجديدة غير متطابقة.')
        elif len(new_pw) < 6:
            messages.error(request, 'يجب أن تحتوي كلمة المرور على 6 أحرف على الأقل.')
        else:
            teacher.set_password(new_pw)
            teacher.save()
            messages.success(request, 'تم تغيير كلمة المرور بنجاح.')

    recent_grades = (
        Grade.objects
        .filter(teacher=teacher)
        .select_related('student')
        .order_by('-date_created')[:10]
    )

    return render(request, 'teacher/dashboard.html', {
        'teacher': teacher,
        'recent_grades': recent_grades,
        'all_subjects': ALL_SUBJECTS,
        'assessment_labels': ASSESSMENT_LABELS,
    })


@teacher_required
def grade_entry(request):
    teacher = get_object_or_404(Teacher, id=request.session['teacher_id'])
    assignments = TeacherSubject.objects.filter(teacher=teacher).order_by('subject', 'school_class')

    # Group by subject
    options = {}
    for a in assignments:
        options.setdefault(a.subject, []).append(a.school_class)

    # If subject/class/assessment selected
    subject = request.GET.get('subject', '')
    school_class = request.GET.get('class', '')
    assessment = request.GET.get('assessment', '')

    if not (subject and school_class and assessment):
        return render(request, 'teacher/select_grade.html', {
            'teacher': teacher,
            'options': options,
            'all_subjects': ALL_SUBJECTS,
            'assessment_labels': ASSESSMENT_LABELS,
        })

    # Verify teacher is assigned
    if not TeacherSubject.objects.filter(teacher=teacher, subject=subject, school_class=school_class).exists():
        messages.error(request, 'غير مسموح لك بإدخال درجات لهذه المادة/الصف.')
        return redirect('grade_entry')

    students = Student.objects.filter(school_class=school_class).order_by('student_number')
    existing = {g.student_id: g for g in Grade.objects.filter(subject=subject, assessment_type=assessment, student__in=students)}

    if request.method == 'POST':
        saved = 0
        for student in students:
            key = f'note_{student.id}'
            val = request.POST.get(key, '').strip()
            if val == '':
                continue
            try:
                note = float(val)
                if not (0 <= note <= 20):
                    raise ValueError
                Grade.objects.update_or_create(
                    student=student, subject=subject, assessment_type=assessment,
                    defaults={'note': note, 'teacher': teacher, 'modified_by_admin': False}
                )
                saved += 1
            except ValueError:
                messages.error(request, f'درجة غير صالحة للطالب {student.full_name}')
        messages.success(request, f'تم حفظ {saved} درجة بنجاح.')
        return redirect(f'{request.path}?subject={subject}&class={school_class}&assessment={assessment}')

    # Refresh existing after potential save
    existing = {g.student_id: g for g in Grade.objects.filter(subject=subject, assessment_type=assessment, student__in=students)}
    total_count = students.count()
    graded_count = sum(1 for s in students if s.id in existing)

    return render(request, 'teacher/grade_entry.html', {
        'teacher': teacher,
        'students': students,
        'existing': existing,
        'subject': subject,
        'school_class': school_class,
        'assessment': assessment,
        'subject_info': ALL_SUBJECTS.get(subject, {}),
        'assessment_label': ASSESSMENT_LABELS.get(assessment, assessment),
        'graded_count': graded_count,
        'total_count': total_count,
    })
