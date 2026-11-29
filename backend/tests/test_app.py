import pytest
import app as chatbot

@pytest.fixture
def client(monkeypatch):
    monkeypatch.setenv('TNV_API_KEY','test-secret')
    chatbot.app.testing=True
    return chatbot.app.test_client()

def test_health(client):
    assert client.get('/health').status_code==200

def test_no_key(client):
    assert client.post('/v1/chat',json={'messages':[{'role':'user','content':'hi'}]}).status_code==401

def test_bad_input(client):
    r=client.post('/v1/chat',headers={'Authorization':'Bearer test-secret'},json={'messages':[{'role':'user','content':''}]})
    assert r.status_code==400

def test_chat_mocked_inference(client,monkeypatch):
    class Response:
        def raise_for_status(self): pass
        def json(self): return {'choices':[{'message':{'content':'Hello from DeepSeek test adapter'}}]}
    monkeypatch.setattr(chatbot.requests,'post',lambda *a,**k: Response())
    r=client.post('/v1/chat',headers={'Authorization':'Bearer test-secret'},json={'messages':[{'role':'user','content':'Hello'}]})
    assert r.status_code==200
    assert r.json['reply']=='Hello from DeepSeek test adapter'
    assert r.json['request_id']
