(function(){
  const API_BASE = window.location.origin; // dynamic origin for cookie auth
  const qs = new URLSearchParams(window.location.search);
  const employeeId = qs.get('id');
  const form = document.getElementById('employee-form');
  const toastContainer = document.getElementById('toast-container');

  function toast(msg, type='info', timeout=3500){
    if(!toastContainer) return alert(msg);
    const el = document.createElement('div');
    el.className = `toast toast-${type}`;
    el.textContent = msg;
    toastContainer.appendChild(el);
    setTimeout(()=> el.remove(), timeout);
  }

  async function api(endpoint, options={}){
    const final = Object.assign({credentials:'include'}, options);
    final.headers = Object.assign({'Content-Type':'application/json'}, final.headers||{});
    const token = localStorage.getItem('access_token');
    if(token){ final.headers['Authorization'] = `Bearer ${token}`; }
    const url = endpoint.startsWith('http') ? endpoint : `${API_BASE}${endpoint}`;
    const res = await fetch(url, final);
    let data = {};
    try { data = await res.json(); } catch(_){}
    if(res.status === 401){
      toast('Unauthorized – please login','error');
      setTimeout(()=> window.location.href='/login.html', 1000);
      throw new Error('Unauthorized');
    }
    if(!res.ok){ throw new Error(data.detail || data.msg || data.message || res.statusText); }
    return data;
  }

  async function loadEmployee(){
    if(!employeeId) return; // create mode
    try {
      // Primary new endpoint
      let data = await api(`/api/employees/${employeeId}/`);
      // If legacy wrapper shape
      if(data && data.data) data = data.data; // unwrap wrapper
      const emp = data.id ? data : (data.employee || data);
      document.getElementById('employee-id').value = emp.id || '';
      document.getElementById('first-name').value = emp.first_name || '';
      document.getElementById('last-name').value = emp.last_name || '';
      document.getElementById('employee-email').value = emp.email || '';
      document.getElementById('position').value = emp.position || '';
      document.getElementById('department').value = emp.department || 'human_resources';
      document.getElementById('base-salary').value = emp.base_salary || '';
      document.getElementById('hire-date').value = emp.hire_date || '';
      document.getElementById('employment-status').value = emp.employment_status || emp.status || 'active';
      document.getElementById('bank-name').value = emp.bank_name || '';
      document.getElementById('account-number').value = emp.account_number || '';
      document.getElementById('routing-number').value = emp.routing_number || '';
      document.getElementById('account-holder-name').value = emp.account_holder_name || '';
      document.getElementById('page-mode').textContent = 'Edit';
      document.getElementById('mode-verb').textContent = 'update';
      document.getElementById('submit-btn').textContent = 'Update Employee';
    } catch(err){
      toast('Failed loading employee: ' + err.message, 'error');
    }
  }

  form.addEventListener('submit', async (e)=>{
    e.preventDefault();
    const payload = {
      first_name: document.getElementById('first-name').value,
      last_name: document.getElementById('last-name').value,
      email: document.getElementById('employee-email').value,
      position: document.getElementById('position').value,
      department: document.getElementById('department').value,
      base_salary: document.getElementById('base-salary').value,
      hire_date: document.getElementById('hire-date').value,
      employment_status: document.getElementById('employment-status').value,
      bank_name: document.getElementById('bank-name').value || 'TBD Bank',
      account_number: document.getElementById('account-number').value || '0000000000',
      routing_number: document.getElementById('routing-number').value || '000000000',
      account_holder_name: document.getElementById('account-holder-name').value || (document.getElementById('first-name').value + ' ' + document.getElementById('last-name').value)
    };

    const id = document.getElementById('employee-id').value;
    let endpoint = '/api/employees/';
    let method = 'POST';
    if(id){ endpoint += id + '/'; method='PUT'; }
    try {
      await api(endpoint, {method, body: JSON.stringify(payload)});
      toast('Employee ' + (id? 'updated':'created'), 'success');
      setTimeout(()=> window.location.href = '/dashboard_hr.html', 800);
    } catch(err){
      toast('Save failed: ' + err.message, 'error');
    }
  });

  loadEmployee();
})();
