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


def test_reasoning_is_hidden(client, monkeypatch):
    class Response:
        def raise_for_status(self): pass
        def json(self):
            return {'choices': [{'message': {'content': '<think>private thoughts</think>\nThe sky is blue because of Rayleigh scattering.', 'reasoning_content': 'private'}, 'finish_reason': 'stop'}]}
    monkeypatch.setattr(chatbot.requests, 'post', lambda *args, **kwargs: Response())
    result = client.post('/v1/chat', headers={'Authorization': 'Bearer test-secret'}, json={'messages': [{'role': 'user', 'content': 'Why is the sky blue?'}]})
    assert result.status_code == 200
    assert result.json['reply'] == 'The sky is blue because of Rayleigh scattering.'
    assert 'private' not in result.json['reply']


def test_unclosed_thinking_is_not_exposed(client, monkeypatch):
    class Response:
        def raise_for_status(self): pass
        def json(self): return {'choices': [{'message': {'content': '<think>incomplete reasoning'}}]}
    monkeypatch.setattr(chatbot.requests, 'post', lambda *args, **kwargs: Response())
    result = client.post('/v1/chat', headers={'Authorization': 'Bearer test-secret'}, json={'messages': [{'role': 'user', 'content': 'Hello'}]})
    assert result.status_code == 502
    assert 'incomplete reasoning' not in result.get_data(as_text=True)


def test_truncated_answer_returns_error(client, monkeypatch):
    class Response:
        def raise_for_status(self): pass
        def json(self): return {'choices': [{'message': {'content': 'The sky is blue because'}, 'finish_reason': 'length'}]}
    monkeypatch.setattr(chatbot.requests, 'post', lambda *args, **kwargs: Response())
    result = client.post('/v1/chat', headers={'Authorization': 'Bearer test-secret'}, json={'messages': [{'role': 'user', 'content': 'Why is the sky blue?'}]})
    assert result.status_code == 502
    assert 'output limit' in result.json['error']


def test_default_output_budget(client, monkeypatch):
    captured = {}
    class Response:
        def raise_for_status(self): pass
        def json(self): return {'choices': [{'message': {'content': 'Complete answer.'}, 'finish_reason': 'stop'}]}
    def fake_post(*args, **kwargs):
        captured.update(kwargs['json'])
        return Response()
    monkeypatch.setattr(chatbot.requests, 'post', fake_post)
    result = client.post('/v1/chat', headers={'Authorization': 'Bearer test-secret'}, json={'messages': [{'role': 'user', 'content': 'Hello'}]})
    assert result.status_code == 200
    assert captured['max_tokens'] >= 512
