"""Resolve the latest stable MT3600BE source release without executing upstream code."""
import json
import os
from pathlib import Path
import re
import subprocess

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
    release = api(f'{SHARED}/releases/latest')
    tag = release['tag_name']
    if release['draft'] or release['prerelease'] or not tag.startswith('v'):
        raise ValueError('Expected a stable v-prefixed release')
    if version(tag[1:]) <= version(current):
        return None
    # Use the release tag as the version. The shared VERSION file can lag it.
    sha = api(f'{SHARED}/commits/refs/tags/{tag}')['sha']
    if not re.fullmatch('[0-9a-f]{40}', sha):
        raise ValueError('Invalid source commit')
    build = api(f'{SHARED}/contents/ci/build.sh?ref={sha}', raw=True)
    defaults = re.findall(r'^VER=\$\{OPENWRT:-([0-9.]+)\}$', build, re.M)
    if len(defaults) != 1 or 'berylax' not in build or 'PROFILE=glinet_gl-mt3000' not in build:
        raise ValueError('Review shared OpenWrt defaults and GL-MT3000 support')
    version(defaults[0])
    return dict(version=tag[1:], source=tag, sha=sha, openwrt=defaults[0])


if __name__ == '__main__':
    current = Path('VERSION').read_text().strip()
    update = resolve(current)
    print(update or f'Already current at v{current}')
    if 'GITHUB_OUTPUT' in os.environ:
        with open(os.environ['GITHUB_OUTPUT'], 'a') as out:
            print('update=' + ('true' if update else 'false'), file=out)
            for key, value in (update or {}).items():
                print(f'{key}={value}', file=out)
