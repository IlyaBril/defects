from django.contrib import admin
<<<<<<< HEAD
from .models import DefectRecord, Problem, DefectImage
=======
from .models import Defect, DefectImage
>>>>>>> 9c965e6 (init)


class DefectImageInline(admin.TabularInline):
    model = DefectImage
    extra = 1
    readonly_fields = ('uploaded_at',)


<<<<<<< HEAD
@admin.register(Problem)
class DefectAdmin(admin.ModelAdmin):
    list_display = ('defect_type', 'status', 'responsible')
    list_filter = ('status', 'department', 'defect_type')
    search_fields = ('description', 'responsible')
    inlines = [DefectImageInline]


@admin.register(DefectRecord)
class RepairRecordAdmin(admin.ModelAdmin):
    list_display = (
        'model', 'order', 'defect', 'defect_date',
        'repair_date', 'ok', 'repair_time_minutes',
    )
    list_filter = ('model', 'ok', 'inoff', 'shift', 'operation')
    search_fields = ('order', 'number', 'defect', 'inspected_element')
    date_hierarchy = 'defect_date'
=======
@admin.register(Defect)
class DefectAdmin(admin.ModelAdmin):
    list_display = ('id', 'defect_type', 'line', 'status', 'responsible', 'first_defect_date')
    list_filter = ('status', 'department', 'defect_type')
    search_fields = ('description', 'responsible')
    inlines = [DefectImageInline]
>>>>>>> 9c965e6 (init)
