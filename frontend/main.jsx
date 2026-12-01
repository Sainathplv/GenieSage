import React,{useEffect,useState} from 'react';
import {createRoot} from 'react-dom/client';
import './style.css';
import {Admin,Recovery} from './AccountAccess.jsx';
import GoogleLogin from './GoogleLogin.jsx';

const metrics=[
 ['Study minutes','Learning','min'],['Meal kcal','Nutrition','kcal'],
 ['Protein grams','Protein','g'],['Sleep minutes','Sleep','min'],['Expense cents','Spending','USD']
];
const localDay=(d=new Date())=>new Date(d.valueOf()-d.getTimezoneOffset()*60000).toISOString().slice(0,10);
function value(kind,n){return kind==='Expense cents'?(n/100).toLocaleString('en-US',{style:'currency',currency:'USD'}):n.toLocaleString();}
async function api(path,method='GET',body){
 const r=await fetch('/api'+path,{method,headers:{'Content-Type':'application/json'},body:body&&JSON.stringify(body)});
 const data=await r.json();
 if(!r.ok)throw new Error(typeof data.detail==='string'?data.detail:'Please check the fields.');
 return data;
}
function Account({onLogin}){
 const [register,setRegister]=useState(false),[error,setError]=useState(''),[busy,setBusy]=useState(false);
 async function submit(e){
  e.preventDefault();setBusy(true);setError('');
  try{onLogin((await api('/account/'+(register?'register':'login'),'POST',Object.fromEntries(new FormData(e.target)))).name);}
  catch(err){setError(err.message);}finally{setBusy(false);}
 }
 return <main className="auth"><div className="cover"><img src="/cover.webp" alt="Sculpted orange sun above layers of blue paper hills"/><div className="coverTitle">Daybook<span>✳</span></div></div><section className="login"><small>PERSONAL JOURNAL</small><h1>{register?'Your first page.':'Welcome back.'}</h1><p>Learning, meals, sleep and spending in one daily journal.</p><form onSubmit={submit}><label>Username<input name="name" required minLength="3" autoComplete="username"/></label><label>Password<input name="password" type="password" minLength="12" required autoComplete={register?'new-password':'current-password'}/></label>{register&&<small>Use at least 12 characters.</small>}<button disabled={busy}>{register?'Create account':'Sign in'} →</button></form><button className="link" onClick={()=>{setRegister(!register);setError('')}}>{register?'Already registered? Sign in':'New here? Create an account'}</button>{!register && <Recovery api={api}/>}<GoogleLogin api={api} onSuccess={onLogin}/><p role="alert">{error}</p></section></main>
}
function Dashboard({name,onLogout}){
 const [day,setDay]=useState(localDay()),[kind,setKind]=useState(metrics[0][0]),[data,setData]=useState(null),[revision,refresh]=useState(0),[error,setError]=useState(''),[busy,setBusy]=useState(false);
 useEffect(()=>{let current=true;setData(null);
  Promise.all([api('/entries?day='+day),api('/week?day='+day)]).then(([entries,week])=>{if(current)setData({entries,week})}).catch(e=>{if(current)setError(e.message)});return()=>{current=false};
 },[day,revision]);
 async function add(e){e.preventDefault();const form=e.target,fields=new FormData(form);setBusy(true);setError('');
  try{await api('/entries','POST',{day,kind,note:fields.get('note'),amount:Math.round(Number(fields.get('amount'))*(kind==='Expense cents'?100:1))});form.reset();refresh(n=>n+1)}
  catch(e){setError(e.message)}finally{setBusy(false)}
 }
 const weekDays=Array.from({length:7},(_,i)=>{const d=new Date(day+'T12:00:00');d.setDate(d.getDate()-6+i);return localDay(d)});
 const bars=weekDays.map(d=>Number(data?.week.find(r=>r.day===d&&r.kind===kind)?.total||0));
 return <main><header><b>✳ Daybook</b><span>{name} <button className="link" onClick={async()=>{try{await api('/logout','POST');onLogout()}catch(e){setError(e.message)}}}>Sign out</button></span></header>
 <Recovery api={api} signedIn/><details><summary>Link Google account</summary><GoogleLogin api={api} link/></details><section className="hero"><div><small>DAILY JOURNAL</small><h1>Your day.</h1><label>Journal date<input type="date" value={day} onChange={e=>e.target.value&&setDay(e.target.value)}/></label></div><img src="/cover.webp" alt="Orange sun and blue paper hills"/></section>
 <section className="tiles">{metrics.map(([key,title,unit],i)=>{const rows=data?.entries.filter(e=>e.kind===key)||[];return <button key={key} className={'tile t'+i} aria-pressed={kind===key} onClick={()=>setKind(key)}><span>{title}</span><strong>{rows.length?value(key,rows.reduce((a,r)=>a+r.amount,0)):'—'}</strong><small>{unit}</small></button>})}</section>
 <div className="columns"><section className="panel"><small>LAST SEVEN DAYS</small><h2>{metrics.find(m=>m[0]===kind)[1]}</h2><div className="bars">{bars.map((v,i)=><div key={weekDays[i]}><small>{v?value(kind,v):'—'}</small><i style={{height:3+80*v/Math.max(...bars,1)}}/><small>{weekDays[i].slice(5)}</small></div>)}</div></section>
 <section className="panel"><h2>Quick entry</h2><form onSubmit={add}><label>Tracker<select value={kind} onChange={e=>setKind(e.target.value)}>{metrics.map(([k,t])=><option key={k} value={k}>{t}</option>)}</select></label><label>Amount ({metrics.find(m=>m[0]===kind)[2]})<input name="amount" type="number" min={kind==='Expense cents'?0.01:1} step={kind==='Expense cents'?0.01:1} required/></label><label>Description<input name="note" maxLength="240" required/></label><button disabled={busy}>Save entry →</button></form></section></div>
 <p role="alert">{error}</p><section className="panel"><h2>Journal entries</h2>{!data?'Loading…':!data.entries.length?'No entries for this date.':data.entries.map(r=><article key={r.id}><span>{r.note}<small>{metrics.find(m=>m[0]===r.kind)?.[1]}</small></span><b>{value(r.kind,r.amount)} {r.kind==='Expense cents'?'':metrics.find(m=>m[0]===r.kind)?.[2]}</b><button className="link" onClick={async()=>{if(!confirm('Delete this entry?'))return;try{await api('/entries/'+r.id,'DELETE');refresh(n=>n+1)}catch(e){setError(e.message)}}}>Delete</button></article>)}</section></main>
}
function App(){const [name,setName]=useState(null);useEffect(()=>{api('/me').then(r=>setName(r.name)).catch(()=>setName(''))},[]);if(name===null)return <p>Opening Daybook…</p>;return name?<Dashboard name={name} onLogout={()=>setName('')}/>:<Account onLogin={setName}/>}
createRoot(document.getElementById('root')).render(['/admin','/admin/'].includes(location.pathname)?<Admin api={api}/>:<App/>);
