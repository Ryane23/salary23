// HR Dashboard extracted script
// (Moved from inline <script> in dashboard_hr.html)

// Use the current origin so cookies (session, CSRF) line up even if user visits via 127.0.0.1 or a LAN host.
const API_BASE = window.location.origin; // dynamic base
let employees = [];
let toastsContainer = null;

function ensureToastContainer(){
    if(!toastsContainer){
        toastsContainer = document.createElement('div');
        toastsContainer.id = 'toast-container';
        toastsContainer.style.position='fixed';
        toastsContainer.style.top='16px';
        toastsContainer.style.right='16px';
        toastsContainer.style.zIndex='2000';
        document.body.appendChild(toastsContainer);
    }
}
function showToast(msg,type='info',timeout=3000){
    ensureToastContainer();
    const el=document.createElement('div');
    el.className='toast toast-'+type;
    el.textContent=msg;
    toastsContainer.appendChild(el);
    setTimeout(()=>{el.remove();},timeout);
}

async function apiFetch(endpoint, options = {}) {
    try {
        const finalOptions = Object.assign({credentials:'include'}, options);
        // Optional token support if stored (progressively enhance auth)
        const token = localStorage.getItem('access_token');
        finalOptions.headers = Object.assign({'Content-Type':'application/json'}, finalOptions.headers||{});
        if(token){ finalOptions.headers['Authorization'] = `Bearer ${token}`; }
        const url = endpoint.startsWith('http') ? endpoint : `${API_BASE}${endpoint}`;
        const res = await fetch(url, finalOptions);
        let data;
        try { data = await res.json(); } catch(_) { data = {}; }
        if (res.status === 401) {
            showToast('Unauthorized – please login again','error',5000);
            // Optionally redirect to login after short delay
            setTimeout(()=>{ window.location.href = '/login.html'; }, 1200);
            throw new Error('Unauthorized');
        }
        if (data.code === 403 || res.status === 403) {
            showToast('Permission denied','error');
            throw new Error('Permission denied');
        }
        if (!res.ok) {
            const msg = data.msg || data.message || res.statusText;
            showToast(msg,'error',5000);
            throw new Error(msg);
        }
        return data;
    } catch (err) {
        console.error('API call failed:', err);
        throw err;
    }
}

// Employees
async function loadEmployees(){
    try {
        console.debug('[HR] Loading employees from /api/employees');
        const data = await apiFetch('/api/employees');
        console.debug('[HR] Raw employees response:', data);
        // Accept multiple response shapes
        let list = [];
        if(Array.isArray(data)) list = data;
        else if(Array.isArray(data.employees)) list = data.employees;
        else if(Array.isArray(data.data)) list = data.data; // wrapper with data list
        else if(Array.isArray(data.results)) list = data.results;
        employees = list;
        console.debug('[HR] Normalized employee list length:', employees.length);
        renderEmployees(employees);
        populatePayrollEmployeeSelect();
        // If table still empty, inject diagnostic placeholder
        if(!employees.length){
            const tbody = document.querySelector('#employees-table tbody');
            if(tbody && !tbody.innerHTML.trim()){
                tbody.innerHTML = '<tr><td colspan="7" style="text-align:center;color:#777;">No employees returned by API</td></tr>';
            }
        }
    }catch(e){ console.error('Failed to load employees', e);
        const tbody = document.querySelector('#employees-table tbody');
        if(tbody){ tbody.innerHTML = '<tr><td colspan="7" style="text-align:center;color:#b00;">Error loading employees</td></tr>'; }
    }    
}
function populatePayrollEmployeeSelect(){
    const sel = document.getElementById('payroll-employee-select');
    if(!sel) return;
    sel.innerHTML = '<option value="">Select Employee</option>' + employees.map(e=>`<option value="${e.id}">${e.first_name} ${e.last_name}</option>`).join('');
}
function renderEmployees(list){
    const tbody = document.querySelector('#employees-table tbody');
    if(!tbody) return;
    tbody.innerHTML='';
    list.forEach(emp=>{
        tbody.innerHTML += `<tr>
            <td>${emp.id}</td>
            <td>${emp.first_name} ${emp.last_name}</td>
            <td>${emp.position}</td>
            <td>${emp.base_salary}</td>
            <td>${emp.hire_date}</td>
            <td><span class="status-badge ${emp.status}">${emp.status}</span></td>
            <td>
                <button onclick="editEmployee(${emp.id})">Edit</button>
                <button onclick="deleteEmployee(${emp.id})">Delete</button>
            </td>
        </tr>`;
    });
}
async function saveEmployee(){
    const id = document.getElementById('employee-id').value;
    const data = {
        first_name: document.getElementById('first-name').value,
        last_name: document.getElementById('last-name').value,
        email: document.getElementById('employee-email').value,
        position: document.getElementById('position').value,
        department: normalizeDepartment(document.getElementById('department') ? document.getElementById('department').value : 'human_resources'),
        base_salary: parseFloat(document.getElementById('base-salary').value || '0'),
        hire_date: document.getElementById('hire-date').value,
        employment_status: document.getElementById('status').value
    };
    let url = '/api/employees';
    let method = 'POST';
    if(id){ url += `/${id}`; method='PUT'; }
    try{
        const payload = Object.assign({
            bank_name: 'TBD Bank',
            account_number: '0000000000',
            routing_number: '000000000',
            account_holder_name: data.first_name + ' ' + data.last_name
        }, data);
        const res = await apiFetch(url, {method, body: JSON.stringify(payload), headers:{'Content-Type':'application/json'}});
        showToast('Employee '+ (id? 'updated':'created') +' successfully','success');
        closeModal();
        loadEmployees();
    }catch(e){ showToast('Failed to save employee: '+ e.message,'error',6000); }
}
function editEmployee(id){
    const emp = employees.find(e=>e.id===id); if(!emp) return;
    document.getElementById('employee-id').value = emp.id;
    document.getElementById('first-name').value = emp.first_name;
    document.getElementById('last-name').value = emp.last_name;
    document.getElementById('employee-email').value = emp.email;
    document.getElementById('position').value = emp.position;
    document.getElementById('base-salary').value = emp.base_salary;
    document.getElementById('hire-date').value = emp.hire_date;
    document.getElementById('status').value = emp.status;
    document.getElementById('modal-overlay').classList.remove('hidden');
}
async function deleteEmployee(id){
    if(!confirm('Are you sure you want to delete this employee?')) return;
    try { await apiFetch(`/api/employees/${id}`, {method:'DELETE'}); loadEmployees(); }
    catch(e){ console.error('Failed delete', e);}    
}
function openEmployeeModal(){
    document.getElementById('employee-form').reset();
    document.getElementById('employee-id').value='';
    document.getElementById('modal-overlay').classList.remove('hidden');
    document.getElementById('modal-title-employee').textContent='Add Employee';
}
function closeModal(type){
    if(type==='rules') return document.getElementById('rules-modal-overlay').classList.add('hidden');
    document.getElementById('modal-overlay').classList.add('hidden');
    const form = document.getElementById('employee-form'); if(form) form.reset();
    const hidden = document.getElementById('employee-id'); if(hidden) hidden.value='';
}
function normalizeDepartment(val){
    if(!val) return 'human_resources';
    const map = {hr:'human_resources'}; return map[val] || val;
}
function searchEmployees(query){
    const filtered = employees.filter(emp =>
        emp.first_name.toLowerCase().includes(query.toLowerCase()) ||
        emp.last_name.toLowerCase().includes(query.toLowerCase()) ||
        emp.position.toLowerCase().includes(query.toLowerCase())
    );
    renderEmployees(filtered);
}

// Payroll Rules
function openRulesModal(){
    document.getElementById('rules-modal-overlay').classList.remove('hidden');
    loadAndPopulatePayrollRules();
}
async function loadPayrollRules(){
    try { const res = await apiFetch('/payroll/rules/'); return res.data || res.rules || res || []; } catch(e){ return []; }
}
async function loadAndPopulatePayrollRules(){
    try{
        const rules = await loadPayrollRules();
        if(rules.length){
            const r = rules[0];
            document.getElementById('rules-id').value = r.id || '';
            document.getElementById('absence-penalty').value = r.absence_penalty_percentage || '0';
            document.getElementById('performance-bonus').value = r.performance_bonus_percentage || '0';
            document.getElementById('overtime-rate').value = r.overtime_rate || '1.5';
        }
    }catch(e){ showToast('Failed to load rules','error'); }
}
async function savePayrollRules(){
    try{
        const payload = {
            absence_penalty_percentage: document.getElementById('absence-penalty').value || '0',
            performance_bonus_percentage: document.getElementById('performance-bonus').value || '0',
            overtime_rate: document.getElementById('overtime-rate').value || '1.5'
        };
        await apiFetch('/payroll/rules/', {method:'POST', headers:{'Content-Type':'application/json'}, body:JSON.stringify(payload)});
        showToast('Rules saved','success');
        closeModal('rules');
    }catch(e){ showToast('Failed saving rules','error',5000); }
}

// Payroll Preparation
async function loadPayrollPreparation(){
    const month = document.getElementById('month-select').value;
    const year = document.getElementById('year-select').value;
    if(!month || !year){ showToast('Select month and year','info'); return; }
    try{
        const result = await apiFetch(`/payroll/preparation/?month=${month}&year=${year}`);
        const data = result.data || result;
        const rows = data.payroll_data || [];
        const tbody = document.querySelector('#preparation-table tbody');
        if(!tbody) return;
        tbody.innerHTML='';
        rows.forEach(r=>{
            tbody.innerHTML += `<tr>
                <td>${r.employee_name}</td>
                <td>${r.base_salary}</td>
                <td>${r.bonuses}</td>
                <td>${r.overtime_hours}</td>
                <td>${r.overtime_amount}</td>
                <td>${r.deductions}</td>
                <td>${r.gross_salary}</td>
                <td>${r.net_salary}</td>
                <td>${r.status}</td>
            </tr>`;
        });
        document.getElementById('total-employees').textContent = rows.length;
        document.getElementById('total-gross').textContent = '$'+ (data.summary?.total_gross || '0.00');
        document.getElementById('total-deductions').textContent = '$'+ (data.summary?.total_deductions || '0.00');
        document.getElementById('net-payroll').textContent = '$'+ (data.summary?.net_payroll || '0.00');
        document.getElementById('submit-btn').disabled = rows.length===0;
    }catch(e){ showToast('Failed to load preparation','error'); }
}
async function submitPayrollData(){
    const month = document.getElementById('month-select').value;
    const year = document.getElementById('year-select').value;
    try{ await apiFetch('/payroll/submissions/', {method:'POST', headers:{'Content-Type':'application/json'}, body:JSON.stringify({month, year})}); showToast('Submitted to Director','success'); }
    catch(e){ showToast('Submission failed','error'); }
}

// Payslips
async function generateAllPayslips(){
    try{ await apiFetch('/payroll/payslips/', {method:'POST', headers:{'Content-Type':'application/json'}, body:JSON.stringify({all:true})}); showToast('Payslips generation requested','success'); }
    catch(e){ showToast('Failed generating payslips','error'); }
}
async function loadPayslipsTable(){
    try{
        const resp = await apiFetch('/payroll/payslips/');
        const list = resp.results || resp.data || resp.payslips || resp || [];
        const tbody = document.querySelector('#payslips-table tbody'); if(!tbody) return;
        if(!Array.isArray(list)) return;
        tbody.innerHTML='';
        list.forEach(p=>{
            tbody.innerHTML += `<tr>
                <td>${p.employee_name || ''}</td>
                <td>${(p.month||'')+'/'+(p.year||'')}</td>
                <td>${p.gross_salary || ''}</td>
                <td>${p.net_salary || ''}</td>
                <td>${p.created_at || ''}</td>
                <td><button class='btn btn-sm' data-id='${p.id}' onclick='downloadPayslip(${p.id})'>PDF</button></td>
            </tr>`;
        });
    }catch(e){ showToast('Failed loading payslips','error'); }
}
function downloadPayslip(id){ showToast('PDF download not yet implemented','info'); }

// Analytics
async function loadEmployeeAnalytics(){
    try{
        const data = await apiFetch('/payroll/analytics/');
        document.getElementById('active-employees').textContent = data.active_employees || data.active || 0;
        document.getElementById('average-salary').textContent = '$'+ (data.average_salary || '0.00');
        document.getElementById('monthly-payroll').textContent = '$'+ (data.monthly_payroll || '0.00');
        document.getElementById('yearly-total').textContent = '$'+ (data.yearly_total || '0.00');
    }catch(e){ showToast('Failed loading analytics','error'); }
}

// Navigation
function setActiveSection(sectionKey){
    const mapping = {
        'employees': 'employees-section',
        'payroll-rules': 'payroll-rules-section',
        'payroll-preparation': 'payroll-preparation-section',
        'payroll-history': 'payroll-history-section',
        'payslips': 'payslips-section',
        'employee-analytics': 'employee-analytics-section'
    };
    Object.values(mapping).forEach(id=>{ const elem = document.getElementById(id); if(elem) elem.classList.add('hidden'); });
    document.querySelectorAll('.sidebar-nav .nav-item').forEach(a=>a.classList.remove('active'));
    const targetId = mapping[sectionKey];
    if(targetId){ const target = document.getElementById(targetId); if(target) target.classList.remove('hidden'); }
    const activeLink = document.querySelector(`.sidebar-nav .nav-item[data-section="${sectionKey}"]`);
    if(activeLink) activeLink.classList.add('active');
    const titleMap = {
        'employees': 'Employee Records',
        'payroll-rules': 'Payroll Rules',
        'payroll-preparation': 'Prepare Payroll',
        'payroll-history': 'Payroll History',
        'payslips': 'Payslips',
        'employee-analytics': 'Department Analytics'
    };
    const pageTitle = document.getElementById('page-title');
    if(pageTitle) pageTitle.textContent = titleMap[sectionKey] || 'Dashboard';
    switch(sectionKey){
        case 'employees': loadEmployees(); break;
        case 'payroll-rules': fetchAndRenderRulesTable(); break;
        case 'payroll-preparation': break; // manual load
        case 'payroll-history': loadPayrollHistory(); break;
        case 'payslips': loadPayslipsTable(); break;
                case 'employee-analytics':
                        ensureAnalyticsLayout();
                        if(typeof refreshAnalytics==='function') { refreshAnalytics(); }
                        else { loadEmployeeAnalytics(); }
                        break;
    }
}

// Dynamically inject analytics layout if template not yet updated
function ensureAnalyticsLayout(){
    const sec = document.getElementById('employee-analytics-section');
    if(!sec) return;
    // Detect if KPI container already present
    if(sec.querySelector('#analytics-kpi-cards')) return; // already built
    sec.classList.remove('hidden');
    sec.innerHTML = `
        <div class="w-full mx-auto p-4">
            <div class="mb-6 flex items-center justify-between">
                <h3 class="text-xl font-semibold text-gray-800">HR & Payroll Analytics</h3>
                <button onclick="refreshAnalytics()" class="px-3 py-1.5 rounded-md bg-indigo-600 text-white text-sm hover:bg-indigo-500 transition">Refresh</button>
            </div>
            <div class="grid gap-4 sm:grid-cols-2 xl:grid-cols-4 mb-8" id="analytics-kpi-cards">
                ${['Total Employees','Active Employees','Departments','Monthly Payroll Cost'].map((label,i)=>{
                    const ids=['kpi-total-employees','kpi-active-employees','kpi-departments','kpi-monthly-payroll'];
                    const subs=['Loaded from API','—','Distinct','Current Period'];
                    const colors=['text-gray-800','text-emerald-600','text-gray-800','text-indigo-600'];
                    return `<div class=\"rounded-xl bg-white shadow p-5 flex flex-col gap-2 border border-gray-100\"><div class=\"text-sm font-medium text-gray-500\">${label}</div><div id=\"${ids[i]}\" class=\"text-2xl font-semibold ${colors[i]}\">0</div><div id=\"${ids[i]}-sub\" class=\"text-xs text-gray-400\">${subs[i]}</div></div>`;
                }).join('')}
            </div>
            <div class="grid grid-cols-1 lg:grid-cols-2 gap-8 mb-10">
                <div class="rounded-2xl bg-white shadow border border-gray-100 p-5 flex flex-col">
                    <div class="flex items-center justify-between mb-4"><h4 class="text-lg font-medium text-gray-700">Payroll Cost per Department</h4><span class="text-xs text-gray-400" id="dept-chart-meta">Loading...</span></div>
                    <div class="relative h-72"><canvas id="deptPayrollChart"></canvas></div>
                </div>
                <div class="rounded-2xl bg-white shadow border border-gray-100 p-5 flex flex-col">
                    <div class="flex items-center justify-between mb-4"><h4 class="text-lg font-medium text-gray-700">Monthly Salary Trend</h4><span class="text-xs text-gray-400" id="trend-chart-meta">Loading...</span></div>
                    <div class="relative h-72"><canvas id="monthlyTrendChart"></canvas></div>
                </div>
            </div>
            <div class="hidden" id="legacy-metrics">
                <p id="active-employees">0</p>
                <p id="average-salary">$0.00</p>
                <p id="monthly-payroll">$0.00</p>
                <p id="yearly-total">$0.00</p>
            </div>
        </div>`;
    ensureTailwind();
    ensureChartJs().then(()=>{ if(typeof refreshAnalytics==='function') refreshAnalytics(); });
}

// Ensure Tailwind (for dev robustness if template missing script)
function ensureTailwind(){
    if(document.querySelector('script[src*="tailwind"]')) return;
    const s=document.createElement('script'); s.src='https://cdn.tailwindcss.com'; document.head.appendChild(s);
}
// Ensure Chart.js loaded
function ensureChartJs(){
    return new Promise(resolve=>{
        if(window.Chart){ return resolve(); }
        const s=document.createElement('script');
        s.src='https://cdn.jsdelivr.net/npm/chart.js@4.4.1/dist/chart.umd.min.js';
        s.onload=()=>resolve();
        document.head.appendChild(s);
    });
}

document.addEventListener('DOMContentLoaded', ()=>{
    // Attach listeners
    document.querySelectorAll('.sidebar-nav .nav-item').forEach(link => {
        link.addEventListener('click', function(e){ e.preventDefault(); setActiveSection(this.getAttribute('data-section')); });
    });
    // Initial load
        injectSkeletons();
        prefetchAllDashboardData();
});

// Rapid prefetch of all dashboard data in parallel so sections have content when user clicks
async function prefetchAllDashboardData(){
    try {
        await Promise.all([
            (async()=>{ try{ await loadEmployees(); }catch(_){}})(),
            (async()=>{ try{ await fetchAndRenderRulesTable(); }catch(_){}})(),
            (async()=>{ try{ await loadPayrollHistory(); }catch(_){}})(),
            (async()=>{ try{ await loadPayslipsTable(); }catch(_){}})(),
            (async()=>{ try{ if(typeof refreshAnalytics==='function') await refreshAnalytics(); else await loadEmployeeAnalytics(); }catch(_){}})()
        ]);
        removeSkeletons();
    } catch(err){ console.warn('Prefetch encountered issues', err); removeSkeletons(); }
}

function injectSkeletons(){
    // Employees
    const empBody = document.querySelector('#employees-table tbody');
    if(empBody) empBody.innerHTML = '<tr><td colspan="7"><div class="dash-skel"></div></td></tr>';
    const rulesBody = document.querySelector('#rules-table tbody');
    if(rulesBody) rulesBody.innerHTML = '<tr><td colspan="5"><div class="dash-skel"></div></td></tr>';
    const histBody = document.querySelector('#history-table tbody');
    if(histBody) histBody.innerHTML = '<tr><td colspan="8"><div class="dash-skel"></div></td></tr>';
    const payBody = document.querySelector('#payslips-table tbody');
    if(payBody) payBody.innerHTML = '<tr><td colspan="6"><div class="dash-skel"></div></td></tr>';
}
function removeSkeletons(){
    document.querySelectorAll('.dash-skel').forEach(s=>{
        const td = s.closest('td'); if(td){ /* leave whatever loaders replaced */ }
    });
}

async function fetchAndRenderRulesTable(){
    try{
        const rules = await loadPayrollRules();
        const tbody = document.querySelector('#rules-table tbody'); if(!tbody) return;
        tbody.innerHTML='';
        (rules||[]).forEach(r=>{
            tbody.innerHTML += `<tr>
                <td>${r.department || 'All'}</td>
                <td>${r.absence_penalty_percentage ?? '0'}</td>
                <td>${r.performance_bonus_percentage ?? '0'}</td>
                <td>${r.overtime_rate ?? '1.5'}</td>
                <td>${r.updated_at || r.created_at || ''}</td>
            </tr>`;
        });
    }catch(e){ showToast('Failed loading rules','error'); }
}
async function loadPayrollHistory(){
    try{
        const subs = await apiFetch('/payroll/submissions/');
        const data = subs.results || subs.data || subs;
        const list = Array.isArray(data)?data:(data.submissions||[]);
        const tbody = document.querySelector('#history-table tbody'); if(!tbody) return;
        tbody.innerHTML='';
        list.forEach(s=>{
            tbody.innerHTML += `<tr>
                <td>${s.id || ''}</td>
                <td>${s.department || 'All'}</td>
                <td>${(s.month||'')+'/'+(s.year||'')}</td>
                <td>${s.total_amount || s.total || ''}</td>
                <td>${s.status || ''}</td>
                <td>${s.submitted_by || ''}</td>
                <td>${s.reviewed_by || ''}</td>
                <td>${s.created_at || s.submitted_at || ''}</td>
            </tr>`;
        });
    }catch(e){ showToast('Failed loading history','error'); }
}

// Payroll creation form logic
async function createPayrollFromForm(){
    const empId = document.getElementById('payroll-employee-select').value;
    const month = document.getElementById('payroll-month').value;
    const year = document.getElementById('payroll-year').value;
    const baseSalary = document.getElementById('payroll-base-salary').value;
    const bonuses = document.getElementById('payroll-bonuses').value || '0.00';
    const deductions = document.getElementById('payroll-deductions').value || '0.00';
    const overtimeHours = document.getElementById('payroll-overtime-hours').value || '0.00';
    const overtimeAmount = document.getElementById('payroll-overtime-amount').value || '0.00';
    if(!empId || !month || !year){ showToast('Employee, month and year required','info'); return; }
    try {
        const payload = {
            employee: parseInt(empId),
            month: parseInt(month),
            year: parseInt(year),
            base_salary: baseSalary || '0.00',
            bonuses: bonuses,
            deductions: deductions,
            overtime_hours: overtimeHours,
            overtime_amount: overtimeAmount,
            gross_salary: (parseFloat(baseSalary||0) + parseFloat(bonuses||0) + parseFloat(overtimeAmount||0)).toFixed(2),
            net_salary: (parseFloat(baseSalary||0) + parseFloat(bonuses||0) + parseFloat(overtimeAmount||0) - parseFloat(deductions||0)).toFixed(2),
            status: 'draft'
        };
        await apiFetch('/payroll/payroll/', {method:'POST', headers:{'Content-Type':'application/json'}, body: JSON.stringify(payload)});
        showToast('Payroll entry created','success');
        // Optionally refresh preparation if period matches
    }catch(e){ showToast('Failed to create payroll: '+ e.message,'error'); }
}
window.createPayrollFromForm = createPayrollFromForm;

// Export key functions to window for inline handlers still present
window.openEmployeeModal = openEmployeeModal;
window.saveEmployee = saveEmployee;
window.editEmployee = editEmployee;
window.deleteEmployee = deleteEmployee;
window.generateAllPayslips = generateAllPayslips;
window.loadPayrollPreparation = loadPayrollPreparation;
window.submitPayrollData = submitPayrollData;
window.openRulesModal = openRulesModal;
window.savePayrollRules = savePayrollRules;
window.downloadPayslip = downloadPayslip;
window.setActiveSection = setActiveSection;
// ...existing code augmentation start...
if(!window.__HR_DASHBOARD_ENHANCED__){
  window.__HR_DASHBOARD_ENHANCED__ = true;
  console.debug('Enhancing HR dashboard loaders');
  const _origApiFetch = apiFetch;
  apiFetch = async function(endpoint, opts){
    const data = await _origApiFetch(endpoint, opts);
    return data; // keep logging inside original
  };
  // Replace loaders with more defensive versions
  loadEmployees = async function(){
    try{
      const data = await apiFetch('/api/employees');
      let list=[];
      if(Array.isArray(data)) list=data; else if(Array.isArray(data.employees)) list=data.employees; else if(Array.isArray(data.data)) list=data.data; else if(Array.isArray(data.results)) list=data.results;
      employees=list;
      renderEmployees(employees);
      if(typeof populatePayrollEmployeeSelect==='function') populatePayrollEmployeeSelect();
    }catch(e){ console.error('Employees load failed', e); const tbody=document.querySelector('#employees-table tbody'); if(tbody) tbody.innerHTML='<tr><td colspan="7">Error loading employees</td></tr>'; }
  };
  const oldRenderEmployees = renderEmployees;
  renderEmployees = function(list){
    const tbody=document.querySelector('#employees-table tbody'); if(!tbody) return;
    tbody.innerHTML='';
    if(!Array.isArray(list) || !list.length){ tbody.innerHTML='<tr><td colspan="7" style="text-align:center;color:#666;">No employees found.</td></tr>'; return; }
    oldRenderEmployees(list);
  };
  loadEmployeeAnalytics = async function(){
    try{ const raw = await apiFetch('/payroll/analytics/'); const data = raw.data||raw; const ae=document.getElementById('active-employees'); if(ae) ae.textContent=data.active_employees||data.active||0; const av=document.getElementById('average-salary'); if(av) av.textContent='$'+(data.average_salary||'0.00'); const mp=document.getElementById('monthly-payroll'); if(mp) mp.textContent='$'+(data.monthly_payroll||data.monthly_total||'0.00'); const yt=document.getElementById('yearly-total'); if(yt) yt.textContent='$'+(data.yearly_total||data.year_total||'0.00'); }
    catch(e){ console.error('Analytics load failed', e); }
  };
  fetchAndRenderRulesTable = async function(){
    try{ const raw = await loadPayrollRules(); const rules = raw.data||raw.rules||raw; const arr=Array.isArray(rules)?rules:(Array.isArray(raw)?raw:[]); const tbody=document.querySelector('#rules-table tbody'); if(!tbody) return; tbody.innerHTML=''; if(!arr.length){ tbody.innerHTML='<tr><td colspan="5" style="text-align:center;color:#666;">No rules found.</td></tr>'; return;} arr.forEach(r=>{ tbody.innerHTML += `<tr><td>${r.department||'All'}</td><td>${r.absence_penalty_percentage??'0'}</td><td>${r.performance_bonus_percentage??'0'}</td><td>${r.overtime_rate??'1.5'}</td><td>${r.updated_at||r.created_at||''}</td></tr>`; }); }
    catch(e){ console.error('Rules load failed', e); }
  };
  loadPayrollHistory = async function(){
    try{ const subs = await apiFetch('/payroll/submissions/'); const body=subs.data||subs.submissions||subs; const list=Array.isArray(body)?body:(Array.isArray(subs.results)?subs.results:[]); const tbody=document.querySelector('#history-table tbody'); if(!tbody) return; tbody.innerHTML=''; if(!list.length){ tbody.innerHTML='<tr><td colspan="8" style="text-align:center;color:#666;">No submissions.</td></tr>'; return;} list.forEach(s=>{ tbody.innerHTML += `<tr><td>${s.id||''}</td><td>${s.department||'All'}</td><td>${(s.month||'')+'/'+(s.year||'')}</td><td>${s.total_amount||s.total||''}</td><td>${s.status||''}</td><td>${s.submitted_by||''}</td><td>${s.reviewed_by||''}</td><td>${s.created_at||s.submitted_at||''}</td></tr>`; }); }
    catch(e){ console.error('History load failed', e); }
  };
  loadPayslipsTable = async function(){
    try{ const resp=await apiFetch('/payroll/payslips/'); const list=resp.data||resp.payslips||resp.results||resp; const arr=Array.isArray(list)?list:[]; const tbody=document.querySelector('#payslips-table tbody'); if(!tbody) return; tbody.innerHTML=''; if(!arr.length){ tbody.innerHTML='<tr><td colspan="6" style="text-align:center;color:#666;">No payslips.</td></tr>'; return;} arr.forEach(p=>{ tbody.innerHTML += `<tr><td>${p.employee_name||p.employee||''}</td><td>${(p.month||'')+'/'+(p.year||'')}</td><td>${p.gross_salary||''}</td><td>${p.net_salary||''}</td><td>${p.created_at||''}</td><td><button class='btn btn-sm' onclick='downloadPayslip(${p.id})'>PDF</button></td></tr>`; }); }
    catch(e){ console.error('Payslips load failed', e); }
  };
  // Force initial render if nothing visible
  if(document.readyState==='complete' || document.readyState==='interactive'){
    try{ setActiveSection('employees'); }catch(_){ loadEmployees(); }
  } else {
    document.addEventListener('DOMContentLoaded', ()=>{ try{ setActiveSection('employees'); }catch(_){ loadEmployees(); } });
  }
}
// ...existing code augmentation end...
