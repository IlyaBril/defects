from django.urls import path
from . import views

urlpatterns = [
    # HTML-страница
    path('', views.index, name='index'),

    # Список строк (AJAX-фильтрация)
    path('api/problems/', views.ProblemListAPIView.as_view(), name='rows_api'),

    # Обновление одной ячейки
    path('api/update-cell/', views.UpdateCellAPIView.as_view(), name='update_cell'),

    # Добавление строки
    path('api/add-row/', views.ProblemCreateAPIView.as_view(), name='add_row'),

    # Удаление строки
    path('api/delete-row/<int:defect_id>/', views.ProblemDeleteAPIView.as_view(), name='delete_row'),
    path('api/upload-images/<int:defect_id>/', views.UploadImagesAPIView.as_view(), name='upload_images'),
    path('api/export/', views.ExportExcelAPIView.as_view(), name='export-excel'),
    path('api/images/<int:image_id>/', views.DeleteImageAPIView.as_view(), name='delete_image'),
]
