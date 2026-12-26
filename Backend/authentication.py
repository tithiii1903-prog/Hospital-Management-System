from flask_restful import Resource 
from flask import request, jsonify ,make_response
from flask_security import utils, auth_token_required,  roles_required, roles_accepted
from user_datastores import user_datastore
from database import db
from model import Patient


def _dashboard_for(user):
    role_names = [r.name for r in user.roles]
    if 'admin'   in role_names: return 'admin_dashboard'
    if 'doctor'  in role_names: return 'doctor_dashboard'
    if 'patient' in role_names: return 'patient_dashboard'
    return 'unknown'


class Login(Resource):
    def post(self):
        info = request.get_json()

        if not info: 
            result = {'message': 'Invalid credentials'}
            return make_response(jsonify(result), 401)


        
        email = info.get('email',None)
        password = info.get('password',None)
        if not email or not password:
            result = {'message': 'Invalid credentials'}
            return make_response(jsonify(result), 401)        
        user = user_datastore.find_user(email=email)
        if not user:
            result = {'message': 'User not found'}
            return make_response(jsonify(result), 401)
        if not utils.verify_password(password, user.password):
            result = {'message': 'Incorrect password'}
            return make_response(jsonify(result), 401)

        if not user.active:
            result = {'message': 'You are blocklisted by admin'}
            return make_response(jsonify(result), 403)

        auth_token = user.get_auth_token()
        utils.login_user(user)
        response = {
            'message': 'Login successful',
            'auth_token': auth_token,
            'user': {
                'email': user.email,
                'roles': [role.name for role in user.roles],
                'auth_token': auth_token
            },
        }
        return make_response(jsonify(response), 200)

       

class Logout(Resource):
    @auth_token_required
    @roles_accepted('admin', 'doctor', 'patient')
    def post(self):
        utils.logout_user()
        response = {'message': 'Logout successful'}
        return make_response(jsonify(response),200)


class Register(Resource):
    def post(self):
        info = request.get_json()
        if not info:
            result = {'message': 'Registration credentials missing'}
            return make_response(jsonify(result), 401)
        email = info.get('email',None)
        password = info.get('password',None)
        fullName = info.get('fullName',None)
        if not email or not password:
            result = {'message': 'Email or password missing'}
            return make_response(jsonify(result), 401)
        if not fullName:
            result = {'message': 'Name missing'}
            return make_response(jsonify(result), 401)
        user = user_datastore.find_user(email=email)
        if user:
            result = {'message': 'User already exists'}
            return make_response(jsonify(result), 400)

        user_role = user_datastore.find_role('patient')

        
        new_user = user_datastore.create_user(
            email    = email,
            password = password,
            roles    = [user_role]
        )
        db.session.flush()  

        patient = Patient(
            user_id    = new_user.id,
            fullName   = fullName,
            age        = info.get('age'),
            gender     = info.get('gender'),
            phone      = info.get('phone'),
            bloodGroup = info.get('bloodGroup'),
        )
        db.session.add(patient)
        db.session.commit()

        return make_response(jsonify({
            'message' : 'Registration successful',
            'user': {
                'id'        : new_user.id,
                'email'     : new_user.email,
                'roles'     : ['patient'],
                'dashboard' : 'patient_dashboard'
            }
        }), 201)
        