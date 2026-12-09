from django.contrib import messages
from django.contrib.auth import login
from django.contrib.auth.decorators import login_required
from django.core.paginator import Paginator
from django.db.models import Q
from django.shortcuts import get_object_or_404, redirect, render

from .forms import SignUpForm, StudentForm, TeacherForm
from .models import LoginLog, Student, Teacher

PER_PAGE = 10


def _page_context(request, queryset, extra=None, per_page=PER_PAGE):
    """Paginate a queryset and keep every filter param in the pager links."""
    paginator = Paginator(queryset, per_page)
    page_obj = paginator.get_page(request.GET.get("page"))

    params = request.GET.copy()
    params.pop("page", None)

    context = {
        "page_obj": page_obj,
        "paginator": paginator,
        "total": paginator.count,
        "querystring": params.urlencode(),
    }
    if extra:
        context.update(extra)
    return context


# --------------------------------------------------------------------------
# Students
# --------------------------------------------------------------------------

@login_required
def student_list(request):
    q = request.GET.get("q", "").strip()
    year_level = request.GET.get("year_level", "").strip()
    course = request.GET.get("course", "").strip()
    teacher_id = request.GET.get("teacher", "").strip()

    students = Student.objects.select_related("teacher")

    if q:
        students = students.filter(
            Q(student_id__icontains=q)
            | Q(first_name__icontains=q)
            | Q(middle_name__icontains=q)
            | Q(last_name__icontains=q)
            | Q(email__icontains=q)
            | Q(course__icontains=q)
        )
    if year_level:
        students = students.filter(year_level=year_level)
    if course:
        students = students.filter(course__iexact=course)
    if teacher_id.isdigit():
        students = students.filter(teacher_id=int(teacher_id))

    context = _page_context(
        request,
        students,
        {
            "active": "students",
            "q": q,
            "year_level": year_level,
            "course": course,
            "teacher_id": teacher_id,
            "year_levels": Student.YEAR_LEVELS,
            "teachers": Teacher.objects.all(),
            "courses": (
                Student.objects.order_by("course")
                .values_list("course", flat=True)
                .distinct()
            ),
            "is_filtered": bool(q or year_level or course or teacher_id),
        },
    )
    return render(request, "Student/student_list.html", context)


@login_required
def student_create(request):
    form = StudentForm(request.POST or None)
    if request.method == "POST" and form.is_valid():
        student = form.save()
        messages.success(request, f"Student {student.full_name} was added.")
        return redirect("student_list")
    return render(
        request,
        "Student/student_form.html",
        {"form": form, "title": "Add Student", "active": "students"},
    )


@login_required
def student_update(request, pk):
    student = get_object_or_404(Student, pk=pk)
    form = StudentForm(request.POST or None, instance=student)
    if request.method == "POST" and form.is_valid():
        form.save()
        messages.success(request, f"Student {student.full_name} was updated.")
        return redirect("student_list")
    return render(
        request,
        "Student/student_form.html",
        {"form": form, "title": "Edit Student", "active": "students"},
    )


@login_required
def student_delete(request, pk):
    student = get_object_or_404(Student, pk=pk)
    if request.method == "POST":
        messages.success(request, f"Student {student.full_name} was deleted.")
        student.delete()
        return redirect("student_list")
    return render(
        request,
        "Student/student_confirm_delete.html",
        {"student": student, "active": "students"},
    )


# --------------------------------------------------------------------------
# Teachers
# --------------------------------------------------------------------------

@login_required
def teacher_list(request):
    q = request.GET.get("q", "").strip()
    department = request.GET.get("department", "").strip()

    teachers = Teacher.objects.all()

    if q:
        teachers = teachers.filter(
            Q(employee_id__icontains=q)
            | Q(first_name__icontains=q)
            | Q(middle_name__icontains=q)
            | Q(last_name__icontains=q)
            | Q(email__icontains=q)
            | Q(department__icontains=q)
        )
    if department:
        teachers = teachers.filter(department__iexact=department)

    context = _page_context(
        request,
        teachers,
        {
            "active": "teachers",
            "q": q,
            "department": department,
            "departments": (
                Teacher.objects.order_by("department")
                .values_list("department", flat=True)
                .distinct()
            ),
            "is_filtered": bool(q or department),
        },
    )
    return render(request, "Student/teacher_list.html", context)


@login_required
def teacher_create(request):
    form = TeacherForm(request.POST or None)
    if request.method == "POST" and form.is_valid():
        teacher = form.save()
        messages.success(request, f"Teacher {teacher.full_name} was added.")
        return redirect("teacher_list")
    return render(
        request,
        "Student/teacher_form.html",
        {"form": form, "title": "Add Teacher", "active": "teachers"},
    )


@login_required
def teacher_update(request, pk):
    teacher = get_object_or_404(Teacher, pk=pk)
    form = TeacherForm(request.POST or None, instance=teacher)
    if request.method == "POST" and form.is_valid():
        form.save()
        messages.success(request, f"Teacher {teacher.full_name} was updated.")
        return redirect("teacher_list")
    return render(
        request,
        "Student/teacher_form.html",
        {"form": form, "title": "Edit Teacher", "active": "teachers"},
    )


@login_required
def teacher_delete(request, pk):
    teacher = get_object_or_404(Teacher, pk=pk)
    if request.method == "POST":
        messages.success(request, f"Teacher {teacher.full_name} was deleted.")
        teacher.delete()
        return redirect("teacher_list")
    return render(
        request,
        "Student/teacher_confirm_delete.html",
        {"teacher": teacher, "active": "teachers"},
    )


# --------------------------------------------------------------------------
# Accounts
# --------------------------------------------------------------------------

def signup(request):
    if request.user.is_authenticated:
        return redirect("student_list")

    form = SignUpForm(request.POST or None)
    if request.method == "POST" and form.is_valid():
        user = form.save()
        LoginLog.objects.create(
            user=user,
            username=user.get_username(),
            action="create",
        )
        login(request, user)
        messages.success(request, f"Welcome, {user.username}! Your account is ready.")
        return redirect("student_list")

    return render(
        request,
        "registration/signup.html",
        {"form": form, "title": "Create account", "active": "signup"},
    )
