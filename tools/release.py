"""Builds the package and everything a release needs into dist/.

    python tools/release.py            build, check and write dist/
    python tools/release.py --no-build reuse the package already in dist/

Version, name and game come from horizon-mod.toml, the changelog from CHANGELOG.md. Nothing is uploaded.
"""
import datetime
import hashlib
import json
import pathlib
import re
import shutil
import subprocess
import sys
import tomllib

OWNER, OWNER_ID, REPO = 'fenomp12', 101055434, 'shared-soul'
SUMMARY = ('Co-op mod where all players share the same health, hunger, inventory, armor, XP, effects and Ender Chest. '
           'If one dies, everyone dies.')
CATEGORIES = ['game-mechanics']
TAGS = ['co-op', 'multiplayer', 'survival', 'challenge', 'server-side']

ROOT = pathlib.Path(__file__).resolve().parent.parent
DIST = ROOT / 'dist'


def write(path, text):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text.strip() + '\n', encoding='utf-8', newline='\n')


def main():
    manifest = tomllib.loads((ROOT / 'horizon-mod.toml').read_text(encoding='utf-8'))
    id, version, game = manifest['id'], manifest['version'], manifest['native']['game']
    crate = tomllib.loads((ROOT / 'Cargo.toml').read_text(encoding='utf-8'))
    if crate['package']['version'] != version:
        sys.exit('Cargo.toml and horizon-mod.toml have different versions')
    found = re.search(rf'^## {re.escape(version)} - (\d{{4}}-\d\d-\d\d)\n(.*?)(?=^## |\Z)',
                      (ROOT / 'CHANGELOG.md').read_text(encoding='utf-8'), re.M | re.S)
    if not found:
        sys.exit(f'CHANGELOG.md has no "## {version} - YYYY-MM-DD" section')
    date, changes = datetime.date.fromisoformat(found[1]), found[2].strip()

    file = f'{id}-{version}.hmod'
    package = DIST / file
    if '--no-build' not in sys.argv:
        shutil.rmtree(DIST, ignore_errors=True)
        subprocess.run(['cargo', 'horizon-mod', 'build'], cwd=ROOT, check=True)
        target = json.loads(subprocess.run(['cargo', 'metadata', '--format-version=1', '--no-deps'], cwd=ROOT,
                                           check=True, capture_output=True).stdout)['target_directory']
        built = next(p for p in (ROOT / 'target/horizon-mod' / f'{id}.hmod',
                                 pathlib.Path(target) / 'horizon-mod' / f'{id}.hmod') if p.exists())
        DIST.mkdir(exist_ok=True)
        shutil.copyfile(built, package)
    subprocess.run(['cargo', 'horizon-mod', 'check', str(package)], cwd=ROOT, check=True)

    sha256 = hashlib.sha256(package.read_bytes()).hexdigest()
    url = f'https://github.com/{OWNER}/{REPO}/releases/download/v{version}/{file}'
    description = (ROOT / 'tools/catalog-description.md').read_text(encoding='utf-8').strip()
    write(DIST / 'SHA256SUMS', f'{sha256}  {file}')
    write(DIST / 'release-notes.md', f'''
Shared Soul is a co-op mod for Horizon that makes every player in the world share the same health, hunger, inventory, armor, XP, status effects and Ender Chest. If one player dies, everyone dies.

{changes}

### Installing

Add `{file}` to your instance in the Horizon launcher's **Mods** tab. Only the host or the server needs it. Requires Horizon for Minecraft {game}. Back up your world first: joining merges everyone's inventories.

SHA-256: `{sha256}`
''')
    q = lambda value: json.dumps(value, ensure_ascii=False)
    write(DIST / f'catalog/mods/{id}.toml', f'''
id = "{id}"
kind = "native-mod"
name = {q(manifest['name'])}
summary = {q(SUMMARY)}
description = """
{description}
"""
authors = {q(manifest['authors'])}
owners = ["{OWNER}"]
owner_ids = [{OWNER_ID}]
license = "{crate['package']['license']}"
source = "https://github.com/{OWNER}/{REPO}"
icon = "icons/{id}.png"
categories = {q(CATEGORIES)}
tags = {q(TAGS)}

[[versions]]
version = "{version}"
published = "{date}"
game = "{game}"
file = "{file}"
sha256 = "{sha256}"
changelog = """
{changes}
"""
''')
    icons = DIST / 'catalog/icons'
    icons.mkdir(parents=True, exist_ok=True)
    shutil.copyfile(ROOT / 'icon.png', icons / f'{id}.png')
    write(DIST / 'pull-request.md', f'''
**Project:** `{id}`, new project

**File:** {url}

Shared Soul makes everyone in a world share one life: health, hunger, inventory, experience, effects, Ender Chest and
death. It is server-side (`side = "server"`), so only the host installs it. It uses the public mod API only, with no
mixins, internals, `unsafe`, file or network access.

- Game: {game}, Horizon `{manifest['native']['horizon'][:7]}`
- SHA-256: `{sha256}`
- Source: https://github.com/{OWNER}/{REPO}/tree/v{version}

- [ ] I made it, or I am allowed to publish it, under the licence the entry names.
- [ ] If it ports or translates another mod, the original's licence allows it (or its authors agreed), and my page
      credits and links the original.
- [ ] It has no code, assets or data from Minecraft, Mojang or Microsoft, and nothing that harms players.
- [ ] I read and accept the [mod policy](https://github.com/horizon-rust/horizon-mods/blob/main/MOD-POLICY.md): I am this
      project's author or publisher and responsible for it; the Horizon project is not.
- [ ] The `source` link has the code this file was built from.
- [ ] I ran `cargo horizon-mod check <file>` and it passed.
''')
    print(f'{file}  {package.stat().st_size} bytes\nsha256  {sha256}\nurl     {url}')


if __name__ == '__main__':
    main()
