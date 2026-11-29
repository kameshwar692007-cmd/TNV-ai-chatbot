"""Live acceptance test: requires Flask + llama.cpp + DeepSeek running.
Usage: python live_smoke_test.py --url http://127.0.0.1:5000 --key YOUR_KEY
Never paste real API keys into shared logs.
"""
import argparse
import json
import time
import urllib.error
import urllib.request


def request_json(url, payload=None, key=None, timeout=240):
    headers = {'Accept': 'application/json'}
    if payload is not None:
        headers['Content-Type'] = 'application/json'
    if key:
        headers['Authorization'] = f'Bearer {key}'
    body = json.dumps(payload).encode() if payload is not None else None
    req = urllib.request.Request(url, data=body, headers=headers, method='POST' if body else 'GET')
    try:
        with urllib.request.urlopen(req, timeout=timeout) as response:
            return response.status, json.loads(response.read())
    except urllib.error.HTTPError as exc:
        return exc.code, json.loads(exc.read())


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--url', default='http://127.0.0.1:5000')
    parser.add_argument('--key', required=True)
    args = parser.parse_args()
    root = args.url.rstrip('/')
    status, body = request_json(f'{root}/health')
    assert status == 200, (status, body)
    print('PASS /health')
    payload = {'messages': [{'role': 'user', 'content': 'What is 2+2? Answer in one sentence.'}], 'max_tokens': 512}
    status, body = request_json(f'{root}/v1/chat', payload, key='intentionally-wrong-key')
    assert status == 401, (status, body)
    print('PASS rejects invalid key')
    started = time.monotonic()
    status, body = request_json(f'{root}/v1/chat', payload, key=args.key)
    seconds = round(time.monotonic() - started, 2)
    if status != 200:
        raise RuntimeError(f'Live model FAILED: HTTP {status} {body}')
    assert isinstance(body.get('reply'), str) and body['reply'].strip(), body
    assert body.get('request_id') and body.get('model'), body
    print(f'PASS live DeepSeek response in {seconds}s; model={body["model"]}')
    print('Answer preview:', body['reply'][:300].replace('\n', ' '))
    print('This verifies one live request, NOT broad accuracy, hosting or concurrency.')


if __name__ == '__main__':
    main()
