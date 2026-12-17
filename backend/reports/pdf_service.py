from io import BytesIO
from reportlab.lib import colors
from reportlab.lib.pagesizes import A4, landscape
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.enums import TA_CENTER
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, PageBreak, KeepTogether
from reportlab.lib.units import mm
from xml.sax.saxutils import escape

NAVY = colors.HexColor('#14264b')
BLUE = colors.HexColor('#244b87')
GREEN = colors.HexColor('#dff4eb')
VACANT = colors.HexColor('#fff2d8')


def _footer(canvas, doc):
    canvas.saveState()
    w, h = doc.pagesize
    canvas.setStrokeColor(colors.HexColor('#d8dfeb'))
    canvas.line(16*mm, 14*mm, w-16*mm, 14*mm)
    canvas.setFont('Helvetica', 8)
    canvas.setFillColor(colors.HexColor('#52617a'))
    canvas.drawString(16*mm, 9*mm, 'TechNova – Smart Examination Seating Management System')
    canvas.drawRightString(w-16*mm, 9*mm, f'Page {doc.page}')
    canvas.restoreState()


def _p(value, style):
    return Paragraph(escape(str(value if value is not None else '—')), style)


def _hall_story(exam, hall, records, institution, styles, include_heading=True):
    story=[]
    if include_heading:
        story += [Paragraph('HALL-WISE SEATING ARRANGEMENT', styles['TNHeading1']), Paragraph(escape(institution), styles['TNInstitution'])]
    story += [Paragraph(escape(exam['name']), styles['TNHeading2']), Paragraph(f"Subject: {escape(exam['subject'])} &nbsp;&nbsp; | &nbsp;&nbsp; Date: {escape(exam['date'])} &nbsp;&nbsp; | &nbsp;&nbsp; Time: {escape(exam['start'])} – {escape(exam['end'])}", styles['Normal']), Spacer(1,5*mm)]
    allocated=len(records); vacant=max(0, int(hall['capacity'])-allocated)
    details=[['Hall ID',hall['id'],'Hall Name',hall['name']],['Building',hall['building'],'Floor',hall['floor']],['Capacity',str(hall['capacity']),'Allocated',str(allocated)],['Vacant Seats',str(vacant),'Grid',f"{hall['rows']} rows × {hall['cols']} columns"]]
    dt=Table(details,colWidths=[25*mm,55*mm,25*mm,65*mm])
    dt.setStyle(TableStyle([('BACKGROUND',(0,0),(0,-1),colors.HexColor('#eaf0fa')),('BACKGROUND',(2,0),(2,-1),colors.HexColor('#eaf0fa')),('TEXTCOLOR',(0,0),(-1,-1),NAVY),('FONTNAME',(0,0),(0,-1),'Helvetica-Bold'),('FONTNAME',(2,0),(2,-1),'Helvetica-Bold'),('GRID',(0,0),(-1,-1),.4,colors.HexColor('#ccd5e3')),('FONTSIZE',(0,0),(-1,-1),8),('PADDING',(0,0),(-1,-1),6),('VALIGN',(0,0),(-1,-1),'MIDDLE')]))
    story += [dt, Spacer(1,5*mm)]
    story.append(Paragraph('Visual seating layout',styles['TNHeading3']))
    rows=max(1,int(hall['rows'])); cols=max(1,int(hall['cols']))
    seatmap={int(r['seat_no']):r for r in records}
    grid=[]
    grid.append([Paragraph('<b>FRONT / BOARD</b>',styles['TNBoard'])])
    board=Table(grid,colWidths=[min(170*mm,cols*22*mm)])
    board.setStyle(TableStyle([('BACKGROUND',(0,0),(-1,-1),NAVY),('TEXTCOLOR',(0,0),(-1,-1),colors.white),('ALIGN',(0,0),(-1,-1),'CENTER'),('PADDING',(0,0),(-1,-1),6)]))
    story += [board,Spacer(1,2*mm)]
    grid=[]
    for row in range(rows):
        line=[]
        for col in range(cols):
            seat=row*cols+col+1
            if seat>int(hall['capacity']):
                line.append('')
            else:
                rec=seatmap.get(seat)
                label=f"<b>{seat:02d}</b><br/>{escape(rec['student_id']) if rec else 'VACANT'}"
                line.append(Paragraph(label,styles['TNSeat']))
        grid.append(line)
    available_width=174*mm
    cellw=available_width/cols
    gt=Table(grid,colWidths=[cellw]*cols,rowHeights=[max(12*mm,min(19*mm,130*mm/rows))]*rows)
    style=[('GRID',(0,0),(-1,-1),.6,colors.HexColor('#b9c6d8')),('VALIGN',(0,0),(-1,-1),'MIDDLE'),('ALIGN',(0,0),(-1,-1),'CENTER'),('LEFTPADDING',(0,0),(-1,-1),2),('RIGHTPADDING',(0,0),(-1,-1),2),('TOPPADDING',(0,0),(-1,-1),3),('BOTTOMPADDING',(0,0),(-1,-1),3)]
    for r in range(rows):
        for c in range(cols):
            seat=r*cols+c+1
            if seat<=int(hall['capacity']): style.append(('BACKGROUND',(c,r),(c,r),GREEN if seat in seatmap else VACANT))
    gt.setStyle(TableStyle(style))
    story += [gt,Spacer(1,2*mm),Paragraph('Green: Occupied &nbsp;&nbsp;&nbsp; Pale yellow: Vacant',styles['TNSmall']),Spacer(1,5*mm)]
    story.append(Paragraph('Student seating list',styles['TNHeading3']))
    data=[[Paragraph('<b>S.No</b>',styles['TNTableHeader']),Paragraph('<b>Seat Number</b>',styles['TNTableHeader']),Paragraph('<b>Student Roll Number</b>',styles['TNTableHeader']),Paragraph('<b>Student Name</b>',styles['TNTableHeader']),Paragraph('<b>Department</b>',styles['TNTableHeader'])]]
    for i,r in enumerate(records,1):
        data.append([str(i),str(r['seat_no']),escape(r['student_id']),escape(r['student_name']),escape(r['department'])])
    if not records: data.append([Paragraph('No students allocated to this hall.',styles['Normal']),'','','',''])
    table=Table(data,repeatRows=1,colWidths=[13*mm,25*mm,38*mm,55*mm,43*mm])
    table.setStyle(TableStyle([('BACKGROUND',(0,0),(-1,0),NAVY),('TEXTCOLOR',(0,0),(-1,0),colors.white),('GRID',(0,0),(-1,-1),.35,colors.HexColor('#cbd3df')),('ROWBACKGROUNDS',(0,1),(-1,-1),[colors.white,colors.HexColor('#f4f7fb')]),('FONTSIZE',(0,1),(-1,-1),8),('PADDING',(0,0),(-1,-1),5),('VALIGN',(0,0),(-1,-1),'MIDDLE')]))
    story.append(table)
    return story


def build_hall_pdf(exam, hall, records, institution):
    buf=BytesIO(); styles=getSampleStyleSheet()
    styles.add(ParagraphStyle(name='TNHeading1',parent=styles['Title'],fontName='Helvetica-Bold',fontSize=16,textColor=NAVY,spaceAfter=5,alignment=TA_CENTER))
    styles.add(ParagraphStyle(name='TNInstitution',parent=styles['Normal'],fontSize=9,textColor=BLUE,alignment=TA_CENTER,spaceAfter=8))
    styles.add(ParagraphStyle(name='TNHeading2',parent=styles['Heading2'],fontSize=13,textColor=NAVY,spaceAfter=5))
    styles.add(ParagraphStyle(name='TNHeading3',parent=styles['Heading3'],fontSize=10,textColor=BLUE,spaceBefore=4,spaceAfter=4))
    styles.add(ParagraphStyle(name='TNSeat',parent=styles['Normal'],fontSize=6.5,leading=8,alignment=TA_CENTER,textColor=NAVY))
    styles.add(ParagraphStyle(name='TNBoard',parent=styles['Normal'],fontSize=8,alignment=TA_CENTER,textColor=colors.white))
    styles.add(ParagraphStyle(name='TNSmall',parent=styles['Normal'],fontSize=7,textColor=colors.HexColor('#59677c')))
    styles.add(ParagraphStyle(name='TNTableHeader',parent=styles['Normal'],fontSize=7.5,textColor=colors.white,alignment=TA_CENTER))
    doc=SimpleDocTemplate(buf,pagesize=A4,rightMargin=16*mm,leftMargin=16*mm,topMargin=15*mm,bottomMargin=20*mm)
    doc.build(_hall_story(exam,hall,records,institution,styles),onFirstPage=_footer,onLaterPages=_footer)
    return buf.getvalue()


def build_all_halls_pdf(exam, halls, records_by_hall, institution):
    buf=BytesIO(); styles=getSampleStyleSheet()
    styles.add(ParagraphStyle(name='TNHeading1',parent=styles['Title'],fontName='Helvetica-Bold',fontSize=16,textColor=NAVY,spaceAfter=5,alignment=TA_CENTER))
    styles.add(ParagraphStyle(name='TNInstitution',parent=styles['Normal'],fontSize=9,textColor=BLUE,alignment=TA_CENTER,spaceAfter=8))
    styles.add(ParagraphStyle(name='TNHeading2',parent=styles['Heading2'],fontSize=13,textColor=NAVY,spaceAfter=5))
    styles.add(ParagraphStyle(name='TNHeading3',parent=styles['Heading3'],fontSize=10,textColor=BLUE,spaceBefore=4,spaceAfter=4))
    styles.add(ParagraphStyle(name='TNSeat',parent=styles['Normal'],fontSize=6.5,leading=8,alignment=TA_CENTER,textColor=NAVY))
    styles.add(ParagraphStyle(name='TNBoard',parent=styles['Normal'],fontSize=8,alignment=TA_CENTER,textColor=colors.white))
    styles.add(ParagraphStyle(name='TNSmall',parent=styles['Normal'],fontSize=7,textColor=colors.HexColor('#59677c')))
    styles.add(ParagraphStyle(name='TNTableHeader',parent=styles['Normal'],fontSize=7.5,textColor=colors.white,alignment=TA_CENTER))
    doc=SimpleDocTemplate(buf,pagesize=A4,rightMargin=16*mm,leftMargin=16*mm,topMargin=15*mm,bottomMargin=20*mm)
    story=[Paragraph('COMPLETE EXAMINATION SEATING ARRANGEMENT',styles['TNHeading1']),Paragraph(escape(institution),styles['TNInstitution']),Paragraph(escape(exam['name']),styles['TNHeading2']),Paragraph(f"Subject: {escape(exam['subject'])} | Date: {escape(exam['date'])} | Time: {escape(exam['start'])} – {escape(exam['end'])}",styles['Normal']),Spacer(1,5*mm)]
    summary=[['Hall ID','Hall Name','Capacity','Allocated','Vacant']]
    for h in halls:
        recs=records_by_hall.get(h['id'],[]); summary.append([h['id'],h['name'],h['capacity'],len(recs),max(0,h['capacity']-len(recs))])
    st=Table(summary,repeatRows=1,colWidths=[25*mm,65*mm,25*mm,25*mm,25*mm])
    st.setStyle(TableStyle([('BACKGROUND',(0,0),(-1,0),NAVY),('TEXTCOLOR',(0,0),(-1,0),colors.white),('GRID',(0,0),(-1,-1),.4,colors.HexColor('#cbd3df')),('ROWBACKGROUNDS',(0,1),(-1,-1),[colors.white,colors.HexColor('#f4f7fb')]),('FONTSIZE',(0,0),(-1,-1),8),('PADDING',(0,0),(-1,-1),6)]))
    story += [st]
    for hall in halls:
        story.append(PageBreak())
        story += _hall_story(exam,hall,records_by_hall.get(hall['id'],[]),institution,styles,True)
    doc.build(story,onFirstPage=_footer,onLaterPages=_footer)
    return buf.getvalue()
