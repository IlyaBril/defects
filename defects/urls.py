from django.urls import path
from . import views

urlpatterns = [
<<<<<<< HEAD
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
=======
    path('', views.index, name='index'),
    path('api/update-cell/', views.update_cell, name='update_cell'),
    path('api/add-row/', views.add_row, name='add_row'),
    path('api/delete-row/<int:defect_id>/', views.delete_row, name='delete_row'),
    path('api/upload-images/<int:defect_id>/', views.upload_images, name='upload_images'),
    path('export/excel/', views.export_excel, name='export_excel'),
>>>>>>> 9c965e6 (init)
]
