from backend.reports.pdf_service import build_hall_pdf, build_all_halls_pdf

EXAM={'id':'EX-1','name':'Data Structures','subject':'DSA','date':'2026-12-20','start':'09:30','end':'12:30'}
HALL={'id':'H-1','name':'Hall A','building':'Main Block','floor':'Ground Floor','capacity':8,'rows':2,'cols':4}
RECORDS=[{'seat_no':1,'student_id':'TN001','student_name':'Aarav Sharma','department':'CSE'},{'seat_no':2,'student_id':'TN002','student_name':'Diya Reddy','department':'ECE'}]

def test_individual_pdf_is_valid():
    data=build_hall_pdf(EXAM,HALL,RECORDS,'Demo College')
    assert data.startswith(b'%PDF-')
    assert len(data)>1000

def test_all_halls_pdf_is_valid():
    data=build_all_halls_pdf(EXAM,[HALL],{'H-1':RECORDS},'Demo College')
    assert data.startswith(b'%PDF-')
    assert len(data)>1000

def test_empty_hall_pdf_is_valid():
    data=build_hall_pdf(EXAM,HALL,[],'Demo College')
    assert data.startswith(b'%PDF-')
