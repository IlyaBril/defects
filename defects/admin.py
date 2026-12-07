from django.contrib import admin
from .models import DefectRecord, Problem, DefectImage


class DefectImageInline(admin.TabularInline):
    model = DefectImage
    extra = 1
    readonly_fields = ('uploaded_at',)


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
