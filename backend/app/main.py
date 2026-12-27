from typing import Literal
from urllib.parse import urlparse
import re
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field, field_validator
from app.services.recommendation_engine import analyze_and_recommend
from app.services.action_engine import get_action_plan

app = FastAPI(title="PAUSE-DETECTTION API", version="2.0.0", description="Privacy-first, explainable scam indicator and incident recovery API")
app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "https://pause-detecttion.vercel.app",
        "http://localhost:5173",
        "http://127.0.0.1:5173",
    ],
    allow_origin_regex=r"https://.*\.vercel\.app",
    allow_credentials=False,
    allow_methods=["GET", "POST", "OPTIONS"],
    allow_headers=["*"],
)
Situation = Literal['received_message','clicked_link','shared_otp','shared_password','installed_apk','screen_shared','money_sent','upi_pin_entered','family_impersonation','identity_documents_shared','card_details_shared','account_takeover','blackmail','unknown']
class AnalyzeRequest(BaseModel):
    message: str = Field(min_length=3, max_length=10000)
    situations: list[Situation] = Field(default_factory=lambda: ['received_message'], max_length=20)
    locale: Literal['en','hi','kn','ta','te'] = 'en'
    @field_validator('message')
    @classmethod
    def trim_message(cls,v):
        v=v.strip()
        if len(v)<3: raise ValueError('Enter at least 3 non-space characters.')
        return v
class URLRequest(BaseModel):
    url: str = Field(min_length=4,max_length=2048)

def inspect_url(raw: str):
    value=raw.strip()
    if not re.match(r'^[a-zA-Z][a-zA-Z0-9+.-]*://', value): value='https://'+value
    try: p=urlparse(value)
    except Exception: return {'valid':False,'host':'','status':'invalid','warnings':['The address could not be parsed.'],'checked':'structure_only'}
    host=(p.hostname or '').lower(); warnings=[]
    if p.scheme!='https': warnings.append('The address does not use HTTPS.')
    if not host or '.' not in host: warnings.append('The hostname looks incomplete or unusual.')
    if host.startswith('xn--') or '.xn--' in host: warnings.append('The hostname contains an internationalized/punycode label; verify carefully.')
    if '@' in p.netloc: warnings.append('The address contains user-info before the hostname, which can be misleading.')
    if len(host.split('.'))>4: warnings.append('The hostname has many subdomain levels.')
    if any(x in host for x in ['login','verify','secure','account','update','wallet','bank']) and len(host.split('.'))>2: warnings.append('The hostname uses trust-related words in a subdomain.')
    if any(s in host for s in ['bit.ly','tinyurl.com','t.co','shorturl.at','cutt.ly']): warnings.append('This appears to be a link-shortening service; its destination is not visible here.')
    status='suspicious' if warnings else 'unverified'
    return {'valid':bool(host),'host':host,'scheme':p.scheme,'status':status,'warnings':warnings or ['No obvious structural warning was found. This does not establish that the site is safe.'],'checked':'structure_only','reputation':'not_checked','disclaimer':'PAUSE did not open this URL or check live threat-intelligence reputation.'}

@app.get('/')
def health(): return {'message':'PAUSE-DETECTTION API is running','status':'active','version':'2.0.0'}
@app.get('/api/health')
def health_detail(): return {'status':'ok','service':'pause-detecttion','analysis':'heuristic indicators; not a trained ML model'}
@app.post('/api/analyze')
def analyze(req: AnalyzeRequest):
    situations=req.situations or ['received_message']
    primary=next((s for s in ['shared_otp','upi_pin_entered','shared_password','money_sent','installed_apk','screen_shared','clicked_link','account_takeover','identity_documents_shared','card_details_shared','blackmail','family_impersonation'] if s in situations), situations[0])
    result=analyze_and_recommend(req.message, primary)
    plans=[get_action_plan(s) for s in situations if s!='received_message']
    result['incident_context']={'selected_situations':situations,'action_plans':plans,'primary_situation':primary}
    result['report_meta']={'product':'PAUSE-DETECTTION','method':'rule-based heuristic indicators','content_retained':False}
    return result
@app.post('/api/inspect-url')
def url_check(req: URLRequest): return inspect_url(req.url)
