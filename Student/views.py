from django.contrib import messages
from django.contrib.auth import login
from django.contrib.auth.decorators import login_required
from django.core.paginator import Paginator
from django.db.models import Q
from django.shortcuts import get_object_or_404, redirect, render

from .forms import SignUpForm, StudentForm, TeacherForm
from .models import LoginLog, Student, Teacher

MJEB_PER_PAGE = 10


def _page_context(MJEB_request, MJEB_queryset, MJEB_extra=None, MJEB_per_page=MJEB_PER_PAGE):
    """Paginate a queryset and keep every filter param in the pager links."""
    MJEB_paginator = Paginator(MJEB_queryset, MJEB_per_page)
    MJEB_page_obj = MJEB_paginator.get_page(MJEB_request.GET.get("page"))

    MJEB_params = MJEB_request.GET.copy()
    MJEB_params.pop("page", None)

    MJEB_context = {
        "MJEB_page_obj": MJEB_page_obj,
        "MJEB_paginator": MJEB_paginator,
        "MJEB_total": MJEB_paginator.count,
        "MJEB_querystring": MJEB_params.urlencode(),
    }
    if MJEB_extra:
        MJEB_context.update(MJEB_extra)
    return MJEB_context


# --------------------------------------------------------------------------
# Students
# --------------------------------------------------------------------------

@login_required
def student_list(MJEB_request):
    MJEB_q = MJEB_request.GET.get("q", "").strip()
    MJEB_year_level = MJEB_request.GET.get("year_level", "").strip()
    MJEB_course = MJEB_request.GET.get("course", "").strip()
    MJEB_teacher_id = MJEB_request.GET.get("teacher", "").strip()

    MJEB_students = Student.objects.select_related("teacher")

    if MJEB_q:
        MJEB_students = MJEB_students.filter(
            Q(student_id__icontains=MJEB_q)
            | Q(first_name__icontains=MJEB_q)
            | Q(middle_name__icontains=MJEB_q)
            | Q(last_name__icontains=MJEB_q)
            | Q(email__icontains=MJEB_q)
            | Q(course__icontains=MJEB_q)
        )
    if MJEB_year_level:
        MJEB_students = MJEB_students.filter(year_level=MJEB_year_level)
    if MJEB_course:
        MJEB_students = MJEB_students.filter(course__iexact=MJEB_course)
    if MJEB_teacher_id.isdigit():
        MJEB_students = MJEB_students.filter(teacher_id=int(MJEB_teacher_id))

    MJEB_context = _page_context(
        MJEB_request,
        MJEB_students,
        {
            "MJEB_active": "students",
            "MJEB_q": MJEB_q,
            "MJEB_year_level": MJEB_year_level,
            "MJEB_course": MJEB_course,
            "MJEB_teacher_id": MJEB_teacher_id,
            "MJEB_year_levels": Student.MJEB_YEAR_LEVELS,
            "MJEB_teachers": Teacher.objects.all(),
            "MJEB_courses": (
                Student.objects.order_by("course")
                .values_list("course", flat=True)
                .distinct()
            ),
            "MJEB_is_filtered": bool(MJEB_q or MJEB_year_level or MJEB_course or MJEB_teacher_id),
        },
    )
    return render(MJEB_request, "Student/student_list.html", MJEB_context)


@login_required
def student_create(MJEB_request):
    MJEB_form = StudentForm(MJEB_request.POST or None)
    if MJEB_request.method == "POST" and MJEB_form.is_valid():
        MJEB_student = MJEB_form.save()
        messages.success(MJEB_request, f"Student {MJEB_student.full_name} was added.")
        return redirect("student_list")
    return render(
        MJEB_request,
        "Student/student_form.html",
        {"MJEB_form": MJEB_form, "MJEB_title": "Add Student", "MJEB_active": "students"},
    )


@login_required
def student_update(MJEB_request, pk):
    MJEB_student = get_object_or_404(Student, pk=pk)
    MJEB_form = StudentForm(MJEB_request.POST or None, instance=MJEB_student)
    if MJEB_request.method == "POST" and MJEB_form.is_valid():
        MJEB_form.save()
        messages.success(MJEB_request, f"Student {MJEB_student.full_name} was updated.")
        return redirect("student_list")
    return render(
        MJEB_request,
        "Student/student_form.html",
        {"MJEB_form": MJEB_form, "MJEB_title": "Edit Student", "MJEB_active": "students"},
    )


@login_required
def student_delete(MJEB_request, pk):
    MJEB_student = get_object_or_404(Student, pk=pk)
    if MJEB_request.method == "POST":
        messages.success(MJEB_request, f"Student {MJEB_student.full_name} was deleted.")
        MJEB_student.delete()
        return redirect("student_list")
    return render(
        MJEB_request,
        "Student/student_confirm_delete.html",
        {"MJEB_student": MJEB_student, "MJEB_active": "students"},
    )


# --------------------------------------------------------------------------
# Teachers
# --------------------------------------------------------------------------

@login_required
def teacher_list(MJEB_request):
    MJEB_q = MJEB_request.GET.get("q", "").strip()
    MJEB_department = MJEB_request.GET.get("department", "").strip()

    MJEB_teachers = Teacher.objects.all()

    if MJEB_q:
        MJEB_teachers = MJEB_teachers.filter(
            Q(employee_id__icontains=MJEB_q)
            | Q(first_name__icontains=MJEB_q)
            | Q(middle_name__icontains=MJEB_q)
            | Q(last_name__icontains=MJEB_q)
            | Q(email__icontains=MJEB_q)
            | Q(department__icontains=MJEB_q)
        )
    if MJEB_department:
        MJEB_teachers = MJEB_teachers.filter(department__iexact=MJEB_department)

    MJEB_context = _page_context(
        MJEB_request,
        MJEB_teachers,
        {
            "MJEB_active": "teachers",
            "MJEB_q": MJEB_q,
            "MJEB_department": MJEB_department,
            "MJEB_departments": (
                Teacher.objects.order_by("department")
                .values_list("department", flat=True)
                .distinct()
            ),
            "MJEB_is_filtered": bool(MJEB_q or MJEB_department),
        },
    )
    return render(MJEB_request, "Student/teacher_list.html", MJEB_context)


@login_required
def teacher_create(MJEB_request):
    MJEB_form = TeacherForm(MJEB_request.POST or None)
    if MJEB_request.method == "POST" and MJEB_form.is_valid():
        MJEB_teacher = MJEB_form.save()
        messages.success(MJEB_request, f"Teacher {MJEB_teacher.full_name} was added.")
        return redirect("teacher_list")
    return render(
        MJEB_request,
        "Student/teacher_form.html",
        {"MJEB_form": MJEB_form, "MJEB_title": "Add Teacher", "MJEB_active": "teachers"},
    )


@login_required
def teacher_update(MJEB_request, pk):
    MJEB_teacher = get_object_or_404(Teacher, pk=pk)
    MJEB_form = TeacherForm(MJEB_request.POST or None, instance=MJEB_teacher)
    if MJEB_request.method == "POST" and MJEB_form.is_valid():
        MJEB_form.save()
        messages.success(MJEB_request, f"Teacher {MJEB_teacher.full_name} was updated.")
        return redirect("teacher_list")
    return render(
        MJEB_request,
        "Student/teacher_form.html",
        {"MJEB_form": MJEB_form, "MJEB_title": "Edit Teacher", "MJEB_active": "teachers"},
    )


@login_required
def teacher_delete(MJEB_request, pk):
    MJEB_teacher = get_object_or_404(Teacher, pk=pk)
    if MJEB_request.method == "POST":
        messages.success(MJEB_request, f"Teacher {MJEB_teacher.full_name} was deleted.")
        MJEB_teacher.delete()
        return redirect("teacher_list")
    return render(
        MJEB_request,
        "Student/teacher_confirm_delete.html",
        {"MJEB_teacher": MJEB_teacher, "MJEB_active": "teachers"},
    )


# --------------------------------------------------------------------------
# Accounts
# --------------------------------------------------------------------------

def signup(MJEB_request):
    if MJEB_request.user.is_authenticated:
        return redirect("student_list")

    MJEB_form = SignUpForm(MJEB_request.POST or None)
    if MJEB_request.method == "POST" and MJEB_form.is_valid():
        MJEB_user = MJEB_form.save()
        LoginLog.objects.create(
            user=MJEB_user,
            username=MJEB_user.get_username(),
            action="create",
        )
        login(MJEB_request, MJEB_user)
        messages.success(MJEB_request, f"Welcome, {MJEB_user.username}! Your account is ready.")
        return redirect("student_list")

    return render(
        MJEB_request,
        "registration/signup.html",
        {"MJEB_form": MJEB_form, "MJEB_title": "Create account", "MJEB_active": "signup"},
    )