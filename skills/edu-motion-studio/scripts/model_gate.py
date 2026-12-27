"""查詢公開 GLB 候選，或依已審核的來源紀錄取得可重用模型。"""
import argparse
from datetime import datetime, timezone
import hashlib
import http.client
import json
import os
from pathlib import Path
import re
import struct
import sys
import tempfile
import urllib.parse
import urllib.request

LUNGS = Path(__file__).resolve().parents[1] / 'templates/science/lungs.source.json'
LIBRARIES = {
    'hubmapconsortium/ccf-3d-reference-object-library': 'f1a3a63f110e27ff0736047d52d04dba5d3087f9',
    'KhronosGroup/glTF-Sample-Assets': '6927e3f720516e33929f0361d564a2c075f4b3d2',
}
LICENSES = {
    'CC-BY-4.0': 'https://creativecommons.org/licenses/by/4.0/',
    'CC0-1.0': 'https://creativecommons.org/publicdomain/zero/1.0/',
}
MAX_SIZE = 32 * 1024 * 1024
SOURCE_ERRORS = (OSError, http.client.HTTPException, ValueError)


class NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, *args, **kwargs):
        raise ValueError('來源重新導向，請重新核對網址')


def download(url, limit):
    request = urllib.request.Request(url, headers={'User-Agent': 'edu-motion-studio/model-gate'})
    with urllib.request.build_opener(NoRedirect()).open(request, timeout=10) as response:
        data = response.read(limit + 1)
    if len(data) > limit:
        raise ValueError('來源超出大小限制')
    return data


def find(query):
    """Only the two fixed catalog requests leave this machine. Filter locally."""
    terms = re.findall('[a-z0-9]+', query.lower())
    if not terms:
        raise ValueError('請用模型的英文關鍵字，例如 lung、heart 或 engine')
    matches, errors = [], []
    for project, rev in LIBRARIES.items():
        try:
            tree = json.loads(download(
                f'https://api.github.com/repos/{project}/git/trees/{rev}?recursive=1', 2*1024*1024))
            if (not isinstance(tree, dict) or tree.get('truncated') or tree.get('sha') != rev
                    or not isinstance(tree.get('tree'), list)):
                raise ValueError('索引版本不符或不完整')
            for row in tree['tree']:
                if not isinstance(row, dict) or not isinstance(row.get('path'), str) or type(row.get('size')) is not int:
                    continue
                path = row['path']
                if not path.endswith('.glb') or not all(t in path.lower() for t in terms):
                    continue
                if row['size'] > MAX_SIZE or 'UnderReview' in path:
                    continue
                if project.startswith('KhronosGroup/') and '/glTF-Binary/' not in path:
                    continue
                link = f'https://github.com/{project}/tree/{rev}/' + urllib.parse.quote(path.rsplit('/', 1)[0])
                matches.append(dict(project=project, revision=rev, path=path, bytes=row['size'], review=link))
        except SOURCE_ERRORS as error:
            errors.append(f'{project} · {error}')
    # Sort newer versions first within the same category. Prefer complete
    # organs over extraction sites and landmark-only meshes.
    matches.sort(key=lambda row: row['path'], reverse=True)
    matches.sort(key=lambda row: (row['path'].count('/'), len(Path(row['path']).name)))
    return dict(status='review_required', candidates=matches[:5], errors=errors)


def reviewed(record):
    """A human/skill must check the *asset* terms before writing a source record."""
    if not isinstance(record, dict):
        raise ValueError('來源紀錄須為 JSON 物件')
    for field in ('title', 'creators', 'project', 'revision', 'path', 'license',
                  'license_source', 'sha256'):
        if not isinstance(record.get(field), str) or not record[field].strip():
            raise ValueError('來源紀錄缺少 ' + field)
    if record['license'] not in LICENSES:
        raise ValueError('自動取得僅接受已核實的 CC-BY-4.0、CC0-1.0')
    link = urllib.parse.urlsplit(record['license_source'])
    if link.scheme != 'https' or not link.hostname or link.username or link.password:
        raise ValueError('需提供 HTTPS 授權依據')
    project, rev, path = record['project'], record['revision'], record['path']
    if (not re.fullmatch(r'[\w-]+/[\w.-]+', project, re.ASCII)
            or not re.fullmatch('[0-9a-f]{40}', rev)
            or not path.endswith('.glb')
            or any(x in ('', '.', '..') for x in (project+'/'+path).split('/'))
            or '\\' in path):
        raise ValueError('請指定 GitHub 專案、固定 commit 和 GLB 路徑')
    if type(record.get('bytes')) is not int or not 28 <= record['bytes'] <= MAX_SIZE:
        raise ValueError('GLB 大小不符，最多 32 MiB')
    if not re.fullmatch('[0-9a-f]{64}', record['sha256']):
        raise ValueError('需要完整的 SHA-256')
    return dict(record, project_url=f'https://github.com/{project}',
                asset_url=f'https://github.com/{project}/blob/{rev}/'+urllib.parse.quote(path),
                license_url=LICENSES[record['license']])


def glb_chunks(data):
    if len(data) < 28 or struct.unpack_from('<4sII', data) != (b'glTF', 2, len(data)):
        raise ValueError('不是有效的 GLB 2.0 檔')
    n, kind = struct.unpack_from('<I4s', data, 12)
    if kind != b'JSON' or n % 4 or n > min(len(data)-28, 4*1024*1024):
        raise ValueError('GLB JSON 標頭有誤')
    length, kind = struct.unpack_from('<I4s', data, 20+n)
    if kind != b'BIN\0' or not length or length+28+n != len(data):
        raise ValueError('GLB 缺少完整的二進位資料')
    doc = json.loads(data[20:20+n])
    if (not isinstance(doc, dict) or not isinstance(doc.get('meshes'), list) or not doc['meshes']
            or not isinstance(doc.get('buffers'), list) or len(doc['buffers']) != 1
            or any(not isinstance(doc.get(k, []), list) for k in ('images', 'skins', 'animations'))
            or any(not isinstance(e, dict) or 'uri' in e
                   for k in ('buffers', 'images') for e in doc.get(k, []))):
        raise ValueError('需要內含網格且不引用外部檔案的 GLB')
    return doc, memoryview(data)[28+n:]


def summary(data):
    # Keep binary arrays and long node lists out of the agent's context.
    doc, _ = glb_chunks(data)
    names = [m['name'][:80] for m in doc['meshes']
             if isinstance(m, dict) and isinstance(m.get('name'), str)]
    return dict(meshes=len(doc['meshes']), sample=names[:8],
                skins=len(doc.get('skins', [])), animations=len(doc.get('animations', [])))


def verify(data, source):
    if len(data) != source['bytes'] or hashlib.sha256(data).hexdigest() != source['sha256']:
        raise ValueError('模型大小或 SHA-256 不符')
    glb_chunks(data)


def acquire(record, cache=None, offline=False):
    source = reviewed(record)
    if cache is None:
        cache = Path(os.environ.get('XDG_CACHE_HOME') or Path.home()/'.cache')/'edu-motion-studio/models'
    path = Path(cache) / (source['sha256']+'.glb')

    def result(origin):
        source['retrieved'] = datetime.fromtimestamp(path.stat().st_mtime, timezone.utc).date().isoformat()
        return source, data, path, origin

    if path.exists():
        try:
            with path.open('rb') as f:
                data = f.read(source['bytes'] + 1)
            verify(data, source)
            return result('cache')
        except SOURCE_ERRORS:
            if offline:
                raise
    if offline:
        raise ValueError('離線快取中沒有符合的版本')
    url = ('https://raw.githubusercontent.com/' + source['project'] + '/' + source['revision']
           + '/' + urllib.parse.quote(source['path']))
    data = download(url, source['bytes'])
    verify(data, source)
    path.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(dir=path.parent) as scratch:
        tmp = Path(scratch) / path.name
        tmp.write_bytes(data)
        tmp.replace(path)
    return result('download')


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    subs = parser.add_subparsers(dest='action', required=True)
    search = subs.add_parser('find', help='查詢兩個公開索引，最多列出五筆待審核項目')
    search.add_argument('query')
    fetch = subs.add_parser('fetch', help='取得已審核模型，可指定來源 JSON')
    fetch.add_argument('record', type=Path, nargs='?', default=LUNGS)
    fetch.add_argument('--cache-dir', type=Path)
    fetch.add_argument('--offline', action='store_true')
    args = parser.parse_args()
    try:
        if args.action == 'find':
            output = find(args.query)
        else:
            record = json.loads(args.record.read_text(encoding='utf-8'))
            source, data, path, origin = acquire(record, args.cache_dir, args.offline)
            output = dict(source=source, file=str(path), origin=origin, summary=summary(data))
        print(json.dumps(output, indent=2, ensure_ascii=False))
        if output.get('errors') and not output['candidates']:
            sys.exit(1)
    except SOURCE_ERRORS as err:
        parser.error(str(err))


if __name__ == '__main__':
    main()
