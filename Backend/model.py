from database import db
from flask_security import RoleMixin, UserMixin


class Role(db.Model, RoleMixin):
    __tablename__ = 'role'
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(80), unique=True, nullable=False)
    description = db.Column(db.String(255))

class User(db.Model, UserMixin):
    __tablename__ = 'user'
    id = db.Column(db.Integer, primary_key=True)
    email = db.Column(db.String(120), unique=True, nullable=False)
    password = db.Column(db.String(255), nullable=False)
    active = db.Column(db.Boolean, default=True)

    fs_uniquifier = db.Column(db.String(255), unique=True, nullable=False)
    fs_token_uniquifier = db.Column(db.String(255), unique=True, nullable=False)
    roles = db.relationship('Role', secondary='user_roles',backref=db.backref('users', lazy='dynamic'))

class UserRoles(db.Model):
    __tablename__ = 'user_roles'
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'))
    role_id = db.Column(db.Integer, db.ForeignKey('role.id'))

class Doctor(db.Model):      
    __tablename__ = 'doctor'                    
    id = db.Column(db.Integer, primary_key=True)
    full_name = db.Column(db.String(80), nullable=False)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    department_id = db.Column(db.Integer, db.ForeignKey('department.id'))
    specialization = db.Column(db.String(120), nullable=False)
    availability = db.Column(db.String(255))     
    phone = db.Column(db.String(20))
    user = db.relationship('User', backref=db.backref('doctor_profile', uselist=False))
    appointments = db.relationship('Appointment', cascade="all, delete-orphan", backref='doctor', lazy=True)

    def to_dict(self):
        return {'id': self.id, 'name': self.full_name, 'email': self.user.email,'specialization': self.specialization, 'availability': self.availability, 'phone': self.phone,'department_id': self.department_id}

class Patient(db.Model):  
    __tablename__ = 'patient'                        
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    fullName = db.Column(db.String(120), nullable=False)
    age = db.Column(db.Integer)
    gender = db.Column(db.String(20))
    phone = db.Column(db.String(20))
    bloodGroup = db.Column(db.String(10))
    user = db.relationship('User', backref=db.backref('patient_profile', uselist=False))
    appointments = db.relationship('Appointment', cascade="all, delete-orphan", backref='patient', lazy=True)

    def to_dict(self):
        return {'id': self.id, 'name': self.fullName, 'email': self.user.email,'age': self.age, 'gender': self.gender, 'phone': self.phone,'bloodGroup': self.bloodGroup}

class Department(db.Model):
    __tablename__ = 'department'
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(80), unique=True, nullable=False)
    description = db.Column(db.String(255))  
    doctors = db.relationship('Doctor', cascade="all, delete-orphan", backref='department', lazy=True)      

    def to_dict(self):
        return {'id': self.id, 'name': self.name, 'description': self.description}

class Appointment(db.Model):
    __tablename__ = 'appointment'
    id = db.Column(db.Integer, primary_key=True)
    patient_id = db.Column(db.Integer, db.ForeignKey('patient.id'), nullable=False)
    doctor_id = db.Column(db.Integer, db.ForeignKey('doctor.id'), nullable=False)
    appointment_date = db.Column(db.Date, nullable=False)
    appointment_time = db.Column(db.String(80), nullable=False)
    appointment_status = db.Column(db.String(80), default='Booked', nullable=False)
    treatment = db.relationship('Treatment', cascade="all, delete-orphan", backref='appointment',uselist=False)

    def to_dict(self):
        return {
            'id': self.id,
            'patient_id': self.patient_id,
            'doctor_id': self.doctor_id,
            'appointment_date': str(self.appointment_date),
            'appointment_time': self.appointment_time,
            'appointment_status': self.appointment_status
        }

class Treatment(db.Model):
    __tablename__ = 'treatment'
    id = db.Column(db.Integer, primary_key=True)
    appointment_id = db.Column(db.Integer, db.ForeignKey('appointment.id'), nullable=False)
    diagnosis = db.Column(db.String(255), nullable=False)
    prescription = db.Column(db.String(255), nullable=False)
    treatment_notes = db.Column(db.String(255), nullable=False)
    next_visit_suggested = db.Column(db.Date)
    

    def to_dict(self):
        return {
            'id': self.id,
            'appointment_id': self.appointment_id,
            'diagnosis': self.diagnosis,
            'prescription': self.prescription,
            'treatment_notes': self.treatment_notes,
            'next_visit_suggested': str(self.next_visit_suggested) if self.next_visit_suggested else None
        }