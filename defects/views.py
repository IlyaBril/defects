import json
<<<<<<< HEAD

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
=======
import openpyxl
from openpyxl.utils import get_column_letter
from django.shortcuts import render, get_object_or_404
from django.http import JsonResponse, HttpResponse
from django.views.decorators.csrf import csrf_exempt
from django.core.files.storage import FileSystemStorage
from django.shortcuts import render
from django.views.decorators.http import require_POST, require_http_methods
from django.db import transaction

from .models import Defect, DefectImage


def index(request):
    """Главная страница с таблицей"""
    defects = Defect.objects.all().prefetch_related('images')
    # Подготавливаем данные для JSON
    data = []
    for d in defects:
        images = [{'url': img.image.url, 'id': img.id} for img in d.images.all()]
        data.append({
            'id': d.id,
            'department': d.department,
            'defect_type': d.defect_type,
            'status': d.get_status_display(),
            'status_raw': d.status,
            'line': d.line,
            'post': d.post,
            'model_name': d.model_name,
            'description': d.description,
            'counter_measures': d.counter_measures,
            'responsible': d.responsible,
            'first_defect_date': d.first_defect_date.strftime('%Y-%m-%d %H:%M') if d.first_defect_date else '',
            'total': d.total,
            'prev_week': d.prev_week,
            'current_week': d.current_week,
            'images': images,
        })
    return render(request, 'defects/index.html', {'defects_json': json.dumps(data)})

@csrf_exempt
def update_cell(request):
    """AJAX для обновления одной ячейки"""
    if request.method == 'POST':
        try:
            data = json.loads(request.body)
            defect_id = data.get('id')
            field = data.get('field')
            value = data.get('value')
            
            defect = Defect.objects.get(pk=defect_id)
            
            # Обработка специальных полей
            if field == 'status':
                # Если пришло отображаемое имя, конвертируем обратно
                if value == 'Закрыто':
                    defect.status = 'closed'
                else:
                    defect.status = 'open'
            elif field in ['total', 'prev_week', 'current_week', 'monday', 'tuesday', 'wednesday', 'thursday', 'friday']:
                defect.__setattr__(field, int(value) if value else 0)
            else:
                defect.__setattr__(field, value)
            
            defect.save()
            return JsonResponse({'status': 'ok'})
        except Exception as e:
            return JsonResponse({'status': 'error', 'message': str(e)}, status=400)
    return JsonResponse({'status': 'error'}, status=405)

@csrf_exempt
def upload_images(request, defect_id):
    """Загрузка нескольких изображений через AJAX (Dropzone)"""
    if request.method == 'POST':
        defect = get_object_or_404(Defect, pk=defect_id)
        files = request.FILES.getlist('file') # Dropzone использует 'file' по умолчанию
        
        uploaded = []
        for f in files:
            img = DefectImage.objects.create(defect=defect, image=f)
            uploaded.append({'id': img.id, 'url': img.image.url})
        
        return JsonResponse({'status': 'ok', 'images': uploaded})
    return JsonResponse({'status': 'error'}, status=405)

def export_excel(request):
    """Экспорт в XLSX"""
    response = HttpResponse(content_type='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet')
    response['Content-Disposition'] = 'attachment; filename="defects.xlsx"'
    
    wb = openpyxl.Workbook()
    ws = wb.active
    ws.title = "Дефекты"
    
    headers = ['№', 'Департамент', 'Дефект', 'Статус', 'Линия', 'Пост', 'Модель', 'Описание', 'Контр меры', 'Ответственный', 'Дата']
    ws.append(headers)
    
    for d in Defect.objects.all():
        ws.append([
            d.id, d.department, d.defect_type, d.get_status_display(),
            d.line, d.post, d.model_name, d.description,
            d.counter_measures, d.responsible, d.first_defect_date.strftime('%Y-%m-%d')
        ])
    
    # Автоширина столбцов (простая реализация)
    for col in ws.columns:
        max_length = 0
        column = col[0].column_letter
        for cell in col:
            try:
                if len(str(cell.value)) > max_length:
                    max_length = len(str(cell.value))
            except:
                pass
        adjusted_width = (max_length + 2)
        ws.column_dimensions[column].width = min(adjusted_width, 50)
        
    wb.save(response)
    return response


@csrf_exempt
@require_POST
def add_row(request):
    """Создание новой строки (дефекта)"""
    try:
        data = json.loads(request.body) if request.body else {}
        defect = Defect.objects.create(
            department=data.get('department', 'Сборка'),
            defect_type=data.get('defect_type', 'НПС'),
            status='open',
            line=data.get('line', ''),
            post=data.get('post', ''),
            model_name=data.get('model_name', ''),
            description='',
            responsible='',
            total=0,
            prev_week=0,
            current_week=0,
        )
        return JsonResponse({
            'status': 'ok',
            'row': {
                'id': defect.id,
                'department': defect.department,
                'defect_type': defect.defect_type,
                'status': defect.get_status_display(),
                'status_raw': defect.status,
                'line': defect.line,
                'post': defect.post,
                'model_name': defect.model_name,
                'description': defect.description,
                'counter_measures': defect.counter_measures,
                'responsible': defect.responsible,
                'first_defect_date': defect.first_defect_date.strftime('%Y-%m-%d %H:%M'),
                'total': defect.total,
                'prev_week': defect.prev_week,
                'current_week': defect.current_week,
                'images': [],
            }
        })
    except Exception as e:
        return JsonResponse({'status': 'error', 'message': str(e)}, status=400)


@csrf_exempt
@require_http_methods(["DELETE"])
def delete_row(request, defect_id):
    """Удаление строки по id"""
    try:
        defect = get_object_or_404(Defect, pk=defect_id)
        defect.delete()  # связанные DefectImage удалятся каскадно
        return JsonResponse({'status': 'ok'})
    except Exception as e:
        return JsonResponse({'status': 'error', 'message': str(e)}, status=400)

>>>>>>> 9c965e6 (init)
