import os
from app import app
from database import db
from user_datastores import user_datastore
from flask_security import hash_password
from model import Role, User

with app.app_context():
    db.drop_all()
    print("Dropped all tables.")
    db.create_all()
    print("Tables created.")
    
 
    r_admin = user_datastore.find_or_create_role(name='admin', description='Administrator')
    r_doctor = user_datastore.find_or_create_role(name='doctor', description='Doctor')
    r_patient = user_datastore.find_or_create_role(name='patient', description='Patient')
    db.session.commit()
    print("Roles created.")
    
    # Create admin
    if not user_datastore.find_user(email='admin@123'):
        user_datastore.create_user(
            email='admin@123', 
            password='admin', 
            roles=[r_admin]
        )
        db.session.commit()
        print("Admin user created.")
    else:
        print("Admin user already exists.")

print("Database reset complete.")
