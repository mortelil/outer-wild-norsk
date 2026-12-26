# Bygging

Klon med `--recurse-submodules`. Bruk Python 3.12 på Windows x64 eller Ubuntu 22.04 x64 og kjør fra prosjektroten.

```sh
python -m pip install -r installer/requirements.txt
python -m unittest discover -s installer/shared/tests
python installer/package.py --gui
```

Resultatene ligger i dist. Publiser også gui-kilder.zip med kildekode og Qt-kilder. Installatøren bruker uendret felleskode med en egen oppstart og underklasse for Outer Wilds. Interplanetary Polyglot er pakket fra den offisielle 0.3.3-utgivelsen. OWML hentes fra utgivelse 2.16.4 med låst SHA-256. Bare bibliotekene som trengs i Managed blir lagt inn.

assembly.patch er en BSDIFF40-differanse mellom spillerens originale Assembly-CSharp.dll i Steam-bygg 20230391 og samme fil etter OWML 2.16.4. Den kan gjenskapes med bsdiff4.diff(original, modifisert). Både inndata og resultat sammenlignes med files.json. Spillbibliotekene er ikke del av pakken. Backup av filer som erstattes ligger i .spill-pa-norsk/backups/outer-wild-norsk i spillmappa. Fjerning av norsk beholder modlasteren.

Modden er kompilert fra mod/Norwegian.cs med Mono og referanser til OWML.ModHelper, OWML.Common, OWML.Abstractions, UnityEngine.CoreModule, UnityEngine og netstandard fra OWML. I XML-fila krever Polyglot de engelske oppslagsnøklene. Bare verdiene oversettes. Ved tekstendringer kjøres python installer/sync.py før bygging.
