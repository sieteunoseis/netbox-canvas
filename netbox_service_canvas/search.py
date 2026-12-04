from netbox.search import SearchIndex

from .models import Application, Canvas, ServiceConnection, Shape


class CanvasIndex(SearchIndex):
    model = Canvas
    fields = (
        ('name', 100),
        ('description', 500),
        ('comments', 5000),
    )
    display_attrs = ('site', 'cluster', 'description')


class ServiceConnectionIndex(SearchIndex):
    model = ServiceConnection
    fields = (
        ('data_description', 300),
        ('description', 500),
        ('comments', 5000),
    )
    display_attrs = ('protocol', 'port', 'status', 'description')


class ApplicationIndex(SearchIndex):
    model = Application
    fields = (
        ('name', 100),
        ('version', 300),
        ('web_url', 300),
        ('description', 500),
        ('comments', 5000),
    )
    display_attrs = ('status', 'version', 'description')


class ShapeIndex(SearchIndex):
    model = Shape
    fields = (
        ('name', 100),
        ('web_url', 300),
        ('description', 500),
        ('compose_service', 500),
        ('comments', 5000),
    )
    display_attrs = ('icon', 'description')


indexes = [ApplicationIndex, CanvasIndex, ServiceConnectionIndex, ShapeIndex]
