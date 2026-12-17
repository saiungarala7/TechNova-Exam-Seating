from flask_sqlalchemy import SQLAlchemy
from datetime import datetime

db = SQLAlchemy()

class Admin(db.Model):
    __tablename__ = 'admins'
    admin_id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(80), unique=True, nullable=False)
    email = db.Column(db.String(160), unique=True, nullable=False)
    password_hash = db.Column(db.String(255), nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

class Student(db.Model):
    __tablename__ = 'students'
    student_id = db.Column(db.String(40), primary_key=True)  # frontend roll number
    full_name = db.Column(db.String(160), nullable=False)
    department = db.Column(db.String(100), nullable=False)
    academic_year = db.Column(db.String(30), default='')
    section = db.Column(db.String(20), default='')
    email = db.Column(db.String(160), default='')
    phone_number = db.Column(db.String(30), default='')
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

class Examination(db.Model):
    __tablename__ = 'examinations'
    exam_id = db.Column(db.String(40), primary_key=True)
    examination_name = db.Column(db.String(200), nullable=False)
    subject = db.Column(db.String(160), nullable=False)
    examination_date = db.Column(db.Date, nullable=False)
    start_time = db.Column(db.Time, nullable=False)
    end_time = db.Column(db.Time, nullable=False)
    department = db.Column(db.String(100), default='All Departments')
    examination_type = db.Column(db.String(50), default='Semester')
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

class ExaminationHall(db.Model):
    __tablename__ = 'examination_halls'
    hall_id = db.Column(db.String(40), primary_key=True)
    hall_name = db.Column(db.String(160), nullable=False)
    building_name = db.Column(db.String(120), nullable=False)
    floor = db.Column(db.String(80), default='')
    capacity = db.Column(db.Integer, nullable=False)
    total_rows = db.Column(db.Integer, nullable=False)
    total_columns = db.Column(db.Integer, nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

class ExamEligibleStudent(db.Model):
    __tablename__ = 'exam_eligible_students'
    eligibility_id = db.Column(db.Integer, primary_key=True)
    exam_id = db.Column(db.String(40), db.ForeignKey('examinations.exam_id', ondelete='CASCADE'), nullable=False)
    student_id = db.Column(db.String(40), db.ForeignKey('students.student_id', ondelete='CASCADE'), nullable=False)
    __table_args__ = (db.UniqueConstraint('exam_id','student_id',name='uq_exam_eligible_student'),)

class SeatAllocation(db.Model):
    __tablename__ = 'seat_allocations'
    allocation_id = db.Column(db.Integer, primary_key=True)
    exam_id = db.Column(db.String(40), db.ForeignKey('examinations.exam_id', ondelete='CASCADE'), nullable=False, index=True)
    student_id = db.Column(db.String(40), db.ForeignKey('students.student_id', ondelete='RESTRICT'), nullable=False)
    hall_id = db.Column(db.String(40), db.ForeignKey('examination_halls.hall_id', ondelete='RESTRICT'), nullable=False)
    seat_number = db.Column(db.Integer, nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    __table_args__ = (db.UniqueConstraint('exam_id','student_id',name='uq_exam_student'), db.UniqueConstraint('exam_id','hall_id','seat_number',name='uq_exam_hall_seat'))

class ActivityLog(db.Model):
    __tablename__ = 'activity_logs'
    log_id = db.Column(db.Integer, primary_key=True)
    action = db.Column(db.String(120), nullable=False)
    details = db.Column(db.Text, default='')
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
