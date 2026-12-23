"""Fail the build if the SDK reused an updater package with the wrong feed."""
from pathlib import Path
import subprocess
import sys
import zlib

root = Path(sys.argv[1])
library = root / 'packages/cortex-update/files/lib/cortex/update.uc'
source = library.read_bytes()
board = source.split(b"'glinet,gl-mt3000': {", 1)[1].split(b'}', 1)[0]
if b"repo: 'shaelr/gl-mt3000-openwrt'" not in board:
    sys.exit('Beryl AX update feed is not the fork')

# apk v3 packages store the payload after an ADB compression header.
apk, = (root / 'out/packages').glob('cortex-update-*.apk')
data = apk.read_bytes()
if data[:4] == b'ADBd':
    data = zlib.decompress(data[4:], -15)
elif data[:4] == b'ADBz':
    data = subprocess.check_output(['zstd', '-dc'], input=data[4:])
if source not in data:
    sys.exit('The compiled cortex-update package does not contain the patched updater')
manifest, = (root / 'out').glob('*glinet_gl-mt3000.manifest')
if not any(line.startswith('cortex-update - ') for line in manifest.read_text().splitlines()):
    sys.exit('Missing cortex-update in Beryl AX image manifest')
print('Verified Beryl AX updater package and image manifest')
