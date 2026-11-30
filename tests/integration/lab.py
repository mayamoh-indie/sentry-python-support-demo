import json
import os
import socket
import subprocess
import sys
import time
from contextlib import contextmanager
from pathlib import Path
from urllib.error import HTTPError, URLError
from urllib.request import Request, urlopen

ROOT = Path(__file__).resolve().parents[2]


def port():
    with socket.socket() as sock:
        sock.bind(('127.0.0.1', 0))
        return sock.getsockname()[1]


def request(url, payload=None, headers=None):
    req = Request(url, data=None if payload is None else json.dumps(payload).encode(),
                  headers={'Content-Type': 'application/json', **(headers or {})})
    try:
        response = urlopen(req, timeout=5)
    except HTTPError as error:
        response = error
    with response:
        return response.status, response.read().decode()


@contextmanager
def lab(directory, mode='sentry'):
    directory.mkdir(parents=True, exist_ok=True)
    api_port, inventory_port = port(), port()
    env = {**os.environ, 'SENTRY_DSN': '', 'SENTRY_ENVIRONMENT': 'integration',
           'SENTRY_RELEASE': 'toolkit@test', 'SENTRY_TRACES_SAMPLE_RATE': '1',
           'SENTRY_SPOTLIGHT': '', 'OBSERVABILITY_MODE': mode,
           'INVENTORY_URL': f'http://127.0.0.1:{inventory_port}'}
    children, logs = [], []
    try:
        for service, module, service_port in [('inventory', 'app.inventory:app', inventory_port),
                                               ('api', 'app.main:app', api_port)]:
            log = (directory / f'{service}.log').open('w')
            logs.append(log)
            children.append(subprocess.Popen(
                [sys.executable, str(ROOT / 'scripts/capture_server.py'), module, str(service_port)],
                cwd=ROOT, env={**env, 'CAPTURE_FILE': str(directory / f'{service}.jsonl')},
                stdout=log, stderr=log))
            deadline = time.monotonic() + 15
            while True:
                if children[-1].poll() is not None:
                    raise RuntimeError((directory / f'{service}.log').read_text())
                try:
                    if request(f'http://127.0.0.1:{service_port}/health')[0] == 200:
                        break
                except (URLError, TimeoutError):
                    pass
                if time.monotonic() > deadline:
                    raise TimeoutError(f'{service} did not start')
                time.sleep(.05)
        yield f'http://127.0.0.1:{api_port}'
    finally:
        for child in reversed(children):
            child.terminate()
            try:
                child.wait(timeout=5)
            except subprocess.TimeoutExpired:
                child.kill()
                child.wait(timeout=5)
        for log in logs:
            log.close()


def events(directory, service):
    path = directory / f'{service}.jsonl'
    return [json.loads(line) for line in path.read_text().splitlines()] if path.exists() else []
