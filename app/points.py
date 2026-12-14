from django.db.models import Sum

from app.models import StudentAnswers


def best_marks_total(user):
    """Sum of the student's best attempt mark in every chapter.

    Retaking a chapter only counts if the new attempt scores higher.
    """
    attempts = (StudentAnswers.objects
                .filter(student_quiz__user=user, question__chapter__isnull=False)
                .values('student_quiz', 'question__chapter')
                .annotate(total=Sum('mark'))
                .order_by())
    best = {}
    for attempt in attempts:
        chapter = attempt['question__chapter']
        best[chapter] = max(best.get(chapter, 0), attempt['total'])
    return sum(best.values())


def update_points(user):
    user.points = best_marks_total(user)
    user.save(update_fields=['points'])
    return user.points
