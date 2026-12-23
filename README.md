# Sistema de Gestión de Citas Médicas e Historias Clínicas — FUNDACREDESA

[![CI](https://github.com/XorDu/citasmedicas_fundacredesa/actions/workflows/ci.yml/badge.svg)](https://github.com/XorDu/citasmedicas_fundacredesa/actions/workflows/ci.yml)

Aplicación web full-stack desarrollada en **Python (Flask)** para la administración integral de pacientes, agenda médica por especialidad, historias clínicas electrónicas y exportación automatizada a PDF.

---

## ¿Qué hace este sistema?

Digitaliza la atención ambulatoria y el registro clínico de la fundación en un solo entorno web con control de acceso por roles:

1. **Gestión de Pacientes**  
   Registro de fichas clínicas con búsqueda en tiempo real por cédula, nombre o apellido, incluyendo soporte para pacientes menores de edad vinculados a un representante legal.
2. **Agenda Global por Especialidad**  
   Calendario centralizado con código de colores por especialidad médica para programar, reprogramar y hacer seguimiento a las consultas.
3. **Historias Clínicas Electrónicas y Exportación a PDF**  
   Formularios clínicos estructurados (anamnesis, antecedentes, hábitos y examen físico por sistemas) con generación instantánea de reportes PDF listos para impresión y firma mediante ReportLab.
4. **Control de Acceso y Roles (RBAC)**  
   - **Superadmin**: Gestión completa de usuarios, especialidades, permisos granulares y restablecimiento de contraseñas.
   - **Médico / Especialista**: Acceso restringido únicamente a su agenda y a las historias clínicas de sus pacientes.

---

## Stack Tecnológico

| Capa | Tecnologías |
| :--- | :--- |
| **Backend** | Python 3, Flask, SQLAlchemy, Werkzeug Security |
| **Base de Datos** | SQLite (configurable vía `DATABASE_URL` para PostgreSQL/MySQL) |
| **Frontend** | Jinja2, HTML5, CSS3, Bootstrap 5, Vanilla JavaScript |
| **Reportes** | ReportLab (generación dinámica de historias clínicas en PDF) |

---

## Estructura del Proyecto

```text
.
├── backend/
│   ├── app.py                  # Factory de aplicación Flask y registro de blueprints
│   ├── config.py               # Configuración por entorno (Development / Production)
│   ├── database.py             # Inicialización de SQLAlchemy
│   ├── middleware/             # Decoradores de autenticación y validación de permisos
│   ├── models/                 # Modelos ORM (User, Patient, Appointment, MedicalHistory, Specialty, Permission)
│   ├── routes/                 # Blueprints (auth, dashboard, patients, appointments, calendar, historias, admin)
│   └── utils/pdf_generator.py  # Motor de generación de historias clínicas en PDF
├── frontend/
│   ├── static/                 # CSS, JS e imágenes
│   └── templates/              # Vistas Jinja2 por módulo
├── init_db.py                  # Creación de tablas y carga inicial
├── seed.py                     # Datos iniciales de demostración
├── run.py                      # Punto de entrada del servidor
└── requirements.txt            # Dependencias Python
```

---

## Instalación y Ejecución Local

### Linux / macOS
```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt

python init_db.py
python run.py
```

### Windows
```bat
python init_db.py
start.bat
```

Abrir en el navegador: `http://127.0.0.1:5000`

### Variables de Entorno (Producción)

| Variable | Descripción |
| :--- | :--- |
| `SECRET_KEY` | Clave secreta de sesión Flask (obligatoria en producción) |
| `DATABASE_URL` | URI de conexión SQLAlchemy (por defecto SQLite local) |

### Credenciales de Demostración (Seed)
- **Administrador**: `admin` / `admin123`
- **Médico de prueba**: generado en `seed.py` con clave inicial `user123` (cambiar en primer inicio).

---

## Pruebas Automatizadas

La suite en `tests/` utiliza `pytest` sobre una base de datos SQLite temporal y aislada para validar autenticación, RBAC por especialidad, agenda de citas, historias clínicas y generación de PDF con ReportLab:

```bash
pip install -r requirements.txt pytest
python -m compileall -q backend run.py
pytest -v
```

---

## Despliegue con Docker y Nginx

El repositorio incluye `Dockerfile`, `docker-compose.yml` y `deploy/nginx.conf` para ejecutar la aplicación detrás de Gunicorn y Nginx:

```bash
SECRET_KEY="clave-segura-produccion" docker compose up -d --build
```

Nginx escucha en el puerto `80`, sirve archivos estáticos directamente desde `/static/` y reenvía el tráfico dinámico al servicio Flask/Gunicorn.
