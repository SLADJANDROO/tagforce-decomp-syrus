#!/usr/bin/env python3
"""Host-only engine selection tests; fake clients never start a container."""
from __future__ import annotations
import json
import os
import subprocess
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
WRAPPER = ROOT/'scripts/codex/container_engine.sh'
CLIENT = '''#!/usr/bin/python3
import json, os, sys
from pathlib import Path
name = Path(sys.argv[0]).name
with open(os.environ['TF1_ENGINE_TEST_LOG'], 'a') as out:
    out.write(json.dumps([name, *sys.argv[1:]])+'\\n')
if name == 'docker':
    sys.exit(int(os.environ.get('TF1_DOCKER_STATUS', '0')))
if name == 'podman' and sys.argv[1:2] == ['info']:
    print(os.environ.get('TF1_PODMAN_ROOTLESS', 'true'))
    sys.exit(int(os.environ.get('TF1_PODMAN_STATUS', '0')))
'''


def main():
    with tempfile.TemporaryDirectory(prefix='tf1-container-engine-') as tmp:
        root = Path(tmp)
        for name in ('docker', 'podman', 'custom-engine'):
            client = root/name
            client.write_text(CLIENT)
            client.chmod(0o755)
        log = root/'calls.jsonl'
        env = os.environ.copy()
        for name in ('MAKEFLAGS', 'MFLAGS', 'DOCKER'):
            env.pop(name, None)
        env.update(PATH=str(root)+':'+os.defpath, TF1_ENGINE_TEST_LOG=str(log))

        def run(args, **changes):
            log.write_text('')
            result = subprocess.run(args, env=env | changes, cwd=ROOT,
                                    capture_output=True, text=True)
            calls = [json.loads(line) for line in log.read_text().splitlines()]
            return result, calls

        args = ['run', '--rm', '--user', '1000:1000', '--volume',
                '/tmp/source with spaces:/project', 'docker.io/pspdev/pspdev:latest',
                'make', '-f', 'Makefile.psp', 'literal=$HOME;$(no-command)']
        result, calls = run(['bash', str(WRAPPER), *args])
        assert result.returncode == 0, result.stderr
        assert calls == [['docker', 'version'], ['docker', *args]], calls
        result, calls = run(['bash', str(WRAPPER), *args], TF1_DOCKER_STATUS='1')
        assert result.returncode == 0, result.stderr
        assert calls == [['docker', 'version'],
                         ['podman', 'info', '--format', '{{.Host.Security.Rootless}}'],
                         ['podman', 'run', '--userns=keep-id', '--security-opt',
                          'label=disable', *args[1:]]], calls
        for changes in ({'TF1_PODMAN_ROOTLESS': 'false'}, {'TF1_PODMAN_STATUS': '1'}):
            result, calls = run(['bash', str(WRAPPER), *args],
                                TF1_DOCKER_STATUS='1', **changes)
            assert result.returncode == 1
            assert not any(call[0] == 'podman' and call[1] == 'run' for call in calls)
        result, calls = run(['make', '--no-print-directory', 'docker-check',
                             'DOCKER='+str(root/'custom-engine')], TF1_DOCKER_STATUS='1')
        assert result.returncode == 0, result.stderr
        assert calls == [['custom-engine', 'version']], calls
        result, calls = run(['make', '--no-print-directory', 'docker-check'],
                            DOCKER=str(root/'custom-engine'), TF1_DOCKER_STATUS='1')
        assert result.returncode == 0, result.stderr
        assert calls == [['custom-engine', 'version']], calls
        # Read-only make output verifies the official default and custom image passthrough.
        result, _ = run(['make', '-n', 'all', 'DOCKER_IMAGE=local/custom:test'])
        assert result.returncode == 0, result.stderr
        assert 'local/custom:test make -f Makefile.psp' in result.stdout
        assert 'DOCKER_IMAGE ?= docker.io/pspdev/pspdev:latest' in (ROOT/'Makefile').read_text()
        print('PASS host-only: Docker priority, rootless Podman fallback, argument preservation, rootful refusal, explicit engine/image overrides')


if __name__ == '__main__':
    main()
