import json
from django.db.models import Q

# Ключ — имя поля в URL, значение — имя поля в модели
FILTER_FIELDS = {
    'problem_numb': 'problem_numb',
    'model_name': 'model_name',
    'department': 'department',
    'description': 'description',
    'counter_measures': 'counter_measures',
    'cm_apply_date': 'cm_apply_date',
    'status': 'status',
    'responsible': 'responsible',
}


def _build_q_for_field(field, value):
    if field == 'status':
        normalized = value.lower()
        if 'закрыт' in normalized or normalized == 'closed':
            return Q(status='closed')
        if 'открыт' in normalized or normalized == 'open':
            return Q(status='open')
        return Q(status__icontains=value)

    if field == 'cm_apply_date':
        return Q(cm_apply_date__startswith=value)

    model_field = FILTER_FIELDS[field]
    return Q(**{f'{model_field}__icontains': value})


def parse_filters(request):
    """
    Универсальный парсер ?filter=<json>.
    Возвращает (Q-объект, dict активных фильтров).
    """
    q = Q()
    active = {}

    raw_filter = request.GET.get('filter')
    if raw_filter:
        try:
            data = json.loads(raw_filter)
        except (json.JSONDecodeError, TypeError):
            return q, active

        if isinstance(data, dict):
            for key, value in data.items():
                if key not in FILTER_FIELDS:
                    continue
                if value is None or str(value).strip() == '':
                    continue
                cleaned = str(value).strip()
                q &= _build_q_for_field(key, cleaned)
                active[key] = cleaned

    # Обратная совместимость: отдельные GET-параметры
    for key in FILTER_FIELDS:
        val = request.GET.get(key, '').strip()
        if val and key not in active:
            q &= _build_q_for_field(key, val)
            active[key] = val

    return q, active
