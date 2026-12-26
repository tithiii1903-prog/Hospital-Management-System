from flask import Flask, jsonify, send_from_directory
from flask_security import Security, auth_token_required, roles_required,utils
from flask_restful import Api

from database import db
from config import Config
from user_datastores import user_datastore
from routes.celery_config import make_celery
from extensions import cache, mail



def create_app():
    app = Flask(__name__)
    app.config.from_object(Config)
    db.init_app(app)
    import os
    import re
    from flask_cors import CORS

    allowed_origins = [
        "http://localhost:5173",
        "http://localhost:5174",
        "http://127.0.0.1:5173",
        "http://127.0.0.1:5174",
        re.compile(r"^https://.*\.vercel\.app$"),
    ]
    frontend_url = os.environ.get("FRONTEND_URL")
    if frontend_url:
        allowed_origins.append(frontend_url.rstrip("/"))

    CORS(app, resources={r"/api/*": {"origins": allowed_origins}}, supports_credentials=True)
    security = Security(app, user_datastore)
    mail.init_app(app)
    cache.init_app(app)

    api = Api(app, prefix='/api')
    with app.app_context():
        db.create_all()

        admin = user_datastore.find_or_create_role(name='admin', description='Admin')
        doctor = user_datastore.find_or_create_role(name='doctor', description='Doctor')
        patient = user_datastore.find_or_create_role(name='patient', description='Patient')
        
        if not user_datastore.find_user(email='admin@123'):
            user_datastore.create_user(
                email='admin@123', 
                password='admin', 
                roles=[admin])


        db.session.commit()
     
    return app, api


 
    
app, api = create_app()

try:
    celery = make_celery(app)
    print(f"[INFO] Celery initialized with broker: {celery.conf.broker_url}")
except Exception as e:
    print(f"[ERROR] Celery initialization failed: {e}")
    celery = None

import os
@app.route('/ui/')
@app.route('/ui/<path:path>')
def serve_ui(path='index.html'):
    frontend_dir = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', 'Frontend'))
    if os.path.isdir(os.path.join(frontend_dir, path)):
        path = os.path.join(path, 'index.html')
    return send_from_directory(frontend_dir, path)

@app.route('/api/dashboard/admin')
@auth_token_required
@roles_required('admin')
def admin_dashboard():
    return jsonify({
        'dashboard' : 'admin',
        'message'   : 'Welcome Admin',
        'links'     : {
            'manage_doctors'      : '/api/doctor',
            'manage_departments'  : '/api/department',
            'manage_appointments' : '/api/appointment',
        }
    }), 200


@app.route('/api/dashboard/doctor')
@auth_token_required
@roles_required('doctor')
def doctor_dashboard():
    return jsonify({
        'dashboard' : 'doctor',
        'message'   : 'Welcome Doctor',
        'links'     : {
            'my_appointments' : '/api/appointment',
            'my_treatments'   : '/api/treatment',
        }
    }), 200


@app.route('/api/dashboard/patient')
@auth_token_required
@roles_required('patient')
def patient_dashboard():
    return jsonify({
        'dashboard' : 'patient',
        'message'   : 'Welcome Patient',
        'links'     : {
            'book_appointment' : '/api/appointment',
            'my_appointments'  : '/api/appointment',
            'my_treatments'    : '/api/treatment',
        }
    }), 200






from authentication import Login, Logout, Register
api.add_resource(Login, '/login')
api.add_resource(Logout, '/logout')
api.add_resource(Register, '/register')

from crud import Departmentapi, Doctorapi, AdminDashboard, AdminSearch, PatientApi, AppointmentApi, DoctorAvailability, DoctorPatientHistory, DoctorTreatment,DoctorDashboard, DoctorPatients, DoctorAppointments,PatientProfile, PatientDoctorSearch,PatientAppointments, PatientHistory,PatientExportCSV, PatientDashboardApi
api.add_resource(Departmentapi, '/department', '/department/<int:department_id>')
api.add_resource(Doctorapi, '/doctor', '/doctor/<int:doctor_id>')
api.add_resource(PatientApi, '/patient', '/patient/<int:patient_id>')
api.add_resource(AppointmentApi, '/appointment', '/appointment/<int:appointment_id>')
api.add_resource(AdminDashboard, '/admin/dashboard')
api.add_resource(AdminSearch, '/admin/search')
api.add_resource(DoctorAvailability, '/doctor/availability')
api.add_resource(DoctorPatientHistory, '/doctor/patient/<int:patient_id>/history')
api.add_resource(DoctorTreatment, '/doctor/treatment', '/doctor/treatment/<int:appointment_id>')
api.add_resource(DoctorDashboard, '/doctor/dashboard')
api.add_resource(DoctorPatients, '/doctor/patients')
api.add_resource(DoctorAppointments, '/doctor/appointments', '/doctor/appointments/<int:appointment_id>')
api.add_resource(PatientProfile, '/patient/profile')
api.add_resource(PatientDoctorSearch, '/patient/doctors','/patient/doctors/<int:doctor_id>')
api.add_resource(PatientAppointments, '/patient/appointments', '/patient/appointments/<int:appointment_id>')
api.add_resource(PatientHistory, '/patient/history')
api.add_resource(PatientExportCSV, '/patient/export/csv')
api.add_resource(PatientDashboardApi, '/patient/dashboard')




if __name__ == "__main__":
    app.run(debug=True) 


