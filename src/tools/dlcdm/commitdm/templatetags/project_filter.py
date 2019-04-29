from django import template

register = template.Library()

@register.filter(name='prjfilter')
def prjfilter(value, prjname):
    return value.filter(projects__name=prjname)

@register.filter(name='prjcount')
def prjcount(value, prjname):
    return value.filter(projects__name=prjname).count()
