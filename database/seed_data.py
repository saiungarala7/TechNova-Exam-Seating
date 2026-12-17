from datetime import date, time
from werkzeug.security import generate_password_hash
from app import app
from models import db, Admin, Student, Examination, ExaminationHall, ExamEligibleStudent

with app.app_context():
    db.create_all()
    if not Admin.query.filter_by(username='admin').first():
        db.session.add(Admin(username='admin',email='admin@technova.local',password_hash=generate_password_hash('TechNova@123')))
    if Student.query.count()==0:
        sample=[
          ('TN2026001','Aarav Sharma','Computer Science','3rd Year','A','aarav@example.edu'),('TN2026002','Diya Reddy','Electronics','3rd Year','A','diya@example.edu'),('TN2026003','Ishaan Kumar','Computer Science','2nd Year','B','ishaan@example.edu'),('TN2026004','Meera Nair','Mechanical','3rd Year','A','meera@example.edu'),('TN2026005','Arjun Patel','Civil','2nd Year','B','arjun@example.edu'),('TN2026006','Ananya Das','Electronics','3rd Year','A','ananya@example.edu'),('TN2026007','Rohan Verma','Computer Science','4th Year','A','rohan@example.edu'),('TN2026008','Kavya Rao','Information Technology','2nd Year','A','kavya@example.edu'),('TN2026009','Vikram Singh','Computer Science','3rd Year','B','vikram@example.edu'),('TN2026010','Sara Khan','Information Technology','3rd Year','A','sara@example.edu'),('TN2026011','Nikhil Joshi','Mechanical','2nd Year','A','nikhil@example.edu'),('TN2026012','Pooja Iyer','Civil','4th Year','B','pooja@example.edu'),('TN2026013','Rahul Das','Electronics','2nd Year','A','rahul@example.edu'),('TN2026014','Aditi Rao','Computer Science','4th Year','B','aditi@example.edu'),('TN2026015','Kiran Kumar','Information Technology','3rd Year','A','kiran@example.edu')]
        for x in sample:db.session.add(Student(student_id=x[0],full_name=x[1],department=x[2],academic_year=x[3],section=x[4],email=x[5]))
    if Examination.query.count()==0:
        for x in [('EX-2601','Data Structures & Algorithms','Data Structures','2026-12-20','09:30','12:30','Computer Science','Semester'),('EX-2602','Database Management Systems','DBMS','2026-12-22','09:30','12:30','All Departments','Semester'),('EX-2603','Computer Networks','Computer Networks','2026-12-24','14:00','17:00','Computer Science','Internal')]:
            db.session.add(Examination(exam_id=x[0],examination_name=x[1],subject=x[2],examination_date=date.fromisoformat(x[3]),start_time=time.fromisoformat(x[4]),end_time=time.fromisoformat(x[5]),department=x[6],examination_type=x[7]))
    if ExaminationHall.query.count()==0:
        for x in [('H-101','Main Block - Hall A','Main Block','Ground Floor',40,5,8),('H-102','Main Block - Hall B','Main Block','First Floor',32,4,8),('H-201','Technology Block - Lab 1','Technology Block','Second Floor',24,3,8)]:
            db.session.add(ExaminationHall(hall_id=x[0],hall_name=x[1],building_name=x[2],floor=x[3],capacity=x[4],total_rows=x[5],total_columns=x[6]))
    db.session.commit()
    # All current students are eligible for the first two demo examinations.
    for exam_id in ['EX-2601','EX-2602','EX-2603']:
        for s in Student.query.all():
            if not ExamEligibleStudent.query.filter_by(exam_id=exam_id,student_id=s.student_id).first(): db.session.add(ExamEligibleStudent(exam_id=exam_id,student_id=s.student_id))
    db.session.commit()
    print('Database initialized. Demo admin: admin / TechNova@123')
