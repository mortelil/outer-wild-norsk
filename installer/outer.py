# SPDX-License-Identifier: GPL-3.0-only
"""Steam build 20230391. All game writes go through the shared transaction."""
import bz2
import json
import os
from core import Installer, InstallError, digest, safe_path
from payloads import PayloadResolver

MANAGED = 'OuterWilds_Data/Managed/'
ASSEMBLY = MANAGED + 'Assembly-CSharp.dll'
CONFIG = MANAGED + 'OWML.Config.json'


def number(b):
    if len(b) != 8:
        raise InstallError('Ufullstendig endringsfil.')
    value = int.from_bytes(b, 'little')
    return -(value & (2**63-1)) if value >> 63 else value


def apply_delta(old, patch):
    # BSDIFF40: three bzip2 streams of control triples, byte differences and literals.
    a, b, size = [number(patch[i:i+8]) for i in (8, 16, 24)]
    if patch[:8] != b'BSDIFF40' or min(a,b,size)<0 or size>8000000:
        raise InstallError('Ugyldig endringsfil.')
    ctrl, diff, extra = map(bz2.decompress, (patch[32:32+a], patch[32+a:32+a+b], patch[32+a+b:]))
    pos = di = ei = 0
    out = bytearray()
    for i in range(0,len(ctrl),24):
        x,y,z = [number(ctrl[j:j+8]) for j in (i,i+8,i+16)]
        if min(x,y)<0 or len(out)+x+y>size:
            raise InstallError('Ugyldig lengde i endringsfil.')
        out.extend((d+(old[p] if 0<=p<len(old) else 0)) & 255
                   for p,d in enumerate(diff[di:di+x],pos))
        out.extend(extra[ei:ei+y])
        pos += x+z
        di += x
        ei += y
    if len(out)!=size:
        raise InstallError('Ufullstendig resultat.')
    return bytes(out)


class OuterInstaller(Installer):
    def payload(self, root=None):
        if root is None:
            raise InstallError('Kontrollen krever den lokale Steam-utgaven av Outer Wilds.')
        resolver = PayloadResolver(self.bundle,self.game,safe_path,InstallError)
        files = {}
        for name, spec in self.game['files'].items():
            if name == ASSEMBLY:
                data = safe_path(root,name).read_bytes()
                if digest(data) != spec['sha256']:
                    if digest(data) not in spec['replace_hashes']:
                        raise InstallError('Ukjent spillversjon.')
                    patch = (self.bundle/'assembly.patch').read_bytes()
                    if digest(patch) != self.game['patch_sha256']:
                        raise InstallError('Endringsfilen er skadet.')
                    data = apply_delta(data,patch)
            elif name == CONFIG:
                # WineChecker adds Z: itself under Proton.
                data = json.dumps(dict(gamePath=str(root),owmlPath=str(root/'OWML')+os.sep,
                    debugMode=False,forceExe=False,incrementalGC=True,socketPort=0,
                    disableVersionPopup=False),indent=2).encode()
            elif 'download' in spec:
                data = resolver.resolve(spec)
            else:
                data = safe_path(self.bundle/'payload',name).read_bytes()
            if name != CONFIG and digest(data)!=spec['sha256']:
                raise InstallError('Feil kontrollsum for '+name)
            files[name]=data
        return files

    def plan(self, folder):
        root=self.folder(folder)
        if safe_path(root,CONFIG).exists() and not safe_path(root,'OWML/Mods/xen.LocalizationUtility/manifest.json').is_file():
            raise InstallError('Du har allerede OWML. Bruk den manuelle ZIP-filen i modmappa di.')
        return super().plan(root)
