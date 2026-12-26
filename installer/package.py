# SPDX-License-Identifier: GPL-3.0-only
from pathlib import Path
import json, hashlib, shutil, sys, zipfile, tempfile
ROOT=Path(__file__).resolve().parent
PROJECT=ROOT.parent
SLUG='outer-wild-norsk'
VERSION='0.2.0'
OWML='7c4a4bc695e21811ddebcf9ef32deac1d05de35390d026a2f369b8f7402354f3'
POLY='13470b0ca13a4373a41099668377c9ae7998b57985fcb796410599af4176ec69'
MANAGED='OuterWilds_Data/Managed/'
def sha(data):
    return hashlib.sha256(data).hexdigest()

def prepare():
    bundle=ROOT/'bundle'
    out=PROJECT/'dist'
    out.mkdir(exist_ok=True)
    if bundle.exists():shutil.rmtree(bundle)
    shutil.copytree(ROOT/'licenses',bundle/'licenses')
    (bundle/'sources').mkdir()
    (bundle/'sources/Avhengigheter.txt').write_text(
        'https://github.com/ow-mods/owml/tree/2.16.4\nhttps://github.com/xen-42/outer-wilds-localization-utility/tree/v0.3.3\n',encoding='utf8')
    (bundle/'THIRD-PARTY-NOTICES.txt').write_text(
        'Spill på norsk og adapteren: GPL-3.0-only. Interplanetary Polyglot 0.3.3: MIT. '
        'OWML 2.16.4 hentes separat. Se licenses/ og sources/.',encoding='utf8')
    files={}
    checks={}
    patch=(ROOT/'data/assembly.patch').read_bytes()
    (bundle/'assembly.patch').write_bytes(patch)
    for leaf,row in json.loads((ROOT/'files.json').read_text()).items():
        name=MANAGED+leaf
        spec=files[name]=dict(kind='loader',sha256=row['sha256'])
        if 'member' in row:
            spec['download']=dict(archive='owml',member=row['member'])
        if 'original' in row:
            checks[name]=[row['original'],row['sha256']]
            spec.update(replace_hashes=[row['original']],backup='.spill-pa-norsk/backups/'+SLUG+'/'+name)
    files[MANAGED+'OWML.Config.json']=dict(kind='loader',generated_path=True)
    def add(name,data,kind):
        p=bundle/'payload/OWML/Mods'/name
        p.parent.mkdir(parents=True,exist_ok=True)
        p.write_bytes(data)
        files[p.relative_to(bundle/'payload').as_posix()]=dict(kind=kind,sha256=sha(data))
    poly=ROOT/'data/poly.zip'
    assert sha(poly.read_bytes())==POLY
    with zipfile.ZipFile(poly) as z:
        for leaf in ('LocalizationUtility.dll','manifest.json','default-config.json'):
            add('xen.LocalizationUtility/'+leaf,z.read(leaf),'dependency')
    add('xen.LocalizationUtility/LICENSE.txt',(ROOT/'licenses/Polyglot-MIT.txt').read_bytes(),'dependency')
    with zipfile.ZipFile(out/f'{SLUG}-v{VERSION}-kun-oversettelsen.zip','w',zipfile.ZIP_DEFLATED) as z:
        for p in sorted((PROJECT/'mod/mortelil.Norwegian').rglob('*')):
            if p.is_file():
                name=p.relative_to(PROJECT/'mod').as_posix()
                z.write(p,name)
                add(name,p.read_bytes(),'translation')
        z.write(PROJECT/'README.md','LES-MEG.md')
        z.write(PROJECT/'LICENSE','LICENSE')
    manifest=dict(id=SLUG,title='Outer Wilds',version=VERSION,build='20230391',steam_id='753640',
        steam_folder='Outer Wilds',executable='OuterWilds.exe',loader_name='OWML',
        loader_markers=[MANAGED+'OWML.ModLoader.dll',MANAGED+'OWML.Config.json'],
        conflicts=['BepInEx/core','doorstop_config.ini'],game_checks=checks,files=files,
        downloads={'owml':dict(url='https://github.com/ow-mods/owml/releases/download/2.16.4/OWML.zip',sha256=OWML)},
        required_dependency_licenses=['OWML-MIT.txt','Polyglot-MIT.txt'],patch_sha256=sha(patch),
        install_help='Norsk og Interplanetary Polyglot følger med. OWML hentes ved første kontroll. Har du OWML fra før, bruk den manuelle pakken.',
        language_help='Start Outer Wilds i Steam og velg Norsk bokmål under lyd og språk.',
        launch_command='',launch_help='Start spillet som vanlig med Proton. Ingen ekstra startalternativer er nødvendig.')
    (bundle/'game.json').write_text(json.dumps(manifest,indent=2,ensure_ascii=False),encoding='utf8')
    return bundle,out

if __name__=='__main__':
    if '--gui' not in sys.argv:
        prepare()
    else:
        from shared import build_gui
        # Stage a dedicated entry point without changing shared files for other games.
        with tempfile.TemporaryDirectory() as tmp:
            stage=Path(tmp)/'shared'
            shutil.copytree(ROOT/'shared',stage,ignore=shutil.ignore_patterns('.git','__pycache__'))
            (stage/'app.py').rename(stage/'gui.py')
            shutil.copyfile(ROOT/'entry.py',stage/'app.py')
            shutil.copyfile(ROOT/'outer.py',stage/'outer.py')
            original_notices=build_gui.gui_notices
            def notices(*args,**kwargs):
                build_gui.SHARED=ROOT/'shared'
                original_notices(*args,**kwargs)
            build_gui.gui_notices=notices
            build_gui.SHARED=stage
            build_gui.build(ROOT,VERSION,SLUG,'Outer-Wild-Norsk',prepare,
                source_paths=('README.md','LICENSE','mod/**/*','nb/*.json','installer/data/*','installer/licenses/*','installer/LICENSE','.github/workflows/*.yml'))
