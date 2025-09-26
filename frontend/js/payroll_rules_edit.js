(function(){
  const API_BASE = window.location.origin; // dynamic origin for session auth
  const qs = new URLSearchParams(window.location.search);
  const deptOverride = qs.get('department');
  const form = document.getElementById('rules-form');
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
    if(!res.ok){ throw new Error(data.detail || data.error || data.msg || res.statusText); }
    return data;
  }

  async function loadRules(){
    try {
      const data = await api('/payroll/rules/');
      const list = Array.isArray(data) ? data : (data.data || data.rules || []);
      const dept = deptOverride || document.getElementById('department').value;
      const match = list.find(r => r.department === dept) || list[0];
      if(match){
        document.getElementById('department').value = match.department;
        document.getElementById('absence-penalty').value = match.absence_penalty_percentage || '0';
        document.getElementById('performance-bonus').value = match.performance_bonus_percentage || '0';
        document.getElementById('overtime-rate').value = match.overtime_rate || '1.5';
      }
    } catch(err){
      toast('Failed loading rules: ' + err.message, 'error');
    }
  }

  form.addEventListener('submit', async (e)=>{
    e.preventDefault();
    const payload = {
      department: document.getElementById('department').value,
      absence_penalty_percentage: document.getElementById('absence-penalty').value || '0',
      performance_bonus_percentage: document.getElementById('performance-bonus').value || '0',
      overtime_rate: document.getElementById('overtime-rate').value || '1.5'
    };
    try {
      await api('/payroll/rules/', {method:'POST', body: JSON.stringify(payload)});
      toast('Rules saved', 'success');
      setTimeout(()=> window.location.href='/dashboard_hr.html#payroll-rules', 800);
    } catch(err){
      toast('Save failed: ' + err.message, 'error');
    }
  });

  document.getElementById('department').addEventListener('change', loadRules);
  loadRules();
})();
