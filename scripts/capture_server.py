"""Offline verification runner. Never sends envelopes to a live Sentry project."""
import json
import os
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import sentry_sdk
import uvicorn
from sentry_sdk.transport import Transport


class FileTransport(Transport):
    def capture_envelope(self, envelope):
        with Path(os.environ['CAPTURE_FILE']).open('a') as output:
            for item in envelope.items:
                if item.headers['type'] in {'event', 'transaction'}:
                    output.write(json.dumps(item.payload.json) + '\n')


capture_path = Path(os.environ["CAPTURE_FILE"])
capture_path.parent.mkdir(parents=True, exist_ok=True)
capture_path.write_text("")

initialize = sentry_sdk.init


def offline_init(**options):
    if os.environ.get('OBSERVABILITY_MODE') != 'legacy':
        options['dsn'] = ''
        options['transport'] = FileTransport()
    return initialize(**options)


sentry_sdk.init = offline_init
# Disable dotenv so a developer's real DSN cannot affect this runner.
import dotenv
dotenv.load_dotenv = lambda *args, **kwargs: None
uvicorn.run(sys.argv[1], host='127.0.0.1', port=int(sys.argv[2]), log_level='warning')
