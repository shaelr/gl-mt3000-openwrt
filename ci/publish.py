"""Publish only the tested Beryl AX artifact for an automatic main update."""
import hashlib
import json
import os
from pathlib import Path
import re
import subprocess
import time

IMAGE = 'berylax-neophoenix-sysupgrade.bin'


def gh(*args):
    return subprocess.check_output(['gh', *args], text=True).strip()


def api(path, *args):
    return json.loads(gh('api', 'repos/' + os.environ['GH_REPO'] + '/' + path, *args))


def release_for(tag):
    # The tag endpoint omits drafts. Include drafts when resuming a partial upload.
    matches = [r for page in api('releases?per_page=100', '--paginate', '--slurp')
               for r in page if r['tag_name'] == tag]
    if len(matches) > 1:
        raise ValueError('More than one release for this tag')
    return matches[0] if matches else None


def validate(folder, tag, openwrt):
    if (folder / 'RELEASE').read_text().strip() != tag or (folder / 'OPENWRT').read_text().strip() != openwrt:
        raise ValueError('Firmware version mismatch')
    image = (folder / IMAGE).read_bytes()
    if b'"glinet,gl-mt3000"' not in image[-1024:]:
        raise ValueError('Missing Beryl AX metadata')
    digest = hashlib.sha256(image).hexdigest()
    sums = (folder / 'SHA256SUMS').read_bytes()
    if sums != f'{digest}  {IMAGE}\n'.encode():
        raise ValueError('Firmware checksum mismatch')
    return {IMAGE: 'sha256:' + digest, 'SHA256SUMS': 'sha256:' + hashlib.sha256(sums).hexdigest()}


def publish(folder, tag, openwrt, commit, run):
    if not re.fullmatch(r'v[0-9]+(?:\.[0-9]+)+', tag) or not re.fullmatch('[a-f0-9]{40}', commit):
        raise ValueError('Invalid release tag or commit')
    expected = validate(folder, tag, openwrt)
    marker = f'<!-- berylax-build {commit} {run} -->'
    notes = f"""**GL.iNet Beryl AX (GL-MT3000) only** · OpenWrt {openwrt}

This Beryl AX image uses [NeoPhoenix {tag} shared source](https://github.com/misal1337/gl-mt3600be-openwrt/tree/{tag}) and the fork’s Gateway Ports controls. Each port remembers its WAN settings and LAN VLAN profile.

Back up your configuration, then use **Settings → Updates → Install from File** to upload `{IMAGE}`. After installation, the dashboard checks this fork’s releases by default. An explicit repository override takes precedence.

[Build and QEMU tests]({run}) passed. Automated checks do not cover physical router hardware.

SHA-256: `{expected[IMAGE][7:]}`

{marker}"""
    release = release_for(tag)
    if release and (marker not in release['body'] or release['target_commitish'] != commit or release['prerelease']):
        raise ValueError('Refusing to modify an unrelated release')
    if release and not release['draft']:
        if {a['name']: a['digest'] for a in release['assets']} != expected or api('commits/' + tag)['sha'] != commit:
            raise ValueError('Published release differs from this build')
        return release['html_url']

    def guard():
        if api('commits/main')['sha'] != commit:
            raise ValueError('main changed since this build')
        if any(r['ref'] == 'refs/tags/' + tag for r in api('git/matching-refs/tags/' + tag)):
            raise ValueError('Refusing to reuse an existing tag')

    guard()
    if not release:
        gh('release', 'create', tag, '--draft', '--target', commit, '--notes', notes,
           '--title', f'NeoPhoenix {tag} for the Beryl AX (GL-MT3000)')
        # GitHub may take a few seconds to list a new draft. Retry only
        # the read, never creation or a mismatched release.
        for delay in (0, 2, 4, 8, 16):
            if delay:
                time.sleep(delay)
            release = release_for(tag)
            if release:
                break
    if not release or release['prerelease'] or not release['draft'] or marker not in release['body'] or release['target_commitish'] != commit:
        raise ValueError('Could not verify draft')
    assets = {a['name']: a['digest'] for a in release['assets']}
    for name in expected:
        if name not in assets:
            gh('release', 'upload', tag, str(folder / name))
    endpoint = 'releases/' + str(release['id'])
    draft = api(endpoint)
    if not draft['draft'] or draft['target_commitish'] != commit or draft['tag_name'] != tag or draft['prerelease']:
        raise ValueError('Draft changed during upload')
    if {a['name']: a['digest'] for a in draft['assets']} != expected:
        raise ValueError('Uploaded file digests differ from the tested files')
    guard()
    result = api(endpoint, '-X', 'PATCH', '-F', 'draft=false', '-f', 'make_latest=true')
    if result['draft'] or api('commits/' + tag)['sha'] != commit:
        raise ValueError('Could not verify published release')
    return result['html_url']


if __name__ == '__main__':
    url = publish(Path('art'), 'v' + os.environ['VERSION'], os.environ['OPENWRT'],
                  os.environ['COMMIT'], os.environ['RUN_URL'])
    print(url)
    with open(os.environ['GITHUB_STEP_SUMMARY'], 'a') as out:
        print(f'[Published firmware]({url})', file=out)
