import React, {useEffect, useState} from 'react';

function Fields({reset=false}) {
  return <><label>Username<input required name="name" minLength={3} autoComplete="username"/></label>
    {reset && <label>Saved recovery code<input required name="code" autoComplete="off"/></label>}
    <label>{reset?'New password':'Password'}<input required name="password" type="password" minLength={12}/></label></>;
}

export function Recovery({api, signedIn=false}) {
  const [message,setMessage]=useState(''), [code,setCode]=useState('');
  async function submit(event) {
    event.preventDefault();
    const form=event.currentTarget;
    setCode(''); setMessage('');
    try {
      const result=await api(signedIn?'/recovery/code':'/recovery/reset','POST',Object.fromEntries(new FormData(form)));
      form.reset();
      if(signedIn) setCode(result.code);
      setMessage(signedIn?'Store this code privately. It replaces any earlier code.':'Password reset. Sign in with your new password and save a new recovery code.');
    } catch(error) {setMessage(error.message);}
  }
  return <details onToggle={e=>{if(!e.currentTarget.open){setCode('');setMessage('')}}}>
    <summary>{signedIn?'Set up password recovery':'Forgot password?'}</summary>
    <form onSubmit={submit}>{signedIn?<label>Current password<input required name="password" type="password" autoComplete="current-password"/></label>:<Fields reset/>}
    <button>{signedIn?'Generate recovery code':'Reset password'}</button></form>
    <p role="status">{message}</p>{code && <code style={{overflowWrap:'anywhere'}}>{code}</code>}</details>;
}

export function Admin({api}) {
  const [staff,setStaff]=useState(null),[message,setMessage]=useState('');
  useEffect(()=>{api('/admin/me').then(setStaff).catch(()=>{});},[api]);
  async function submit(e) {
    e.preventDefault();
    const form=e.currentTarget;
    try {
      const result=await api(staff?'/admin/users':'/admin/login','POST',Object.fromEntries(new FormData(form)));
      form.reset(); setMessage(staff?'Admin account created.':'');
      if(!staff)setStaff(result);
    } catch(error){setMessage(error.message);}
  }
  return <main className="login"><h1>Staff access</h1>{staff && <p>Signed in as {staff.name}</p>}
    {(!staff || staff.role==='super_admin') && <form onSubmit={submit} key={staff?'create':'login'}><Fields/><button>{staff?'Create admin account':'Staff sign in'}</button></form>}
    {staff && <button onClick={async()=>{try{await api('/admin/logout','POST');setStaff(null);setMessage('');}catch(error){setMessage(error.message)}}}>Sign out</button>}
    <p role="status">{message}</p></main>;
}
