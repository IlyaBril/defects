import json

import openpyxl
from django.http import HttpResponse
from rest_framework import status
from rest_framework.decorators import action, api_view
from rest_framework.response import Response
from rest_framework.views import APIView

from django.shortcuts import render

from .filters import parse_filters
from .models import Problem, DefectImage
from .serializers import (
    ProblemSerializer,
    ProblemCreateSerializer,
    DefectImageSerializer,
    CellUpdateSerializer,
)

# Поля, которые можно обновлять через update_cell
INT_FIELDS = {'total', 'prev_week', 'current_week',
              'monday', 'tuesday', 'wednesday', 'thursday', 'friday'}



from django.shortcuts import render
from .filters import parse_filters


def index(request):
    qs = Problem.objects.all().prefetch_related('images')
    filters_q, active_filters = parse_filters(request)
    if filters_q:
        qs = qs.filter(filters_q)

    data = ProblemSerializer(qs, many=True).data
    return render(request, 'defects/index.html', {
        'defects_json': json.dumps(data),
        'active_filters_json': json.dumps(active_filters),
    })



# ---------------------------------------------------------------------------
# Список строк + фильтрация (аналог index и rows_api)
# ---------------------------------------------------------------------------

class ProblemListAPIView(APIView):
    """
    GET /api/problems/          → {"rows": [...]} (аналог rows_api)
    GET /api/problems/?index=1  → для рендера страницы (см. index_view ниже)
    """

    def get(self, request):
        qs = Problem.objects.all().prefetch_related('images')
        filters_q, active_filters = parse_filters(request)
        if filters_q:
            qs = qs.filter(filters_q)

        data = ProblemSerializer(qs, many=True).data

        # Режим «index» — отдаём ещё и активные фильтры
        if request.GET.get('with_filters'):
            return Response({
                'rows': data,
                'active_filters': active_filters,
            })

        return Response({'rows': data})


# ---------------------------------------------------------------------------
# Обновление ячейки
# ---------------------------------------------------------------------------

class UpdateCellAPIView(APIView):
    def post(self, request):
        serializer = CellUpdateSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        defect_id = serializer.validated_data['id']
        field = serializer.validated_data['field']
        value = serializer.validated_data.get('value')

        try:
            defect = Problem.objects.get(pk=defect_id)
        except Problem.DoesNotExist:
            return Response(
                {'status': 'error', 'message': 'Not found'},
                status=status.HTTP_404_NOT_FOUND,
            )

        try:
            if field == 'status':
                defect.status = 'closed' if value == 'Закрыто' else 'open'
            elif field in INT_FIELDS:
                defect.__setattr__(field, int(value) if value else 0)
            else:
                defect.__setattr__(field, value)
            defect.save()
        except Exception as e:
            return Response(
                {'status': 'error', 'message': str(e)},
                status=status.HTTP_400_BAD_REQUEST,
            )

        return Response({'status': 'ok'})


# ---------------------------------------------------------------------------
# Загрузка изображений
# ---------------------------------------------------------------------------

class UploadImagesAPIView(APIView):
    def post(self, request, defect_id):
        try:
            defect = Problem.objects.get(pk=defect_id)
        except Problem.DoesNotExist:
            return Response(
                {'status': 'error', 'message': 'Not found'},
                status=status.HTTP_404_NOT_FOUND,
            )

        files = request.FILES.getlist('file')
        uploaded = []
        for f in files:
            img = DefectImage.objects.create(defect=defect, image=f)
            uploaded.append(DefectImageSerializer(img).data)

        return Response({'status': 'ok', 'images': uploaded})


# ---------------------------------------------------------------------------
# Добавление / удаление строки
# ---------------------------------------------------------------------------

class ProblemCreateAPIView(APIView):
    def post(self, request):
        serializer = ProblemCreateSerializer(data=request.data or {})
        serializer.is_valid(raise_exception=True)
        defect = serializer.save()
        return Response(
            {'status': 'ok', 'row': ProblemSerializer(defect).data},
            status=status.HTTP_201_CREATED,
        )


class ProblemDeleteAPIView(APIView):
    def delete(self, request, defect_id):
        try:
            defect = Problem.objects.get(pk=defect_id)
        except Problem.DoesNotExist:
            return Response(
                {'status': 'error', 'message': 'Not found'},
                status=status.HTTP_404_NOT_FOUND,
            )
        defect.delete()
        return Response({'status': 'ok'})


# ---------------------------------------------------------------------------
# Экспорт в XLSX
# ---------------------------------------------------------------------------

class ExportExcelAPIView(APIView):
    def get(self, request):
        response = HttpResponse(
            content_type='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet'
        )
        response['Content-Disposition'] = 'attachment; filename="defects.xlsx"'

        wb = openpyxl.Workbook()
        ws = wb.active
        ws.title = 'Дефекты'

        headers = ['№', 'Департамент', 'Дефект', 'Статус', 'Линия', 'Пост',
                   'Модель', 'Описание', 'Контр меры', 'Ответственный', 'Дата']
        ws.append(headers)

        qs = Problem.objects.all()
        filters_q, _ = parse_filters(request)
        if filters_q:
            qs = qs.filter(filters_q)

        for d in qs:
            ws.append([
                d.id,
                d.department,
                d.defect_type,
                d.get_status_display(),
                getattr(d, 'line', ''),
                getattr(d, 'post', ''),
                d.model_name,
                d.description,
                d.counter_measures,
                d.responsible,
                getattr(d, 'first_defect_date', None) and d.first_defect_date.strftime('%Y-%m-%d') or '',
            ])

        for col in ws.columns:
            max_length = 0
            column = col[0].column_letter
            for cell in col:
                try:
                    if cell.value is not None and len(str(cell.value)) > max_length:
                        max_length = len(str(cell.value))
                except Exception:
                    pass
            ws.column_dimensions[column].width = min(max_length + 2, 50)

        wb.save(response)
        return response


class DeleteImageAPIView(APIView):
    """Удаление одного изображения дефекта."""

    def delete(self, request, image_id):
        try:
            img = DefectImage.objects.get(pk=image_id)
        except DefectImage.DoesNotExist:
            return Response(
                {'status': 'error', 'message': 'Not found'},
                status=status.HTTP_404_NOT_FOUND,
            )

        # Удаляем и запись, и сам файл с диска
        try:
            if img.image:
                img.image.delete(save=False)
            img.delete()
        except Exception as e:
            return Response(
                {'status': 'error', 'message': str(e)},
                status=status.HTTP_400_BAD_REQUEST,
            )

        return Response({'status': 'ok'})
