from rest_framework import serializers

from .models import Course, Teacher, SchoolClass, ConstraintConfig

DEFAULT_CONSTRAINTS = {
    "teacher_conflict": True,
    "class_conflict": True,
    "room_conflict": True,
    "lab_requirement": True,
    "teacher_off_day": True,
    "no_all_teachers_same_day_off": True,
    "teacher_max_hours_check": True,
    "teacher_class_check": True,
    "prevent_course_piling": True,
    "lunch_break_enabled": True,
    "max_daily_hours_enabled": True,
    "max_daily_hours_limit": 6,
    "daily_hours": 8,
    "working_days": ["Pazartesi", "Salı", "Çarşamba", "Perşembe", "Cuma"],
    "max_consecutive_hours": 4,
    "consecutive_hours_mode": "soft",
    "consecutive_hours_penalty": 10,
}


class FlexibleOffDaysField(serializers.Field):
    def to_internal_value(self, data):
        if data in (None, ""):
            return []

        if isinstance(data, str):
            return [data]

        if isinstance(data, list):
            return [item for item in data if item]

        raise serializers.ValidationError("off_day alanı string veya liste olmalıdır.")

    def to_representation(self, value):
        if isinstance(value, list):
            return value[0] if value else ""
        return value or ""


class CourseInputSerializer(serializers.Serializer):
    name = serializers.CharField(max_length=100)
    is_lab_required = serializers.BooleanField(required=False, default=False)


class TeacherInputSerializer(serializers.Serializer):
    name = serializers.CharField(max_length=100)
    skills = serializers.ListField(child=serializers.CharField(), allow_empty=True)
    off_day = FlexibleOffDaysField(required=False, default=list)
    max_weekly_hours = serializers.IntegerField(required=False, default=20)
    allowed_classes = serializers.ListField(child=serializers.CharField(), required=False, default=list)


class SchoolClassInputSerializer(serializers.Serializer):
    name = serializers.CharField(max_length=50)
    requirements = serializers.DictField(child=serializers.IntegerField(), required=False, default=dict)


class RoomsInputSerializer(serializers.Serializer):
    lab_count = serializers.IntegerField(required=False, default=0, min_value=0)
    class_count = serializers.IntegerField(required=False, default=0, min_value=0)


class ConstraintInputSerializer(serializers.Serializer):
    teacher_conflict = serializers.BooleanField(required=False, default=True)
    class_conflict = serializers.BooleanField(required=False, default=True)
    room_conflict = serializers.BooleanField(required=False, default=True)
    lab_requirement = serializers.BooleanField(required=False, default=True)
    teacher_off_day = serializers.BooleanField(required=False, default=True)
    no_all_teachers_same_day_off = serializers.BooleanField(required=False, default=True)
    teacher_max_hours_check = serializers.BooleanField(required=False, default=True)
    teacher_class_check = serializers.BooleanField(required=False, default=True)
    prevent_course_piling = serializers.BooleanField(required=False, default=True)
    lunch_break_enabled = serializers.BooleanField(required=False, default=True)
    max_daily_hours_enabled = serializers.BooleanField(required=False, default=True)
    max_daily_hours_limit = serializers.IntegerField(required=False, default=6)
    daily_hours = serializers.IntegerField(required=False, default=8)
    working_days = serializers.ListField(child=serializers.CharField(), required=False, default=list)
    max_consecutive_hours = serializers.IntegerField(required=False, default=4)
    consecutive_hours_mode = serializers.ChoiceField(
        choices=[("disabled", "Pasif"), ("soft", "Esnek Kısıt"), ("hard", "Katı Kısıt")],
        required=False,
        default="soft",
    )
    consecutive_hours_penalty = serializers.IntegerField(required=False, default=10)


class GenerateScheduleRequestSerializer(serializers.Serializer):
    courses = CourseInputSerializer(many=True, required=False, default=list)
    teachers = TeacherInputSerializer(many=True, required=False, default=list)
    classes = SchoolClassInputSerializer(many=True, required=False, default=list)
    rooms = RoomsInputSerializer(required=False, default=dict)
    daily_hours = serializers.IntegerField(required=False, default=8)
    working_days = serializers.ListField(child=serializers.CharField(), required=False, default=list)
    constraints = ConstraintInputSerializer(required=False, default=dict)


class CourseSerializer(serializers.ModelSerializer):
    is_lab_required = serializers.SerializerMethodField()

    class Meta:
        model = Course
        fields = ["name", "is_lab_required"]

    def get_is_lab_required(self, obj):
        return obj.required_room_type == "laboratuvar"


class TeacherSerializer(serializers.ModelSerializer):
    off_day = serializers.SerializerMethodField()

    class Meta:
        model = Teacher
        fields = ["name", "skills", "off_day"]

    def get_off_day(self, obj):
        return obj.off_days[0] if obj.off_days else ""


class SchoolClassSerializer(serializers.ModelSerializer):
    class Meta:
        model = SchoolClass
        fields = ["name", "requirements"]


class ConstraintConfigSerializer(serializers.ModelSerializer):
    class Meta:
        model = ConstraintConfig
        fields = [
            "teacher_conflict",
            "class_conflict",
            "room_conflict",
            "lab_requirement",
            "teacher_off_day",
            "no_all_teachers_same_day_off",
            "teacher_max_hours_check",
            "teacher_class_check",
            "prevent_course_piling",
            "lunch_break_enabled",
            "max_daily_hours_enabled",
            "max_daily_hours_limit",
            "daily_hours",
            "working_days",
            "max_consecutive_hours",
            "consecutive_hours_mode",
            "consecutive_hours_penalty",
        ]


class RoomCountsSerializer(serializers.Serializer):
    lab_count = serializers.IntegerField()
    class_count = serializers.IntegerField()


class DatabaseDataSerializer(serializers.Serializer):
    courses = CourseSerializer(many=True)
    teachers = TeacherSerializer(many=True)
    classes = SchoolClassSerializer(many=True)
    rooms = RoomCountsSerializer()
    daily_hours = serializers.IntegerField()
    working_days = serializers.ListField(child=serializers.CharField())
    constraints = serializers.DictField()


class DatabaseDataResponseSerializer(serializers.Serializer):
    success = serializers.BooleanField()
    data = DatabaseDataSerializer()