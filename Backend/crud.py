from flask_restful import Resource
from flask import request, jsonify, make_response
from flask_security import auth_token_required, roles_required, utils,current_user
from user_datastores import user_datastore
from database import db
from model import *
from datetime import datetime,date,timedelta
from extensions import cache

class Departmentapi(Resource):
    def get(self, department_id = None):
        if department_id:
            cache_key = f'department:{department_id}'
            try:
                cached = cache.get(cache_key) 
            except Exception:
                cached = None
            if cached:
                return make_response(jsonify(cached), 200)
            department = Department.query.get(department_id)
            if not department:
                return make_response(jsonify({'message': 'Department not found'}), 404)
            try:
                cache.set(cache_key, department.to_dict(), timeout=600)
            except Exception:
                pass
            return make_response(jsonify(department.to_dict()), 200)
        try:
            cached = cache.get('departments:all')        
        except Exception:
            cached = None
        if cached:
            return make_response(jsonify(cached), 200)
        departments = Department.query.all()
        try:
            cache.set('departments:all', [d.to_dict() for d in departments], timeout=600)
        except Exception:
            pass
        return make_response(jsonify([d.to_dict() for d in departments]), 200)

    @auth_token_required
    @roles_required('admin')
    def post(self):
        data = request.get_json()
        if not data:
            return make_response(jsonify({'message': 'No data entered'}), 400)

        name = data.get('name')
        description = data.get('description', '')
        if not name:
            return make_response(jsonify({'message': 'Missing name'}), 400)
        if Department.query.filter_by(name=name).first():
            return make_response(jsonify({'message': 'Department already exists'}), 400)
        department = Department(name=name, description=description)
        db.session.add(department)
        db.session.commit()
        cache.delete('departments:all')
        return make_response(jsonify({'message': 'Department created', 'data': {'id': department.id, 'name': department.name, 'description': department.description}}), 201)

    @auth_token_required
    @roles_required('admin')
    def put(self, department_id):
        department = Department.query.get(department_id)
        if not department:
            return make_response(jsonify({'message': 'Department not found'}), 404)
        data = request.get_json()
        if not data:
            return make_response(jsonify({'message': 'No data entered'}), 400)
        name = data.get('name')
        description = data.get('description')
        if not name or not description:
            return make_response(jsonify({'message': 'Missing name or description'}), 400)
        department.name = name
        department.description = description
        db.session.commit()
        cache.delete('departments:all')
        cache.delete(f'department:{department_id}')
        return make_response(jsonify({'message': 'Department updated', 'data': {'id': department.id, 'name': department.name, 'description': department.description}}), 200)

    @auth_token_required
    @roles_required('admin')
    def delete(self, department_id):
        department = Department.query.get(department_id)
        if not department:
            return make_response(jsonify({'message': 'Department not found'}), 404)
        db.session.delete(department)
        db.session.commit()
        cache.delete('departments:all')
        cache.delete(f'department:{department_id}')
        return make_response(jsonify({'message': 'Department deleted'}), 200)
    

class Doctorapi(Resource):

    @auth_token_required
    @roles_required('admin')
    def get(self, doctor_id=None):
        if doctor_id:
            doctor = Doctor.query.get(doctor_id)
            if not doctor:
                return make_response(jsonify({'message': 'Doctor not found'}), 404)
            return make_response(jsonify(doctor.to_dict()), 200)

        doctors = Doctor.query.join(User).filter(User.active == True).all()
        return make_response(jsonify([d.to_dict() for d in doctors]), 200)

    @auth_token_required
    @roles_required('admin')
    def post(self):
        data = request.get_json()
        if not data:
            return make_response(jsonify({'message': 'No data provided'}), 400)

        email          = data.get('email')
        password       = data.get('password')
        full_name      = data.get('full_name')
        specialization = data.get('specialization')

        if not email or not password or not full_name or not specialization:
            return make_response(jsonify({
                'message': 'email, password, full_name and specialization are required'
            }), 400)

        if user_datastore.find_user(email=email):
            return make_response(jsonify({'message': 'Email already registered'}), 409)

        doctor_role = user_datastore.find_role('doctor')


        new_user = user_datastore.create_user(
            email    = email,
            password = password,
            roles    = [doctor_role]
        )
        db.session.flush() 

       
        doctor = Doctor(
            user_id        = new_user.id,
            full_name      = full_name,
            specialization = specialization,
            department_id  = data.get('department_id'),
            availability   = data.get('availability'),
            phone          = data.get('phone'),
        )
        db.session.add(doctor)
        db.session.commit()
        cache.clear()

        return make_response(jsonify({
            'message': 'Doctor created successfully',
            'data'   : doctor.to_dict()
        }), 201)

    @auth_token_required
    @roles_required('admin')
    def put(self, doctor_id):
        doctor = Doctor.query.get(doctor_id)
        if not doctor:
            return make_response(jsonify({'message': 'Doctor not found'}), 404)

        data = request.get_json()
        if not data:
            return make_response(jsonify({'message': 'No data provided'}), 400)

        if data.get('full_name'):      doctor.full_name      = data['full_name']
        if data.get('specialization'): doctor.specialization = data['specialization']
        if data.get('availability'):   doctor.availability   = data['availability']
        if data.get('phone'):          doctor.phone          = data['phone']
        if data.get('department_id'):  doctor.department_id  = data['department_id']
        db.session.commit()
        cache.clear()

        return make_response(jsonify({'message': 'Doctor updated', 'data': doctor.to_dict()}), 200)
    
    @auth_token_required
    @roles_required('admin')
    def delete(self, doctor_id):
        doctor = Doctor.query.get(doctor_id)
        if not doctor:
            return make_response(jsonify({'message': 'Doctor not found'}), 404)

        doctor.user.active = False      
        db.session.commit()
        cache.clear()
        return make_response(jsonify({'message': 'Doctor deactivated'}), 200)

class AdminDashboard(Resource):

    @auth_token_required
    @roles_required('admin')
    def get(self):
        total_doctors      = Doctor.query.count()
        total_patients     = Patient.query.count()
        total_appointments = Appointment.query.count()

        return make_response(jsonify({
            'dashboard': 'admin',
            'stats': {
                'total_doctors'     : total_doctors,
                'total_patients'    : total_patients,
                'total_appointments': total_appointments,
            }
        }), 200)

class AdminSearch(Resource):
    @auth_token_required
    @roles_required('admin')
    def get(self):
        q = request.args.get('q', '').strip()
        search_type = request.args.get('type', 'all').lower()
        result = {}

        if not q:
            return make_response(jsonify({'message': 'Search query q is required'}), 400)

        if search_type in ('doctor', 'all'):
            doctors = Doctor.query.filter(
                db.or_(
                    Doctor.full_name.ilike(f'%{q}%'),
                    Doctor.specialization.ilike(f'%{q}%'),
                )
            ).all()
            result['doctors'] = [d.to_dict() for d in doctors]

        if search_type in ('patient', 'all'):
            patient_query = Patient.query.filter(
                db.or_(
                    Patient.fullName.ilike(f'%{q}%'),
                    Patient.phone.ilike(f'%{q}%'),
                )
            )
            if q.isdigit():
                patient_query = Patient.query.filter(
                    db.or_(
                        Patient.id == int(q),
                        Patient.fullName.ilike(f'%{q}%'),
                        Patient.phone.ilike(f'%{q}%'),
                    )
                )
            result['patients'] = [p.to_dict() for p in patient_query.all()]

        return make_response(jsonify(result), 200)


class PatientApi(Resource):

    @auth_token_required
    @roles_required('admin')
    def get(self, patient_id=None):
        if patient_id:
            patient = Patient.query.get(patient_id)
            if not patient:
                return make_response(jsonify({'message': 'Patient not found'}), 404)
            return make_response(jsonify(patient.to_dict()), 200)
        patients = Patient.query.join(User).filter(User.active == True).all()
        return make_response(jsonify([p.to_dict() for p in patients]), 200)

    @auth_token_required
    @roles_required('admin')
    def put(self, patient_id):
        patient = Patient.query.get(patient_id)
        if not patient:
            return make_response(jsonify({'message': 'Patient not found'}), 404)
        data = request.get_json()
        if not data:
            return make_response(jsonify({'message': 'No data provided'}), 400)
        if data.get('fullName'):   patient.fullName   = data['fullName']
        if data.get('age'):        patient.age        = data['age']
        if data.get('gender'):     patient.gender     = data['gender']
        if data.get('phone'):      patient.phone      = data['phone']
        if data.get('bloodGroup'): patient.bloodGroup = data['bloodGroup']
        db.session.commit()
        return make_response(jsonify({'message': 'Patient updated', 'data': patient.to_dict()}), 200)

    @auth_token_required
    @roles_required('admin')
    def delete(self, patient_id):
        patient = Patient.query.get(patient_id)
        if not patient:
            return make_response(jsonify({'message': 'Patient not found'}), 404)
        patient.user.active = False     
        db.session.commit()
        return make_response(jsonify({'message': 'Patient blacklisted'}), 200)


class AppointmentApi(Resource):

    @auth_token_required
    @roles_required('admin')
    def get(self, appointment_id=None):
        if appointment_id:
            appointment = Appointment.query.get(appointment_id)
            if not appointment:
                return make_response(jsonify({'message': 'Appointment not found'}), 404)
            data = appointment.to_dict()
            data['treatment'] = appointment.treatment.to_dict() if appointment.treatment else None
            data['patient_name'] = appointment.patient.fullName
            data['doctor_name']  = appointment.doctor.full_name
            return make_response(jsonify(data), 200)

        status      = request.args.get('status')
        time_filter = request.args.get('filter')     
        today       = date.today()

        query = Appointment.query
        if status:
            query = query.filter_by(appointment_status=status)
        if time_filter == 'upcoming':
            query = query.filter(Appointment.appointment_date >= today)
        elif time_filter == 'past':
            query = query.filter(Appointment.appointment_date < today)

        appointments = query.order_by(Appointment.appointment_date).all()

        result = []
        for appt in appointments:
            entry = appt.to_dict()
            entry['treatment']    = appt.treatment.to_dict() if appt.treatment else None
            entry['patient_name'] = appt.patient.fullName
            entry['doctor_name']  = appt.doctor.full_name
            result.append(entry)
        return make_response(jsonify(result), 200)

    @auth_token_required
    @roles_required('admin')
    def put(self, appointment_id):
        appointment = Appointment.query.get(appointment_id)
        if not appointment:
            return make_response(jsonify({'message': 'Appointment not found'}), 404)
        data = request.get_json()
        if not data:
            return make_response(jsonify({'message': 'No data provided'}), 400)

        new_status = data.get('appointment_status')
        allowed    = ('Booked', 'Completed', 'Cancelled')
        if new_status and new_status not in allowed:
            return make_response(jsonify({'message': f'Status must be one of {allowed}'}), 400)
        if new_status:
            appointment.appointment_status = new_status

        db.session.commit()
        return make_response(jsonify({'message': 'Appointment updated', 'data': appointment.to_dict()}), 200)


def _get_my_doctor():
    return Doctor.query.filter_by(user_id=current_user.id).first()


class DoctorDashboard(Resource):

    @auth_token_required
    @roles_required('doctor')
    def get(self):
        doctor = _get_my_doctor()
        if not doctor:
            return make_response(jsonify({'message': 'Doctor profile not found'}), 404)

        today= date.today()
        week_end = today + timedelta(days=7)

        today_appointments = Appointment.query.filter(
            Appointment.doctor_id == doctor.id,
            Appointment.appointment_date == today,
            Appointment.appointment_status == 'Booked'
        ).all()
        week_appointments = Appointment.query.filter(
            Appointment.doctor_id == doctor.id,
            Appointment.appointment_date >= today,
            Appointment.appointment_date <= week_end,
            Appointment.appointment_status == 'Booked'
        ).order_by(Appointment.appointment_date, Appointment.appointment_time).all()

        def appt_with_patient(a):
            d = a.to_dict()
            d['patient_name'] = a.patient.fullName
            return d

        return make_response(jsonify({
            'dashboard' : 'doctor',
            'doctor' : doctor.to_dict(),
            'today_appointments': [appt_with_patient(a) for a in today_appointments],
            'week_appointments' : [appt_with_patient(a) for a in week_appointments],
        }), 200)

class DoctorPatients(Resource):

    @auth_token_required
    @roles_required('doctor')
    def get(self):
        doctor = _get_my_doctor()
        if not doctor:
            return make_response(jsonify({'message': 'Doctor profile not found'}), 404)

        appointments = Appointment.query.filter_by(doctor_id=doctor.id).all()

        seen = set()
        patients = []
        for appointment in appointments:
            if appointment.patient_id not in seen:
                seen.add(appointment.patient_id)
                patients.append(appointment.patient.to_dict())

        return make_response(jsonify({'patients': patients}), 200)


class DoctorAppointments(Resource):

    @auth_token_required
    @roles_required('doctor')
    def get(self, appointment_id=None):
        doctor = _get_my_doctor()
        if not doctor:
            return make_response(jsonify({'message': 'Doctor profile not found'}), 404)

        if appointment_id:
            appointment = Appointment.query.filter_by(
                id=appointment_id, doctor_id=doctor.id
            ).first()
            if not appointment:
                return make_response(jsonify({'message': 'Appointment not found'}), 404)
            return make_response(jsonify(appointment.to_dict()), 200)

        today      = date.today()
        week_end   = today + timedelta(days=7)
        time_filter = request.args.get('filter', 'all')

        query = Appointment.query.filter_by(doctor_id=doctor.id)

        if time_filter == 'today':
            query = query.filter(Appointment.appointment_date == today)
        elif time_filter == 'week':
            query = query.filter(
                Appointment.appointment_date >= today,
                Appointment.appointment_date <= week_end
            )
        elif time_filter == 'past':
            query = query.filter(Appointment.appointment_date < today)

        appointments = query.order_by(
            Appointment.appointment_date, Appointment.appointment_time
        ).all()

        result = []
        for a in appointments:
            d = a.to_dict()
            d['patient_name'] = a.patient.fullName
            result.append(d)
        return make_response(jsonify(result), 200)

    @auth_token_required
    @roles_required('doctor')
    def put(self, appointment_id):
        doctor = _get_my_doctor()
        if not doctor:
            return make_response(jsonify({'message': 'Doctor profile not found'}), 404)

        appointment = Appointment.query.filter_by(
            id=appointment_id, doctor_id=doctor.id
        ).first()
        if not appointment:
            return make_response(jsonify({'message': 'Appointment not found'}), 404)

        data = request.get_json()
        if not data:
            return make_response(jsonify({'message': 'No data provided'}), 400)

        new_status = data.get('appointment_status')
        allowed = ('Completed', 'Cancelled')
        if new_status and new_status not in allowed:
            return make_response(jsonify({'message': f'Doctor can only set status to {allowed}'}), 400)
        if new_status:
            appointment.appointment_status = new_status

        db.session.commit()
        return make_response(jsonify({'message': 'Appointment updated', 'data': appointment.to_dict()}), 200)


class DoctorTreatment(Resource):

    @auth_token_required
    @roles_required('doctor')
    def get(self, appointment_id):
        doctor = _get_my_doctor()
        if not doctor:
            return make_response(jsonify({'message': 'Doctor profile not found'}), 404)

        appointment = Appointment.query.filter_by(
            id=appointment_id, doctor_id=doctor.id
        ).first()
        if not appointment:
            return make_response(jsonify({'message': 'Appointment not found'}), 404)

        if not appointment.treatment:
            return make_response(jsonify({'message': 'No treatment recorded yet'}), 404)

        return make_response(jsonify(appointment.treatment.to_dict()), 200)

    @auth_token_required
    @roles_required('doctor')
    def post(self):
        doctor = _get_my_doctor()
        if not doctor:
            return make_response(jsonify({'message': 'Doctor profile not found'}), 404)

        data = request.get_json()
        if not data:
            return make_response(jsonify({'message': 'No data provided'}), 400)

        appointment_id       = data.get('appointment_id')
        diagnosis            = data.get('diagnosis')
        prescription         = data.get('prescription')
        treatment_notes      = data.get('treatment_notes')
        next_visit_suggested = data.get('next_visit_suggested')

        if not appointment_id or not diagnosis or not prescription or not treatment_notes:
            return make_response(jsonify({
                'message': 'appointment_id, diagnosis, prescription and treatment_notes are required'
            }), 400)

        appointment = Appointment.query.filter_by(
            id=appointment_id, doctor_id=doctor.id
        ).first()
        if not appointment:
            return make_response(jsonify({'message': 'Appointment not found'}), 404)

        if appointment.appointment_status != 'Completed':
            return make_response(jsonify({
                'message': 'Mark appointment as Completed before adding treatment'
            }), 400)

        if appointment.treatment:
            return make_response(jsonify({
                'message': 'Treatment already exists. Use PUT to update it'
            }), 409)

        next_visit_obj = None
        if next_visit_suggested:
            try:
                next_visit_obj = date.fromisoformat(next_visit_suggested)
            except ValueError:
                return make_response(jsonify({'message': 'Invalid date format for next visit. Use YYYY-MM-DD'}), 400)

        treatment = Treatment(
            appointment_id       = appointment_id,
            diagnosis            = diagnosis,
            prescription         = prescription,
            treatment_notes      = treatment_notes,
            next_visit_suggested = next_visit_obj
        )
        db.session.add(treatment)
        db.session.commit()

        return make_response(jsonify({
            'message': 'Treatment recorded',
            'data'   : treatment.to_dict()
        }), 201)

    @auth_token_required
    @roles_required('doctor')
    def put(self, appointment_id):
        doctor = _get_my_doctor()
        if not doctor:
            return make_response(jsonify({'message': 'Doctor profile not found'}), 404)

        appointment = Appointment.query.filter_by(
            id=appointment_id, doctor_id=doctor.id
        ).first()
        if not appointment:
            return make_response(jsonify({'message': 'Appointment not found'}), 404)

        if not appointment.treatment:
            return make_response(jsonify({'message': 'No treatment found. Use POST to create it'}), 404)

        data = request.get_json()
        if not data:
            return make_response(jsonify({'message': 'No data provided'}), 400)

        if data.get('diagnosis'):       appointment.treatment.diagnosis       = data['diagnosis']
        if data.get('prescription'):    appointment.treatment.prescription    = data['prescription']
        if data.get('treatment_notes'): appointment.treatment.treatment_notes = data['treatment_notes']
        if 'next_visit_suggested' in data:
            val = data['next_visit_suggested']
            if val:
                try:
                    appointment.treatment.next_visit_suggested = date.fromisoformat(val)
                except ValueError:
                    return make_response(jsonify({'message': 'Invalid date format. Use YYYY-MM-DD'}), 400)
            else:
                appointment.treatment.next_visit_suggested = None

        db.session.commit()
        return make_response(jsonify({
            'message': 'Treatment updated',
            'data'   : appointment.treatment.to_dict()
        }), 200)

class DoctorAvailability(Resource):

    @auth_token_required
    @roles_required('doctor')
    def get(self):
        doctor = _get_my_doctor()
        if not doctor:
            return make_response(jsonify({'message': 'Doctor profile not found'}), 404)

        today   = date.today()
        next_7  = [(today + timedelta(days=i)).isoformat() for i in range(7)]

        return make_response(jsonify({
            'availability': doctor.availability,
            'next_7_days' : next_7,
        }), 200)

    @auth_token_required
    @roles_required('doctor')
    def put(self):
        doctor = _get_my_doctor()
        if not doctor:
            return make_response(jsonify({'message': 'Doctor profile not found'}), 404)

        data = request.get_json()
        if not data:
            return make_response(jsonify({'message': 'No data provided'}), 400)

        availability = data.get('availability')
        if not availability:
            return make_response(jsonify({'message': 'availability field is required'}), 400)

        doctor.availability = availability
        db.session.commit()

        return make_response(jsonify({
            'message'     : 'Availability updated',
            'availability': doctor.availability
        }), 200)

class DoctorPatientHistory(Resource):

    @auth_token_required
    @roles_required('doctor')
    def get(self, patient_id):
        doctor = _get_my_doctor()
        if not doctor:
            return make_response(jsonify({'message': 'Doctor profile not found'}), 404)

        has_appointment = Appointment.query.filter_by(
            doctor_id=doctor.id, patient_id=patient_id
        ).first()
        if not has_appointment:
            return make_response(jsonify({
                'message': 'This patient has no appointments with you'
            }), 403)

        patient = Patient.query.get(patient_id)
        if not patient:
            return make_response(jsonify({'message': 'Patient not found'}), 404)

        all_appointments = Appointment.query.filter_by(
            patient_id=patient_id
        ).order_by(Appointment.appointment_date.desc()).all()

        history = []
        for appointment in all_appointments:
            entry = appointment.to_dict()
            entry['treatment'] = appointment.treatment.to_dict() if appointment.treatment else None
            history.append(entry)

        return make_response(jsonify({
            'patient': patient.to_dict(),
            'history': history,
        }), 200)



def _get_my_patient():
    return Patient.query.filter_by(user_id=current_user.id).first()

class PatientProfile(Resource):

    @auth_token_required
    @roles_required('patient')
    def get(self):
        patient = _get_my_patient()
        if not patient:
            return make_response(jsonify({'message': 'Patient profile not found'}), 404)
        return make_response(jsonify(patient.to_dict()), 200)

    @auth_token_required
    @roles_required('patient')
    def put(self):
        patient = _get_my_patient()
        if not patient:
            return make_response(jsonify({'message': 'Patient profile not found'}), 404)

        data = request.get_json()
        if not data:
            return make_response(jsonify({'message': 'No data provided'}), 400)

        if data.get('fullName'):   patient.fullName   = data['fullName']
        if data.get('age'):        patient.age        = data['age']
        if data.get('gender'):     patient.gender     = data['gender']
        if data.get('phone'):      patient.phone      = data['phone']
        if data.get('bloodGroup'): patient.bloodGroup = data['bloodGroup']

        db.session.commit()
        return make_response(jsonify({
            'message': 'Profile updated',
            'data'   : patient.to_dict()
        }), 200)

class PatientDoctorSearch(Resource):

    @auth_token_required
    @roles_required('patient')
    def get(self, doctor_id=None):

        if doctor_id:
            cache_key = f'doctor:patient_view:{doctor_id}'
            cached = cache.get(cache_key)
            if cached:
                return make_response(jsonify(cached), 200)

            doctor = Doctor.query.get(doctor_id)
            if not doctor or not doctor.user.active:
                return make_response(jsonify({'message': 'Doctor not found'}), 404)

            cache.set(cache_key, doctor.to_dict(), timeout=300)
            return make_response(jsonify(doctor.to_dict()), 200)

        q = request.args.get('q', '').strip()
        cache_key = f'patient:doctor:search:{q.lower()}'
        cached = cache.get(cache_key)

        if cached:
            return make_response(jsonify(cached), 200)

        query = Doctor.query.join(User).filter(User.active == True)

        if q:
            query = query.filter(
                db.or_(
                    Doctor.full_name.ilike(f'%{q}%'),
                    Doctor.specialization.ilike(f'%{q}%'),
                )
            )

        doctors = query.all()
        cache.set(cache_key, [d.to_dict() for d in doctors], timeout=300)
        return make_response(jsonify([d.to_dict() for d in doctors]), 200)



class PatientAppointments(Resource):

    @auth_token_required
    @roles_required('patient')
    def get(self, appointment_id=None):
        patient = _get_my_patient()
        if not patient:
            return make_response(jsonify({'message': 'Patient profile not found'}), 404)

        today = date.today()

        if appointment_id:
            appt = Appointment.query.filter_by(
                id=appointment_id, patient_id=patient.id
            ).first()
            if not appt:
                return make_response(jsonify({'message': 'Appointment not found'}), 404)
            return make_response(jsonify(appt.to_dict()), 200)


        upcoming = Appointment.query.filter(
            Appointment.patient_id         == patient.id,
            Appointment.appointment_date   >= today,
            Appointment.appointment_status == 'Booked'
        ).order_by(Appointment.appointment_date, Appointment.appointment_time).all()

        result = []
        for a in upcoming:
            d = a.to_dict()
            d['doctor_name'] = a.doctor.full_name
            d['specialization'] = a.doctor.specialization
            result.append(d)
        return make_response(jsonify(result), 200)

    @auth_token_required
    @roles_required('patient')
    def post(self):
        patient = _get_my_patient()
        if not patient:
            return make_response(jsonify({'message': 'Patient profile not found'}), 404)

        data = request.get_json()
        if not data:
            return make_response(jsonify({'message': 'No data provided'}), 400)

        doctor_id        = data.get('doctor_id')
        appointment_date = data.get('appointment_date')   
        appointment_time = data.get('appointment_time')   

        if not doctor_id or not appointment_date or not appointment_time:
            return make_response(jsonify({
                'message': 'doctor_id, appointment_date and appointment_time are required'
            }), 400)

        doctor = Doctor.query.get(doctor_id)
        if not doctor or not doctor.user.active:
            return make_response(jsonify({'message': 'Doctor not found or inactive'}), 404)
        try:
            appt_date = date.fromisoformat(appointment_date)
        except ValueError:
            return make_response(jsonify({'message': 'Invalid date format. Use YYYY-MM-DD'}), 400)

        if appt_date < date.today():
            return make_response(jsonify({'message': 'Cannot book an appointment in the past'}), 400)

        conflict = Appointment.query.filter_by(
            doctor_id          = doctor_id,
            appointment_date   = appt_date,
            appointment_time   = appointment_time,
            appointment_status = 'Booked'
        ).first()
        if conflict:
            return make_response(jsonify({
                'message': 'This time slot is already booked. Please choose another time'
            }), 409)

        new_appt = Appointment(
            patient_id         = patient.id,
            doctor_id          = doctor_id,
            appointment_date   = appt_date,
            appointment_time   = appointment_time,
            appointment_status = 'Booked'
        )
        db.session.add(new_appt)
        db.session.commit()

        return make_response(jsonify({
            'message': 'Appointment booked successfully',
            'data'   : new_appt.to_dict()
        }), 201)

    @auth_token_required
    @roles_required('patient')
    def put(self, appointment_id):
        patient = _get_my_patient()
        if not patient:
            return make_response(jsonify({'message': 'Patient profile not found'}), 404)

        appt = Appointment.query.filter_by(
            id=appointment_id, patient_id=patient.id
        ).first()
        if not appt:
            return make_response(jsonify({'message': 'Appointment not found'}), 404)

        if appt.appointment_status != 'Booked':
            return make_response(jsonify({
                'message': 'Only Booked appointments can be rescheduled'
            }), 400)

        data = request.get_json()
        if not data:
            return make_response(jsonify({'message': 'No data provided'}), 400)

        new_date = data.get('appointment_date')
        new_time = data.get('appointment_time')

        if not new_date and not new_time:
            return make_response(jsonify({
                'message': 'Provide appointment_date or appointment_time to reschedule'
            }), 400)

        if new_date:
            try:
                new_date_obj = date.fromisoformat(new_date)
            except ValueError:
                return make_response(jsonify({'message': 'Invalid date format. Use YYYY-MM-DD'}), 400)

            if new_date_obj < date.today():
                return make_response(jsonify({'message': 'Cannot reschedule to a past date'}), 400)
            appt.appointment_date = new_date_obj

        if new_time:
            appt.appointment_time = new_time

        conflict = Appointment.query.filter(
            Appointment.doctor_id          == appt.doctor_id,
            Appointment.appointment_date   == appt.appointment_date,
            Appointment.appointment_time   == appt.appointment_time,
            Appointment.appointment_status == 'Booked',
            Appointment.id                 != appointment_id      # exclude self
        ).first()
        if conflict:
            return make_response(jsonify({
                'message': 'This time slot is already booked. Please choose another time'
            }), 409)

        db.session.commit()
        return make_response(jsonify({
            'message': 'Appointment rescheduled',
            'data'   : appt.to_dict()
        }), 200)

    @auth_token_required
    @roles_required('patient')
    def delete(self, appointment_id):
        patient = _get_my_patient()
        if not patient:
            return make_response(jsonify({'message': 'Patient profile not found'}), 404)

        appt = Appointment.query.filter_by(
            id=appointment_id, patient_id=patient.id
        ).first()
        if not appt:
            return make_response(jsonify({'message': 'Appointment not found'}), 404)

        if appt.appointment_status != 'Booked':
            return make_response(jsonify({
                'message': f'Cannot cancel an appointment with status: {appt.appointment_status}'
            }), 400)

        appt.appointment_status = 'Cancelled'
        db.session.commit()
        return make_response(jsonify({'message': 'Appointment cancelled'}), 200)


class PatientHistory(Resource):

    @auth_token_required
    @roles_required('patient')
    def get(self):
        patient = _get_my_patient()
        if not patient:
            return make_response(jsonify({'message': 'Patient profile not found'}), 404)

        today = date.today()

        past_appointments = Appointment.query.filter(
            Appointment.patient_id == patient.id,
            db.or_(
                Appointment.appointment_date < today,
                Appointment.appointment_status.in_(['Completed', 'Cancelled'])
            )
        ).order_by(Appointment.appointment_date.desc()).all()

        history = []
        for appt in past_appointments:
            entry = appt.to_dict()

            entry['doctor_name'] = appt.doctor.full_name
            entry['specialization'] = appt.doctor.specialization

            entry['treatment'] = appt.treatment.to_dict() if appt.treatment else None

            history.append(entry)

        return make_response(jsonify({'history': history}), 200)


class PatientExportCSV(Resource):

    @auth_token_required
    @roles_required('patient')
    def post(self):
        patient = _get_my_patient()
        if not patient:
            return make_response(jsonify({'message': 'Patient profile not found'}), 404)

        try:
            from tasks import build_patient_csv, export_patient_csv
            found, csv_content = build_patient_csv(patient.id)
            if not found:
                return make_response(jsonify({'message': 'Patient not found'}), 404)
            try:
                export_patient_csv.delay(patient.id)
            except Exception as celery_err:
                print(f"[CSV] Background email enqueue skipped: {celery_err}")
            return make_response(jsonify({
                'message'  : 'Treatment history CSV exported.',
                'filename' : f'treatment_history_{patient.id}.csv',
                'csv'      : csv_content,
            }), 200)
        except Exception as e:
            return make_response(jsonify({
                'message' : f'Export failed: {str(e)}',
            }), 500)


class PatientDashboardApi(Resource):

    @auth_token_required
    @roles_required('patient')
    def get(self):
        patient = _get_my_patient()
        if not patient:
            return make_response(jsonify({'message': 'Patient profile not found'}), 404)

        # All departments
        departments = Department.query.all()

        # Doctors available in the next 7 days (active only)
        doctors = Doctor.query.join(User).filter(User.active == True).all()

        today = date.today()
        next_7 = [(today + timedelta(days=i)).isoformat() for i in range(7)]

        doctors_data = []
        for doc in doctors:
            d = doc.to_dict()
            d['department_name'] = doc.department.name if doc.department else None
            doctors_data.append(d)

        # Upcoming appointments count
        upcoming_count = Appointment.query.filter(
            Appointment.patient_id == patient.id,
            Appointment.appointment_date >= today,
            Appointment.appointment_status == 'Booked'
        ).count()

        return make_response(jsonify({
            'patient': patient.to_dict(),
            'departments': [d.to_dict() for d in departments],
            'doctors': doctors_data,
            'next_7_days': next_7,
            'upcoming_appointments': upcoming_count,
        }), 200)