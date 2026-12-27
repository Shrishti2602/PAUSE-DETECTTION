from fastapi.testclient import TestClient
from app.main import app, inspect_url
client=TestClient(app)
def test_health(): assert client.get('/').json()['status']=='active'
def test_analysis_contract():
 r=client.post('/api/analyze',json={'message':'Your bank account will be blocked today. Share OTP immediately.','situations':['shared_otp']})
 assert r.status_code==200
 d=r.json(); assert d['risk']['level'] in ['LOW','MEDIUM','HIGH']; assert d['incident_context']['selected_situations']==['shared_otp']; assert d['action_plan']['situation']=='shared_otp'
def test_multiple_incidents():
 d=client.post('/api/analyze',json={'message':'I clicked a link and sent money','situations':['clicked_link','money_sent']}).json()
 assert len(d['incident_context']['action_plans'])==2
 assert any(p['situation']=='money_sent' for p in d['incident_context']['action_plans'])
def test_validation(): assert client.post('/api/analyze',json={'message':'x'}).status_code==422
def test_url_no_network():
 d=client.post('/api/inspect-url',json={'url':'http://login.verify.example.test/path'}).json()
 assert d['status']=='suspicious' and d['reputation']=='not_checked'
def test_url_does_not_claim_safe():
 d=inspect_url('https://example.com'); assert d['status']=='unverified'
