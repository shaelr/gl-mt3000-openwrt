"""Resolve the latest stable Beryl AX release without executing upstream code."""
import json
import os
from pathlib import Path
import re
import subprocess

AX = 'misal1337/gl-mt3000-openwrt'
SHARED = 'misal1337/gl-mt3600be-openwrt'


def api(path, raw=False):
    args = ['gh', 'api', 'repos/' + path]
    if raw:
        args += ['-H', 'Accept: application/vnd.github.raw+json']
    data = subprocess.check_output(args, text=True)
    return data.strip() if raw else json.loads(data)


def version(value):
    if not re.fullmatch(r'[0-9]+(?:\.[0-9]+)+', value):
        raise ValueError(f'Unexpected version {value!r}')
    return tuple(map(int, value.split('.')))


def resolve(current):
    release = api(f'{AX}/releases/latest')
    tag = release['tag_name']
    if release['draft'] or release['prerelease'] or not tag.startswith('v'):
        raise ValueError('Expected a stable v-prefixed release')
    if version(tag[1:]) <= version(current):
        return None
    commit = api(f'{AX}/commits/{tag}')['sha']

    def read(name):
        return api(f'{AX}/contents/{name}?ref={commit}', raw=True)

    source = read('SOURCE')
    if read('VERSION') != tag[1:] or not re.fullmatch(r'v[0-9]+(?:\.[0-9]+)+', source):
        raise ValueError('Upstream VERSION or SOURCE needs review')
    workflow = read('.github/workflows/build.yml')
    matches = re.findall(r"""^  OPENWRT: *["']?([0-9.]+)["']? *$""", workflow, re.M)
    if len(matches) != 1 or not re.search(r'^  DEVICE: +berylax *$', workflow, re.M):
        raise ValueError('Review the upstream Beryl AX build configuration')
    version(matches[0])
    sha = api(f'{SHARED}/commits/{source}')['sha']
    if not re.fullmatch('[0-9a-f]{40}', sha):
        raise ValueError('Invalid source commit')
    return dict(version=tag[1:], source=source, sha=sha, openwrt=matches[0])


if __name__ == '__main__':
    current = Path('VERSION').read_text().strip()
    update = resolve(current)
    print(update or f'Already current at v{current}')
    if 'GITHUB_OUTPUT' in os.environ:
        with open(os.environ['GITHUB_OUTPUT'], 'a') as out:
            print('update=' + ('true' if update else 'false'), file=out)
            for key, value in (update or {}).items():
                print(f'{key}={value}', file=out)
