"""TNV AI chatbot API. Real responses are supplied by a local llama.cpp server."""
import hmac
import re
import os
import uuid
from flask import Flask, jsonify, request
from flask_cors import CORS
from dotenv import load_dotenv
import requests

load_dotenv()
app = Flask(__name__)
app.config['MAX_CONTENT_LENGTH'] = 32 * 1024
CORS(app, resources={r'/v1/*': {'origins': os.getenv('ALLOWED_ORIGINS','http://localhost:5173').split(',')}})

MODEL = os.getenv('MODEL_NAME', 'DeepSeek-R1-Distill-Qwen-1.5B')
INFERENCE_URL = os.getenv('INFERENCE_URL','http://127.0.0.1:8080/v1/chat/completions')
TIMEOUT = int(os.getenv('INFERENCE_TIMEOUT_SECONDS','180'))
MAX_TOKENS = min(int(os.getenv('MAX_OUTPUT_TOKENS','1024')),2048)

@app.get('/health')
def health():
    return jsonify({'status':'ok','service':'tnv-ai-api','model':MODEL})

def authorized():
    token = request.headers.get('Authorization','')
    expected = os.getenv('TNV_API_KEY','')
    return bool(expected and expected != 'replace-with-generated-key' and token.startswith('Bearer ') and hmac.compare_digest(token[7:],expected))

def extract_final_answer(content):
    """Remove reasoning traces and reject incomplete final answers."""
    if not isinstance(content, str):
        raise ValueError('Model returned no text')
    visible = re.sub(r'<think\b[^>]*>.*?</think\s*>', '', content, flags=re.I | re.S)
    if re.search(r'</?think\b', visible, flags=re.I):
        raise ValueError('Unclosed or malformed reasoning block')
    visible = visible.strip()
    if not visible:
        raise ValueError('Model returned no final answer')
    return visible

@app.post('/v1/chat')
def chat():
    if not authorized():
        return jsonify({'error':'Unauthorized'}),401
    data = request.get_json(silent=True)
    if not isinstance(data,dict):
        return jsonify({'error':'Expected JSON object'}),400
    messages = data.get('messages')
    if not isinstance(messages,list) or not 1 <= len(messages) <= 12:
        return jsonify({'error':'messages must contain 1 to 12 entries'}),400
    sanitized=[]
    for m in messages:
        if not isinstance(m,dict) or m.get('role') not in ('user','assistant') or not isinstance(m.get('content'),str) or not 1 <= len(m['content'].strip()) <= 2000:
            return jsonify({'error':'Invalid message: role must be user/assistant and text 1-2000 characters'}),400
        sanitized.append({'role':m['role'],'content':m['content'].strip()})
    if sanitized[-1]['role'] != 'user':
        return jsonify({'error':'Final message must be from user'}),400
    max_tokens=data.get('max_tokens',MAX_TOKENS)
    if type(max_tokens) is not int or not 1 <= max_tokens <= MAX_TOKENS:
        return jsonify({'error':f'max_tokens must be an integer from 1 to {MAX_TOKENS}'}),400
    payload={'model':MODEL,'messages':[{'role':'system','content':'You are a concise, helpful assistant for Tamil Nadu Volunteers. Reply with the final answer only, without reasoning traces or <think> tags. Do not invent facts. Admit uncertainty.'},*sanitized], 'max_tokens':max_tokens,'temperature':0.6,'stream':False}
    try:
        response=requests.post(INFERENCE_URL,json=payload,timeout=TIMEOUT)
        response.raise_for_status()
        body=response.json()
        choice=body['choices'][0]
        if choice.get('finish_reason') == 'length':
            return jsonify({'error':'Model reached its output limit before completing an answer. Shorten your prompt or increase the token limit.'}),502
        reply=extract_final_answer(choice['message']['content'])
    except (requests.Timeout,requests.ConnectionError):
        return jsonify({'error':'Model unavailable or timed out. Check llama.cpp server.'}),503
    except (requests.HTTPError,ValueError,KeyError,IndexError,TypeError):
        return jsonify({'error':'Inference request failed. Check model service logs.'}),502
    return jsonify({'reply':reply,'model':MODEL,'request_id':str(uuid.uuid4())})

@app.errorhandler(413)
def too_large(_):
    return jsonify({'error':'Request body too large'}),413

if __name__ == '__main__':
    # Development only. Never expose Flask's debug server publicly.
    app.run(host='127.0.0.1',port=5000,debug=False)
