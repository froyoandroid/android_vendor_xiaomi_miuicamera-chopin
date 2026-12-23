#!/usr/bin/env python3
# Turn android:allowBackup off in MiuiCamera.apk. Its backup agent extends
# miui.app.backup.FullBackupAgent from the MIUI framework, so every backup run
# crashed the app.
import struct
import sys
import zipfile

ALLOW_BACKUP_RES_ID = 0x01010280
BOOLEAN_TRUE = struct.pack('<IHBBI', 0xFFFFFFFF, 8, 0, 0x12, 0xFFFFFFFF)
BOOLEAN_FALSE = struct.pack('<IHBBI', 0xFFFFFFFF, 8, 0, 0x12, 0)


def disallow_backup(manifest: bytes) -> bytes:
    res_map = 8 + struct.unpack_from('<I', manifest, 12)[0]
    chunk_type, header_size, size = struct.unpack_from('<HHI', manifest, res_map)
    assert chunk_type == 0x0180, 'No resource map in the manifest'
    ids = struct.unpack_from(f'<{(size - header_size) // 4}I', manifest, res_map + header_size)
    name = struct.pack('<I', ids.index(ALLOW_BACKUP_RES_ID))
    if manifest.count(name + BOOLEAN_FALSE) == 1 and manifest.count(name + BOOLEAN_TRUE) == 0:
        return manifest
    assert manifest.count(name + BOOLEAN_TRUE) == 1, 'android:allowBackup="true" not found'
    return manifest.replace(name + BOOLEAN_TRUE, name + BOOLEAN_FALSE)


def main(path: str) -> None:
    with zipfile.ZipFile(path) as apk:
        entries = [(info, apk.read(info)) for info in apk.infolist()]
    with zipfile.ZipFile(path, 'w') as apk:
        for info, data in entries:
            if info.filename == 'AndroidManifest.xml':
                data = disallow_backup(data)
            apk.writestr(info, data)


if __name__ == '__main__':
    main(sys.argv[1])
