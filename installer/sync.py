# SPDX-License-Identifier: GPL-3.0-only
from pathlib import Path
import hashlib,json,xml.etree.ElementTree as ET
root=Path(__file__).resolve().parents[1]
path=root/'mod/mortelil.Norwegian/assets/Translation.xml'
tree=ET.parse(path)
values={}
for file in sorted((root/'nb').glob('*.json')):
    data=json.loads(file.read_text(encoding='utf8'))
    assert not values.keys() & data.keys()
    values.update(data)
assert len(values)==3729
for family,pattern in [('T','entry'),('L','table_shipLog/*'),('U','table_ui/*')]:
    for row in tree.findall(pattern):
        key=family+hashlib.sha256(row.findtext('key').encode()).hexdigest()[:12]
        el=row.find('value')
        old=el.text or ''
        text=values.pop(key)
        if old.strip()!=text:
            el.text=old[:len(old)-len(old.lstrip())]+text+old[len(old.rstrip()):]
assert not values
tree.write(path,encoding='utf-8',xml_declaration=True)
