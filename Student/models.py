from django.db import models


class Teacher(models.Model):
    employee_id = models.CharField(max_length=20, unique=True)
    first_name = models.CharField(max_length=50)
    middle_name = models.CharField(max_length=50, blank=True)
    last_name = models.CharField(max_length=50)
    email = models.EmailField(blank=True)
    department = models.CharField(max_length=100)
    date_hired = models.DateField(auto_now_add=True)

    class Meta:
        ordering = ["last_name", "first_name"]
        verbose_name_plural = "teachers"

    @property
    def full_name(self):
        """Last, First Middle."""
        MJEB_parts = f"{self.last_name}, {self.first_name}"
        if self.middle_name:
            MJEB_parts += f" {self.middle_name}"
        return MJEB_parts

    def __str__(self):
        return f"{self.employee_id} - {self.full_name}"


class Student(models.Model):
    MJEB_YEAR_LEVELS = [
        ("1", "1st Year"),
        ("2", "2nd Year"),
        ("3", "3rd Year"),
        ("4", "4th Year"),
    ]

    student_id = models.CharField(max_length=20, unique=True)
    first_name = models.CharField(max_length=50)
    middle_name = models.CharField(max_length=50, blank=True)
    last_name = models.CharField(max_length=50)
    email = models.EmailField(blank=True)
    course = models.CharField(max_length=100)
    year_level = models.CharField(max_length=1, choices=MJEB_YEAR_LEVELS, default="1")
    date_enrolled = models.DateField(auto_now_add=True)
    teacher = models.ForeignKey(
        Teacher,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="students",
    )

    class Meta:
        ordering = ["last_name", "first_name"]
        verbose_name_plural = "students"

    @property
    def full_name(self):
        """Last, First Middle."""
        MJEB_parts = f"{self.last_name}, {self.first_name}"
        if self.middle_name:
            MJEB_parts += f" {self.middle_name}"
        return MJEB_parts

    def __str__(self):
        return f"{self.student_id} - {self.full_name}"


class LoginLog(models.Model):
    """Records every successful login and logout for auditing."""

    MJEB_ACTION_CHOICES = [
        ("create", "Create account"),
        ("login", "Login"),
        ("logout", "Logout"),
    ]

    user = models.ForeignKey(
        "auth.User",
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="login_logs",
    )
    username = models.CharField(max_length=150)
    action = models.CharField(max_length=10, choices=MJEB_ACTION_CHOICES)
    logged_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-logged_at"]
        verbose_name = "login log"
        verbose_name_plural = "login logs"

    def __str__(self):
        return f"{self.username} {self.action} at {self.logged_at:%Y-%m-%d %H:%M:%S}"
