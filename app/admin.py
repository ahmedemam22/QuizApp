from django.contrib import admin

from app.models import *

# Register your models here.
admin.site.register(Grade)
admin.site.register(Level)
admin.site.register(User)
admin.site.register(Quiz)
admin.site.register(Question)
admin.site.register(StudentQuizzes)
admin.site.register(Ranking)
admin.site.register(Chapter)
admin.site.register(StudentAnswers)
admin.site.register(UserLogo)
admin.site.register(RankingPoints)