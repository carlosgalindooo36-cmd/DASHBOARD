# app.py
# app.py
from flask import Flask, jsonify, render_template
from typing import Dict, Any
import gspread
from google.oauth2.service_account import Credentials
import os
import time
import json

# --- Constantes y Caché ---
SHEET_NAME = "Copia de Dashboard Data"  # Nombre de la hoja de cálculo de Google
SHEET_DATA_CACHE = {'data': None, 'timestamp': 0}
CACHE_DURATION_SECONDS = 300 # 5 minutos

def get_gsheet_data():
    """
    Se conecta a Google Sheets y extrae los datos de las pestañas.
    Devuelve un diccionario con los datos procesados.
    """
    current_time = time.time()
    if SHEET_DATA_CACHE['data'] and (current_time - SHEET_DATA_CACHE['timestamp'] < CACHE_DURATION_SECONDS):
        print("Datos obtenidos desde el caché.")
        return SHEET_DATA_CACHE['data']
    
    try:
        scopes = ["https://www.googleapis.com/auth/spreadsheets", "https://www.googleapis.com/auth/drive"]
        
        # Intentar cargar credenciales desde Variable de Entorno (Para Producción/Nube)
        if os.environ.get('GOOGLE_CREDENTIALS'):
            creds_dict = json.loads(os.environ.get('GOOGLE_CREDENTIALS'))
            creds = Credentials.from_service_account_info(creds_dict, scopes=scopes)
        else:
            # Fallback: Cargar desde archivo local (Para Desarrollo)
            creds_path = os.path.join(os.path.dirname(__file__), 'credentials.json')
            creds = Credentials.from_service_account_file(creds_path, scopes=scopes)
            
        client = gspread.authorize(creds)

        # Abre la hoja de cálculo por su nombre
        sheet = client.open(SHEET_NAME)

        # Extrae los datos de las pestañas
        activity_worksheet = sheet.worksheet("ActividadesSemanales")
        colors_worksheet = sheet.worksheet("ColoresActividades")
        projects_worksheet = sheet.worksheet("Proyectos")
        tasks_worksheet = sheet.worksheet("Tareas")
        notes_worksheet = sheet.worksheet("Notas") # <-- NUEVO: Lee la pestaña de notas

        # Convierte los datos a un formato de diccionario fácil de usar
        activity_records = activity_worksheet.get_all_records()
        color_records = colors_worksheet.get_all_records()
        project_records = projects_worksheet.get_all_records()
        task_records = tasks_worksheet.get_all_records()
        notes_records = notes_worksheet.get_all_records() # <-- NUEVO: Obtiene los registros de notas

        # Procesa los datos para que sean más fáciles de usar
        day_labels = activity_worksheet.row_values(1)[1:] # ['Lunes', 'Martes', ...]
        activity_colors = {row['Actividad']: row['Color'] for row in color_records}
        
        processed_data = {
            "activities": activity_records, 
            "colors": activity_colors, 
            "days": day_labels,
            "projects": project_records,
            "tasks": task_records,
            "notes": notes_records  # <-- Añade las notas a los datos procesados
        }
        
        # Actualizar el caché
        SHEET_DATA_CACHE['data'] = processed_data
        SHEET_DATA_CACHE['timestamp'] = time.time()
        print("Datos obtenidos de Google Sheets y caché actualizado.")
        return processed_data

    except gspread.exceptions.SpreadsheetNotFound:
        print(f"Error: No se encontró la hoja de cálculo '{SHEET_NAME}'. Asegúrate de que el nombre es correcto y que la has compartido con el email de servicio.")
        return None
    except Exception as e:
        print(f"Ocurrió un error al conectar con Google Sheets: {e}")
        return None

# --- Datos para el Tablero de Redes Sociales ---
SOCIAL_FEED_DATA = [
    {'id': 'tw1', 'platform': 'Twitter', 'author': '@EmpresaGenial', 'content': '¡Lanzamos nuestra nueva actualización! Más rápida, más segura y con nuevas funcionalidades. #Lanzamiento #Tech', 'timestamp': 'Hace 15 minutos', 'likes': 58, 'comments': 12, 'shares': 23, 'author_avatar': 'https://via.placeholder.com/48/B0E0E6/000000?text=EG'},
    {'id': 'fb1', 'platform': 'Facebook', 'author': 'Empresa Genial Inc.', 'content': 'Estamos emocionados de compartir un vistazo detrás de cámaras de nuestro equipo trabajando en el próximo gran proyecto. ¡La colaboración es la clave del éxito!', 'timestamp': 'Hace 2 horas', 'likes': 120, 'comments': 25, 'shares': 10, 'author_avatar': 'https://via.placeholder.com/48/B0E0E6/000000?text=EG'},
    {'id': 'tw2', 'platform': 'Twitter', 'author': '@UsuarioFeliz', 'content': 'Acabo de probar la nueva función de @EmpresaGenial y es increíble. ¡Me ahorra muchísimo tiempo!', 'timestamp': 'Hace 5 horas', 'likes': 15, 'comments': 3, 'shares': 2, 'author_avatar': 'https://via.placeholder.com/48/FFB6C1/000000?text=UF'},
    {'id': 'fb2', 'platform': 'Facebook', 'author': 'Socio Estratégico', 'content': 'Orgullosos de nuestra alianza con Empresa Genial Inc. Juntos estamos construyendo el futuro de la tecnología.', 'timestamp': 'Hace 1 día', 'likes': 88, 'comments': 9, 'shares': 7, 'author_avatar': 'https://via.placeholder.com/48/B2DFDB/000000?text=SE'},
]

# --- Datos para el Módulo de Soporte al Cliente ---
SUPPORT_TICKETS_DATA = [
    {'id': 'T001', 'subject': 'No puedo iniciar sesión', 'customer_name': 'Juan Pérez', 'status': 'Abierto', 'priority': 'Alta', 'assigned_to': 'Equipo de Soporte', 'last_update': 'Hace 5 minutos'},
    {'id': 'T002', 'subject': 'Error al exportar reporte a PDF', 'customer_name': 'María García', 'status': 'En progreso', 'priority': 'Media', 'assigned_to': 'Carlos', 'last_update': 'Hace 2 horas'},
    {'id': 'T003', 'subject': 'Consulta sobre facturación', 'customer_name': 'Luis Rodríguez', 'status': 'Abierto', 'priority': 'Baja', 'assigned_to': 'Equipo de Soporte', 'last_update': 'Hace 8 horas'},
    {'id': 'T004', 'subject': 'El sistema se congela al cargar datos', 'customer_name': 'Ana López', 'status': 'En progreso', 'priority': 'Alta', 'assigned_to': 'Ana', 'last_update': 'Hace 1 día'},
    {'id': 'T005', 'subject': 'Problema de visualización en móvil', 'customer_name': 'Pedro Martínez', 'status': 'Cerrado', 'priority': 'Media', 'assigned_to': 'Laura', 'last_update': 'Hace 3 días'},
]

# --- Datos para el Generador de Campañas de Email ---
EMAIL_TEMPLATES_DATA = [
    {
        'id': 'tpl_welcome', 'name': 'Bienvenida a Nuevos Usuarios',
        'subject': '¡Bienvenido a [Nombre de tu Empresa]!',
        'body': 'Hola [Nombre del Usuario],\n\nTe damos una calurosa bienvenida a nuestra comunidad. Estamos muy contentos de tenerte con nosotros.\n\nPara empezar, te recomendamos explorar [Enlace a una característica clave].\n\nSaludos,\nEl equipo de [Nombre de tu Empresa]'
    },
    {
        'id': 'tpl_newsletter', 'name': 'Boletín Mensual',
        'subject': 'Novedades de [Mes] en [Nombre de tu Empresa]',
        'body': 'Hola a todos,\n\nEste mes ha estado lleno de avances. Aquí te contamos lo más destacado:\n\n- [Novedad 1]\n- [Novedad 2]\n\nAdemás, no te pierdas nuestro último artículo en el blog: [Título del Artículo]([Enlace al Blog]).\n\n¡Gracias por seguir con nosotros!\nEl equipo de [Nombre de tu Empresa]'
    },
    {
        'id': 'tpl_offer', 'name': 'Oferta Especial',
        'subject': '🎁 Una oferta especial solo para ti, [Nombre del Usuario]',
        'body': 'Hola [Nombre del Usuario],\n\nComo agradecimiento por tu lealtad, queremos ofrecerte un descuento exclusivo del [Porcentaje de Descuento]% en tu próxima compra.\n\nUsa el código: [CÓDIGO_DESCUENTO]\n\nLa oferta es válida hasta el [Fecha de Expiración].\n\n¡No te la pierdas!\nEl equipo de [Nombre de tu Empresa]'
    }
]

# --- Datos para el Creador de Formularios y Encuestas ---
FORM_TEMPLATES_DATA = [
    {
        'id': 'form_satisfaction', 'name': 'Encuesta de Satisfacción del Cliente',
        'title': 'Su opinión nos importa',
        'description': 'Por favor, tómese un momento para contarnos sobre su experiencia.',
        'questions': [
            {'id': 'q1', 'label': 'En una escala del 1 al 5, ¿qué tan satisfecho está con nuestro servicio?', 'type': 'rating'},
            {'id': 'q2', 'label': '¿Qué fue lo que más le gustó?', 'type': 'text'},
            {'id': 'q3', 'label': '¿Hay algo que podamos mejorar?', 'type': 'textarea'},
        ]
    },
    {
        'id': 'form_employee_eval', 'name': 'Evaluación de Desempeño (Empleado)',
        'title': 'Evaluación de Desempeño Trimestral',
        'description': 'Reflexión sobre los logros y áreas de mejora del último trimestre.',
        'questions': [
            {'id': 'q4', 'label': '¿Cuáles considera que han sido sus mayores logros este trimestre?', 'type': 'textarea'},
            {'id': 'q5', 'label': '¿En qué áreas le gustaría recibir más formación o apoyo?', 'type': 'textarea'},
            {'id': 'q6', 'label': 'Valore su nivel de colaboración con el equipo (1-5).', 'type': 'rating'},
            {'id': 'q7', 'label': '¿Qué objetivos se propone para el próximo trimestre?', 'type': 'textarea'},
        ]
    }
]

# Inicializar la aplicación Flask
app = Flask(__name__)

# Ruta principal que renderiza la página HTML del dashboard
@app.route('/')
def home() -> str:
    """Sirve el archivo HTML principal."""
    return render_template('index.html')

# Ruta de la API que proporciona los datos para el gráfico
@app.route('/api/data')
def get_data() -> Any:
    """
    Prepara y devuelve los datos para el gráfico.
    En un caso real, aquí te conectarías a una base de datos o a otra fuente.
    """
    sheet_data = get_gsheet_data()
    if not sheet_data:
        return jsonify({"error": "No se pudieron obtener los datos de Google Sheets"}), 500

    day_labels = sheet_data['days']
    activity_colors = sheet_data['colors']
    activities = sheet_data['activities']

    datasets = []
    for record in activities:
        activity_name = record['Actividad']
        # Extraemos los valores de los días, asegurando que sean números
        daily_counts = [int(record.get(day, 0)) for day in day_labels]
        datasets.append({
            'label': activity_name,
            'data': daily_counts,
            'backgroundColor': activity_colors.get(activity_name, '#CCCCCC'),
            'borderColor': '#ffffff',
            'borderWidth': 1
        })

    chart_data: Dict[str, Any] = {
        'labels': day_labels,
        'datasets': datasets
    }
    return jsonify(chart_data)

# Ruta de la API que proporciona los datos para el gráfico de productividad
@app.route('/api/productivity_data')
def get_productivity_data() -> Any:
    """
    Prepara y devuelve los datos para el gráfico de productividad.
    Calcula el total de horas por actividad para toda la semana.
    """
    sheet_data = get_gsheet_data()
    if not sheet_data:
        return jsonify({"error": "No se pudieron obtener los datos de Google Sheets"}), 500

    day_labels = sheet_data['days']
    activity_colors = sheet_data['colors']
    activities = sheet_data['activities']

    labels = []
    data = []
    background_colors = []

    for record in activities:
        activity_name = record['Actividad']
        total = sum(int(record.get(day, 0)) for day in day_labels)
        if total > 0: # Solo incluir actividades con tiempo registrado
            labels.append(activity_name)
            data.append(total)
            background_colors.append(activity_colors.get(activity_name, '#CCCCCC'))

    chart_data: Dict[str, Any] = {
        'labels': labels,
        'datasets': [{'data': data, 'backgroundColor': background_colors}]
    }
    return jsonify(chart_data)

# Ruta de la API que proporciona los datos de organización
@app.route('/api/work_organization')
def get_work_organization_data() -> Any:
    """
    Prepara y devuelve los datos de proyectos y tareas.
    """
    sheet_data = get_gsheet_data()
    if not sheet_data:
        return jsonify({"error": "No se pudieron obtener los datos de Google Sheets"}), 500

    # Filtramos para mostrar solo proyectos no completados y tareas no hechas
    active_projects = [p for p in sheet_data['projects'] if p.get('status') != 'Completado']
    pending_tasks = [t for t in sheet_data['tasks'] if t.get('status') != 'Hecho']

    return jsonify({
        'projects': active_projects,
        'tasks': pending_tasks
    })

# Ruta de la API que proporciona los datos del feed de redes sociales
@app.route('/api/social_feed')
def get_social_feed_data() -> Any:
    """
    Prepara y devuelve los datos simulados de un feed de redes sociales.
    """
    # Ordenamos por un 'id' o 'timestamp' si fuera real. Aquí lo dejamos como está.
    return jsonify(SOCIAL_FEED_DATA)

# Ruta de la API que proporciona los datos de tickets de soporte
@app.route('/api/support_tickets')
def get_support_tickets_data() -> Any:
    """
    Prepara y devuelve los datos de tickets de soporte activos.
    """
    # Filtramos para mostrar solo tickets que no están cerrados
    active_tickets = [t for t in SUPPORT_TICKETS_DATA if t['status'] != 'Cerrado']
    return jsonify(active_tickets)

# Ruta de la API que proporciona las plantillas de correo electrónico
@app.route('/api/email_templates')
def get_email_templates_data() -> Any:
    """
    Devuelve la lista de plantillas de correo electrónico disponibles.
    """
    return jsonify(EMAIL_TEMPLATES_DATA)

# Ruta de la API que proporciona las plantillas de formularios
@app.route('/api/form_templates')
def get_form_templates_data() -> Any:
    """
    Devuelve la lista de plantillas de formularios y encuestas.
    """
    return jsonify(FORM_TEMPLATES_DATA)

# Ruta de la API que proporciona las notas adicionales
@app.route('/api/notes')
def get_notes() -> Any:
    """
    Devuelve la lista de notas desde la hoja de cálculo dedicada.
    """
    sheet_data = get_gsheet_data()
    if not sheet_data or 'notes' not in sheet_data:
        return jsonify({"error": "No se pudieron obtener los datos de las notas"}), 500
    return jsonify(sheet_data['notes'])

# Iniciar el servidor si el script se ejecuta directamente
if __name__ == '__main__':
    # El servidor de desarrollo de Flask es ideal para pruebas locales.
    # Para producción, se recomienda usar un servidor WSGI como Gunicorn o Waitress.
    # Ejemplo con Gunicorn: gunicorn --bind 0.0.0.0:8000 app:app
    app.run(host='0.0.0.0', port=5000, debug=True)
