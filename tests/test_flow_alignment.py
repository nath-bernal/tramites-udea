"""Pruebas que siguen el diagrama de flujo de la homologación y el mapa conceptual."""

import pytest
from django.urls import reverse

from apps.notifications.models import Notification
from apps.requests import services

pytestmark = pytest.mark.django_db


def test_rejection_is_notified_with_its_reason(submitted_request, staff):
    services.reject(submitted_request, staff["coord"], "Los contenidos no son equivalentes")
    note = Notification.objects.filter(user=submitted_request.student).first()
    assert "rechazada" in note.message
    assert "Los contenidos no son equivalentes" in note.message


def test_student_sees_rejection_reason_on_detail(client, submitted_request, staff):
    services.reject(submitted_request, staff["coord"], "Fuera de plazo")
    client.force_login(submitted_request.student)
    html = client.get(reverse("requests:detail", args=[submitted_request.pk])).content.decode()
    assert "Solicitud rechazada por Coordinación de programa" in html
    assert "Fuera de plazo" in html


def test_approval_is_registered_and_notified(submitted_request, staff, client):
    for key in ("coord", "comite", "registro"):
        services.approve(submitted_request, staff[key])
    note = Notification.objects.filter(user=submitted_request.student).first()
    assert "quedó registrada en tu historial" in note.message
    client.force_login(submitted_request.student)
    html = client.get(reverse("requests:detail", args=[submitted_request.pk])).content.decode()
    assert "Solicitud aprobada y registrada" in html


def test_review_buttons_follow_the_stage(client, submitted_request, staff):
    url = reverse("requests:detail", args=[submitted_request.pk])
    client.force_login(staff["coord"])
    assert "Aprobar y pasar a la siguiente dependencia" in client.get(url).content.decode()
    services.approve(submitted_request, staff["coord"])
    services.approve(submitted_request, staff["comite"])
    client.force_login(staff["registro"])
    assert "Aprobar y registrar" in client.get(url).content.decode()


def test_about_page_reflects_concept_map(client, homologation):
    html = client.get(reverse("about")).content.decode()
    for text in [
        "Homologación",
        "Coordinación de programa",
        "Comité de carrera",
        "Admisiones y Registro",
        "Aprobaciones manuales en cadena",
        "Emitir certificados bilingües con QR",
        "Gestión por procesos (BPM)",
        "Ley 2052 de 2020",
        "Decreto 088 de 2022",
    ]:
        assert text in html, text


def test_about_lists_departments_in_process_order(client, homologation):
    html = client.get(reverse("about")).content.decode()
    positions = [
        html.index(name)
        for name in ("Coordinación de programa", "Comité de carrera", "Admisiones y Registro")
    ]
    assert positions == sorted(positions)
