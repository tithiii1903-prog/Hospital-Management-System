import csv
import io
from datetime import date, timedelta
from celery import shared_task
from flask_mail import Message

from database import db
from model import Appointment, Doctor, Patient, Treatment



@shared_task(name='tasks.send_daily_reminders')
def send_daily_reminders():
    from extensions import mail
    today = date.today()

    appointments = Appointment.query.filter_by(
        appointment_date   = today,
        appointment_status = 'Booked'
    ).all()

    sent = 0
    for appt in appointments:
        patient_email = appt.patient.user.email
        doctor_name   = appt.doctor.full_name
        appt_time     = appt.appointment_time

        msg = Message(
            subject    = 'HMS – Appointment Reminder for Today',
            recipients = [patient_email],
            body       = (
                f"Dear {appt.patient.fullName},\n\n"
                f"This is a reminder that you have an appointment today "
                f"({today.strftime('%d %B %Y')}) at {appt_time} "
                f"with Dr. {doctor_name}.\n\n"
                f"Please visit the hospital on time.\n\n"
                f"Hospital Management System"
            )
        )
        try:
            mail.send(msg)
            sent += 1
        except Exception as e:
            print(f"[REMINDER] Failed to send to {patient_email}: {e}")

    print(f"[REMINDER] Daily reminders sent: {sent}/{len(appointments)}")
    return {'sent': sent, 'total': len(appointments)}


 
@shared_task(name='tasks.send_monthly_reports')
def send_monthly_reports():
    from extensions import mail

    today      = date.today()
    
    first_day  = date(today.year, today.month - 1 if today.month > 1 else 12,  1)
    if today.month == 1:
        first_day = date(today.year - 1, 12, 1)
    else:
        first_day = date(today.year, today.month - 1, 1)
    last_day = today.replace(day=1) - timedelta(days=1)

    doctors = Doctor.query.all()
    sent = 0

    for doctor in doctors:
        if not doctor.user.active:
            continue

        appointments = Appointment.query.filter(
            Appointment.doctor_id        == doctor.id,
            Appointment.appointment_date >= first_day,
            Appointment.appointment_date <= last_day,
        ).order_by(Appointment.appointment_date).all()

        total    = len(appointments)
        completed = sum(1 for a in appointments if a.appointment_status == 'Completed')
        cancelled = sum(1 for a in appointments if a.appointment_status == 'Cancelled')

        rows = ''
        for appt in appointments:
            treatment = appt.treatment
            rows += f"""
            <tr>
                <td>{appt.appointment_date}</td>
                <td>{appt.appointment_time}</td>
                <td>{appt.patient.fullName}</td>
                <td>{appt.appointment_status}</td>
                <td>{treatment.diagnosis if treatment else '—'}</td>
                <td>{treatment.prescription if treatment else '—'}</td>
                <td>{treatment.treatment_notes if treatment else '—'}</td>
                <td>{treatment.next_visit_suggested if (treatment and treatment.next_visit_suggested) else '—'}</td>
            </tr>"""

        html_body = f"""
        <html><body>
        <h2>Monthly Activity Report — Dr. {doctor.full_name}</h2>
        <p><strong>Period:</strong> {first_day} to {last_day}</p>
        <p><strong>Specialization:</strong> {doctor.specialization}</p>
        <hr>
        <h3>Summary</h3>
        <ul>
            <li>Total Appointments: <strong>{total}</strong></li>
            <li>Completed: <strong>{completed}</strong></li>
            <li>Cancelled: <strong>{cancelled}</strong></li>
        </ul>
        <h3>Appointment Details</h3>
        <table border="1" cellpadding="6" cellspacing="0" style="border-collapse:collapse;width:100%;">
            <thead>
                <tr style="background:#f2f2f2;">
                    <th>Date</th><th>Time</th><th>Patient</th>
                    <th>Status</th><th>Diagnosis</th>
                    <th>Prescription</th><th>Notes</th>
                    <th>Next Visit</th>
                </tr>
            </thead>
            <tbody>{rows}</tbody>
        </table>
        <br><p style="color:gray;font-size:12px;">
            This is an automated monthly report from Hospital Management System.
        </p>
        </body></html>
        """

        msg = Message(
            subject    = f'HMS – Monthly Report for {first_day.strftime("%B %Y")}',
            recipients = [doctor.user.email],
            html       = html_body,
        )
        try:
            mail.send(msg)
            sent += 1
        except Exception as e:
            print(f"[MONTHLY] Failed for Dr. {doctor.full_name}: {e}")

    print(f"[MONTHLY] Reports sent: {sent}/{len(doctors)}")
    return {'sent': sent}



def build_patient_csv(patient_id):
    patient = Patient.query.get(patient_id)
    if not patient:
        return None, None

    appointments = Appointment.query.filter_by(
        patient_id=patient_id
    ).order_by(Appointment.appointment_date.desc()).all()

    output = io.StringIO()
    writer = csv.writer(output)

    writer.writerow([
        'Patient ID',
        'Patient Name',
        'Appointment ID',
        'Date',
        'Time',
        'Status',
        'Consulting Doctor',
        'Specialization',
        'Diagnosis',
        'Treatment/Prescription',
        'Treatment Notes',
        'Next Visit Suggested',
    ])

    for appt in appointments:
        treatment = appt.treatment
        writer.writerow([
            patient.id,
            patient.fullName,
            appt.id,
            str(appt.appointment_date),
            appt.appointment_time,
            appt.appointment_status,
            appt.doctor.full_name,
            appt.doctor.specialization,
            treatment.diagnosis            if treatment else '',
            treatment.prescription         if treatment else '',
            treatment.treatment_notes      if treatment else '',
            str(treatment.next_visit_suggested) if (treatment and treatment.next_visit_suggested) else '—',
        ])

    csv_content = output.getvalue()
    output.close()
    return patient, csv_content


@shared_task(name='tasks.export_patient_csv')
def export_patient_csv(patient_id):
    from extensions import mail

    patient, csv_content = build_patient_csv(patient_id)
    if not patient:
        print(f"[CSV] Patient {patient_id} not found")
        return {'error': 'Patient not found'}

    msg = Message(
        subject    = 'HMS – Your Treatment History Export',
        recipients = [patient.user.email],
        body       = (
            f"Dear {patient.fullName},\n\n"
            f"Please find your complete treatment history attached as a CSV file.\n\n"
            f"Hospital Management System"
        )
    )
    msg.attach(
        filename    = f'treatment_history_{patient_id}.csv',
        content_type= 'text/csv',
        data        = csv_content,
    )

    try:
        mail.send(msg)
        print(f"[CSV] Export sent to {patient.user.email}")
        return {'status': 'sent', 'email': patient.user.email}
    except Exception as e:
        print(f"[CSV] Failed to send email: {e}")
        return {'error': f'Failed to connect to email server (SMTP blocked or offline). Detailed error: {str(e)}'}