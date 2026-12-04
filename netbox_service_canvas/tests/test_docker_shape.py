"""
Shapes bound to a Docker Compose service (netbox-docker-plugin): live container counts and status, "runs on" the
host's Device/VM, filters (host, project) and permissions. Skipped when netbox-docker-plugin is not installed.
"""

import unittest

from dcim.models import Device, DeviceRole, DeviceType, Manufacturer, Site
from django.apps import apps
from django.core.exceptions import ValidationError as DjangoValidationError
from django.urls import reverse
from rest_framework import status
from utilities.testing import APITestCase

from .. import graph
from ..models import Canvas, CanvasNode, Shape

NAMESPACE = "plugins-api:netbox_service_canvas"
DOCKER = apps.is_installed("netbox_docker_plugin")


@unittest.skipUnless(DOCKER, "netbox-docker-plugin is not installed")
class DockerShapeTest(APITestCase):

    @classmethod
    def setUpTestData(cls):
        Host = apps.get_model("netbox_docker_plugin", "Host")
        Registry = apps.get_model("netbox_docker_plugin", "Registry")
        Image = apps.get_model("netbox_docker_plugin", "Image")
        Container = apps.get_model("netbox_docker_plugin", "Container")
        Label = apps.get_model("netbox_docker_plugin", "Label")
        Port = apps.get_model("netbox_docker_plugin", "Port")

        site = Site.objects.create(name="Site 1", slug="site-1")
        manufacturer = Manufacturer.objects.create(name="Acme", slug="acme")
        device_type = DeviceType.objects.create(manufacturer=manufacturer, model="Server", slug="server")
        role = DeviceRole.objects.create(name="Server", slug="server")
        cls.app1 = Device.objects.create(name="app1", site=site, device_type=device_type, role=role)

        def container(host, name, state, service, project="stack"):
            registry, _ = Registry.objects.get_or_create(
                host=host, name="dockerhub", defaults={"serveraddress": "https://registry.hub.docker.com/v2/"}
            )
            image, _ = Image.objects.get_or_create(host=host, registry=registry, name="worker", version="1")
            c = Container.objects.create(host=host, image=image, name=name, state=state, operation="none")
            Label.objects.create(container=c, key="com.docker.compose.service", value=service)
            Label.objects.create(container=c, key="com.docker.compose.project", value=project)
            return c

        app1 = Host.objects.create(name="app1", endpoint="http://app1.example.com:1880")
        app2 = Host.objects.create(name="app2", endpoint="http://app2.example.com:1880")
        container(app1, "stack-worker-1", "running", "worker")
        container(app1, "stack-worker-2", "running", "worker")
        container(app1, "stack-worker-3", "exited", "worker")
        container(app1, "stack-server-1", "running", "server")
        container(app2, "other-worker-1", "running", "worker", project="other")
        proxy = container(app1, "proxy-1", "running", "proxy")
        Port.objects.create(container=proxy, type="tcp", private_port=443, public_port=443)
        api = container(app1, "api-1", "exited", "api")
        Port.objects.create(container=api, type="tcp", private_port=8000, public_port=8001)
        # another container publishing 8000 on the same host: the service name decides (API -> api-1)
        other = container(app1, "portainer", "running", "portainer")
        Port.objects.create(container=other, type="tcp", private_port=8000, public_port=8000)
        # same name words, same port: the container publishing it wins over one only listening on it inside
        db = container(app1, "mongodb-mongodb-1", "running", "mongodb")
        Port.objects.create(container=db, type="tcp", private_port=27017, public_port=27017)
        db2 = container(app1, "graylog-mongodb-1", "running", "mongodb", project="graylog")
        Port.objects.create(container=db2, type="tcp", private_port=27017, public_port=27018)

        from ipam.models import Service
        from django.contrib.contenttypes.models import ContentType
        device_ct = ContentType.objects.get_for_model(Device)

        def service(name, port):
            s = Service(name=name, parent_object_type=device_ct, parent_object_id=cls.app1.pk)
            if hasattr(s, "port_mappings"):
                s.port_mappings = [f"tcp/{port}"]
            else:
                s.protocol, s.ports = "tcp", [port]
            s.save()
            return s

        cls.https = service("Proxy", 443)  # published port
        cls.api = service("API", 8000)  # internal port, published as 8001
        cls.ssh = service("SSH", 22)  # no container
        cls.mongo = service("MongoDB", 27017)

        cls.on_app1 = Shape.objects.create(name="Workers app1", docker_host="app1", compose_service="worker")
        cls.everywhere = Shape.objects.create(name="All workers", compose_service="worker")
        cls.project = Shape.objects.create(name="Other workers", compose_project="other", compose_service="worker")
        cls.plain = Shape.objects.create(name="Internet")

    def grant(self, docker=True):
        perms = [
            "netbox_service_canvas.view_canvas",
            "netbox_service_canvas.view_shape",
            "netbox_service_canvas.view_serviceconnection",
            "dcim.view_device",
        ]
        if docker:
            perms.append("netbox_docker_plugin.view_container")
        self.add_permissions(*perms)

    def graph_of(self, *objects):
        canvas = Canvas.objects.create(name=f"Canvas {Canvas.objects.count() + 1}")
        for i, obj in enumerate(objects):
            CanvasNode.objects.create(canvas=canvas, object=obj, x=i * 300, y=0)
        url = reverse(f"{NAMESPACE}-api:canvas-graph", kwargs={"pk": canvas.pk})
        response = self.client.get(url, **self.header)
        self.assertHttpStatus(response, status.HTTP_200_OK)
        return response.data

    @staticmethod
    def key(obj):
        return f"{graph.SHAPE}:{obj.pk}"

    def test_bound_to_one_host(self):
        self.grant()
        data = self.graph_of(self.on_app1, self.app1)
        desc = data["objects"][self.key(self.on_app1)]
        docker = desc["docker"]
        self.assertEqual((docker["total"], docker["running"]), (3, 2))
        self.assertEqual([c["name"] for c in docker["containers"]],
                         ["stack-worker-1", "stack-worker-2", "stack-worker-3"])
        self.assertEqual((desc["status"]["label"], desc["status"]["color"]), ("Running 2/3", "orange"))
        self.assertEqual(desc["subtitle"], "worker ×3 · app1")
        device_key = f"dcim.device:{self.app1.pk}"
        self.assertEqual(desc["host_key"], device_key)
        self.assertIn(
            {"id": f"runs_on:{self.key(self.on_app1)}", "source": self.key(self.on_app1), "target": device_key},
            data["edges"]["runs_on"],
        )

    def test_any_host_and_project(self):
        self.grant()
        data = self.graph_of(self.everywhere, self.project)
        everywhere = data["objects"][self.key(self.everywhere)]
        self.assertEqual((everywhere["docker"]["total"], everywhere["docker"]["hosts"]), (4, ["app1", "app2"]))
        self.assertIsNone(everywhere["host_key"])  # spread over two hosts: no single "runs on"
        project = data["objects"][self.key(self.project)]
        self.assertEqual((project["docker"]["total"], project["status"]["color"]), (1, "green"))
        self.assertEqual(project["docker"]["hosts"], ["app2"])

    def test_unbound_shape_unchanged(self):
        self.grant()
        desc = self.graph_of(self.plain)["objects"][self.key(self.plain)]
        self.assertNotIn("docker", desc)
        self.assertIsNone(desc["status"])

    def test_containers_need_view_permission(self):
        self.grant(docker=False)
        desc = self.graph_of(self.on_app1)["objects"][self.key(self.on_app1)]
        self.assertEqual((desc["docker"]["total"], desc["status"]["label"]), (0, "No containers"))

    def test_service_runs_as_container(self):
        self.grant()
        self.add_permissions("ipam.view_service")
        data = self.graph_of(self.https, self.api, self.ssh)["objects"]
        https = data[f"ipam.service:{self.https.pk}"]
        self.assertEqual([c["name"] for c in https["docker"]["containers"]], ["proxy-1"])
        self.assertEqual(https["status"]["label"], "Running 1/1")
        api = data[f"ipam.service:{self.api.pk}"]
        self.assertEqual(([c["name"] for c in api["docker"]["containers"]], api["status"]["color"]), (["api-1"], "red"))
        self.assertNotIn("docker", data[f"ipam.service:{self.ssh.pk}"])
        mongo = self.graph_of(self.mongo)["objects"][f"ipam.service:{self.mongo.pk}"]
        self.assertEqual([c["name"] for c in mongo["docker"]["containers"]], ["mongodb-mongodb-1"])

    def test_binding_needs_service(self):
        Shape(name="ok", docker_host="app1", compose_service="worker").full_clean()
        with self.assertRaises(DjangoValidationError):
            Shape(name="bad", docker_host="app1").full_clean()
