"""Replay identical workloads before, during, and after a reversible Sentry rollout."""
import argparse
import json
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from tests.integration.lab import events, lab, request


SCENARIOS = ['success', 'slow', 'failure']


def run(output):
    output = output.resolve()
    output.mkdir(parents=True, exist_ok=True)
    report = {'capture': 'offline SDK envelopes; no Sentry ingestion', 'stages': {}}
    for stage, mode in [('baseline', 'legacy'), ('canary', 'sentry'), ('rollback', 'legacy')]:
        directory = output / stage
        responses = []
        with lab(directory, mode=mode) as origin:
            for index, scenario in enumerate(SCENARIOS, 1):
                started = time.perf_counter()
                status, body = request(origin + '/api/checkout', {'scenario': scenario},
                                       {'sentry-trace': f'{index:032x}-abcdef1234567890-1'})
                responses.append({'scenario':scenario, 'status':status, 'body':json.loads(body),
                                  'elapsed_ms':round((time.perf_counter() - started) * 1000, 2)})
        api, inventory = events(directory, 'api'), events(directory, 'inventory')
        checkouts = [e for e in api if e.get('type') == 'transaction' and e.get('transaction') == '/api/checkout']
        reservations = [e for e in inventory if e.get('type') == 'transaction' and e.get('transaction') == '/reserve']
        linked = 0
        for checkout in checkouts:
            trace_id = checkout['contexts']['trace']['trace_id']
            http_span = next(s for s in checkout['spans'] if s['op'] == 'http.client')
            if any(e['contexts']['trace']['trace_id'] == trace_id and
                   e['contexts']['trace']['parent_span_id'] == http_span['span_id']
                   for e in reservations):
                linked += 1
        report['stages'][stage] = {'mode':mode, 'responses':responses,
                                  'linked_checkout_traces':linked,
                                  'business_spans':sum(s['op'] == 'checkout.submit' for e in checkouts for s in e['spans']),
                                  'error_events':sum(e.get('type') != 'transaction' for e in api + inventory)}
        assert [r['status'] for r in responses] == [200, 200, 502]
        if mode == 'sentry':
            assert linked == 3
            assert report['stages'][stage]['business_spans'] == 3
            assert report['stages'][stage]['error_events'] == 2
        else:
            assert not api and not inventory
            assert '"outcome": "failed"' in (directory / 'api.log').read_text()
    expected = [(r['status'],r['body']) for r in report['stages']['baseline']['responses']]
    for stage in ['canary','rollback']:
        assert [(r['status'],r['body']) for r in report['stages'][stage]['responses']] == expected
    report['response_parity'] = True
    (output / 'report.json').write_text(json.dumps(report, indent=2) + '\n')
    return report


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--output', type=Path, default=ROOT / 'artifacts/migration')
    args = parser.parse_args()
    print(json.dumps(run(args.output), indent=2))
