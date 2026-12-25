// api('/kesarwood/inbox') returns the JSON for that client's inbox.
// Under FastAPI it is a normal fetch. Inside Streamlit the page is in an iframe, so
// requests go to streamlit_app.py as messages, one batch at a time.
const inStreamlit = window.parent !== window;

const send = (type, data) =>
  window.parent.postMessage({isStreamlitMessage: true, type: 'streamlit:' + type, ...data}, '*');

let ready = false, waiting = [], batch = null;

function flush(){
  if(!ready || batch || !waiting.length) return;
  batch = {id: `${Date.now()}-${Math.random()}`, jobs: waiting};
  waiting = [];
  send('setComponentValue', {dataType: 'json', value: {
    id: batch.id, requests: batch.jobs.map(({path, body}) => ({path, body})),
  }});
}

if(inStreamlit){
  window.addEventListener('message', e => {
    if(e.source !== window.parent || e.data.type !== 'streamlit:render') return;
    ready = true;
    const reply = e.data.args.reply;
    if(batch && reply && reply.id === batch.id){
      const jobs = batch.jobs;
      batch = null;
      jobs.forEach((job, i) => job.done(reply.results[i]));
    }
    flush();
  });
  send('componentReady', {apiVersion: 1});
}

async function api(path, body){
  let status, data;
  if(inStreamlit){
    ({status, data} = await new Promise(done => {
      waiting.push({path, body, done});
      setTimeout(flush);    // lets calls made together share a batch
    }));
  } else {
    const opts = body && {method:'POST', headers:{'Content-Type':'application/json'}, body:JSON.stringify(body)};
    const r = await fetch('api/clients' + path, opts);
    status = r.status;
    data = r.ok ? await r.json() : null;
  }
  if(status !== 200) throw Object.assign(new Error(`Request failed (${status})`), {status});
  return data;
}
