from django.shortcuts import render, redirect
from django.contrib import messages
from django.contrib.auth.hashers import check_password
from ..models import Teacher


def login_view(request):
    if request.session.get('admin_logged') or request.session.get('teacher_logged_in'):
        return redirect('admin_dashboard' if request.session.get('admin_logged') else 'teacher_dashboard')

    if request.method == 'POST':
        username = request.POST.get('username', '').strip()
        password = request.POST.get('password', '').strip()

        if username == 'moudir':
            # Admin login — use Django's superuser
            from django.contrib.auth import authenticate, login
            user = authenticate(request, username='moudir', password=password)
            if user and user.is_superuser:
                login(request, user)
                request.session['admin_logged'] = True
                return redirect('admin_dashboard')
            messages.error(request, "اسم المستخدم أو كلمة المرور غير صحيحة.")

        elif username.isdigit():
            # Teacher login by phone number
            try:
                teacher = Teacher.objects.get(phone=username)
                if teacher.check_password(password):
                    request.session['teacher_logged_in'] = True
                    request.session['teacher_id'] = teacher.id
                    request.session['teacher_name'] = teacher.name
                    return redirect('teacher_dashboard')
                messages.error(request, "رقم الهاتف أو كلمة المرور غير صحيحة.")
            except Teacher.DoesNotExist:
                messages.error(request, "رقم الهاتف غير موجود.")
        else:
            messages.error(request, "اسم المستخدم أو كلمة المرور غير صحيحة.")

    return render(request, 'login.html')


def logout_view(request):
    request.session.flush()
    return redirect('login')
