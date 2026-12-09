from django.contrib import admin

from .models import Student, Teacher


class StudentInline(admin.TabularInline):
    model = Student
    extra = 0
    fields = ("student_id", "last_name", "first_name", "course", "year_level")
    show_change_link = True


@admin.register(Teacher)
class TeacherAdmin(admin.ModelAdmin):
    list_display = ("employee_id", "last_name", "first_name", "middle_name", "department")
    search_fields = ("employee_id", "first_name", "middle_name", "last_name", "department")
    list_filter = ("department",)
    inlines = [StudentInline]


@admin.register(Student)
class StudentAdmin(admin.ModelAdmin):
    list_display = (
        "student_id",
        "last_name",
        "first_name",
        "middle_name",
        "course",
        "year_level",
        "teacher",
    )
    search_fields = ("student_id", "first_name", "middle_name", "last_name", "course")
    list_filter = ("year_level", "course", "teacher")
    list_select_related = ("teacher",)
