"""Representação determinística dos valores CLite, com detecção de ciclos."""

from clite.values import ArrayValue, BoolValue, ObjectValue, Undef, Value


def format_value(value: Value, active: frozenset[int] = frozenset()) -> str:
    """Expande somente o caminho atual; aliases sem ciclo são impressos por inteiro."""
    if isinstance(value, ObjectValue):
        identity = id(value)
        if identity in active:
            return f"{value.class_name}{{...}}"
        if not value.fields:
            return f"{value.class_name}{{}}"
        path = active | {identity}
        fields = ", ".join(
            f"{name}={format_value(child, path)}" for name, child in value.fields.items()
        )
        return f"{value.class_name}{{ {fields} }}"
    if isinstance(value, ArrayValue):
        return "[" + ", ".join(format_value(child, active) for child in value.elements) + "]"
    if isinstance(value, Undef):
        return "undef"
    if isinstance(value, BoolValue):
        return str(value.value).lower()
    return str(value.value)
