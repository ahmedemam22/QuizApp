from rest_framework import serializers
from rest_framework.validators import UniqueValidator
from rest_framework_simplejwt.serializers import TokenObtainPairSerializer

from app.api.utils import options_as_dict, answer_as_key
from app.models import User, Grade, Level, Quiz, Chapter, Question, StudentQuizzes, StudentAnswers, Ranking, UserLogo


class UserSerializer(serializers.ModelSerializer):
    level = serializers.CharField(source='level.level_name', required=False)

    class Meta:
        model = User
        fields = [
            "id",
            "first_name",
            "last_name",
            "username",
            "email",
            "mobile",
            "user_type",
            "avatar",
            "logo",
            "level",
            "points"
        ]


class GradeSerializer(serializers.ModelSerializer):
    class Meta:
        model = Grade
        fields = "__all__"


class LevelSerializer(serializers.ModelSerializer):
    grade = GradeSerializer(required=False)

    class Meta:
        model = Level
        fields = "__all__"


class LoginSerializer(TokenObtainPairSerializer):
    username = serializers.CharField(max_length=255)
    password = serializers.CharField(max_length=255)

    @classmethod
    def get_token(cls, user):
        token = super().get_token(user)
        token["first_name"] = user.first_name
        token["last_name"] = user.last_name
        token["user_id"] = str(user.id)
        return token

    def handel_error(self, error):
        # print(error)
        if isinstance(error.detail, list) and len(error.detail) == 1:
            error.detail = error.detail[0]
        elif isinstance(error.detail, str):
            pass
            # error_response.data = get_response(
            #     message=error[0], status_code=error_response.status_code)
        elif isinstance(error, dict):
            pass
        raise error

    def validate(self, attrs):
        username = attrs.get("username")
        data = {}
        try:
            user = User.objects.get(username=username)

            # if user.is_deleted:
            #     error = serializers.ValidationError(
            #         {"error": "There is no account with these credentials"}
            #     )
            #     self.handel_error(error)
            if not user.is_verified:
                error = serializers.ValidationError(
                    {"error": "This User Is Not Verified"}
                )
                self.handel_error(error)
                # raise serializers.ValidationError({
                #     "error": "This User Is Not Verified"
                # })

            data = super(LoginSerializer, self).validate(attrs)
            # data.update({"IsVerified": user.is_verified})

            user_serializer = UserSerializer(user)
            user_data = user_serializer.data
            data.update({"user_data": user_data})
            if user.level:
                level = LevelSerializer(user.level).data
            else:
                level = {}
            data.update({"level": level})


        except User.DoesNotExist:
            raise serializers.ValidationError({"error": "user does not exist"})
            # data.update({"error": "user does not exist"})

        return data


class RegisterSerializer(serializers.ModelSerializer):
    username = serializers.CharField(
        required=True, validators=[UniqueValidator(queryset=User.objects.all())]
    )
    password = serializers.CharField(
        write_only=True, required=True
    )
    password2 = serializers.CharField(write_only=True, required=True)

    class Meta:
        model = User
        fields = (
            "username",
            "password",
            "password2",
            "email",
            "first_name",
            "last_name",
            "logo",
            "level",
        )
        extra_kwargs = {
            "first_name": {"required": True},
            "last_name": {"required": True},
            # "type": {"required": True},
        }

    def validate(self, attrs):
        if attrs["password"] != attrs["password2"]:
            raise serializers.ValidationError(
                {"password": "Password fields didn't match."}
            )

        return attrs

    def create(self, validated_data):
        user = User.objects.create(
            username=validated_data["username"],
            email=validated_data["email"],
            user_type="Student",
            logo=validated_data["logo"],
            level=validated_data["level"],
            first_name=validated_data["first_name"],
            last_name=validated_data["last_name"],
            is_verified=True,
        )
        user.set_password(validated_data["password"])
        user.save()

        return user


class LevelSerializer(serializers.ModelSerializer):
    grade = serializers.CharField(source='grade.name')

    class Meta:
        model = Level
        fields = "__all__"


class ChapterSerializer(serializers.ModelSerializer):
    level = serializers.CharField(source="level.level_name")

    class Meta:
        model = Chapter
        fields = "__all__"


class QuestionSerializer(serializers.ModelSerializer):
    chapter = ChapterSerializer(required=False)

    class Meta:
        model = Question
        fields = '__all__'

    def to_representation(self, instance):
        data = super().to_representation(instance)
        data["answer"] = answer_as_key(instance.options, instance.answer)
        data["options"] = options_as_dict(instance.options)
        return data


class QuizSerializer(serializers.ModelSerializer):
    chapter = serializers.CharField(source='chapter.name')
    questions = QuestionSerializer(many=True, required=False)

    class Meta:
        model = Quiz
        fields = '__all__'


class StudentQuizSerializer(serializers.ModelSerializer):
    quiz = QuizSerializer(required=False)
    user = UserSerializer(required=False)

    class Meta:
        model = StudentQuizzes
        fields = "__all__"


class StudentAnswerSerializer(serializers.ModelSerializer):
    class Meta:
        model = StudentAnswers
        fields = "__all__"


class RankingSerializer(serializers.ModelSerializer):
    user = UserSerializer(required=False)

    class Meta:
        model = Ranking
        fields = "__all__"


class LogoSerializer(serializers.ModelSerializer):
    class Meta:
        model = UserLogo
        fields = "__all__"
