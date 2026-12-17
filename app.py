from flask import Flask, jsonify, request, send_file, send_from_directory, session
from flask_cors import CORS
from flask_sqlalchemy import SQLAlchemy
from werkzeug.security import generate_password_hash, check_password_hash
from sqlalchemy import func, text
from datetime import datetime, date, time
from io import BytesIO
import csv, io, re, os
from config import Config
from models import db, Admin, Student, Examination, ExaminationHall, ExamEligibleStudent, SeatAllocation, ActivityLog
from backend.reports.pdf_service import build_hall_pdf, build_all_halls_pdf

app=Flask(__name__, static_folder='static', static_url_path='/static')
app.config.from_object(Config)
db.init_app(app)
CORS(app, supports_credentials=True)

@app.before_request
def require_admin_session():
    if request.path.startswith('/api/'):
        public_paths={'/api/health','/api/auth/login','/api/auth/me'}
        if request.path in public_paths or (request.path.startswith('/api/students/') and request.path.endswith('/allocation')):
            return None
        if not session.get('admin_id'):
            return jsonify(error='Administrator login required.'),401

@app.get('/')
def home(): return send_from_directory('static','index.html')

@app.get('/api/health')
def health():
    try: db.session.execute(text('SELECT 1'))
    except Exception as exc: return jsonify(status='error',database=str(exc)),503
    return jsonify(status='ok',database='connected')

def bad(message,status=400): return jsonify(error=message),status

def as_student(s): return {'id':s.student_id,'name':s.full_name,'department':s.department,'year':s.academic_year,'section':s.section,'email':s.email}
def as_exam(e): return {'id':e.exam_id,'name':e.examination_name,'subject':e.subject,'date':e.examination_date.isoformat(),'start':e.start_time.strftime('%H:%M'),'end':e.end_time.strftime('%H:%M'),'department':e.department,'type':e.examination_type}
def as_hall(h): return {'id':h.hall_id,'name':h.hall_name,'building':h.building_name,'floor':h.floor,'capacity':h.capacity,'rows':h.total_rows,'cols':h.total_columns}
def as_allocation(a):
    s=db.session.get(Student,a.student_id); h=db.session.get(ExaminationHall,a.hall_id)
    return {'examId':a.exam_id,'studentId':a.student_id,'studentName':s.full_name if s else '', 'department':s.department if s else '', 'hallId':a.hall_id,'hallName':h.hall_name if h else '', 'seatNo':a.seat_number}
def log(action,details=''):
    db.session.add(ActivityLog(action=action,details=details)); db.session.commit()

def _parse_date(v): return date.fromisoformat(v)
def _parse_time(v): return time.fromisoformat(v)

# Demo authentication; administrator APIs require an active session.
@app.post('/api/auth/login')
def login():
    data=request.get_json(silent=True) or {}; user=(data.get('username') or '').strip(); password=data.get('password') or ''
    admin=Admin.query.filter((Admin.username==user)|(Admin.email==user)).first()
    if not admin or not check_password_hash(admin.password_hash,password): return bad('Invalid administrator credentials.',401)
    session['admin_id']=admin.admin_id
    return jsonify(message='Login successful',username=admin.username)
@app.post('/api/auth/logout')
def logout(): session.clear(); return jsonify(message='Logged out')
@app.get('/api/auth/me')
def me():
    admin=db.session.get(Admin,session.get('admin_id')) if session.get('admin_id') else None
    return jsonify(authenticated=bool(admin),username=admin.username if admin else None)

@app.get('/api/students')
def students_list(): return jsonify([as_student(s) for s in Student.query.order_by(Student.student_id).all()])
@app.post('/api/students')
def students_create():
    d=request.get_json(silent=True) or {}; required=['id','name','department']
    if any(not str(d.get(k,'')).strip() for k in required): return bad('Roll number, name and department are required.')
    if db.session.get(Student,d['id']): return bad('A student with this roll number already exists.',409)
    s=Student(student_id=d['id'].strip(),full_name=d['name'].strip(),department=d['department'].strip(),academic_year=d.get('year',''),section=d.get('section',''),email=d.get('email',''))
    db.session.add(s); db.session.commit(); return jsonify(as_student(s)),201
@app.put('/api/students/<student_id>')
def students_update(student_id):
    s=db.session.get(Student,student_id)
    if not s:return bad('Student not found.',404)
    d=request.get_json(silent=True) or {}; s.full_name=d.get('name',s.full_name);s.department=d.get('department',s.department);s.academic_year=d.get('year',s.academic_year);s.section=d.get('section',s.section);s.email=d.get('email',s.email)
    db.session.commit();return jsonify(as_student(s))
@app.delete('/api/students/<student_id>')
def students_delete(student_id):
    s=db.session.get(Student,student_id)
    if not s:return bad('Student not found.',404)
    if SeatAllocation.query.filter_by(student_id=student_id).first():return bad('Cannot delete a student with existing seat allocations.',409)
    db.session.delete(s);db.session.commit();return jsonify(message='Student deleted')

@app.get('/api/exams')
def exams_list(): return jsonify([as_exam(e) for e in Examination.query.order_by(Examination.examination_date).all()])
@app.post('/api/exams')
def exams_create():
    d=request.get_json(silent=True) or {}
    try:
        if db.session.get(Examination,d.get('id')):return bad('Examination ID already exists.',409)
        if not all(d.get(k) for k in ('id','name','subject','date','start','end')):return bad('Examination ID, name, subject, date, start and end time are required.')
        start,end=_parse_time(d['start']),_parse_time(d['end'])
        if end<=start:return bad('End time must be later than start time.')
        e=Examination(exam_id=d['id'],examination_name=d['name'],subject=d['subject'],examination_date=_parse_date(d['date']),start_time=start,end_time=end,department=d.get('department','All Departments'),examination_type=d.get('type','Semester'))
        db.session.add(e);db.session.commit();return jsonify(as_exam(e)),201
    except ValueError:return bad('Invalid date or time format.')
@app.put('/api/exams/<exam_id>')
def exams_update(exam_id):
    e=db.session.get(Examination,exam_id)
    if not e:return bad('Examination not found.',404)
    d=request.get_json(silent=True) or {}
    try:
        e.examination_name=d.get('name',e.examination_name);e.subject=d.get('subject',e.subject);e.examination_date=_parse_date(d.get('date',e.examination_date.isoformat()));e.start_time=_parse_time(d.get('start',e.start_time.strftime('%H:%M')));e.end_time=_parse_time(d.get('end',e.end_time.strftime('%H:%M')));e.department=d.get('department',e.department);e.examination_type=d.get('type',e.examination_type)
        if e.end_time<=e.start_time:return bad('End time must be later than start time.')
        db.session.commit();return jsonify(as_exam(e))
    except ValueError:return bad('Invalid date or time format.')
@app.delete('/api/exams/<exam_id>')
def exams_delete(exam_id):
    e=db.session.get(Examination,exam_id)
    if not e:return bad('Examination not found.',404)
    SeatAllocation.query.filter_by(exam_id=exam_id).delete();ExamEligibleStudent.query.filter_by(exam_id=exam_id).delete();db.session.delete(e);db.session.commit();return jsonify(message='Examination and its allocations deleted')

@app.get('/api/halls')
def halls_list(): return jsonify([as_hall(h) for h in ExaminationHall.query.order_by(ExaminationHall.hall_id).all()])
@app.post('/api/halls')
def halls_create():
    d=request.get_json(silent=True) or {}
    if not all(d.get(k) for k in ('id','name','building','capacity')):return bad('Hall ID, name, building and capacity are required.')
    if db.session.get(ExaminationHall,d['id']):return bad('Hall ID already exists.',409)
    cap=int(d['capacity']); rows=int(d.get('rows') or 1); cols=int(d.get('cols') or cap)
    if cap<1 or rows<1 or cols<1 or rows*cols<cap:return bad('Capacity and grid dimensions must be positive; rows × columns must cover capacity.')
    h=ExaminationHall(hall_id=d['id'],hall_name=d['name'],building_name=d['building'],floor=d.get('floor',''),capacity=cap,total_rows=rows,total_columns=cols)
    db.session.add(h);db.session.commit();return jsonify(as_hall(h)),201
@app.put('/api/halls/<hall_id>')
def halls_update(hall_id):
    h=db.session.get(ExaminationHall,hall_id)
    if not h:return bad('Hall not found.',404)
    d=request.get_json(silent=True) or {}; cap=int(d.get('capacity',h.capacity));rows=int(d.get('rows',h.total_rows));cols=int(d.get('cols',h.total_columns))
    if cap<1 or rows<1 or cols<1 or rows*cols<cap:return bad('Invalid capacity or grid dimensions.')
    if SeatAllocation.query.filter_by(hall_id=hall_id).count() and cap<h.capacity and SeatAllocation.query.filter_by(hall_id=hall_id).count()>cap:return bad('Capacity cannot be reduced below existing allocations.',409)
    h.hall_name=d.get('name',h.hall_name);h.building_name=d.get('building',h.building_name);h.floor=d.get('floor',h.floor);h.capacity=cap;h.total_rows=rows;h.total_columns=cols;db.session.commit();return jsonify(as_hall(h))
@app.delete('/api/halls/<hall_id>')
def halls_delete(hall_id):
    h=db.session.get(ExaminationHall,hall_id)
    if not h:return bad('Hall not found.',404)
    if SeatAllocation.query.filter_by(hall_id=hall_id).first():return bad('Cannot delete a hall with existing allocations.',409)
    db.session.delete(h);db.session.commit();return jsonify(message='Hall deleted')

@app.get('/api/allocations')
def allocations_list():
    q=SeatAllocation.query
    if request.args.get('exam_id'):q=q.filter_by(exam_id=request.args['exam_id'])
    if request.args.get('hall_id'):q=q.filter_by(hall_id=request.args['hall_id'])
    return jsonify([as_allocation(a) for a in q.order_by(SeatAllocation.hall_id,SeatAllocation.seat_number).all()])
@app.post('/api/allocations')
def allocations_generate():
    d=request.get_json(silent=True) or {}; exam_id=d.get('examId')
    exam=db.session.get(Examination,exam_id)
    if not exam:return bad('Select a valid examination.')
    group=d.get('group','all')
    eligible_ids=[r.student_id for r in ExamEligibleStudent.query.filter_by(exam_id=exam_id).all()]
    students=Student.query.filter(Student.student_id.in_(eligible_ids)).order_by(Student.student_id).all() if eligible_ids else Student.query.order_by(Student.student_id).all()
    if group!='all':students=[s for s in students if s.department==group]
    halls=ExaminationHall.query.order_by(ExaminationHall.hall_id).all()
    capacity=sum(h.capacity for h in halls)
    if len(students)>capacity:return bad(f'Not enough seats: {len(students)} students, {capacity} available seats.',409)
    existing=SeatAllocation.query.filter_by(exam_id=exam_id).count()
    if existing and not d.get('replace'):return bad('Allocation already exists. Confirm replacement to regenerate.',409)
    try:
        if existing:SeatAllocation.query.filter_by(exam_id=exam_id).delete(synchronize_session=False)
        idx=0; created=[]
        for hall in halls:
            for seat in range(1,hall.capacity+1):
                if idx>=len(students):break
                s=students[idx];idx+=1
                a=SeatAllocation(exam_id=exam_id,student_id=s.student_id,hall_id=hall.hall_id,seat_number=seat);db.session.add(a);created.append(a)
        db.session.commit()
        return jsonify(message='Allocation generated',allocated=len(created),unallocated=max(0,len(students)-len(created)),halls_used=len(set(a.hall_id for a in created)),available_seats=capacity-len(created),allocations=[as_allocation(a) for a in created])
    except Exception as exc:db.session.rollback();app.logger.exception('Allocation failed');return bad('Allocation failed. No changes were saved.',500)

@app.get('/api/dashboard')
def dashboard():
    students=Student.query.count();exams=Examination.query.count();halls=ExaminationHall.query.count();capacity=db.session.query(func.coalesce(func.sum(ExaminationHall.capacity),0)).scalar();allocated=SeatAllocation.query.count()
    return jsonify(students=students,exams=exams,halls=halls,capacity=int(capacity),allocated=allocated,vacant=max(0,int(capacity)-allocated))
@app.get('/api/students/<roll>/allocation')
def student_lookup(roll):
    s=db.session.get(Student,roll)
    if not s:return bad('Student not found.',404)
    rows=SeatAllocation.query.filter_by(student_id=roll).all()
    if not rows:return bad('Student record found, but no examination seat has been allocated yet.',404)
    return jsonify(student=as_student(s),allocations=[{'exam':as_exam(db.session.get(Examination,a.exam_id)),'hall':as_hall(db.session.get(ExaminationHall,a.hall_id)),'seatNo':a.seat_number} for a in rows])

@app.get('/api/reports/exams/<exam_id>/halls/<hall_id>/pdf')
def hall_pdf(exam_id,hall_id):
    exam=db.session.get(Examination,exam_id);hall=db.session.get(ExaminationHall,hall_id)
    if not exam:return bad('Examination not found.',404)
    if not hall:return bad('Hall not found.',404)
    rows=SeatAllocation.query.filter_by(exam_id=exam_id,hall_id=hall_id).order_by(SeatAllocation.seat_number).all()
    records=[]
    for a in rows:
        s=db.session.get(Student,a.student_id);records.append({'seat_no':a.seat_number,'student_id':a.student_id,'student_name':s.full_name,'department':s.department})
    examd=as_exam(exam);halld=as_hall(hall)
    pdf=build_hall_pdf(examd,halld,records,app.config['INSTITUTION_NAME'])
    filename=f"{_safe(exam.examination_name)}_{_safe(hall.hall_name)}_Seating.pdf"
    return send_file(BytesIO(pdf),mimetype='application/pdf',as_attachment=True,download_name=filename)
@app.get('/api/reports/exams/<exam_id>/all-halls/pdf')
def all_halls_pdf(exam_id):
    exam=db.session.get(Examination,exam_id)
    if not exam:return bad('Examination not found.',404)
    halls=ExaminationHall.query.order_by(ExaminationHall.hall_id).all(); mapping={}
    for h in halls:
        rows=SeatAllocation.query.filter_by(exam_id=exam_id,hall_id=h.hall_id).order_by(SeatAllocation.seat_number).all(); recs=[]
        for a in rows:
            s=db.session.get(Student,a.student_id);recs.append({'seat_no':a.seat_number,'student_id':a.student_id,'student_name':s.full_name,'department':s.department})
        mapping[h.hall_id]=recs
    pdf=build_all_halls_pdf(as_exam(exam),[as_hall(h) for h in halls],mapping,app.config['INSTITUTION_NAME'])
    return send_file(BytesIO(pdf),mimetype='application/pdf',as_attachment=True,download_name=f"{_safe(exam.examination_name)}_All_Halls_Seating.pdf")

def _safe(value):
    value=re.sub(r'[^A-Za-z0-9_-]+','_',str(value)).strip('_')
    return value[:80] or 'Report'
@app.get('/api/reports/exams/<exam_id>/csv')
def allocations_csv(exam_id):
    exam=db.session.get(Examination,exam_id)
    if not exam:return bad('Examination not found.',404)
    output=io.StringIO();writer=csv.writer(output);writer.writerow(['Examination','Hall','Seat Number','Roll Number','Student Name','Department'])
    rows=SeatAllocation.query.filter_by(exam_id=exam_id).order_by(SeatAllocation.hall_id,SeatAllocation.seat_number).all()
    for a in rows:
        s=db.session.get(Student,a.student_id);h=db.session.get(ExaminationHall,a.hall_id);writer.writerow([exam.examination_name,h.hall_name,a.seat_number,s.student_id,s.full_name,s.department])
    return app.response_class(output.getvalue(),mimetype='text/csv',headers={'Content-Disposition':f'attachment; filename="{_safe(exam.examination_name)}_Seating.csv"'})

@app.errorhandler(404)
def not_found(e):
    if request.path.startswith('/api/'):return jsonify(error='API endpoint not found'),404
    return e

if __name__=='__main__':
    with app.app_context(): db.create_all()
    app.run(host='127.0.0.1',port=5000,debug=True)
