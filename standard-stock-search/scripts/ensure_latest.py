"""Check the latest official stable release before each skill invocation; update if needed."""
import argparse
import hashlib
import io
import json
import os
from pathlib import Path, PurePosixPath
import re
import shutil
import sys
import tempfile
from datetime import datetime, timezone
import urllib.request
import zipfile

REPO = 'jaychou20172017/standard-stock-search'
API = 'https://api.github.com/repos/' + REPO + '/releases/latest'
PREFIX = 'standard-stock-search/'
MAX_BYTES = 30 * 1024 * 1024

def version(text):
    if not re.fullmatch(r'v?\d+\.\d+\.\d+', text.strip()):
        raise ValueError('版本格式无效 / Invalid stable version')
    return tuple(map(int, text.strip().lstrip('v').split('.')))

def fetch(url, limit=MAX_BYTES):
    req = urllib.request.Request(url, headers={'User-Agent': 'standard-stock-search-updater',
                                             'Accept': 'application/vnd.github+json' if url == API else 'application/octet-stream'})
    with urllib.request.urlopen(req, timeout=20) as response:
        data = response.read(limit + 1)
    if len(data) > limit:
        raise ValueError('下载超过大小限制 / Download too large')
    return data

def safe_name(name):
    rel = PurePosixPath(name)
    if (not isinstance(name, str) or not name or '\\' in name or ':' in name
            or rel.is_absolute() or any(p in ('', '.', '..', '.git') for p in name.split('/'))):
        raise ValueError('更新包含无效路径 / Invalid update path')
    return name

def unpack(data, target, expected):
    with zipfile.ZipFile(io.BytesIO(data)) as z:
        entries = z.infolist()
        if len(entries) > 300 or sum(i.file_size for i in entries) > MAX_BYTES:
            raise ValueError('更新包大小或文件数异常 / Invalid archive size')
        names = [i.filename for i in entries if not i.is_dir()]
        if len(names) != len(set(names)):
            raise ValueError('更新包重复文件 / Duplicate archive entries')
        for item in entries:
            if not item.filename.startswith(PREFIX) or ((item.external_attr >> 16) & 0o170000) == 0o120000:
                raise ValueError('更新包路径或符号链接异常 / Invalid archive entry')
            if not item.is_dir():safe_name(item.filename[len(PREFIX):])
        files = json.loads(z.read(PREFIX + 'manifest.json'))
        if (not isinstance(files, list) or any(not isinstance(n, str) for n in files)
                or len(files) != len(set(files))):
            raise ValueError('更新清单无效 / Invalid manifest')
        for name in files:safe_name(name)
        required = {'VERSION','manifest.json','SKILL.md','SKILL.en.md','LICENSE','scripts/ensure_latest.py'}
        if not required.issubset(files) or set(names) != {PREFIX + n for n in files}:
            raise ValueError('更新包与清单不一致 / Archive/manifest mismatch')
        if version(z.read(PREFIX + 'VERSION').decode()) != version(expected):
            raise ValueError('更新包版本不一致 / Archive version mismatch')
        for name in files:
            path = target / name; path.parent.mkdir(parents=True, exist_ok=True)
            path.write_bytes(z.read(PREFIX + name))
    return files

def apply_files(root, stage, files):
    # Keep unmanaged files and user data untouched. Preserve originals for rollback.
    for name in files:
        dest = root / name
        for part in (dest, *dest.parents):
            if part == root:break
            if part.is_symlink():raise ValueError('更新目标包含符号链接 / Symlink in managed path')
        if dest.exists() and not dest.is_file():raise ValueError('更新目标不是文件 / Invalid managed target')
    stamp = datetime.now(timezone.utc).strftime('%Y%m%dT%H%M%S%fZ')
    backup = root.parent / ('.' + root.name + '-backup-' + stamp)
    backup.mkdir()
    originals = set()
    for name in files:
        dest = root / name
        if dest.exists():
            saved = backup / name;saved.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(dest, saved);originals.add(name)
    # Never overwrite a filled request template. Users may have edited its asset copy.
    asset = 'assets/采购需求模板.xlsx'
    if asset in originals:
        import xml.etree.ElementTree as ET
        with zipfile.ZipFile(root / asset) as z:
            sheet = ET.fromstring(z.read('xl/worksheets/sheet1.xml'))
            ns = {'s':'http://schemas.openxmlformats.org/spreadsheetml/2006/main'}
            if any(c.find('s:v',ns) is not None or c.find('s:is',ns) is not None or c.find('s:f',ns) is not None
                   for row in sheet.findall('.//s:row',ns) if int(row.attrib['r']) >= 5 for c in row):
                raise ValueError('模板含填写内容，请先另存业务文件并恢复空白模板 / Filled template; save it separately before updating')
    changed = []
    try:
        for name in sorted(files, key=lambda n: n == 'VERSION'):
            dest = root / name;dest.parent.mkdir(parents=True, exist_ok=True)
            os.replace(stage / name, dest);changed.append(name)
    except Exception:
        for name in reversed(changed):
            if name in originals:shutil.copy2(backup / name, root / name)
            else:(root / name).unlink()
        raise
    return str(backup)

def ensure(root, check_only=False, loader=fetch):
    root = Path(root).resolve()
    lock = root.parent / ('.' + root.name + '.update-lock')
    if lock.exists() or lock.is_symlink():
        raise FileExistsError(f'更新正在进行或曾中断 / Update active or interrupted: {lock}')
    local = (root / 'VERSION').read_text().strip() if (root / 'VERSION').exists() else '0.0.0'
    release = json.loads(loader(API))
    tag = release['tag_name']; remote = version(tag)
    if release.get('draft') or release.get('prerelease'):
        raise ValueError('不是正式发行版 / Not a stable release')
    result = dict(local_version=local,latest_version=tag.lstrip('v'),checked_at=datetime.now(timezone.utc).isoformat(),
                  repository=REPO,ready=False,status='update_required',updated=False)
    if version(local) > remote:
        result['status']='local_newer_than_release'
        return result
    if version(local) == remote:
        result.update(ready=True,status='latest');return result
    if check_only:return result
    asset = 'standard-stock-search-' + tag + '.zip'
    urls = {a['name']:a['browser_download_url'] for a in release.get('assets',[])}
    expected_base = 'https://github.com/' + REPO + '/releases/download/' + tag + '/'
    for name in (asset, asset + '.sha256'):
        if urls.get(name) != expected_base + name:raise ValueError('缺少官方更新包或校验文件 / Missing official update assets')
    digest = loader(urls[asset + '.sha256']).decode().split()[0]
    if not re.fullmatch('[0-9a-fA-F]{64}',digest):raise ValueError('SHA256格式无效 / Invalid checksum')
    data = loader(urls[asset])
    if hashlib.sha256(data).hexdigest() != digest.lower():raise ValueError('更新包校验失败 / Checksum mismatch')
    lock.mkdir()  # Another updater or interrupted update must be reviewed, never ignored.
    try:
        with tempfile.TemporaryDirectory(prefix='.' + root.name + '-stage-',dir=root.parent) as tmp:
            stage=Path(tmp);files=unpack(data,stage,tag)
            result['backup']=apply_files(root,stage,files)
    finally:lock.rmdir()
    result.update(local_version=tag.lstrip('v'),ready=True,status='updated',updated=True,
                  reload_required=True)
    return result

if __name__ == '__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--check-only',action='store_true',help='仅检查，不更新 / Check without installing')
    args=parser.parse_args()
    try:
        result=ensure(Path(__file__).resolve().parents[1],args.check_only)
        print(json.dumps(result,ensure_ascii=False,indent=2))
        sys.exit(0 if result['ready'] else 2)
    except Exception as exc:
        print(json.dumps(dict(ready=False,status='blocked',error=str(exc)),ensure_ascii=False),file=sys.stderr)
        sys.exit(1)
