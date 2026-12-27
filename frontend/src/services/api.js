const API_BASE = import.meta.env.VITE_API_URL || 'http://127.0.0.1:8000';
async function request(path, body) {
  let response;
  try { response = await fetch(`${API_BASE}${path}`, {method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify(body)}); }
  catch { throw new Error('Cannot reach the PAUSE API. Start the backend at http://127.0.0.1:8000 and try again.'); }
  const data = await response.json().catch(()=>({detail:'The server returned an unreadable response.'}));
  if (!response.ok) throw new Error(typeof data.detail==='string'?data.detail:`Request failed (${response.status}).`);
  return data;
}
export const analyzeMessage=(message,situations=['received_message'],locale='en')=>request('/api/analyze',{message,situations,locale});
export const inspectUrl=(url)=>request('/api/inspect-url',{url});
export const API_URL=API_BASE;
