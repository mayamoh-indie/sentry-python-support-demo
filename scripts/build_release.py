"""Build one immutable release. Publication requires explicit --publish and CI config."""
import argparse
import json
import os
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def build(release, environment, publish=False):
    env = {**os.environ, 'VITE_SENTRY_RELEASE': release,
           'VITE_SENTRY_ENVIRONMENT': environment}
    cli = str(ROOT / 'frontend/node_modules/.bin/sentry-cli')
    if publish:
        required = ['SENTRY_AUTH_TOKEN', 'SENTRY_ORG', 'SENTRY_PROJECT_FRONTEND',
                    'SENTRY_PROJECT_API', 'SENTRY_PROJECT_INVENTORY', 'VITE_SENTRY_DSN']
        if any(not env.get(name, '').strip() for name in required):
            raise ValueError('Missing required Sentry publication configuration')
        subprocess.run([cli, 'releases', 'new', release,
                        '-p', env['SENTRY_PROJECT_FRONTEND'], '-p', env['SENTRY_PROJECT_API'],
                        '-p', env['SENTRY_PROJECT_INVENTORY']], cwd=ROOT, env=env, check=True)
        subprocess.run([cli, 'releases', 'set-commits', release, '--auto', '--ignore-missing'],
                       cwd=ROOT, env=env, check=True)
    else:
        # Dry runs must not upload even when a token exists in the shell.
        env.pop('SENTRY_AUTH_TOKEN', None)
    subprocess.run(['npm', 'run', 'build'], cwd=ROOT / 'frontend', env=env, check=True)
    if publish:
        subprocess.run([cli, 'releases', 'finalize', release], cwd=ROOT, env=env, check=True)
    # Avoid accidentally publishing sourcemaps in the built site, even on a dry run.
    for path in (ROOT / 'frontend/dist').rglob('*.map'):
        path.unlink()
    manifest = {'release': release, 'environment': environment,
                'sentry_published': publish, 'deployed': False,
                'backend_environment': {'SENTRY_RELEASE': release, 'SENTRY_ENVIRONMENT': environment}}
    (ROOT / 'frontend/dist/release.json').write_text(json.dumps(manifest, indent=2) + '\n')
    return manifest


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--release', required=True)
    parser.add_argument('--environment', default='candidate-demo')
    parser.add_argument('--publish', action='store_true')
    args = parser.parse_args()
    if not args.release.strip() or not args.environment.strip():
        parser.error('release and environment must not be blank')
    print(json.dumps(build(args.release, args.environment, args.publish), indent=2))
