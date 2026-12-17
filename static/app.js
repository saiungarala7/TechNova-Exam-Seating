const API = "/api";
let db = {students:[],exams:[],halls:[],allocations:[]};
async function api(path, options={}){
 const response=await fetch(`${API}${path}`,{credentials:"same-origin",headers:{"Content-Type":"application/json",...(options.headers||{})},...options});
 const type=response.headers.get("content-type")||"";
 if(!response.ok){let message="Request failed";try{const body=type.includes("json")?await response.json():null;message=body?.error||message}catch{}throw new Error(message)}
 return type.includes("application/json")?response.json():response;
}
async function loadDB(){
 const [students,exams,halls,allocations]=await Promise.all([api('/students'),api('/exams'),api('/halls'),api('/allocations')]);
 db={students,exams,halls,allocations};
}
function saveDB(){}
let currentPage = "dashboard";
let editing = null;
let modalType = null;
function esc(v){return String(v??"").replace(/[&<>"']/g,c=>({"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;","'":"&#39;"}[c]))}
function fmtDate(v){if(!v)return "—";return new Date(v+"T00:00:00").toLocaleDateString("en-IN",{day:"2-digit",month:"short",year:"numeric"})}
function initials(name){return (name||"?").split(" ").map(x=>x[0]).slice(0,2).join("").toUpperCase()}
function toast(msg){const el=document.getElementById("toast");el.textContent=msg;el.classList.add("show");clearTimeout(toast.t);toast.t=setTimeout(()=>el.classList.remove("show"),2600)}
function allocatedFor(examId){return db.allocations.filter(a=>a.examId===examId)}
function totalCapacity(){return db.halls.reduce((s,h)=>s+Number(h.capacity),0)}
function allocatedCount(){return db.allocations.length}
function pageHead(kicker,title,desc,action=""){return `<div class="page-head"><div><p class="eyebrow">${kicker}</p><h1>${title}</h1><p>${desc}</p></div><div class="head-actions">${action}</div></div>`}
function stat(label,value,icon,tone,foot){return `<div class="stat-card"><div class="stat-top"><span class="stat-label">${label}</span><span class="stat-icon ${tone}">${icon}</span></div><div class="stat-value">${value}</div><div class="stat-foot">${foot}</div></div>`}
function tableShell(title,sub,tools,body,foot=""){return `<section class="panel table-panel"><div class="panel-head"><div><h3 class="panel-title">${title}</h3><p class="panel-sub">${sub}</p></div><div class="table-tools">${tools||""}</div></div><div class="table-wrap">${body}</div>${foot?`<div class="table-foot">${foot}</div>`:""}</section>`}
function emptyRow(cols,msg){return `<tr><td colspan="${cols}" class="empty">${msg}</td></tr>`}
function render(){
 document.getElementById("pageCrumb").textContent=({dashboard:"Dashboard",students:"Students",exams:"Examinations",halls:"Examination Halls",allocation:"Seat Allocation",seating:"Seating Arrangement",reports:"Reports & Analytics","student-portal":"Student Portal"})[currentPage];
 document.querySelectorAll(".nav-link").forEach(b=>b.classList.toggle("active",b.dataset.page===currentPage));
 const views={dashboard:dashboardPage,students:studentsPage,exams:examsPage,halls:hallsPage,allocation:allocationPage,seating:seatingPage,reports:reportsPage,"student-portal":studentPortalPage};
 document.getElementById("content").innerHTML=views[currentPage]();
}
function dashboardPage(){
 const assigned=allocatedCount(),capacity=totalCapacity(),upcoming=db.exams.filter(e=>e.date>=new Date().toISOString().slice(0,10));
 const recent=db.students.slice(-4).reverse();
 const bars=[38,55,45,72,60,86,67];
 return `${pageHead("OVERVIEW","Good morning, Administrator 👋","Here’s what’s happening across your examination workspace.",`<button class="btn btn-light" data-action="print">↧ Export overview</button><button class="btn btn-primary" data-page="allocation">✣ Generate allocation</button>`)}
 <div class="stats-grid">
 ${stat("Total students",db.students.length,"♙","tone-blue",`<span class="positive">●</span> Stored in MySQL database`)}
 ${stat("Examinations",db.exams.length,"▤","tone-purple","Scheduled examinations")}
 ${stat("Examination halls",db.halls.length,"▥","tone-orange","Available venues")}
 ${stat("Seats allocated",assigned,"✓","tone-green",`${Math.max(capacity-assigned,0)} seats remaining in demo halls`)}
 </div>
 <div class="dashboard-grid">
  <section class="panel"><div class="panel-head"><div><h3 class="panel-title">Examination activity</h3><p class="panel-sub">Illustrative weekly activity overview</p></div><span class="badge blue">THIS WEEK</span></div><div class="chart-area">${bars.map((h,i)=>`<div class="bar-group"><div class="bar" style="height:${h*.72}%"></div><div class="bar alt" style="height:${h}%"></div><span class="bar-label">${["Mon","Tue","Wed","Thu","Fri","Sat","Sun"][i]}</span></div>`).join("")}</div><div class="chart-legend"><span><i></i> Students registered</span><span><i></i> Allocations completed</span></div></section>
  <section class="panel"><div class="panel-head"><div><h3 class="panel-title">Hall occupancy</h3><p class="panel-sub">Allocated seats across all halls</p></div><span class="badge green">LIVE DATABASE</span></div><div class="occupancy-list">${db.halls.map(h=>{let n=db.allocations.filter(a=>a.hallId===h.id).length;let p=Math.min(100,Math.round(n/h.capacity*100));return `<div class="occupancy-row"><strong>${esc(h.id)}</strong><div class="progress"><span style="width:${p}%"></span></div><em>${p}%</em></div>`}).join("")||"<p class='empty'>Add halls to view occupancy.</p>"}</div></section>
 </div>
 <div class="dashboard-grid">
  <div>${tableShell("Upcoming examinations","Your next scheduled examinations",`<button class="text-button" data-page="exams">View all →</button>`,`<table><thead><tr><th>Examination</th><th>Date</th><th>Time</th><th>Status</th></tr></thead><tbody>${upcoming.slice(0,4).map(e=>`<tr><td><strong>${esc(e.name)}</strong></td><td>${fmtDate(e.date)}</td><td>${esc(e.start)}</td><td><span class="badge blue">Scheduled</span></td></tr>`).join("")||emptyRow(4,"No upcoming examinations.")}</tbody></table>`)}</div>
  <div>${tableShell("Recently added students","Latest student records",`<button class="text-button" data-page="students">View all →</button>`,`<table><thead><tr><th>Student</th><th>Department</th></tr></thead><tbody>${recent.map(s=>`<tr><td><div class="person-cell"><div class="person-dot">${initials(s.name)}</div><div><strong>${esc(s.name)}</strong><small>${esc(s.id)}</small></div></div></td><td>${esc(s.department)}</td></tr>`).join("")||emptyRow(2,"No students yet.")}</tbody></table>`)}</div>
 </div>`;
}
function studentsPage(){
 const rows=db.students.map(s=>`<tr><td><div class="person-cell"><div class="person-dot">${initials(s.name)}</div><div><strong>${esc(s.name)}</strong><small>${esc(s.email||"No email")}</small></div></div></td><td><strong>${esc(s.id)}</strong></td><td>${esc(s.department)}</td><td>${esc(s.year)}</td><td>${esc(s.section)}</td><td><span class="badge green">Active</span></td><td><div class="actions"><button class="action-btn" data-edit="students" data-id="${esc(s.id)}" title="Edit">✎</button><button class="action-btn" data-delete="students" data-id="${esc(s.id)}" title="Delete">×</button></div></td></tr>`).join("");
 return `${pageHead("MANAGEMENT","Student management","Maintain student records and keep examination data organized.",`<button class="btn btn-light" data-action="export-students">↧ Export CSV</button><button class="btn btn-primary" data-add="students">＋ Add student</button>`)}
 
 <div class="stats-grid">${stat("Registered students",db.students.length,"♙","tone-blue","All student records")}${stat("Departments",new Set(db.students.map(s=>s.department)).size,"▦","tone-purple","Departments represented")}${stat("Allocated",new Set(db.allocations.map(a=>a.studentId)).size,"✓","tone-green","Students with seat assignments")}${stat("Not allocated",Math.max(0,db.students.length-new Set(db.allocations.map(a=>a.studentId)).size),"◷","tone-orange","Across current demo data")}</div>
 ${tableShell("All students",`${db.students.length} student records`,`<input class="search" id="tableSearch" placeholder="Search name, roll no. or department…" />`,`<table><thead><tr><th>Student</th><th>Roll number</th><th>Department</th><th>Year</th><th>Section</th><th>Status</th><th>Actions</th></tr></thead><tbody id="tableBody">${rows||emptyRow(7,"No student records. Add your first student.")}</tbody></table>`,`Showing ${db.students.length} records <span>Use search to filter the table</span>`)}`;
}
function examsPage(){
 const rows=db.exams.map(e=>`<tr><td><div class="person-cell"><div class="person-dot">EX</div><div><strong>${esc(e.name)}</strong><small>${esc(e.id)} · ${esc(e.subject)}</small></div></div></td><td>${fmtDate(e.date)}</td><td>${esc(e.start)} – ${esc(e.end)}</td><td>${esc(e.department)}</td><td><span class="badge blue">${esc(e.type)}</span></td><td>${allocatedFor(e.id).length}</td><td><div class="actions"><button class="action-btn" data-edit="exams" data-id="${esc(e.id)}">✎</button><button class="action-btn" data-delete="exams" data-id="${esc(e.id)}">×</button></div></td></tr>`).join("");
 return `${pageHead("MANAGEMENT","Examination management","Create and manage examination schedules and details.",`<button class="btn btn-light" data-action="export-exams">↧ Export CSV</button><button class="btn btn-primary" data-add="exams">＋ Create examination</button>`)}
 ${tableShell("Examination schedule",`${db.exams.length} examinations configured`,`<input class="search" id="tableSearch" placeholder="Search examinations…" />`,`<table><thead><tr><th>Examination</th><th>Date</th><th>Time</th><th>Department</th><th>Type</th><th>Allocated</th><th>Actions</th></tr></thead><tbody id="tableBody">${rows||emptyRow(7,"No examinations created yet.")}</tbody></table>`)}`;
}
function hallsPage(){
 const rows=db.halls.map(h=>{let used=db.allocations.filter(a=>a.hallId===h.id).length;let p=Math.min(100,Math.round(used/h.capacity*100));return `<tr><td><div class="person-cell"><div class="person-dot">H</div><div><strong>${esc(h.name)}</strong><small>${esc(h.id)} · ${esc(h.building)}</small></div></div></td><td>${esc(h.floor)}</td><td><strong>${h.capacity}</strong></td><td>${used}</td><td><div class="progress" style="width:100px"><span style="width:${p}%"></span></div></td><td><span class="badge ${p>=100?"amber":"green"}">${p>=100?"Full":"Available"}</span></td><td><div class="actions"><button class="action-btn" data-edit="halls" data-id="${esc(h.id)}">✎</button><button class="action-btn" data-delete="halls" data-id="${esc(h.id)}">×</button></div></td></tr>`}).join("");
 return `${pageHead("MANAGEMENT","Examination halls","Configure venues, seating capacity and hall availability.",`<button class="btn btn-primary" data-add="halls">＋ Add examination hall</button>`)}
 <div class="stats-grid">${stat("Total halls",db.halls.length,"▥","tone-blue","Configured venues")}${stat("Total capacity",totalCapacity(),"♙","tone-purple","Seats across all halls")}${stat("Occupied seats",allocatedCount(),"✓","tone-green","Current demo allocations")}${stat("Available seats",Math.max(0,totalCapacity()-allocatedCount()),"◷","tone-orange","Remaining capacity")}</div>
 ${tableShell("Hall directory",`${db.halls.length} examination halls`,`<input class="search" id="tableSearch" placeholder="Search hall…" />`,`<table><thead><tr><th>Hall</th><th>Floor</th><th>Capacity</th><th>Occupied</th><th>Occupancy</th><th>Status</th><th>Actions</th></tr></thead><tbody id="tableBody">${rows||emptyRow(7,"No halls configured yet.")}</tbody></table>`)}`;
}
function allocationPage(){
 return `${pageHead("SEATING OPERATIONS","Automatic seat allocation","Allocate eligible students to available examination halls.",`<button class="btn btn-light" data-page="seating">View seating plan →</button>`)}
 <div class="notice"><strong>Python allocation engine:</strong> Allocation is generated by the Flask backend and saved transactionally in MySQL.</div>
 <div class="two-col">
 <section class="panel"><div class="panel-head"><div><h3 class="panel-title">Allocation setup</h3><p class="panel-sub">Choose an examination to configure seating.</p></div><span class="badge blue">STEP 01</span></div>
 <form id="allocationForm"><div class="field"><label>Examination</label><select name="examId" required>${db.exams.map(e=>`<option value="${esc(e.id)}">${esc(e.name)} · ${fmtDate(e.date)}</option>`).join("")||`<option value="">Create an examination first</option>`}</select></div>
 <div class="field" style="margin-top:14px"><label>Student group</label><select name="group"><option value="all">All registered students</option>${[...new Set(db.students.map(s=>s.department))].map(d=>`<option value="${esc(d)}">${esc(d)}</option>`).join("")}</select></div>
 <div class="field" style="margin-top:14px"><label>Allocation method</label><select disabled><option>Sequential by student roll number (demo)</option></select></div>
 <div class="metric-row"><div><strong>${db.students.length}</strong><small>Registered students</small></div><div><strong>${totalCapacity()}</strong><small>Total hall capacity</small></div><div><strong>${Math.max(0,totalCapacity()-allocatedCount())}</strong><small>Free seats</small></div></div>
 <button class="btn btn-primary" style="margin-top:22px;width:100%" type="submit" ${!db.exams.length||!db.students.length||!db.halls.length?"disabled":""}>✣ Generate seat allocation</button></form></section>
 <section class="info-card"><p class="eyebrow" style="color:#a9b9dc">HOW IT WORKS</p><h3>From student list to seat plan.</h3><p>Select an examination and student group. The demo engine assigns students to halls according to the available capacities, then saves the generated plan in MySQL.</p><div class="metric-row"><div><strong>01</strong><small>Select exam</small></div><div><strong>02</strong><small>Allocate seats</small></div><div><strong>03</strong><small>Review plan</small></div></div></section>
 </div><div id="allocationOutput" class="allocation-result"></div>`;
}
function seatingPage(){
 const examId=new URLSearchParams(location.search).get("exam")||db.exams[0]?.id;
 const exam=db.exams.find(e=>e.id===examId);
 const allocations=exam?allocatedFor(exam.id):[];
 const hallId=new URLSearchParams(location.search).get("hall")||db.halls[0]?.id;
 const hall=db.halls.find(h=>h.id===hallId);
 const hallSeats=hall?allocations.filter(a=>a.hallId===hall.id):[];
 return `${pageHead("SEATING OPERATIONS","Seating arrangement","Explore hall-wise seating plans and assigned student seats.",`<button class="btn btn-light" data-action="print">⎙ Print seating plan</button><button class="btn btn-light" data-action="export-seating-csv">↓ Download CSV</button><button class="btn btn-light" data-download-all="${esc(examId||"")}">↓ Download Complete PDF</button><button class="btn btn-primary" data-download-hall="${esc(examId||"")}" data-hall="${esc(hallId||"")}">↓ Download Hall PDF</button>`)}
 <section class="panel"><div class="panel-head"><div><h3 class="panel-title">Select examination & hall</h3><p class="panel-sub">View the seat map for a selected examination.</p></div></div><div class="form-grid"><div class="field"><label>Examination</label><select id="seatExam">${db.exams.map(e=>`<option value="${esc(e.id)}" ${e.id===examId?"selected":""}>${esc(e.name)}</option>`).join("")}</select></div><div class="field"><label>Examination hall</label><select id="seatHall">${db.halls.map(h=>`<option value="${esc(h.id)}" ${h.id===hallId?"selected":""}>${esc(h.name)}</option>`).join("")}</select></div></div></section>
 <section class="panel" style="margin-top:16px"><div class="panel-head"><div><h3 class="panel-title">${hall?esc(hall.name):"No hall selected"}</h3><p class="panel-sub">${exam?esc(exam.name)+" · "+fmtDate(exam.date):"Select an examination"} · ${hall?hallSeats.length+" of "+hall.capacity+" seats assigned":""}</p></div><span class="badge green">${hall?Math.round(hallSeats.length/hall.capacity*100)+"% OCCUPIED":"NO DATA"}</span></div>
 <div class="seat-legend"><span><i style="background:#e8f7f1"></i> Occupied</span><span><i style="background:#fff7e8"></i> Vacant</span></div>
 <div class="hall-layout"><div class="board">FRONT / WHITEBOARD</div><div class="seat-grid">${hall?Array.from({length:Number(hall.capacity)},(_,i)=>{const a=hallSeats.find(x=>x.seatNo===i+1);return `<div class="seat ${a?"occupied":"vacant"}" title="${a?esc(a.studentName+" · "+a.studentId):"Vacant"}">${String(i+1).padStart(2,"0")}<br>${a?esc(a.studentId.slice(-3)):"—"}</div>`}).join(""):"<div class='empty'>Add an examination hall to view seats.</div>"}</div></div>
 <p class="panel-sub" style="margin-top:14px">Seat labels show the seat number. Hover over a seat to view the assigned roll number.</p></section>
 ${tableShell("Assigned students",`${hallSeats.length} students in this hall`,"",`<table><thead><tr><th>Seat</th><th>Roll number</th><th>Student name</th><th>Department</th></tr></thead><tbody>${hallSeats.map(a=>`<tr><td><strong>${a.seatNo}</strong></td><td>${esc(a.studentId)}</td><td>${esc(a.studentName)}</td><td>${esc(a.department)}</td></tr>`).join("")||emptyRow(4,"No allocation found for this hall and examination.")}</tbody></table>`)}`;
}
function reportsPage(){
 const total=db.students.length,assigned=new Set(db.allocations.map(a=>a.studentId)).size;
 return `${pageHead("INSIGHTS","Reports & analytics","A snapshot of examination readiness and seating utilization.",`<button class="btn btn-light" data-action="export-report">↧ Export report</button>`)}
 <div class="report-grid">${stat("Students registered",total,"♙","tone-blue","Across all departments")}${stat("Students allocated",assigned,"✓","tone-green","Unique students assigned")}${stat("Total hall capacity",totalCapacity(),"▥","tone-purple","Across configured halls")}</div>
 <div class="dashboard-grid" style="margin-top:17px"><section class="panel"><div class="panel-head"><div><h3 class="panel-title">Hall utilization report</h3><p class="panel-sub">Seat occupancy by examination hall</p></div></div><div class="occupancy-list">${db.halls.map(h=>{let n=db.allocations.filter(a=>a.hallId===h.id).length,p=Math.round(n/h.capacity*100);return `<div class="occupancy-row"><strong>${esc(h.id)}</strong><div class="progress"><span style="width:${p}%"></span></div><em>${p}%</em></div>`}).join("")||"<p class='empty'>No hall data available.</p>"}</div></section><section class="panel"><h3 class="panel-title">Allocation summary</h3><p class="panel-sub">Current demo workspace</p><div style="margin-top:20px"><div class="stat-value">${assigned}/${total}</div><p class="panel-sub">Unique students allocated</p><div class="progress" style="margin-top:12px;height:10px"><span style="width:${total?assigned/total*100:0}%"></span></div><p class="panel-sub" style="margin-top:15px">Remaining students: <strong>${Math.max(0,total-assigned)}</strong></p></div></section></div>
 ${tableShell("Examination allocation summary","Allocation totals by examination","",`<table><thead><tr><th>Examination</th><th>Date</th><th>Students allocated</th><th>Action</th></tr></thead><tbody>${db.exams.map(e=>`<tr><td><strong>${esc(e.name)}</strong></td><td>${fmtDate(e.date)}</td><td>${allocatedFor(e.id).length}</td><td><button class="text-button" data-view-exam="${esc(e.id)}">View seating →</button></td></tr>`).join("")||emptyRow(4,"No examinations available.")}</tbody></table>`)}`;
}
function studentPortalPage(){
 return `${pageHead("STUDENT SERVICES","Find your examination seat","Quickly access your examination hall and seat assignment.",`<span class="badge blue">STUDENT PORTAL</span>`)}
 <div class="portal-wrap"><section class="panel"><div class="portal-hero"><div class="portal-icon">⌖</div><h2>Find your seat</h2><p>Enter your registered roll number to view your examination seating details.<br>Use one of the demo roll numbers listed in the student directory.</p><form class="lookup-box" id="studentLookup"><input name="roll" placeholder="Enter your roll number (e.g. TN2026001)" required><button class="btn btn-primary" type="submit">Find my seat →</button></form></div><div id="studentResult" class="result-card"></div></section><p class="panel-sub" style="text-align:center;margin-top:13px">Demo student IDs: ${db.students.slice(0,4).map(s=>esc(s.id)).join(" · ")}</p></div>`;
}
const schemas={
 students:{title:"student",fields:[["id","Roll number","text",true],["name","Full name","text",true],["department","Department","select",true,["Computer Science","Information Technology","Electronics","Mechanical","Civil","Electrical","Other"]],["year","Year","select",true,["1st Year","2nd Year","3rd Year","4th Year"]],["section","Section","text",false],["email","Email address","email",false]]},
 exams:{title:"examination",fields:[["id","Examination ID","text",true],["name","Examination name","text",true],["subject","Subject","text",true],["date","Examination date","date",true],["start","Start time","time",true],["end","End time","time",true],["department","Department","select",true,["All Departments","Computer Science","Information Technology","Electronics","Mechanical","Civil","Electrical"]],["type","Examination type","select",true,["Semester","Internal","Practical","Supplementary"]]]},
 halls:{title:"examination hall",fields:[["id","Hall ID","text",true],["name","Hall name","text",true],["building","Building","text",true],["floor","Floor","text",true],["capacity","Seat capacity","number",true],["rows","Rows","number",false],["cols","Columns","number",false]]}
};
function openModal(type,id=null){
 modalType=type;editing=id;const schema=schemas[type],record=id?db[type].find(x=>x.id===id):{};
 document.getElementById("modalEyebrow").textContent=id?"UPDATE RECORD":"NEW RECORD";
 document.getElementById("modalTitle").textContent=(id?"Edit ":"Add ")+schema.title;
 document.getElementById("saveRecord").textContent=id?"Save changes":"Create "+schema.title;
 document.getElementById("modalFields").innerHTML=schema.fields.map(([key,label,kind,required,opts])=>`<div class="field ${["name","subject","email"].includes(key)?"full":""}"><label>${label}${required?" *":""}</label>${kind==="select"?`<select name="${key}" ${required?"required":""}>${opts.map(o=>`<option ${record?.[key]===o?"selected":""}>${o}</option>`).join("")}</select>`:`<input name="${key}" type="${kind}" value="${esc(record?.[key]??"")}" ${required?"required":""} ${key==="capacity"?"min='1'":""} placeholder="${label}">`}</div>`).join("");
 document.getElementById("modalBackdrop").classList.add("show");
}
function closeModal(){document.getElementById("modalBackdrop").classList.remove("show");editing=null;modalType=null}
async function saveRecord(form){
 const data=Object.fromEntries(new FormData(form).entries());
 if(modalType==="halls"){data.capacity=Number(data.capacity);data.rows=Number(data.rows||1);data.cols=Number(data.cols||data.capacity)}
 const type=modalType, id=editing;
 try{
   if(type==="students") await api(id?`/students/${encodeURIComponent(id)}`:'/students',{method:id?'PUT':'POST',body:JSON.stringify(data)});
   if(type==="exams") await api(id?`/exams/${encodeURIComponent(id)}`:'/exams',{method:id?'PUT':'POST',body:JSON.stringify(data)});
   if(type==="halls") await api(id?`/halls/${encodeURIComponent(id)}`:'/halls',{method:id?'PUT':'POST',body:JSON.stringify(data)});
   await loadDB();closeModal();render();toast(id?"Record updated in MySQL.":"Record created in MySQL.");
 }catch(err){toast(err.message)}
}
async function deleteRecord(type,id){
 const endpoint={students:'/students/',exams:'/exams/',halls:'/halls/'}[type];
 try{await api(endpoint+encodeURIComponent(id),{method:'DELETE'});await loadDB();render();toast("Record deleted from MySQL.")}catch(err){toast(err.message)}
}
async function runAllocation(form){
 const data=Object.fromEntries(new FormData(form).entries());
 try{
   let replace=false;
   if(db.allocations.some(a=>a.examId===data.examId)){if(!confirm("An allocation already exists for this examination. Replace it?"))return;replace=true}
   const result=await api('/allocations',{method:'POST',body:JSON.stringify({...data,replace})});
   await loadDB();
   document.getElementById("allocationOutput").innerHTML=`<section class="panel"><div class="panel-head"><div><h3 class="panel-title">Allocation completed</h3><p class="panel-sub">${esc(db.exams.find(e=>e.id===data.examId)?.name||'Examination')} · ${result.allocated} student seats assigned</p></div><span class="badge green">SAVED TO MYSQL</span></div><div class="stats-grid">${stat("Allocated",result.allocated,"✓","tone-green","Students assigned")}${stat("Halls used",result.halls_used,"▥","tone-blue","Venues utilized")}${stat("Unallocated",result.unallocated,"◷","tone-orange","Students remaining")}${stat("Available seats",result.available_seats,"♙","tone-purple","Remaining capacity")}</div><div class="table-wrap"><table><thead><tr><th>Roll number</th><th>Student</th><th>Hall</th><th>Seat</th></tr></thead><tbody>${result.allocations.slice(0,12).map(a=>`<tr><td>${esc(a.studentId)}</td><td>${esc(a.studentName)}</td><td>${esc(a.hallName)}</td><td><strong>${a.seatNo}</strong></td></tr>`).join("")}</tbody></table></div><div style="padding:15px"><button class="btn btn-primary" data-page="seating">View seating arrangement →</button></div></section>`;
   toast("Python allocation saved in MySQL.");renderAfterAllocationStats();
 }catch(err){toast(err.message)}
}
function renderAfterAllocationStats(){/* Result stays visible; navigation counts refresh on next page render. */}
async function lookupStudent(form){
 const roll=new FormData(form).get("roll").trim().toUpperCase(),result=document.getElementById("studentResult");
 try{
  const data=await api(`/students/${encodeURIComponent(roll)}/allocation`);const student=data.student;const a=data.allocations[0];const exam=a.exam;const hall=a.hall;
  result.className="result-card show";result.innerHTML=`<div class="result-head"><div><p class="eyebrow">SEATING CONFIRMATION</p><strong>${esc(exam.name)}</strong></div><span class="badge green">ALLOCATED</span></div><div class="result-body"><div class="result-item"><small>STUDENT NAME</small><strong>${esc(student.name)}</strong></div><div class="result-item"><small>ROLL NUMBER</small><strong>${esc(student.id)}</strong></div><div class="result-item"><small>EXAMINATION DATE</small><strong>${fmtDate(exam.date)}</strong></div><div class="result-item"><small>EXAMINATION TIME</small><strong>${esc(exam.start)} – ${esc(exam.end)}</strong></div><div class="result-item"><small>EXAMINATION HALL</small><strong>${esc(hall.name)}</strong></div><div class="result-item"><small>BUILDING</small><strong>${esc(hall.building)}</strong></div><div class="seat-highlight"><small>YOUR ALLOCATED SEAT</small><strong>${esc(a.seatNo)}</strong></div></div>`;
 }catch(err){result.className="result-card show";result.innerHTML=`<div class="result-body"><div class="notice" style="grid-column:1/-1;margin:0">${esc(err.message)}</div></div>`}
}
async function exportCSV(type){
 if(type==="allocations"){
  const examId=new URLSearchParams(location.search).get('exam')||db.exams[0]?.id;if(!examId){toast('Select an examination first.');return}
  try{const response=await fetch(`${API}/reports/exams/${encodeURIComponent(examId)}/csv`);if(!response.ok)throw new Error('CSV download failed');const blob=await response.blob();triggerDownload(blob,`${examId}_Seating.csv`);toast('CSV downloaded from MySQL.')}catch(err){toast(err.message)}return;
 }
 const rows=db[type]||[];if(!rows.length){toast("No records to export.");return}
 const keys=Object.keys(rows[0]),csv=[keys.join(","),...rows.map(r=>keys.map(k=>`"${String(r[k]??"").replace(/"/g,'""')}"`).join(","))].join("\n");download(csv,`${type}-technova.csv`,"text/csv");toast("CSV export downloaded.");
}
function triggerDownload(blob,name){const url=URL.createObjectURL(blob),a=document.createElement('a');a.href=url;a.download=name;document.body.appendChild(a);a.click();a.remove();setTimeout(()=>URL.revokeObjectURL(url),1000)}
async function downloadPdf(url){try{const response=await fetch(url);if(!response.ok){let msg='PDF download failed';try{msg=(await response.json()).error||msg}catch{}throw new Error(msg)}const blob=await response.blob();const disposition=response.headers.get('Content-Disposition')||'';const match=disposition.match(/filename="?([^";]+)"?/i);triggerDownload(blob,match?.[1]||'TechNova_Seating.pdf');toast('PDF generated from MySQL records.')}catch(err){toast(err.message)}}
function download(content,name,type){const a=document.createElement("a"),url=URL.createObjectURL(new Blob([content],{type}));a.href=url;a.download=name;a.click();URL.revokeObjectURL(url)}
function exportReport(){const lines=["TechNova Examination Seating Report",`Students,${db.students.length}`,`Examinations,${db.exams.length}`,`Halls,${db.halls.length}`,`Allocations,${db.allocations.length}`,"","Examination,Date,Allocated",...db.exams.map(e=>`${e.name},${e.date},${allocatedFor(e.id).length}`)];download(lines.join("\n"),"technova-report.csv","text/csv")}
document.addEventListener("click",e=>{
 const page=e.target.closest("[data-page]");if(page){e.preventDefault();currentPage=page.dataset.page;document.getElementById("sidebar").classList.remove("open");render();return}
 const add=e.target.closest("[data-add]");if(add){openModal(add.dataset.add);return}
 const edit=e.target.closest("[data-edit]");if(edit){openModal(edit.dataset.edit,edit.dataset.id);return}
 const del=e.target.closest("[data-delete]");if(del){if(confirm("Delete this record? This action cannot be undone."))deleteRecord(del.dataset.delete,del.dataset.id);return}
 const act=e.target.closest("[data-action]");if(act){const a=act.dataset.action;if(a==="export-students")exportCSV("students");if(a==="export-exams")exportCSV("exams");if(a==="export-report")exportReport();if(a==="print")window.print();if(a==="export-seating-csv")exportCSV("allocations");return}
 const logout=e.target.closest("[data-logout]");if(logout){api("/auth/logout",{method:"POST"}).then(()=>location.reload()).catch(err=>toast(err.message));return}
 const hallPdf=e.target.closest("[data-download-hall]");if(hallPdf){downloadPdf(`/api/reports/exams/${encodeURIComponent(hallPdf.dataset.downloadHall)}/halls/${encodeURIComponent(hallPdf.dataset.hall)}/pdf`);return}
 const allPdf=e.target.closest("[data-download-all]");if(allPdf){downloadPdf(`/api/reports/exams/${encodeURIComponent(allPdf.dataset.downloadAll)}/all-halls/pdf`);return}
 const view=e.target.closest("[data-view-exam]");if(view){currentPage="seating";render();return}
 if(e.target.closest(".close-modal"))closeModal();
});
document.getElementById("recordForm").addEventListener("submit",e=>{e.preventDefault();saveRecord(e.target)});
document.getElementById("modalBackdrop").addEventListener("click",e=>{if(e.target.id==="modalBackdrop")closeModal()});
document.addEventListener("submit",e=>{
 if(e.target.id==="allocationForm"){e.preventDefault();runAllocation(e.target)}
 if(e.target.id==="studentLookup"){e.preventDefault();lookupStudent(e.target)}
});
document.addEventListener("input",e=>{if(e.target.id==="tableSearch"){const q=e.target.value.toLowerCase();document.querySelectorAll("#tableBody tr").forEach(r=>r.style.display=r.innerText.toLowerCase().includes(q)?"":"none")}});
document.addEventListener("change",e=>{if(e.target.id==="seatExam"||e.target.id==="seatHall"){const exam=document.getElementById("seatExam").value,hall=document.getElementById("seatHall").value;history.replaceState(null,"",`?exam=${encodeURIComponent(exam)}&hall=${encodeURIComponent(hall)}`);render()}});
document.getElementById("mobileMenu").addEventListener("click",()=>document.getElementById("sidebar").classList.toggle("open"));
document.getElementById("notifyBtn").addEventListener("click",()=>toast("You're all caught up!"));
async function boot(){
 const gate=document.getElementById('loginGate');
 try{const auth=await api('/auth/me');if(!auth.authenticated){gate.classList.remove('hidden');return}await loadDB();render();document.querySelector('.demo-pill').innerHTML='<i></i> MYSQL CONNECTED';}
 catch(err){document.getElementById('content').innerHTML=`<section class="panel"><h2>Backend connection required</h2><p>${esc(err.message)}</p><p>Start Flask, initialize MySQL, then refresh this page.</p></section>`;}
}
document.getElementById('adminLoginForm').addEventListener('submit',async e=>{e.preventDefault();const data=Object.fromEntries(new FormData(e.target).entries());const error=document.getElementById('loginError');error.textContent='';try{await api('/auth/login',{method:'POST',body:JSON.stringify(data)});document.getElementById('loginGate').classList.add('hidden');await loadDB();render();document.querySelector('.demo-pill').innerHTML='<i></i> MYSQL CONNECTED';}catch(err){error.textContent=err.message}});
boot();
