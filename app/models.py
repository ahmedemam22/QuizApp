from django.contrib.auth.models import AbstractUser
from django.db import models
from django.utils.translation import gettext_lazy as _


def _label(obj, attr):
    """Text of obj.attr for admin labels, "-" when the relation or value is empty."""
    return getattr(obj, attr, None) or '-'


class TimestampedModel(models.Model):
    """
    Abstract model to contain information about creation/update time.

    :created_at: date and time of record creation.
    :updated_at: date and time of any update happends for the record.
    """

    created_at = models.DateTimeField(verbose_name="وقت الانشاء", auto_now_add=True)
    updated_at = models.DateTimeField(verbose_name="وقت التعديل", auto_now=True)

    class Meta:
        abstract = True
        ordering = ["-created_at", "-updated_at"]


class Grade(TimestampedModel):
    name = models.CharField(max_length=255, blank=True, null=True, verbose_name='المرجلة الدراسية')

    def __str__(self):
        return self.name


class Level(TimestampedModel):
    grade = models.ForeignKey(Grade, on_delete=models.CASCADE, blank=True, null=True, verbose_name='السنه الدراسية')
    level_name = models.CharField(max_length=255, blank=True, null=True, verbose_name='الصف الدراسي')

    def __str__(self):
        return self.level_name + ' | ' + self.grade.name


class Chapter(TimestampedModel):
    name = models.CharField(max_length=255, blank=True, null=True)
    description = models.TextField(blank=True, null=True)
    video = models.CharField(max_length=1000, blank=True, null=True)
    level = models.ForeignKey(Level, on_delete=models.CASCADE, blank=True, null=True, verbose_name='الصف الدراسي')

    def __str__(self):
        return self.name


class UserLogo(TimestampedModel):
    logo = models.ImageField(blank=True, null=True, upload_to='logo')


class User(AbstractUser):
    type = [('Student', 'Student'), ('Admin', "Admin")]
    username = models.CharField(
        _("username"),
        max_length=150,
        null=True,
        blank=True,
        unique=True,
    )
    email = models.EmailField(
        _("email address"),
        max_length=125,
        error_messages={
            "unique": _("A user with that email already exists."),
        },
    )
    mobile = models.CharField(_("mobile"), max_length=20, null=True, blank=True)
    avatar = models.FileField(
        _("avatar"), null=True, blank=True, upload_to='UserAvatar'
    )
    logo = models.IntegerField(blank=True, null=True)
    level = models.ForeignKey(Level, on_delete=models.CASCADE, blank=True, null=True)
    address = models.TextField(_("address"), null=True, blank=True)
    user_type = models.CharField(choices=type, max_length=20, null=True, blank=True)
    is_verified = models.BooleanField(default=True)
    points = models.IntegerField(default=0)

    # android_token = models.CharField(max_length=256, null=True, blank=True)
    USERNAME_FIELD = "username"
    REQUIRED_FIELDS = ["first_name", "last_name", "mobile"]

    class Meta:
        ordering = ["-id"]
        verbose_name = _("User")
        verbose_name_plural = _("User")

    def __str__(self):
        return self.username


class Student(TimestampedModel):
    user = models.ForeignKey(User, on_delete=models.CASCADE, blank=True, null=True)
    level = models.ForeignKey(Level, on_delete=models.CASCADE, blank=True, null=True, verbose_name='الصف الدراسي')

    def __str__(self):
        return f"{_label(self.user, 'username')} | {_label(self.level, 'level_name')}"


class Question(TimestampedModel):
    question = models.CharField(max_length=1000, blank=True, null=True)
    options = models.JSONField(blank=True, null=True)
    answer = models.CharField(max_length=255, blank=True, null=True)
    mark = models.IntegerField(default=0)
    time_in_seconds = models.IntegerField(default=0)
    chapter = models.ForeignKey(Chapter, on_delete=models.CASCADE, blank=True, null=True)

    def __str__(self):
        return f"{_label(self.chapter, 'name')} | {self.question or '-'}"


class Quiz(TimestampedModel):
    questions = models.ManyToManyField(Question, blank=True)
    title = models.CharField(max_length=255, blank=True, null=True)
    total_mark = models.IntegerField(default=0)
    total_time = models.IntegerField(default=0)
    chapter = models.ForeignKey(Chapter, on_delete=models.CASCADE, blank=True, null=True)

    def __str__(self):
        return f"{self.title or '-'} | {_label(self.chapter, 'name')}"


class StudentQuizzes(TimestampedModel):
    quiz = models.ForeignKey(Quiz, on_delete=models.CASCADE, blank=True, null=True)
    user = models.ForeignKey(User, on_delete=models.CASCADE, blank=True, null=True)
    mark = models.IntegerField(default=0)
    time_in_seconds = models.IntegerField(default=0)

    def __str__(self):
        return f"{_label(self.user, 'username')} | {_label(self.quiz, 'title')}"


class StudentAnswers(TimestampedModel):
    student_quiz = models.ForeignKey(StudentQuizzes, on_delete=models.CASCADE, blank=True, null=True)
    question = models.ForeignKey(Question, on_delete=models.CASCADE, blank=True, null=True)
    answer = models.CharField(max_length=255, blank=True, null=True)
    mark = models.IntegerField(default=0)
    time_in_seconds = models.IntegerField(default=0)

    def __str__(self):
        return str(self.student_quiz or '-')


class RankingPoints(TimestampedModel):
    points = models.IntegerField(default=0)
    level = models.ForeignKey(Level, on_delete=models.CASCADE, blank=True, null=True)

    def __str__(self):
        return f"{self.points} | {_label(self.level, 'level_name')}"


class Ranking(TimestampedModel):
    student_quiz = models.ForeignKey(StudentQuizzes, on_delete=models.CASCADE, blank=True, null=True)
    user = models.ForeignKey(User, on_delete=models.CASCADE, blank=True, null=True)

    def __str__(self):
        return str(self.student_quiz or '-')
