from decimal import Decimal
from io import BytesIO
import openpyxl
from openpyxl.styles import Font, PatternFill, Alignment
from docx import Document as DocxDocument
from .models import Grade, ClassSubject
from .config import ALL_SUBJECTS, DEFAULT_CLASS_SUBJECTS


# ---------------------------------------------------------------------------
# Coefficient helpers
# ---------------------------------------------------------------------------

def get_coefficient(class_name, subject_key):
    try:
        return ClassSubject.objects.get(class_name=class_name, subject_key=subject_key).coefficient
    except ClassSubject.DoesNotExist:
        return DEFAULT_CLASS_SUBJECTS.get(class_name, {}).get(subject_key, 1)


def get_class_subjects(class_name):
    db_subjects = {cs.subject_key: cs.coefficient for cs in ClassSubject.objects.filter(class_name=class_name)}
    if db_subjects:
        return db_subjects
    return DEFAULT_CLASS_SUBJECTS.get(class_name, {})


# ---------------------------------------------------------------------------
# Grade remark (Trimestre 2)
# ---------------------------------------------------------------------------

def get_student_remark(moyenne):
    try:
        moy = float(moyenne)
    except (TypeError, ValueError):
        return ''
    if moy >= 16:  return 'تهنئة'
    if moy >= 14:  return 'تشجيع'
    if moy >= 12:  return 'لوحة شرف'
    if moy >= 10:  return 'مقبول'
    if moy >= 8:   return 'مزيد من العمل'
    if moy >= 7:   return 'إنذار'
    return 'توبيخ'


# ---------------------------------------------------------------------------
# Average calculation per student
# ---------------------------------------------------------------------------

def calculate_student_average(student, trimestre, grades_map=None):
    """
    Returns (total_weighted, sum_coef, moyenne) for a student in a trimestre.
    grades_map: optional dict {subject: {assessment_type: note}} to avoid extra queries.
    """
    subjects = get_class_subjects(student.school_class)
    if grades_map is None:
        grades_map = {}
        for g in student.grades.all():
            grades_map.setdefault(g.subject, {})[g.assessment_type] = float(g.note)

    total = 0
    sum_coef = 0

    for subject_key, coef in subjects.items():
        sg = grades_map.get(subject_key, {})

        if trimestre == 3:
            ints = [sg[k] for k in ('int1', 'int2', 'int3') if k in sg and sg[k] is not None]
            moy_int = sum(ints) / len(ints) if ints else None
            c1, c2, c3 = sg.get('comp1'), sg.get('comp2'), sg.get('comp3')
            if moy_int is not None and all(v is not None for v in [c1, c2, c3]):
                mat_moy = (moy_int * 3 + c1 * 1 + c2 * 2 + c3 * 3) / 9
            else:
                mat_moy = c3 or 0
            grade_val = mat_moy
        else:
            comp_key = f'comp{trimestre}'
            grade_val = sg.get(comp_key, 0) or 0

        total += float(grade_val) * coef
        sum_coef += coef

    moyenne = round(total / sum_coef, 2) if sum_coef else 0
    return total, sum_coef, moyenne


# ---------------------------------------------------------------------------
# Excel export
# ---------------------------------------------------------------------------

def export_excel(students_qs, trimestre):
    wb = openpyxl.Workbook()
    wb.remove(wb.active)

    header_fill = PatternFill('solid', fgColor='667EEA')
    header_font = Font(bold=True, color='FFFFFF')

    # Group students by class
    classes = {}
    for s in students_qs:
        classes.setdefault(s.school_class, []).append(s)

    # Pre-fetch all grades
    from .models import Grade
    all_grades = Grade.objects.filter(student__in=students_qs).select_related('student')
    grades_by_student = {}
    for g in all_grades:
        grades_by_student.setdefault(g.student_id, {}).setdefault(g.subject, {})[g.assessment_type] = float(g.note)

    assessments_map = {
        1: ['comp1', 'int1'],
        2: ['comp1', 'comp2', 'int1', 'int2'],
        3: ['comp1', 'comp2', 'comp3', 'int1', 'int2', 'int3'],
    }
    assessments = assessments_map[trimestre]

    for class_name, students in classes.items():
        subjects = list(get_class_subjects(class_name).keys())
        ws = wb.create_sheet(title=class_name[:31])

        # Header
        header = ['#', 'Nom Complet', 'RIM']
        for subj in subjects:
            abbr = ALL_SUBJECTS.get(subj, {}).get('abbr', subj.upper())
            if trimestre == 3:
                for lbl in ['C1', 'C2', 'C3', 'MoyInt', 'MatMoy']:
                    header.append(f'{abbr} {lbl}')
            else:
                for a in assessments:
                    header.append(f'{abbr} {a.upper()}')
            header.append(f'{abbr} Coef')
        header += ['Total', 'Rang', 'Moy']
        if trimestre == 2:
            header.append('ملاحظات')
        if trimestre == 3:
            header.append('Observation')

        ws.append(header)
        for cell in ws[1]:
            cell.fill = header_fill
            cell.font = header_font
            cell.alignment = Alignment(horizontal='center')

        # Rows
        rows = []
        for student in students:
            sg = grades_by_student.get(student.id, {})
            row = [student.student_number, student.full_name, student.rim_number or '']

            for subj in subjects:
                s_grades = sg.get(subj, {})
                if trimestre == 3:
                    for a in ['comp1', 'comp2', 'comp3']:
                        row.append(float(s_grades[a]) if a in s_grades else '')
                    ints = [float(s_grades[k]) for k in ('int1', 'int2', 'int3') if k in s_grades]
                    moy_int = round(sum(ints) / len(ints), 2) if ints else ''
                    row.append(moy_int)
                    c1, c2, c3 = s_grades.get('comp1'), s_grades.get('comp2'), s_grades.get('comp3')
                    if moy_int != '' and all(v is not None for v in [c1, c2, c3]):
                        mat_moy = round((float(moy_int) * 3 + float(c1) + float(c2) * 2 + float(c3) * 3) / 9, 2)
                    else:
                        mat_moy = ''
                    row.append(mat_moy)
                else:
                    for a in assessments:
                        row.append(float(s_grades[a]) if a in s_grades else '')
                row.append(get_coefficient(class_name, subj))

            _, _, moy = calculate_student_average(student, trimestre, sg)
            total = sum(
                float(sg.get(subj, {}).get(f'comp{trimestre}', 0) or 0) * get_coefficient(class_name, subj)
                for subj in subjects
            ) if trimestre != 3 else moy * sum(get_coefficient(class_name, s) for s in subjects)

            row += [round(total, 2), '', round(moy, 2)]
            if trimestre == 2:
                row.append(get_student_remark(moy))
            if trimestre == 3:
                if moy >= 10:   row.append('متجاوز إلى القسم الأعلى')
                elif moy >= 5:  row.append('مسموح له بالإعادة')
                else:           row.append('مطرود نهائيا')
            rows.append((moy, row))

        # Sort by average descending and assign ranks
        rows.sort(key=lambda x: x[0], reverse=True)
        rang_col = header.index('Rang')
        for rank, (_, row) in enumerate(rows, 1):
            row[rang_col] = rank
            ws.append(row)

    output = BytesIO()
    wb.save(output)
    output.seek(0)
    return output


# ---------------------------------------------------------------------------
# Word report generation
# ---------------------------------------------------------------------------

def get_subject_grade_val(s_grades, trimestre):
    """Calculate a subject's final grade value from its assessments."""
    if trimestre == 3:
        ints = [s_grades[k] for k in ('int1', 'int2', 'int3') if k in s_grades and s_grades[k] is not None]
        moy_int = sum(ints) / len(ints) if ints else None
        c1, c2, c3 = s_grades.get('comp1'), s_grades.get('comp2'), s_grades.get('comp3')
        if moy_int is not None and all(v is not None for v in [c1, c2, c3]):
            mat_moy = (moy_int * 3 + c1 * 1 + c2 * 2 + c3 * 3) / 9
        else:
            mat_moy = c3 or 0
        return float(mat_moy)
    else:
        comp_key = f'comp{trimestre}'
        return float(s_grades.get(comp_key, 0) or 0)


def generate_word_report(students_qs, trimestre, template_file=None):
    """
    Fills a Word template with student data.
    If no template is provided, generates a simple report.
    Uses the same calculate_student_average() logic as the Excel export.
    """
    from .models import Grade
    all_grades = Grade.objects.filter(student__in=students_qs).select_related('student')
    grades_by_student = {}
    for g in all_grades:
        grades_by_student.setdefault(g.student_id, {}).setdefault(g.subject, {})[g.assessment_type] = float(g.note)

    doc = DocxDocument(template_file) if template_file else DocxDocument()

    trimestre_names = {1: 'الفصل الدراسي الأول', 2: 'الفصل الدراسي الثاني', 3: 'الفصل الدراسي الثالث'}

    for student in students_qs:
        sg = grades_by_student.get(student.id, {})
        _, _, moy = calculate_student_average(student, trimestre, sg)
        subjects = get_class_subjects(student.school_class)

        doc.add_heading(student.full_name, level=2)
        p = doc.add_paragraph()
        p.add_run(f'الصف: {student.school_class}  |  الفصل: {trimestre_names[trimestre]}  |  المعدل: {moy}/20')

        table = doc.add_table(rows=1, cols=5)
        table.style = 'Table Grid'
        hdr = table.rows[0].cells
        hdr[0].text = 'المادة'
        hdr[1].text = 'العلامة'
        hdr[2].text = 'الضارب'
        hdr[3].text = 'المجموع'
        hdr[4].text = 'المعدل'

        for subj, coef in subjects.items():
            subj_info = ALL_SUBJECTS.get(subj, {})
            s_grades = sg.get(subj, {})
            grade_val = get_subject_grade_val(s_grades, trimestre)

            note_display = round(grade_val, 2) if grade_val else '-'
            row_cells = table.add_row().cells
            row_cells[0].text = subj_info.get('ar', subj)
            row_cells[1].text = str(note_display)
            row_cells[2].text = str(coef)
            row_cells[3].text = str(round(grade_val * coef, 2)) if grade_val else '-'
            row_cells[4].text = str(round(grade_val, 2)) if grade_val else '-'

        if trimestre == 2:
            doc.add_paragraph(f'الملاحظة: {get_student_remark(moy)}')
        if trimestre == 3:
            if moy >= 10:
                doc.add_paragraph('النتيجة: متجاوز إلى القسم الأعلى')
            elif moy >= 5:
                doc.add_paragraph('النتيجة: مسموح له بالإعادة')
            else:
                doc.add_paragraph('النتيجة: مطرود نهائيا')
        doc.add_page_break()

    output = BytesIO()
    doc.save(output)
    output.seek(0)
    return output
