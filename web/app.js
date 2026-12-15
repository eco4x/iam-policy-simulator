const state = { data: null };
const $ = (selector, root = document) => root.querySelector(selector);
const $$ = (selector, root = document) => [...root.querySelectorAll(selector)];
const escapeHTML = (value = '') => String(value).replace(/[&<>"']/g, char => ({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[char]));
const initials = name => String(name).split(/[._ -]/).filter(Boolean).slice(0,2).map(part => part[0]).join('').toUpperCase();
const fmtTime = value => { const date = new Date(value); return Number.isNaN(+date) ? '—' : date.toLocaleString([], {month:'short',day:'numeric',hour:'2-digit',minute:'2-digit',hour12:false,timeZone:'UTC'}) + ' UTC'; };

async function api(path, options = {}) {
  const response = await fetch(path, { ...options, headers: { 'Content-Type':'application/json', ...(options.headers || {}) } });
  const data = await response.json().catch(() => ({}));
  if (!response.ok) throw new Error(data.error || `Request failed (${response.status})`);
  return data;
}
async function refresh(quiet = true) {
  try { state.data = await api('/api/state'); render(); }
  catch (error) { if (!quiet) toast(error.message, true); }
}
function toast(message, error = false) {
  const box = document.createElement('div'); box.className = `toast${error ? ' error' : ''}`; box.textContent = message;
  $('#toast-region').append(box); setTimeout(() => box.remove(), 3600);
}
function go(page) {
  const valid = ['overview','directory','simulator','helpdesk','audit']; if (!valid.includes(page)) page = 'overview';
  $$('.page').forEach(el => el.classList.toggle('active-page', el.id === `page-${page}`));
  $$('.nav-link').forEach(el => el.classList.toggle('active', el.dataset.page === page));
  const title = ({overview:'Overview',directory:'Identity directory',simulator:'Access simulator',helpdesk:'IT service desk',audit:'Audit trail'})[page];
  $('#page-crumb').textContent = title; document.title = `${title} — Identity Lab`;
  $('#sidebar').classList.remove('sidebar-open'); $('#menu-toggle').setAttribute('aria-expanded','false');
  history.replaceState(null, '', `#${page}`); window.scrollTo({top:0,behavior:'smooth'});
}
function render() {
  if (!state.data) return;
  const {users, roles, tickets, audit, metrics} = state.data;
  $('#nav-pending').textContent = metrics.pending_requests;
  renderMetrics(metrics, tickets); renderUsers(users); renderRoles(roles); renderSelects(users, roles); renderTickets(tickets); renderAudit(audit);
  renderAttention(tickets, users);
  $('#directory-summary').innerHTML = `<span class="summary-chip"><strong>${metrics.identities}</strong> identities</span><span class="summary-chip"><strong>${metrics.active}</strong> active</span><span class="summary-chip"><strong>${metrics.identities - metrics.active}</strong> disabled</span><span class="summary-chip"><strong>${roles.length}</strong> role templates</span>`;
  $('#ticket-stats').innerHTML = `<div class="ticket-stat"><strong>${tickets.filter(t=>t.status==='pending').length}</strong><span>Pending review</span></div><div class="ticket-stat"><strong>${tickets.filter(t=>t.status==='approved').length}</strong><span>Approved</span></div><div class="ticket-stat"><strong>${tickets.filter(t=>t.status==='resolved'||t.status==='rejected').length}</strong><span>Completed</span></div>`;
  $('#queue-label').textContent = `${tickets.filter(t=>t.status==='pending').length} awaiting review`;
  const next = location.hash.slice(1); if (next && $(`#page-${next}`)) go(next);
}
function renderMetrics(m, tickets) {
  const cards = [
    ['Identities',m.identities,'directory','⌕','icon-purple','In the training directory'],
    ['Active accounts',m.active,'directory','◎','icon-green',`${m.identities ? Math.round(m.active/m.identities*100) : 0}% of simulated identities`],
    ['Defined roles',m.roles,'directory','◇','icon-blue','Permission bundles by job function'],
    ['Access requests',m.pending_requests,'helpdesk','▤','icon-amber','Waiting for helpdesk review']
  ];
  $('#metrics-grid').innerHTML = cards.map(([label,value,page,icon,color,caption])=>`<button class="metric-card" data-go="${page}"><div class="metric-top"><span>${label}</span><span class="metric-icon ${color}">${icon}</span></div><div class="metric-value">${value}<span class="metric-caption">${caption}</span></div></button>`).join('');
}
function renderAttention(tickets, users) {
  const pending = tickets.filter(t=>t.status==='pending');
  const disabled = users.filter(u=>!u.active);
  const rows = [];
  pending.slice(0,2).forEach(t=>rows.push(`<div class="attention-row"><span class="attention-icon">▤</span><span class="attention-copy"><strong>Request awaiting review</strong><small>${escapeHTML(t.id)} · ${escapeHTML(t.subject)}</small></span><button data-go="helpdesk">Review →</button></div>`));
  if(disabled.length) rows.push(`<div class="attention-row"><span class="attention-icon attention-danger">⊘</span><span class="attention-copy"><strong>${disabled.length} disabled ${disabled.length===1?'identity':'identities'}</strong><small>Verify leaver access has been revoked.</small></span><button data-go="directory">Review →</button></div>`);
  if(!rows.length) rows.push('<div class="empty-state">All caught up. Continue exploring the simulator.</div>');
  $('#attention-list').innerHTML = rows.join('');
}
function renderUsers(users) {
  const query = ($('#user-search')?.value || '').toLowerCase();
  const filtered = users.filter(u => `${u.username} ${u.roles.join(' ')} ${u.effective_permissions.join(' ')}`.toLowerCase().includes(query));
  $('#users-table').innerHTML = filtered.length ? filtered.map((u,i)=>`<tr><td><div class="identity-cell"><span class="avatar-sm avatar-${i%5}">${escapeHTML(initials(u.username))}</span><span><strong>${escapeHTML(u.username)}</strong><small>${u.active?'Standard identity':'Account blocked'}</small></span></div></td><td>${u.roles.length?u.roles.map(r=>`<span class="role-badge">${escapeHTML(r)}</span>`).join(''):'<span class="permission-chip">No roles</span>'}</td><td><span class="status ${u.active?'status-active':'status-disabled'}">${u.active?'Active':'Disabled'}</span></td><td>${u.effective_permissions.length?u.effective_permissions.slice(0,3).map(p=>`<span class="permission-chip">${escapeHTML(p)}</span>`).join('')+(u.effective_permissions.length>3?` <span class="permission-chip">+${u.effective_permissions.length-3}</span>`:''):'<span class="permission-chip">None</span>'}</td><td><button class="row-action" data-manage-user="${escapeHTML(u.username)}">Manage access</button><br><button class="row-action ${u.active?'row-action-danger':'row-action-enabled'}" data-toggle-user="${escapeHTML(u.username)}" data-active="${u.active}">${u.active?'Disable':'Enable'} account</button></td></tr>`).join('') : '<tr><td class="empty-table" colspan="5">No identities match this search.</td></tr>';
}
function renderRoles(roles) {
  $('#roles-grid').innerHTML = roles.length ? roles.map(role=>`<article class="panel role-card"><div class="role-head"><span class="role-name">${escapeHTML(role.name)}</span><span class="role-count">${role.member_count} ${role.member_count===1?'member':'members'}</span></div><p>Role grants permissions to assigned identities.</p><div>${role.permissions.length?role.permissions.map(p=>`<span class="permission-chip">${escapeHTML(p)}</span>`).join(''):'<span class="permission-chip">No permissions</span>'}</div><div class="role-card-actions"><small>${role.permissions.length} ${role.permissions.length===1?'permission':'permissions'}</small><button class="role-edit" data-edit-role="${escapeHTML(role.name)}">Edit permissions</button></div></article>`).join('') : '<div class="panel role-card">No roles yet. Create a role to get started.</div>';
}
function renderSelects(users, roles) {
  const options = (items, selected, label) => items.length ? items.map(item=>`<option value="${escapeHTML(item)}" ${item===selected?'selected':''}>${escapeHTML(item)}</option>`).join('') : `<option value="">${label}</option>`;
  const checkUser = $('#check-user'), checkPermission = $('#check-permission'), requester=$('#ticket-requester'), roleSelect=$('#ticket-role');
  const previousUser = checkUser.value, previousPerm=checkPermission.value, previousReq=requester.value, previousRole=roleSelect.value;
  checkUser.innerHTML=options(users.map(u=>u.username),previousUser,'No identities yet');
  const permissions=[...new Set(roles.flatMap(r=>r.permissions))].sort();
  checkPermission.innerHTML=options(permissions,previousPerm,'Create a role permission first');
  requester.innerHTML=options(users.map(u=>u.username),previousReq,'Create an identity first');
  roleSelect.innerHTML='<option value="">No role — general support</option>'+roles.map(r=>`<option value="${escapeHTML(r.name)}" ${r.name===previousRole?'selected':''}>${escapeHTML(r.name)}</option>`).join('');
}
function renderTickets(tickets) {
  const sorted=[...tickets].sort((a,b)=>new Date(b.created_at)-new Date(a.created_at));
  $('#ticket-list').innerHTML=sorted.length?sorted.map(t=>`<article class="ticket-card"><div class="ticket-topline"><span class="ticket-id">${escapeHTML(t.id)}</span><span class="ticket-status ${escapeHTML(t.status)}">${escapeHTML(t.status)}</span></div><h4>${escapeHTML(t.subject)}</h4><div class="ticket-meta">${escapeHTML(t.requester)} · ${escapeHTML(t.category)} · ${fmtTime(t.created_at)}</div>${t.details?`<p class="ticket-details">${escapeHTML(t.details)}</p>`:''}${t.requested_role?`<span class="ticket-role">Role requested: ${escapeHTML(t.requested_role)}</span>`:''}${t.status==='pending'?`<div class="ticket-actions"><button class="tiny-button approve" data-ticket-action="approved" data-ticket-id="${escapeHTML(t.id)}">${t.requested_role?'Approve & grant role':'Approve request'}</button><button class="tiny-button reject" data-ticket-action="rejected" data-ticket-id="${escapeHTML(t.id)}">Reject</button>${!t.requested_role?`<button class="tiny-button" data-ticket-action="resolved" data-ticket-id="${escapeHTML(t.id)}">Resolve</button>`:''}</div>`:''}</article>`).join(''):'<div class="empty-tickets">No tickets yet. Log a fictional support request to practice the workflow.</div>';
}
function renderAudit(events) {
  const query=($('#audit-search')?.value||'').toLowerCase();
  const filtered=events.filter(e=>Object.values(e).join(' ').toLowerCase().includes(query));
  $('#audit-table').innerHTML=filtered.length?filtered.map(e=>`<tr><td>${fmtTime(e.timestamp)}</td><td>${escapeHTML(e.actor||'system')}</td><td>${escapeHTML(e.action.replaceAll('_',' '))}</td><td>${escapeHTML(e.target)}</td><td><span class="result-pill ${e.result==='granted'?'result-granted':e.result==='denied'?'result-denied':e.result==='pending'?'result-pending':e.result==='success'?'result-success':'result-muted'}">${escapeHTML(e.result)}</span></td></tr>`).join(''):'<tr><td colspan="5" class="empty-table">No matching events.</td></tr>';
  $('#audit-empty').hidden=filtered.length>0; $('#event-count').textContent=events.length;
}
function showDecision(result, username, permission) {
  const allowed=result.allowed;
  $('#decision-panel').innerHTML=`<div class="decision-result"><span class="section-kicker">POLICY DECISION · ${allowed?'PERMIT':'DENY'}</span><div class="decision-status ${allowed?'allow':'deny'}">${allowed?'ACCESS GRANTED':'ACCESS DENIED'}</div><p class="decision-desc">${escapeHTML(result.reason)}</p><div class="decision-facts"><div class="decision-fact"><span>Identity</span><strong>${escapeHTML(username)}</strong></div><div class="decision-fact"><span>Requested permission</span><strong>${escapeHTML(permission)}</strong></div><div class="decision-fact"><span>Matched role</span><strong>${escapeHTML(result.matched_role||'None')}</strong></div><div class="decision-fact"><span>Evaluation model</span><strong>RBAC · deny by default</strong></div></div><div class="policy-rule"><strong>Instructor prompt</strong>Explain which account state or role grant caused this result. What least-privilege change would be appropriate?</div></div>`;
}
function openRoleManager(username) {
  const user=state.data.users.find(u=>u.username===username); if(!user)return;
  $('#roles-dialog-title').textContent=`Access · ${username}`;
  $('#roles-dialog-copy').textContent=`Assigned roles inherit their permissions. ${user.active?'Review each assignment and remove anything not needed.':'This account is disabled; re-enabling it would restore its role-based access.'}`;
  $('#roles-options').innerHTML=state.data.roles.map(role=>{const assigned=user.roles.includes(role.name);return `<div class="role-option"><span><strong>${escapeHTML(role.name)}</strong><small>${role.permissions.length?escapeHTML(role.permissions.join(', ')):'No permissions'}</small></span><button class="tiny-button ${assigned?'reject':'approve'}" data-role-toggle="${escapeHTML(role.name)}" data-user="${escapeHTML(username)}" data-assigned="${assigned}">${assigned?'Remove role':'Assign role'}</button></div>`}).join('')||'<p class="empty-state">Create roles before assigning access.</p>';
  $('#roles-dialog').showModal();
}
function openPermissionManager(roleName) {
  const role=state.data.roles.find(item=>item.name===roleName); if(!role)return;
  $('#permissions-title').textContent=`Permissions · ${roleName}`;
  $('#permission-list').innerHTML=role.permissions.length?role.permissions.map(permission=>`<div class="role-option"><span><strong>${escapeHTML(permission)}</strong><small>Granted to every identity assigned this role</small></span><button class="tiny-button reject" data-remove-permission="${escapeHTML(permission)}" data-role="${escapeHTML(roleName)}">Remove</button></div>`).join(''):'<p class="empty-state">No permissions yet. Add the minimum required permission below.</p>';
  $('#permissions-form').dataset.role=roleName;
  $('#permissions-dialog').showModal();
}
function goScenario(type) {
  const scenarios={former:['former.user','reports:read'],overreach:['amara.n','iam:roles:manage'],legitimate:['daniel.k','reports:read']};
  const [user,permission]=scenarios[type]||[]; if(!user)return;
  go('simulator'); $('#check-user').value=user; $('#check-permission').value=permission; $('#check-form').requestSubmit();
}

$('#menu-toggle').addEventListener('click',()=>{const open=$('#sidebar').classList.toggle('sidebar-open');$('#menu-toggle').setAttribute('aria-expanded',String(open));});
$('#refresh-button').addEventListener('click',()=>refresh(false));
document.addEventListener('click',async event=>{
  const page=event.target.closest('[data-page]'); if(page){event.preventDefault();go(page.dataset.page);return;}
  const jump=event.target.closest('[data-go]');if(jump){go(jump.dataset.go);return;}
  const scenario=event.target.closest('[data-scenario]');if(scenario){goScenario(scenario.dataset.scenario);return;}
  const manage=event.target.closest('[data-manage-user]');if(manage){openRoleManager(manage.dataset.manageUser);return;}
  const toggle=event.target.closest('[data-toggle-user]');if(toggle){try{await api(`/api/users/${encodeURIComponent(toggle.dataset.toggleUser)}/status`,{method:'PATCH',body:JSON.stringify({active:toggle.dataset.active!=='true'})});await refresh();toast(`Account ${toggle.dataset.active==='true'?'disabled':'enabled'} in the simulator.`)}catch(e){toast(e.message,true)}return;}
  const edit=event.target.closest('[data-edit-role]');if(edit){openPermissionManager(edit.dataset.editRole);return;}
  const removePermission=event.target.closest('[data-remove-permission]');if(removePermission){try{await api(`/api/roles/${encodeURIComponent(removePermission.dataset.role)}/permissions`,{method:'DELETE',body:JSON.stringify({permission:removePermission.dataset.removePermission})});await refresh();openPermissionManager(removePermission.dataset.role);toast('Permission revoked from role.')}catch(e){toast(e.message,true)}return;}
  const roleToggle=event.target.closest('[data-role-toggle]');if(roleToggle){try{await api(`/api/users/${encodeURIComponent(roleToggle.dataset.user)}/roles`,{method:roleToggle.dataset.assigned==='true'?'DELETE':'POST',body:JSON.stringify({role:roleToggle.dataset.roleToggle})});await refresh();openRoleManager(roleToggle.dataset.user);toast(roleToggle.dataset.assigned==='true'?'Role assignment revoked.':'Role assigned.')}catch(e){toast(e.message,true)}return;}
  const ticketAction=event.target.closest('[data-ticket-action]');if(ticketAction){ticketAction.disabled=true;try{await api(`/api/tickets/${encodeURIComponent(ticketAction.dataset.ticketId)}`,{method:'PATCH',body:JSON.stringify({status:ticketAction.dataset.ticketAction})});await refresh();toast(ticketAction.dataset.ticketAction==='approved'?'Request approved and role fulfilled.':ticketAction.dataset.ticketAction==='rejected'?'Request rejected.':'Ticket resolved.')}catch(e){toast(e.message,true);ticketAction.disabled=false}return;}
});
$('#user-search').addEventListener('input',()=>renderUsers(state.data?.users||[]));
$('#audit-search').addEventListener('input',()=>renderAudit(state.data?.audit||[]));
$('#add-user-button').addEventListener('click',()=>$('#user-dialog').showModal());
$('#add-role-button').addEventListener('click',()=>$('#role-dialog').showModal());
$('#new-ticket-button').addEventListener('click',()=>$('#ticket-dialog').showModal());
$('#check-form').addEventListener('submit',async event=>{event.preventDefault();const username=$('#check-user').value,permission=$('#check-permission').value;if(!username||!permission){toast('Create an identity and permission before checking access.',true);return;}try{const result=await api('/api/check',{method:'POST',body:JSON.stringify({username,permission})});showDecision(result,username,permission);await refresh();}catch(e){toast(e.message,true)}});
$('#user-form').addEventListener('submit',async event=>{event.preventDefault();const username=new FormData(event.currentTarget).get('username');try{await api('/api/users',{method:'POST',body:JSON.stringify({username})});$('#user-dialog').close();event.currentTarget.reset();await refresh();toast('Identity created. Assign only the roles it needs.')}catch(e){toast(e.message,true)}});
$('#role-form').addEventListener('submit',async event=>{event.preventDefault();const name=new FormData(event.currentTarget).get('name');try{await api('/api/roles',{method:'POST',body:JSON.stringify({name})});$('#role-dialog').close();event.currentTarget.reset();await refresh();toast('Role created. Add only necessary permissions.')}catch(e){toast(e.message,true)}});
$('#permissions-form').addEventListener('submit',async event=>{event.preventDefault();const role=event.currentTarget.dataset.role;const permission=new FormData(event.currentTarget).get('permission');try{await api(`/api/roles/${encodeURIComponent(role)}/permissions`,{method:'POST',body:JSON.stringify({permission})});event.currentTarget.reset();await refresh();openPermissionManager(role);toast('Permission added to role.')}catch(e){toast(e.message,true)}});
$('#ticket-form').addEventListener('submit',async event=>{event.preventDefault();const form=Object.fromEntries(new FormData(event.currentTarget));try{await api('/api/tickets',{method:'POST',body:JSON.stringify(form)});$('#ticket-dialog').close();event.currentTarget.reset();await refresh();toast('Support ticket logged for review.')}catch(e){toast(e.message,true)}});
$('#reset-button').addEventListener('click',async()=>{if(!confirm('Reset the simulator to its original demo identities, roles, requests, and audit trail? This removes your local lab changes.'))return;try{await api('/api/reset',{method:'POST',body:'{}'});await refresh();toast('Demo environment reset.')}catch(e){toast(e.message,true)}});
window.addEventListener('hashchange',()=>go(location.hash.slice(1)));
refresh(false);
