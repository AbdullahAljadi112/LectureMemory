from django import forms, template

register = template.Library()


@register.filter
def bootstrap_field(field):

    widget = field.field.widget

    if widget.is_hidden:
        return field.as_widget()

    cls = (
        "form-select"
        if isinstance(widget, forms.Select)
        else "form-check-input"
        if isinstance(widget, forms.CheckboxInput)
        else "form-control"
    )

    previous = widget.attrs.get("class", "").split()

    previous = [
        c for c in previous
        if c not in (
            "form-control",
            "form-select",
            "form-check-input"
        )
    ]

    if field.errors:
        previous.append("is-invalid")

    return field.as_widget(
        attrs={
            "class": " ".join([cls, *previous])
        }
    )