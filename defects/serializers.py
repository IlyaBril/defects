from rest_framework import serializers
from .models import Problem, DefectImage


# serializers.py
class DefectImageSerializer(serializers.ModelSerializer):
    url = serializers.SerializerMethodField()

    class Meta:
        model = DefectImage
        fields = ('id', 'url')

    def get_url(self, obj):
        if not obj.image:
            return None
        try:
            return obj.image.url
        except (ValueError, AttributeError):
            return None


class ProblemSerializer(serializers.ModelSerializer):
    """
    Сериализатор Problem.
    Отдаёт те же поля, что и старый _serialize_problem:
      - status       — человекочитаемый (get_status_display)
      - status_raw   — сырое значение enum
      - line, total  — через getattr (на случай отсутствия в модели)
      - images       — вложенные изображения
    """

    status = serializers.CharField(source='get_status_display', read_only=True)
    status_raw = serializers.CharField(source='status', read_only=True)
    line = serializers.SerializerMethodField()
    total = serializers.SerializerMethodField()
    cm_apply_date = serializers.SerializerMethodField()
    images = DefectImageSerializer(many=True, read_only=True)

    class Meta:
        model = Problem
        fields = (
            'id', 'problem_numb', 'department', 'defect_type',
            'status', 'status_raw', 'line', 'model_name',
            'description', 'counter_measures', 'responsible',
            'cm_apply_date', 'total', 'images',
        )

    def get_line(self, obj):
        return getattr(obj, 'line', '')

    def get_total(self, obj):
        return getattr(obj, 'total', 0)

    def get_cm_apply_date(self, obj):
        return obj.cm_apply_date.strftime('%Y-%m-%d %H:%M') if obj.cm_apply_date else ''


class ProblemCreateSerializer(serializers.ModelSerializer):
    """Сериализатор для создания строки (аналог add_row)."""

    class Meta:
        model = Problem
        fields = ('department', 'defect_type', 'line', 'model_name')

    def create(self, validated_data):
        validated_data.setdefault('department', 'Сборка')
        validated_data.setdefault('defect_type', 'НПС')
        validated_data.setdefault('line', '')
        validated_data.setdefault('model_name', '')
        validated_data.setdefault('description', '')
        validated_data.setdefault('responsible', '')
        validated_data['status'] = 'open'
        return super().create(validated_data)


class CellUpdateSerializer(serializers.Serializer):
    """Валидация тела запроса на обновление ячейки."""
    id = serializers.IntegerField()
    field = serializers.CharField()
    value = serializers.JSONField(required=False, allow_null=True)
