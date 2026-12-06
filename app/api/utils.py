from rest_framework.permissions import BasePermission


class IsStudent(BasePermission):
    def has_permission(self, request, view):
        return bool(request.user.user_type == "Student")


class IsAdmin(BasePermission):
    def has_permission(self, request, view):
        return bool(request.user.user_type == "Admin")


OPTION_KEYS = "abcdefgh"


def options_as_dict(options):
    """Questions can be stored as {"a": .., "b": ..} or as a plain list of choices.

    The mobile app always receives the {"a": .., "b": ..} form.
    """
    if isinstance(options, list):
        return {OPTION_KEYS[i]: value for i, value in enumerate(options[:len(OPTION_KEYS)])}
    return options or {}


def answer_as_key(options, answer):
    """Return the option key ("a", "b", ...) that the stored answer refers to.

    The answer may already be a key, or the full text of one of the choices.
    """
    choices = options_as_dict(options)
    if answer in choices:
        return answer
    for key, value in choices.items():
        if str(value).strip() == str(answer).strip():
            return key
    return answer
