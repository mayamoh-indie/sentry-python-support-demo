import json
import time

import pytest

from tests.integration.lab import events, lab, request

TRACE = '1234567890abcdef1234567890abcdef'
PARENT = 'abcdef1234567890'


def test_real_http_trace_business_spans_failure_and_privacy(tmp_path):
    with lab(tmp_path) as url:
        status, body = request(url + '/api/checkout?email=private@example.com&token=TOPSECRET',
                               {'quantity': 2, 'scenario': 'success'},
                               {'sentry-trace': f'{TRACE}-{PARENT}-1',
                                'Authorization': 'Bearer TOPSECRET', 'Cookie': 'session=TOPSECRET'})
        assert status == 200
        assert json.loads(body)['value_cents'] == 5000
        start = time.monotonic()
        assert request(url + '/api/checkout', {'scenario': 'slow'})[0] == 200
        assert time.monotonic() - start >= .3
        assert request(url + '/api/checkout', {'scenario': 'failure'})[0] == 502
        assert request(url + '/health')[0] == 200
    api, inventory = events(tmp_path, 'api'), events(tmp_path, 'inventory')
    transaction = next(e for e in api if e.get('transaction') == '/api/checkout'
                       and e['contexts']['trace']['trace_id'] == TRACE)
    assert transaction['contexts']['trace']['parent_span_id'] == PARENT
    outgoing = next(s for s in transaction['spans'] if s['op'] == 'http.client')
    downstream = next(e for e in inventory if e.get('transaction') == '/reserve'
                      and e['contexts']['trace']['trace_id'] == TRACE)
    assert downstream['contexts']['trace']['parent_span_id'] == outgoing['span_id']
    business = next(s for s in transaction['spans'] if s['op'] == 'checkout.submit')
    assert business['data']['business.outcome'] == 'confirmed'
    assert business['data']['business.quantity'] == 2
    assert business['data']['business.value_cents'] == 5000
    assert outgoing['parent_span_id'] == business['span_id']
    assert any(s['op'] == 'inventory.reserve' for s in downstream['spans'])
    failures = [e for e in api if e.get('type') != 'transaction']
    assert len(failures) == 1
    failure = failures[0]['exception']['values'][-1]
    assert failure['type'] == 'HTTPException'
    assert failure['value'] == 'Inventory reservation failed'
    assert failure['mechanism']['handled'] is True
    upstream_errors = [e for e in inventory if e.get('type') != 'transaction']
    assert len(upstream_errors) == 1
    assert upstream_errors[0]['contexts']['trace']['trace_id'] == failures[0]['contexts']['trace']['trace_id']
    serialized = json.dumps(api + inventory)
    for marker in ['private@example.com', 'TOPSECRET', '?email=']:
        assert marker not in serialized
    health = [e for e in api if e.get('transaction') == '/health'][-1]
    assert 'demo.scenario' not in health.get('tags', {})
    assert all(e['release'] == 'toolkit@test' for e in api + inventory)


@pytest.mark.parametrize('payload', [{'quantity':0}, {'quantity':11}, {'scenario':'unknown'},
                                      {'email':'private@example.com'}])
def test_checkout_rejects_invalid_or_unexpected_fields(tmp_path, payload):
    with lab(tmp_path) as url:
        assert request(url + '/api/checkout', payload)[0] == 422


def test_legacy_mode_preserves_behavior_without_sentry_capture(tmp_path):
    with lab(tmp_path, mode='legacy') as url:
        assert request(url + '/api/checkout', {'scenario':'success'})[0] == 200
        assert request(url + '/api/checkout', {'scenario':'failure'})[0] == 502
    assert events(tmp_path, 'api') == []
    assert events(tmp_path, 'inventory') == []
    assert '"outcome": "confirmed"' in (tmp_path / 'api.log').read_text()


def test_inventory_unavailable_returns_one_safe_error(tmp_path):
    # Override URL only for this independent API process to a closed local port.
    import os
    import subprocess
    import sys
    from tests.integration.lab import ROOT, port
    from urllib.error import URLError
    target = port()
    api_port = port()
    capture = tmp_path / 'api.jsonl'
    env = {**os.environ, 'INVENTORY_URL':f'http://127.0.0.1:{target}',
           'SENTRY_DSN':'', 'OBSERVABILITY_MODE':'sentry', 'SENTRY_TRACES_SAMPLE_RATE':'1',
           'CAPTURE_FILE': str(capture)}
    with (tmp_path / 'api.log').open('w') as log:
        child = subprocess.Popen([sys.executable, str(ROOT / 'scripts/capture_server.py'),
                                  'app.main:app', str(api_port)], env=env, stdout=log, stderr=log)
        try:
            for _ in range(150):
                try:
                    if request(f'http://127.0.0.1:{api_port}/health')[0] == 200:
                        break
                except URLError:
                    time.sleep(.05)
            assert request(f'http://127.0.0.1:{api_port}/api/checkout', {'scenario':'success'})[0] == 502
        finally:
            child.terminate()
            child.wait(timeout=5)
    errors = [e for e in events(tmp_path, 'api') if e.get('type') != 'transaction']
    assert len(errors) == 1
    assert errors[0]['exception']['values'][-1]['value'] == 'Inventory reservation failed'


def test_cors_permits_trace_headers_only_from_configured_frontend(tmp_path):
    from urllib.request import Request, urlopen
    from urllib.error import HTTPError
    with lab(tmp_path) as url:
        for origin, expected in [('http://127.0.0.1:5173', 200), ('https://untrusted.invalid', 400)]:
            req = Request(url + '/api/checkout', method='OPTIONS', headers={
                'Origin': origin, 'Access-Control-Request-Method':'POST',
                'Access-Control-Request-Headers':'sentry-trace,baggage,content-type'})
            try:
                response = urlopen(req, timeout=5)
            except HTTPError as error:
                response = error
            with response:
                assert response.status == expected
                if expected == 200:
                    assert response.headers['access-control-allow-origin'] == origin
