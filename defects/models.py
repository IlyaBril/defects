from django.db import models

from django.db import models
from django.utils import timezone

<<<<<<< HEAD



class Problem(models.Model):
=======
class Defect(models.Model):
>>>>>>> 9c965e6 (init)
    STATUS_CHOICES = [
        ('open', 'Открыто'),
        ('closed', 'Закрыто'),
    ]
    
    # Поля из таблицы
<<<<<<< HEAD
    problem_numb = models.CharField("Номер Проблемы", max_length=100, default = "")
    model_name = models.CharField("Модель", max_length=100, blank=True)
    department = models.CharField("Департамент", max_length=100, default="Сборка")
    description = models.TextField("Описание дефекта", blank=True)
    counter_measures = models.TextField("Контр меры", blank=True)
    cm_apply_date = models.DateTimeField("Дата СМ", blank=True, null=True)    
    line = models.CharField("Линия", max_length=50, blank=True)
    defect_type = models.CharField("Дефект", max_length=100, default="НПС")   
    
    
    responsible = models.CharField("Ответственный", max_length=100, blank=True)
    status = models.CharField("Статус", max_length=20, choices=STATUS_CHOICES, default='open')
    first_defect_date = models.DateTimeField("Дата первого дефекта", default=timezone.now)

=======
    department = models.CharField("Департамент", max_length=100, default="Сборка")
    defect_type = models.CharField("Дефект", max_length=100, default="НПС")
    status = models.CharField("Статус", max_length=20, choices=STATUS_CHOICES, default='open')
    line = models.CharField("Линия", max_length=50, blank=True)
    post = models.CharField("Пост", max_length=50, blank=True)
    model_name = models.CharField("Модель", max_length=100, blank=True)
    description = models.TextField("Описание дефекта", blank=True)
    counter_measures = models.TextField("Контр меры", blank=True)
    responsible = models.CharField("Ответственный", max_length=100, blank=True)
    first_defect_date = models.DateTimeField("Дата первого дефекта", default=timezone.now)
    
    # Числовые поля для недель
    total = models.IntegerField("Всего", default=0)
    prev_week = models.IntegerField("Предыдущая Неделя", default=0)
    current_week = models.IntegerField("Текущая Неделя", default=0)
    
    # Дни недели (упрощенно как булевы или числа, можно расширить)
    monday = models.IntegerField("Пн", default=0)
    tuesday = models.IntegerField("Вт", default=0)
    wednesday = models.IntegerField("Ср", default=0)
    thursday = models.IntegerField("Чт", default=0)
    friday = models.IntegerField("Пт", default=0)
    
    protection_check_week2 = models.CharField("Проверка защиты неделя 2", max_length=200, blank=True)
>>>>>>> 9c965e6 (init)

    def __str__(self):
        return f"№{self.id} {self.defect_type} - {self.line}"

<<<<<<< HEAD


class DefectRecord(models.Model):
    # Справочники выбора
    INOFF_CHOICES = [
        ('OFF', 'OFF (вне линии)'),
        ('ON', 'ON (в линии)'),
    ]

    OK_CHOICES = [
        ('Да', 'Да'),
        ('Нет', 'Нет'),
    ]

    # Основные поля
    model = models.CharField(
        max_length=100,
        verbose_name='Модель',
        db_index=True,
    )
    order = models.CharField(
        max_length=100,
        verbose_name='Заказ',
        db_index=True,
    )
    editor = models.CharField(
        max_length=255,
        verbose_name='Редактор',
        blank=True,
    )
    repair_time_seconds = models.PositiveIntegerField(
        verbose_name='Время ремонта в секундах',
        null=True,
        blank=True,
    )
    inspected_element = models.CharField(
        max_length=255,
        verbose_name='Инспектируемый элемент',
    )
    defect = models.CharField(
        max_length=255,
        verbose_name='Дефект',
    )
    defect_date = models.DateTimeField(
        verbose_name='Дата Дефекта',
    )
    quality_check_point = models.CharField(
        max_length=255,
        verbose_name='Точка проверки качества',
        blank=True,
    )
    created = models.DateTimeField(
        verbose_name='Создан',
    )
    mes_registration_point = models.CharField(
        max_length=255,
        verbose_name='Точка регистрации MES',
        blank=True,
    )
    inoff = models.CharField(
        max_length=20,
        choices=INOFF_CHOICES,
        verbose_name='INOFF (принадлежность линии)',
        blank=True,
    )
    repair_date = models.DateTimeField(
        verbose_name='Дата Ремонта',
        null=True,
        blank=True,
    )
    ok = models.CharField(
        max_length=10,
        choices=OK_CHOICES,
        verbose_name='OK',
        blank=True,
    )
    # Второй "Редактор" (в исходных данных дублируется)
    editor_2 = models.CharField(
        max_length=255,
        verbose_name='Редактор (2)',
        blank=True,
    )
    # Второй "Точка проверки качества" (дублируется)
    quality_check_point_2 = models.CharField(
        max_length=255,
        verbose_name='Точка проверки качества (2)',
        blank=True,
    )
    elimination_method = models.CharField(
        max_length=255,
        verbose_name='Способ устранения',
        blank=True,
    )
    inspected_element_image = models.ImageField(
        upload_to='inspected_elements/',
        verbose_name='Изображение для выбора инспектируемого элемента',
        blank=True,
        null=True,
    )
    inspected_element_image_2 = models.ImageField(
        upload_to='inspected_elements/',
        verbose_name='Изображение инспектируемого элемента',
        blank=True,
        null=True,
    )
    number = models.CharField(
        max_length=100,
        verbose_name='Номер',
        db_index=True,
    )
    edited = models.DateTimeField(
        verbose_name='Редактирован',
        null=True,
        blank=True,
    )
    concern = models.CharField(
        max_length=255,
        verbose_name='Консерн',
        blank=True,
    )
    concern_cost = models.DecimalField(
        max_digits=15,
        decimal_places=2,
        verbose_name='СТОИМОСТЬ КОНСЕРНОВ',
        null=True,
        blank=True,
    )
    defect_responsible = models.CharField(
        max_length=255,
        verbose_name='ОТВЕТСТВЕННЫЙ ЗА ДЕФЕКТ',
        blank=True,
    )
    # Третий "Точка проверки качества" (дублируется)
    quality_check_point_3 = models.CharField(
        max_length=255,
        verbose_name='Точка проверки качества (3)',
        blank=True,
    )
    # Второй "Точка регистрации MES" (дублируется)
    mes_registration_point_2 = models.CharField(
        max_length=255,
        verbose_name='Точка регистрации MES (2)',
        blank=True,
    )
    shift = models.CharField(
        max_length=50,
        verbose_name='Смена',
        blank=True,
    )
    operation = models.CharField(
        max_length=100,
        verbose_name='Операция',
    )
    repair_time_minutes = models.PositiveIntegerField(
        verbose_name='Время ремонта в минутах',
        null=True,
        blank=True,
    )
    defect_numb = models.ForeignKey(
        Problem, related_name='defect_records', on_delete=models.CASCADE)
    

    class Meta:
        verbose_name = 'Запись о ремонте'
        verbose_name_plural = 'Записи о ремонтах'
        ordering = ['-defect_date']
        indexes = [
            models.Index(fields=['model', 'order']),
            models.Index(fields=['defect_date']),
        ]

    def __str__(self):
        return f'{self.model} / {self.order} / {self.defect}'



class DefectImage(models.Model):
    defect = models.ForeignKey(Problem, related_name='images', on_delete=models.CASCADE)
=======
class DefectImage(models.Model):
    defect = models.ForeignKey(Defect, related_name='images', on_delete=models.CASCADE)
>>>>>>> 9c965e6 (init)
    image = models.ImageField(upload_to='defects/%Y/%m/%d/')
    uploaded_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"Фото для дефекта {self.defect.id}"
