import os
from datetime import date

from backend.database import db
from backend.models import Appointment, MedicalHistory, Patient, Specialty, User
from backend.utils.pdf_generator import generate_medical_history_pdf


def login(client, username, password):
    return client.post(
        "/login",
        data={"username": username, "password": password},
        follow_redirects=True,
    )


def test_unauthenticated_redirects_to_login(client):
    resp = client.get("/appointments/create", follow_redirects=False)
    assert resp.status_code == 302
    assert "/login" in resp.headers["Location"]


def test_login_valid_invalid_and_inactive_users(client):
    bad = login(client, "admin_test", "wrong-password")
    assert bad.status_code == 200
    assert b"incorrectos" in bad.data

    inactive = login(client, "inactive_doc", "DocPass123!")
    assert inactive.status_code == 200
    assert b"inactiva" in inactive.data

    ok = login(client, "admin_test", "AdminPass123!")
    assert ok.status_code == 200
    assert b"Panel" in ok.data or b"Dashboard" in ok.data or b"FUNDACREDESA" in ok.data


def test_rbac_admin_routes_restricted_to_superadmin(client):
    login(client, "doc_cardio", "DocPass123!")
    resp = client.get("/admin/users", follow_redirects=False)
    assert resp.status_code in (302, 403)

    client.get("/logout", follow_redirects=True)
    login(client, "admin_test", "AdminPass123!")
    admin_resp = client.get("/admin/users")
    assert admin_resp.status_code == 200


def test_appointment_creation_and_permission_enforcement(app, client):
    # Specialty without can_create is redirected away from /appointments/create
    login(client, "doc_ped", "DocPass123!")
    denied = client.get("/appointments/create", follow_redirects=False)
    assert denied.status_code == 302

    client.get("/logout", follow_redirects=True)
    login(client, "doc_cardio", "DocPass123!")

    create_resp = client.post(
        "/appointments/create",
        data={
            "is_minor": "false",
            "cedula": "V-20123456",
            "first_name": "Maria",
            "last_name": "Perez",
            "birth_date": "1992-04-15",
            "appointment_date": "2026-12-30",
            "appointment_time": "09:30",
            "type": "Primera vez",
            "room": "Consultorio 2",
        },
        follow_redirects=True,
    )
    assert create_resp.status_code == 200

    with app.app_context():
        patient = Patient.query.filter_by(cedula="V-20123456").first()
        assert patient is not None
        appt = Appointment.query.filter_by(patient_id=patient.id).first()
        assert appt is not None
        assert appt.room == "Consultorio 2"
        appt_id = appt.id

    # Cross-specialty delete must not remove the appointment
    client.get("/logout", follow_redirects=True)
    login(client, "doc_ped", "DocPass123!")
    client.post(f"/appointments/delete/{appt_id}", follow_redirects=True)
    with app.app_context():
        assert Appointment.query.get(appt_id) is not None

    # Owner specialty with can_delete removes it
    client.get("/logout", follow_redirects=True)
    login(client, "doc_cardio", "DocPass123!")
    client.post(f"/appointments/delete/{appt_id}", follow_redirects=True)
    with app.app_context():
        assert Appointment.query.get(appt_id) is None


def test_medical_history_creation_and_pdf_generation(app, client, tmp_path):
    with app.app_context():
        patient = Patient(
            cedula="V-18555444",
            first_name="Jose",
            last_name="Martinez",
            birth_date=date(1988, 8, 20),
            gender="M",
        )
        db.session.add(patient)
        db.session.commit()
        patient_id = patient.id

    login(client, "doc_cardio", "DocPass123!")
    resp = client.post(
        f"/historias/create/{patient_id}",
        data={
            "relacion_laboral": "Titular",
            "estado_civil": "Soltero",
            "ocupacion": "Ingeniero",
            "nacionalidad": "Venezolana",
            "tipo_sangre": "O+",
            "motivo_consulta": "Control anual",
            "enfermedad_actual": "Paciente asintomatico",
            "diagnostico": "Sano",
            "tratamiento": "Control en 12 meses",
            "ef_TA": "120/80",
            "ef_FC": "72",
        },
        follow_redirects=True,
    )
    assert resp.status_code == 200

    with app.app_context():
        history = MedicalHistory.query.filter_by(patient_id=patient_id).first()
        assert history is not None
        assert history.diagnostico == "Sano"
        assert history.examen_fisico.get("TA") == "120/80"

        pdf_file = tmp_path / "historia_test.pdf"
        generate_medical_history_pdf(history, str(pdf_file))
        pdf_bytes = pdf_file.read_bytes()
        assert pdf_bytes.startswith(b"%PDF-")
        assert len(pdf_bytes) > 1000
        history_id = history.id

    pdf_resp = client.get(f"/historias/pdf/{history_id}")
    assert pdf_resp.status_code == 200
    assert pdf_resp.data.startswith(b"%PDF-")
    pdf_resp.close()

    generated_pdf = os.path.join(
        app.static_folder, "pdfs", f"historia_V-18555444_{history_id}.pdf"
    )
    if os.path.exists(generated_pdf):
        os.remove(generated_pdf)
