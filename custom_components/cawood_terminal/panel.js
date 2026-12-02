class Panel extends HTMLElement {
set hass(h){this.h=h;if(!this.ready){this.ready=true;this.init()}}
async api(d){try{return await this.h.callApi('POST','cawood_terminal',d)}catch(e){this.status.textContent=e.message||JSON.stringify(e);throw e}}
init(){this.innerHTML=`<style>cawood-terminal,cawood-file-explorer{display:block;padding:16px;color:var(--primary-text-color)}button,input,textarea{font:inherit;margin:4px;padding:8px}textarea,pre{background:var(--card-background-color);color:var(--primary-text-color);border:1px solid #777;width:95%;box-sizing:border-box}pre{height:55vh;overflow:auto;white-space:pre-wrap}textarea{height:45vh}</style><h2>Terminal & SSH</h2><button id="start">Start Bash</button><button id="close">Close</button><button id="interrupt">Ctrl-C</button><pre id="out"></pre><input id="cmd" placeholder="Command" style="width:75%"><button id="send">Send</button><div id="status"></div>`;this.status=this.querySelector('#status');this.setup()}
q(s){return this.querySelector(s)}
setup(){this.q('#start').onclick=async()=>{if(this.session)return;this.session=(await this.api({action:'start'})).session;this.poll()};this.q('#close').onclick=()=>this.close();this.q('#send').onclick=()=>this.send();this.q('#cmd').onkeydown=e=>{if(e.key==='Enter')this.send()};this.q('#interrupt').onclick=()=>this.write('\x03')}
async write(text){if(this.session)await this.api({action:'write',session:this.session,text})}
send(){let x=this.q('#cmd');this.write(x.value+'\n');x.value=''}
async poll(){let s=this.session;if(!s||!this.isConnected)return;try{let r=await this.api({action:'read',session:s});let o=this.q('#out');o.textContent=(o.textContent+r.text).slice(-150000);o.scrollTop=o.scrollHeight;if(r.ended){this.session=null;return}if(this.session===s)setTimeout(()=>this.poll(),400)}catch(e){this.session=null}}
async close(){let s=this.session;this.session=null;if(s)await this.api({action:'close',session:s})}
disconnectedCallback(){this.close().catch(()=>{})}
}customElements.define('cawood-terminal',Panel);
