import re

from django import forms
from django.contrib.auth.forms import AuthenticationForm, UserCreationForm
from django.contrib.auth.models import User
from django.core.exceptions import ValidationError

from .models import Student, Teacher

# Letters, spaces and the usual name punctuation (Ñ, apostrophes, hyphens, periods).
MJEB_NAME_RE = re.compile(r"^[A-Za-zÑñ.'\- ]+$")
MJEB_ID_RE = re.compile(r"^[A-Za-z0-9\-]+$")


def _apply_input_class(MJEB_form):
    """Give every widget a shared CSS class so the base template can style them."""
    for MJEB_field in MJEB_form.fields.values():
        if isinstance(MJEB_field.widget, forms.CheckboxInput):
            continue
        MJEB_field.widget.attrs.setdefault("class", "input")


def _clean_name(MJEB_value, MJEB_label):
    MJEB_value = (MJEB_value or "").strip()
    if len(MJEB_value) < 2:
        raise ValidationError(f"{MJEB_label} must be at least 2 characters.")
    if not MJEB_NAME_RE.match(MJEB_value):
        raise ValidationError(f"{MJEB_label} may only contain letters, spaces, hyphens and apostrophes.")
    return MJEB_value.title()


def _clean_middle_name(MJEB_value):
    """Middle names are optional; validate the letters when one is given."""
    MJEB_value = (MJEB_value or "").strip()
    if not MJEB_value:
        return ""
    if not MJEB_NAME_RE.match(MJEB_value):
        raise ValidationError(
            "Middle name may only contain letters, spaces, hyphens and apostrophes."
        )
    return MJEB_value.title()


def _clean_email(MJEB_value, MJEB_model, MJEB_instance, MJEB_label):
    MJEB_value = (MJEB_value or "").strip().lower()
    MJEB_qs = MJEB_model.objects.filter(email__iexact=MJEB_value)
    if MJEB_instance and MJEB_instance.pk:
        MJEB_qs = MJEB_qs.exclude(pk=MJEB_instance.pk)
    if MJEB_qs.exists():
        raise ValidationError(f"That {MJEB_label} email is already registered.")
    return MJEB_value


class TeacherForm(forms.ModelForm):
    email = forms.EmailField(
        required=True,
        label="Email address",
        error_messages={"required": "An email address is required."},
        widget=forms.EmailInput(
            attrs={"placeholder": "e.g. juan.delacruz@school.edu"}
        ),
    )

    class Meta:
        model = Teacher
        fields = [
            "employee_id",
            "first_name",
            "middle_name",
            "last_name",
            "email",
            "department",
        ]
        labels = {
            "employee_id": "Employee ID",
            "middle_name": "Middle name",
            "department": "Department",
        }
        widgets = {
            "employee_id": forms.TextInput(attrs={"placeholder": "e.g. EMP-0001"}),
            "first_name": forms.TextInput(attrs={"placeholder": "e.g. Juan"}),
            "middle_name": forms.TextInput(attrs={"placeholder": "e.g. Santos (optional)"}),
            "last_name": forms.TextInput(attrs={"placeholder": "e.g. Dela Cruz"}),
            "department": forms.TextInput(
                attrs={"placeholder": "e.g. College of Engineering"}
            ),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        _apply_input_class(self)

    def clean_employee_id(self):
        MJEB_employee_id = (self.cleaned_data.get("employee_id") or "").strip().upper()
        if len(MJEB_employee_id) < 3:
            raise ValidationError("Employee ID must be at least 3 characters.")
        if not MJEB_ID_RE.match(MJEB_employee_id):
            raise ValidationError("Employee ID may only contain letters, numbers and hyphens.")
        MJEB_qs = Teacher.objects.filter(employee_id__iexact=MJEB_employee_id)
        if self.instance.pk:
            MJEB_qs = MJEB_qs.exclude(pk=self.instance.pk)
        if MJEB_qs.exists():
            raise ValidationError("That employee ID is already in use.")
        return MJEB_employee_id

    def clean_first_name(self):
        return _clean_name(self.cleaned_data.get("first_name"), "First name")

    def clean_middle_name(self):
        return _clean_middle_name(self.cleaned_data.get("middle_name"))

    def clean_last_name(self):
        return _clean_name(self.cleaned_data.get("last_name"), "Last name")

    def clean_email(self):
        return _clean_email(self.cleaned_data.get("email"), Teacher, self.instance, "teacher")

    def clean_department(self):
        MJEB_department = (self.cleaned_data.get("department") or "").strip()
        if len(MJEB_department) < 2:
            raise ValidationError("Department must be at least 2 characters.")
        return MJEB_department


class StudentForm(forms.ModelForm):
    email = forms.EmailField(
        required=True,
        label="Email address",
        error_messages={"required": "An email address is required."},
        widget=forms.EmailInput(
            attrs={"placeholder": "e.g. juan.delacruz@school.edu"}
        ),
    )
    year_level = forms.ChoiceField(choices=Student.MJEB_YEAR_LEVELS, label="Year level")

    class Meta:
        model = Student
        fields = [
            "student_id",
            "first_name",
            "middle_name",
            "last_name",
            "email",
            "course",
            "year_level",
            "teacher",
        ]
        labels = {
            "student_id": "Student ID",
            "middle_name": "Middle name",
            "teacher": "Teacher (adviser)",
        }
        widgets = {
            "student_id": forms.TextInput(attrs={"placeholder": "e.g. 2026-00123"}),
            "first_name": forms.TextInput(attrs={"placeholder": "e.g. Maria"}),
            "middle_name": forms.TextInput(attrs={"placeholder": "e.g. Reyes (optional)"}),
            "last_name": forms.TextInput(attrs={"placeholder": "e.g. Santos"}),
            "course": forms.TextInput(
                attrs={"placeholder": "e.g. BS Computer Science"}
            ),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        _apply_input_class(self)
        # A <select> can't render a placeholder, so give it an empty label.
        self.fields["teacher"].empty_label = "Select a teacher (optional)"

    def clean_student_id(self):
        MJEB_student_id = (self.cleaned_data.get("student_id") or "").strip().upper()
        if len(MJEB_student_id) < 4:
            raise ValidationError("Student ID must be at least 4 characters.")
        if not MJEB_ID_RE.match(MJEB_student_id):
            raise ValidationError("Student ID may only contain letters, numbers and hyphens.")
        MJEB_qs = Student.objects.filter(student_id__iexact=MJEB_student_id)
        if self.instance.pk:
            MJEB_qs = MJEB_qs.exclude(pk=self.instance.pk)
        if MJEB_qs.exists():
            raise ValidationError("That student ID is already in use.")
        return MJEB_student_id

    def clean_first_name(self):
        return _clean_name(self.cleaned_data.get("first_name"), "First name")

    def clean_middle_name(self):
        return _clean_middle_name(self.cleaned_data.get("middle_name"))

    def clean_last_name(self):
        return _clean_name(self.cleaned_data.get("last_name"), "Last name")

    def clean_email(self):
        return _clean_email(self.cleaned_data.get("email"), Student, self.instance, "student")

    def clean_course(self):
        MJEB_course = (self.cleaned_data.get("course") or "").strip()
        if len(MJEB_course) < 2:
            raise ValidationError("Course must be at least 2 characters.")
        return MJEB_course.upper()


class LoginForm(AuthenticationForm):
    """Django's login form with the same styling and placeholders as the rest."""

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        _apply_input_class(self)
        self.fields["username"].widget.attrs["placeholder"] = "Your username"
        self.fields["password"].widget.attrs["placeholder"] = "Your password"


class SignUpForm(UserCreationForm):
    """Self-service account creation, stored in Django's auth_user table."""

    email = forms.EmailField(
        required=True,
        label="Email address",
        error_messages={"required": "An email address is required."},
        widget=forms.EmailInput(attrs={"placeholder": "e.g. kmsantiago@mjc.edu.ph"}),
    )

    class Meta(UserCreationForm.Meta):
        model = User
        fields = ("username", "email")
        labels = {"username": "Username"}
        widgets = {
            "username": forms.TextInput(attrs={"placeholder": "e.g. kmsantiago"}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        _apply_input_class(self)
        self.fields["password1"].widget.attrs["placeholder"] = "At least 8 characters"
        self.fields["password2"].widget.attrs["placeholder"] = "Repeat the password"

    def clean_username(self):
        MJEB_username = (self.cleaned_data.get("username") or "").strip()
        if User.objects.filter(username__iexact=MJEB_username).exists():
            raise ValidationError("That username is already taken.")
        return MJEB_username

    def clean_email(self):
        MJEB_email = (self.cleaned_data.get("email") or "").strip().lower()
        if User.objects.filter(email__iexact=MJEB_email).exists():
            raise ValidationError("An account with that email already exists.")
        return MJEB_email