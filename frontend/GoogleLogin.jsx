import React, {useEffect, useRef, useState} from 'react';

let scriptReady;
function loadGoogle() {
  if (!scriptReady) {
    scriptReady = new Promise((resolve, reject) => {
      const script = document.createElement('script');
      script.src = 'https://accounts.google.com/gsi/client';
      script.onload = resolve;
      script.onerror = () => { scriptReady = null; reject(new Error('Google sign-in is unavailable.')); };
      document.head.appendChild(script);
    });
  }
  return scriptReady;
}

export default function GoogleLogin({api, link=false, onSuccess}) {
  const target = useRef(null);
  const [message, setMessage] = useState('');
  useEffect(() => {
    let active = true;
    async function setup() {
      const config = await api('/auth/google/config');
      if (!config.enabled || !active) return;
      await loadGoogle();
      if (!active) return;
      const identity = window.google.accounts.id;
      identity.initialize({
        client_id: config.client_id, nonce: config.nonce,
        callback: async ({credential}) => {
          if (!active) return;
          try {
            const user = await api('/auth/google/' + (link ? 'link' : 'login'), 'POST', {credential});
            if (link) setMessage('Google account linked.');
            else onSuccess(user.name);
          } catch (error) { setMessage(error.message); }
        }
      });
      identity.renderButton(target.current, {type:'standard', text:link?'continue_with':'signin_with'});
    }
    setup().catch(error => { if (active) setMessage(error.message); });
    return () => { active = false; };
  }, [api, link, onSuccess]);
  return <div><div ref={target}/><span role="status">{message}</span></div>;
}
