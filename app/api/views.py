from django.shortcuts import render
from rest_framework import generics, status
from rest_framework.permissions import AllowAny, IsAuthenticated
from rest_framework.response import Response
from rest_framework_simplejwt.views import TokenObtainPairView
from .utils import IsAdmin, IsStudent, answer_as_key
from app.api.serializer import RegisterSerializer, LoginSerializer, GradeSerializer, LevelSerializer, ChapterSerializer, \
    QuizSerializer, QuestionSerializer, StudentQuizSerializer, StudentAnswerSerializer, RankingSerializer, \
    UserSerializer, LogoSerializer
from app.models import Grade, Level, Quiz, Question, Chapter, StudentQuizzes, User, StudentAnswers, Ranking, \
    RankingPoints, UserLogo


class RegisterView(generics.CreateAPIView):
    permission_classes = (AllowAny,)
    serializer_class = RegisterSerializer


class LoginView(TokenObtainPairView):
    serializer_class = LoginSerializer

    def get_serializer_context(self):
        context = super().get_serializer_context()
        context.update({"request": self.request})

        return context


class ListGrades(generics.ListAPIView):
    permission_classes = [IsAuthenticated]

    def list(self, request, *args, **kwargs):
        grades = Grade.objects.all()
        if grades:
            serializer = GradeSerializer(grades, many=True)
            return Response(serializer.data, status=status.HTTP_200_OK)
        else:
            return Response({"data": "Not Found"}, status=status.HTTP_404_NOT_FOUND)


class ListLevels(generics.ListAPIView):
    # Public: the signup screen needs the levels before the user has an account.
    permission_classes = [AllowAny]

    def list(self, request, *args, **kwargs):
        if request.query_params.get("grade_id"):

            levels = Level.objects.filter(grade_id=request.query_params.get("grade_id"))
        else:
            levels = Level.objects.all()
        if levels:
            serializer = LevelSerializer(levels, many=True)
            return Response(serializer.data, status=status.HTTP_200_OK)
        else:
            return Response({"data": "Not Found"}, status=status.HTTP_404_NOT_FOUND)


class ListChapters(generics.ListAPIView):
    permission_classes = [IsAuthenticated]

    def list(self, request, *args, **kwargs):
        chapters = Chapter.objects.filter(level_id=request.query_params.get("level_id"))
        if chapters:
            serializer = ChapterSerializer(chapters, many=True)
            return Response(serializer.data, status=status.HTTP_200_OK)
        else:
            return Response({"data": "Not Found"}, status=status.HTTP_404_NOT_FOUND)


class CreateChapter(generics.CreateAPIView):
    permission_classes = [IsAuthenticated, IsAdmin]

    def create(self, request, *args, **kwargs):
        level = Level.objects.filter(id=request.data.get("level")).first()
        serializer = ChapterSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        serializer.save(level=level)
        return Response(serializer.data, status=status.HTTP_201_CREATED)


class CreateQuestion(generics.CreateAPIView):
    permission_classes = [IsAuthenticated, IsAdmin]

    def create(self, request, *args, **kwargs):
        chapter = Chapter.objects.filter(id=request.data.get('chapter_id')).first()
        serializer = QuestionSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        serializer.save(chapter=chapter)
        return Response(serializer.data, status=status.HTTP_200_OK)


class CreateQuiz(generics.CreateAPIView):
    permission_classes = [IsAuthenticated, IsAdmin]

    def create(self, request, *args, **kwargs):
        chapter = Chapter.objects.filter(id=request.data.get('chapter_id')).first()
        serializer = QuizSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        serializer.save(chapter=chapter)
        quiz = Quiz.objects.filter(id=serializer.data.get('id')).first()
        questions = Question.objects.filter(id__in=request.data.get("questions_id"))
        total_mark = 0
        total_time = 0
        for question in questions:
            total_time += question.time_in_seconds
            total_mark += question.mark
            quiz.questions.add(question)
        quiz.total_mark = total_mark
        quiz.total_time = total_time
        quiz.save()
        serializer2 = QuizSerializer(quiz)
        return Response(serializer2.data, status=status.HTTP_200_OK)


class GetQuizByChapter(generics.ListAPIView):
    permission_classes = [IsAuthenticated]

    def list(self, request, *args, **kwargs):
        quiz = Question.objects.filter(chapter_id=request.query_params.get("chapter_id"))
        if quiz:
            serializer = QuestionSerializer(quiz, many=True)
            return Response(serializer.data, status=status.HTTP_200_OK)
        else:
            return Response({"data": "Not Found"}, status=status.HTTP_404_NOT_FOUND)


class StudentStartQuiz(generics.CreateAPIView):
    permission_classes = [IsAuthenticated, IsStudent]

    def create(self, request, *args, **kwargs):
        user = User.objects.filter(id=request.user.id).first()
        # quiz = Quiz.objects.create(id=request.data.get('quiz_id')).first()
        student_quiz = StudentQuizzes.objects.create(user=user)
        student_quiz.save()
        serializer = StudentQuizSerializer(student_quiz)
        return Response(serializer.data, status=status.HTTP_200_OK)


class StudentSolveQuiz(generics.CreateAPIView):
    permission_classes = [IsAuthenticated, IsStudent]

    def create(self, request, *args, **kwargs):
        data = request.data
        questions_ids = data.get('student_answers')
        # mark = 0
        student_quiz = StudentQuizzes.objects.filter(id=request.data.get('student_quiz_id')).first()
        if questions_ids:
            for question_id in questions_ids:
                mark = 0
                print("S", question_id.get("question_id"))
                question = Question.objects.filter(id=question_id.get("question_id")).first()
                if question_id.get("answer") in (question.answer, answer_as_key(question.options, question.answer)):
                    mark = question.mark
                time_in_seconds = question_id.get("time_in_seconds")
                student_quiz.mark += mark
                student_quiz.time_in_seconds += time_in_seconds
                student_quiz.save()
                student_answer = StudentAnswers.objects.create(student_quiz=student_quiz, question=question,
                                                               answer=question_id.get("answer"), mark=mark,
                                                               time_in_seconds=time_in_seconds)
                student_answer.save()
            # serializer = StudentAnswerSerializer(student_answer)

            serializer = StudentQuizSerializer(student_quiz)
            question = Question.objects.filter(id=questions_ids[0].get("question_id")).first()
            points = RankingPoints.objects.filter(level=question.chapter.level).first()
            if points and student_quiz.mark > (points.points / 2):
                user = student_quiz.user
                user.points += points.points
                user.save()
            user = student_quiz.user
            user.refresh_from_db()
            result = dict(serializer.data)
            result["max_mark"] = sum(
                q.mark for q in Question.objects.filter(chapter=question.chapter))
            result["total_points"] = user.points
            result["rank"] = User.objects.filter(points__gt=user.points).count() + 1
            return Response(result, status=status.HTTP_200_OK)
        else:
            return Response({"error": "You Should Answer First on Questions"}, status=status.HTTP_400_BAD_REQUEST)


class StudentGetQuiz(generics.ListAPIView):
    permission_classes = [IsAuthenticated]

    def list(self, request, *args, **kwargs):
        student_quizzess = StudentQuizzes.objects.filter(user_id=request.user.id)
        if student_quizzess:
            serializer = StudentQuizSerializer(student_quizzess, many=True)
            return Response(serializer.data, status=status.HTTP_200_OK)
        else:
            return Response({"data": "Not Found"}, status=status.HTTP_404_NOT_FOUND)


class ListRaking(generics.ListAPIView):
    permission_classes = [IsAuthenticated]

    def list(self, request, *args, **kwargs):
        ranking = User.objects.filter(points__gt=0).order_by('-points')[:20]
        if ranking:
            serializer = UserSerializer(ranking, many=True)
            return Response(serializer.data, status=status.HTTP_200_OK)
        else:
            return Response({"data": "Not Found"}, status=status.HTTP_404_NOT_FOUND)


class ListLogos(generics.ListAPIView):
    def list(self, request, *args, **kwargs):
        logo = UserLogo.objects.all()
        serializer = LogoSerializer(logo, many=True)
        data = serializer.data
        full_domain_url = request.build_absolute_uri("/").split('0/')[0]
        print(full_domain_url)
        final_data = []
        for image in data:
            image['logo'] = full_domain_url + "0" + image['logo']
            final_data.append(image)
        return Response(final_data, status=status.HTTP_200_OK)
