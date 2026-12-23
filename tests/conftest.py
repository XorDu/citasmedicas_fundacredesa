import os
import tempfile
import pytest
from werkzeug.security import generate_password_hash

from backend.app import create_app
from backend.database import db
from backend.models import User, Specialty, Permission, Patient


@pytest.fixture()
def app():
    db_fd, db_path = tempfile.mkstemp(suffix=".db")
    application = create_app("development")
    application.config.update(
        TESTING=True,
        WTF_CSRF_ENABLED=False,
        SQLALCHEMY_DATABASE_URI=f"sqlite:///{db_path}",
    )

    with application.app_context():
        db.drop_all()
        db.create_all()

        cardio = Specialty(name="Cardiologia", color_hex="#e74c3c")
        pediatria = Specialty(name="Pediatria", color_hex="#3498db")
        db.session.add_all([cardio, pediatria])
        db.session.flush()

        perm_cardio = Permission(
            specialty_id=cardio.id,
            can_create=True,
            can_edit=True,
            can_delete=True,
        )
        perm_ped = Permission(
            specialty_id=pediatria.id,
            can_create=False,
            can_edit=False,
            can_delete=False,
        )
        db.session.add_all([perm_cardio, perm_ped])

        admin_user = User(
            username="admin_test",
            password_hash=generate_password_hash("AdminPass123!"),
            role="superadmin",
            full_name="Administrador Test",
            active=True,
        )
        doctor_cardio = User(
            username="doc_cardio",
            password_hash=generate_password_hash("DocPass123!"),
            role="specialty",
            specialty_id=cardio.id,
            full_name="Dra. Elena Gomez",
            active=True,
        )
        doctor_ped = User(
            username="doc_ped",
            password_hash=generate_password_hash("DocPass123!"),
            role="specialty",
            specialty_id=pediatria.id,
            full_name="Dr. Carlos Ruiz",
            active=True,
        )
        inactive_user = User(
            username="inactive_doc",
            password_hash=generate_password_hash("DocPass123!"),
            role="specialty",
            specialty_id=cardio.id,
            full_name="Usuario Inactivo",
            active=False,
        )
        db.session.add_all([admin_user, doctor_cardio, doctor_ped, inactive_user])
        db.session.commit()

    yield application

    with application.app_context():
        db.session.remove()
        db.drop_all()
    os.close(db_fd)
    if os.path.exists(db_path):
        os.unlink(db_path)


@pytest.fixture()
def client(app):
    return app.test_client()
