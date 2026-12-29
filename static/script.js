const $ = id => document.getElementById(id);
let state = {};
async function api(url, data) {
  const r = await fetch(url, {method:data?'POST':'GET',headers:{'Content-Type':'application/json'},body:data?JSON.stringify(data):undefined});
  const result = await r.json(); if(!r.ok) throw new Error(result.error || 'Request failed'); return result;
}
function toast(msg){$('toast').textContent=msg;$('toast').style.display='block';setTimeout(()=>$('toast').style.display='none',2600)}
function money(n){return '₹'+Number(n).toLocaleString('en-IN',{maximumFractionDigits:2})}
function render(s){
 state=s; $('lamport').textContent=s.lamport; $('lamport2').textContent=s.lamport;
 $('productCount').textContent=s.products.length;
 $('unitCount').textContent=s.products.reduce((a,p)=>a+p.stock,0);
 $('orderCount').textContent=s.orders.length;
 $('stockValue').textContent=money(s.products.reduce((a,p)=>a+p.price*p.stock,0));
 const q=$('search').value.toLowerCase(), cat=$('category').value;
 $('products').innerHTML=s.products.filter(p=>p.name.toLowerCase().includes(q)&&(!cat||p.category===cat)).map(p=>`<tr><td><b>${p.name}</b></td><td>${p.category}</td><td>${money(p.price)}</td><td class="${p.stock<5?'low':'stock'}">${p.stock} units</td></tr>`).join('');
 $('orderProduct').innerHTML=s.products.map(p=>`<option value="${p.id}" ${p.stock===0?'disabled':''}>${p.name} — ${p.stock} available</option>`).join('');
 $('orders').innerHTML=s.orders.length?s.orders.map(o=>`<div class="order"><span>#${o.id} · ${o.product} × ${o.quantity}</span><b>${money(o.total)}</b></div>`).join(''):'<p class="muted">No orders placed yet.</p>';
 $('vectors').innerHTML=Object.entries(s.vectors).map(([p,v])=>`<div class="vector"><strong>${p}</strong><code>[${v.join(', ')}]</code></div>`).join('');
 $('mutexLog').innerHTML=s.mutex_log.length?s.mutex_log.map(x=>'• '+x).join('<br>'):'Place an order to see the mutual-exclusion steps.';
 $('eventList').innerHTML=s.events.length?s.events.map(e=>`<div class="event"><time>${e.time}</time><b>${e.process} · ${e.clock}</b><span><strong>${e.action}</strong> — ${e.details}</span></div>`).join(''):'<p class="muted">No distributed events yet.</p>';
}
async function refresh(){render(await api('/api/state'))}
document.querySelectorAll('.tab').forEach(b=>b.onclick=()=>{document.querySelectorAll('.tab,.panel').forEach(x=>x.classList.remove('active'));b.classList.add('active');$(b.dataset.tab).classList.add('active')});
$('search').oninput=()=>render(state);$('category').onchange=()=>render(state);
$('addForm').onsubmit=async e=>{e.preventDefault();try{const d=Object.fromEntries(new FormData(e.target));render(await api('/api/products',d));e.target.reset();toast('Product added');}catch(err){toast(err.message)}};
$('orderForm').onsubmit=async e=>{e.preventDefault();try{const d=Object.fromEntries(new FormData(e.target));render(await api('/api/order',d));toast('Order confirmed and stock updated');}catch(err){toast(err.message)}};
$('sendMessage').onclick=async()=>{try{render(await api('/api/vector/send',{sender:$('sender').value,receiver:$('receiver').value}));toast('Vector-clock message delivered');}catch(err){toast(err.message)}};
$('resetBtn').onclick=async()=>{render(await api('/api/reset'));toast('Demo reset')};
refresh();
