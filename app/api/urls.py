from django.urls import path

from app.api.views import RegisterView, LoginView, ListGrades, ListLevels, CreateQuiz, ListChapters, CreateQuestion, \
    StudentStartQuiz, StudentSolveQuiz, GetQuizByChapter, StudentGetQuiz, ListRaking, CreateChapter, ListLogos

urlpatterns = [
    path('signup', RegisterView.as_view(), name='signup'),
    path('login', LoginView.as_view(), name='login'),
    path('list_grades', ListGrades.as_view(), name='list_grades'),
    path('list_levels', ListLevels.as_view(), name='list_levels'),
    path('add_chapters', CreateChapter.as_view(), name='add_chapters'),
    path('list_chapters', ListChapters.as_view(), name='list_chapters'),
    path('create_question', CreateQuestion.as_view(), name='create_question'),
    path('create_quiz', CreateQuiz.as_view(), name='create_quiz'),
    path('get_quiz', GetQuizByChapter.as_view(), name='get_quiz'),
    path('start_quiz', StudentStartQuiz.as_view(), name='start_quiz'),
    path('solve_quiz', StudentSolveQuiz.as_view(), name='solve_quiz'),
    path('student_get_quiz', StudentGetQuiz.as_view(), name='student_get_quiz'),
    path('list_ranking', ListRaking.as_view(), name='list_ranking'),
    path('list_logo', ListLogos.as_view(), name='list_logo'),
]
