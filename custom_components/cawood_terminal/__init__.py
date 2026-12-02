import os, pty, subprocess, signal, threading, secrets, select, time
TITLE='Terminal & SSH'
ICON='mdi:console'
sessions={}
lock=threading.Lock()
def close(s):
    try: os.killpg(s[1].pid, signal.SIGTERM)
    except ProcessLookupError: pass
    try: os.close(s[0])
    except OSError: pass
    try: s[1].wait(timeout=0.5)
    except subprocess.TimeoutExpired:
        try: os.killpg(s[1].pid, signal.SIGKILL)
        except ProcessLookupError: pass
        s[1].wait()

def close_all():
    with lock:
        for s in sessions.values(): close(s)
        sessions.clear()
from homeassistant.components.http import HomeAssistantView
from homeassistant.components import frontend
from homeassistant.components.http import StaticPathConfig
from aiohttp import web
from pathlib import Path
DOMAIN = __package__.split('.')[-1]
async def async_setup(hass, config):
    return True

async def async_setup_entry(hass, entry):
    state = hass.data.setdefault(DOMAIN, {})
    if not state.get('registered'):
        await hass.http.async_register_static_paths([StaticPathConfig('/'+DOMAIN+'/panel.js', str(Path(__file__).parent/'panel.js'), False)])
        hass.http.register_view(View(hass))
        state['registered'] = True
    frontend.async_register_built_in_panel(hass, 'custom', TITLE, ICON, DOMAIN, config={'_panel_custom': {'name': DOMAIN.replace('_','-'), 'module_url': '/'+DOMAIN+'/panel.js?v=0.2.0', 'embed_iframe': False}}, require_admin=True)
    state['active'] = True
    return True

async def async_unload_entry(hass, entry):
    hass.data[DOMAIN]['active'] = False
    frontend.async_remove_panel(hass, DOMAIN)
    await hass.async_add_executor_job(close_all)
    return True

class View(HomeAssistantView):
    url = '/api/'+DOMAIN
    name = 'api:'+DOMAIN
    requires_auth = True
    def __init__(self,hass): self.hass=hass
    async def post(self, request):
        if not request['hass_user'].is_admin: raise web.HTTPForbidden()
        if not self.hass.data.get(DOMAIN, {}).get('active'): raise web.HTTPServiceUnavailable()
        try:
            data=await request.json()
            result=await self.hass.async_add_executor_job(self.run, data, request['hass_user'].id)
            return self.json(result)
        except Exception as e: return self.json({'error':str(e)}, status_code=400)
    def run(self,d,user):
        with lock:
            if not self.hass.data.get(DOMAIN, {}).get('active'): raise ValueError('Integration disabled')
            for k,s in list(sessions.items()):
                if time.monotonic()-s[3]>900:
                    close(s); del sessions[k]
            action=d['action']
            if action=='start':
                if len(sessions)>=4: raise ValueError('Session limit reached')
                master,slave=pty.openpty()
                try: p=subprocess.Popen(['/bin/bash','-i'],stdin=slave,stdout=slave,stderr=slave,start_new_session=True,cwd=self.hass.config.config_dir,env={**os.environ,'TERM':'dumb'})
                finally: os.close(slave)
                os.set_blocking(master,False)
                key=secrets.token_urlsafe(24); sessions[key]=[master,p,user,time.monotonic()]; return {'session':key}
            key=d['session']; s=sessions[key]
            if s[2]!=user: raise ValueError('Invalid session')
            s[3]=time.monotonic()
            if action=='close': close(s); del sessions[key]; return {}
            if action=='write': os.write(s[0],d['text'].encode()); return {}
            if action=='read':
                try: out=os.read(s[0],65536).decode(errors='replace')
                except BlockingIOError: out=''
                except OSError: out='[Session ended]'; close(s); del sessions[key]; return {'text':out,'ended':True}
                return {'text':out}
            raise ValueError('Unknown action')
