#  This file is part of Issuarr.
#
#  Issuarr is free software: you can redistribute it and/or modify
#  it under the terms of the GNU General Public License as published by
#  the Free Software Foundation, either version 3 of the License, or
#  (at your option) any later version.
#
#  Issuarr is distributed in the hope that it will be useful,
#  but WITHOUT ANY WARRANTY; without even the implied warranty of
#  MERCHANTABILITY or FITNESS FOR A PARTICULAR PURPOSE.  See the
#  GNU General Public License for more details.
#
#  You should have received a copy of the GNU General Public License
#  along with Issuarr.  If not, see <http://www.gnu.org/licenses/>.

"""Tools > Library check: comic files in the library that are damaged, or that hold another
archive instead of pages, or that some readers can't open.

Every file in every series folder is opened and each entry read back (zip CRCs; rar
through unrar when it's installed). A file is listed when it won't open, isn't a comic
archive at all (an error page saved as .cbz, say), has no pages, or wraps a single .cbz
or .cbr in place of its pages. A solid RAR that reads fine is listed too, since some readers
(Kavita among them) can't open one. Results are remembered per file, so a second run only
opens files that changed.

From the list a wrapped file can be unwrapped in place (its own ComicInfo.xml kept), and
a damaged one can be swapped for a new download: the file goes to the trash and the
issue is marked Wanted. A solid RAR can be repacked as a .cbz, with the original kept in the trash. Nothing happens to a file until you choose.
"""

import datetime
import os
import shutil
import threading
import zipfile

# Issuarr puts lib/ ahead of site-packages, so a bare "import rarfile" finds the empty lib/rarfile package
from lib.rarfile import rarfile

import mylar
from mylar import db, logger

STATE = {'state': 'idle', 'done': 0, 'total': 0, 'opened': 0, 'trusted': 0, 'finished': None, 'stop': False, 'error': None,
         'comicid': None, 'job': None}
_LOCK = threading.Lock()

IMAGE_EXT = ('.jpg', '.jpeg', '.png', '.webp', '.gif', '.bmp', '.avif', '.jxl')
COMIC_EXT = ('.cbz', '.cbr', '.cb7', '.zip', '.rar')
LISTED = ('damaged', 'nested', 'repack')
MIN_PAGES = 3
ZIP_MAGIC = b'PK\x03\x04'
RAR_MAGIC = b'Rar!\x1a\x07'
OTHER_MAGIC = (b'%PDF', b'7z\xbc\xaf\x27\x1c')


def ensure(myDB=None):
    myDB = myDB or db.DBConnection()
    myDB.action('CREATE TABLE IF NOT EXISTS library_check (path TEXT PRIMARY KEY, size INTEGER, mtime REAL, status TEXT, '
                'detail TEXT, comicid TEXT, issueid TEXT, inner TEXT, checked TEXT)')


def _entries(arc):
    test = lambda i: bool((getattr(i, 'is_dir', None) or getattr(i, 'isdir'))())
    return [i for i in arc.infolist() if not test(i)]


def check_file(path):
    """(status, detail, inner): status is 'ok', 'damaged', 'nested', 'repack' or 'unchecked';
    inner is the wrapped archive's name for a nested file."""
    try:
        with open(path, 'rb') as f:
            head = f.read(8)
    except OSError as e:
        return 'damaged', 'Can\'t be read: %s' % e, None
    if head.startswith(OTHER_MAGIC):
        return 'ok', '', None    # PDF and 7z aren't checked
    solid = False
    try:
        if head.startswith(ZIP_MAGIC):
            arc = zipfile.ZipFile(path)
            with arc:
                bad = arc.testzip()
                if bad is not None:
                    return 'damaged', 'Damaged inside (%s).' % bad, None
                entries = _entries(arc)
        elif head.startswith(RAR_MAGIC):
            arc = rarfile.RarFile(path)
            with arc:
                arc.testrar()
                entries = _entries(arc)
                solid = any(e.flags & rarfile.RAR_FILE_SOLID for e in entries)
        else:
            return 'damaged', 'Not a comic archive (it may be an error page saved under a comic name).', None
    except rarfile.RarCannotExec:
        return 'unchecked', 'A .cbr can only be checked when unrar is installed.', None
    except (zipfile.BadZipFile, rarfile.Error, EOFError, OSError, RuntimeError, ValueError) as e:
        return 'damaged', 'Won\'t open: %s' % e, None
    names = [e.filename for e in entries]
    pages = [n for n in names if n.lower().endswith(IMAGE_EXT)]
    inner = [n for n in names if n.lower().endswith(COMIC_EXT)]
    if inner and len(pages) < MIN_PAGES:
        if len(inner) == 1:
            return 'nested', 'Holds %s instead of pages.' % os.path.basename(inner[0]), inner[0]
        return 'nested', 'Holds %s comic files instead of pages, so it may be a pack.' % len(inner), None
    if len(pages) < MIN_PAGES:
        return 'damaged', 'Has %s page%s.' % (len(pages), '' if len(pages) == 1 else 's'), None
    if solid:
        return 'repack', 'Reads fine, but it\'s a solid RAR, which some readers (Kavita among them) can\'t open.', None
    return 'ok', '', None


def _stat(path):
    st = os.stat(path)
    return st.st_size, st.st_mtime


def scan(comicid=None):
    """Check the library, or with comicid just that series. A series check reads every one of
    its files again, whatever was remembered, since it's asked for when something looks wrong."""
    with _LOCK:
        if STATE['state'] == 'running' or _job_running():
            return False
        STATE.update(state='running', done=0, total=0, opened=0, trusted=0, finished=None, stop=False, error=None,
                     comicid=comicid)
    threading.Thread(target=_scan, args=(comicid,), name='LIBRARY-CHECK', daemon=True).start()
    return True


# WebP conversion reads every entry of a zip (which checks each CRC) when it converts it, or
# when it tries and finds nothing worth saving. While the file is unchanged since, that read
# stands in for opening it again here. Files skipped as already WebP or with no pages weren't read.
WEBP_READ = ('nothing to gain',)
WEBP_READ_REASONS = ('nothing to gain', 'saves less than')


def _webp_reads(myDB):
    """{path: (size, mtime, status, detail)} for files WebP read through, or found damaged."""
    from mylar import webp
    out = {}
    try:
        rows = webp.remembered(myDB)
    except Exception as e:
        logger.fdebug('[LIBRARY-CHECK] Unable to read what WebP remembers: %s' % e)
        return out
    for path, r in rows.items():
        reason = r.get('reason') or ''
        if r['status'] == 'converted' or (r['status'] in WEBP_READ and reason.startswith(WEBP_READ_REASONS)):
            out[path] = (r['size'], r['mtime'], 'ok', '')
        elif r['status'] == 'damaged' and not path.lower().endswith(('.cbr', '.rar')):
            # WebP once called readable RARs damaged when unrar faulted on an old block, so open those here
            out[path] = (r['size'], r['mtime'], 'damaged', 'Found while converting to WebP: %s.' % (reason or 'damaged'))
    return out


def _scan(comicid=None):
    from mylar import matching
    try:
        myDB = db.DBConnection()
        ensure(myDB)
        if comicid:
            known, webp_read = {}, {}
            comics = myDB.select('SELECT * FROM comics WHERE ComicID=? AND ComicLocation IS NOT NULL', [comicid])
        else:
            known = {r['path']: r for r in myDB.select('SELECT path, size, mtime FROM library_check')}
            webp_read = _webp_reads(myDB)
            comics = myDB.select('SELECT * FROM comics WHERE ComicLocation IS NOT NULL ORDER BY ComicSortName')
        work = []
        for c in comics:
            linked = {r['Location']: r['IssueID'] for r in myDB.select(
                "SELECT IssueID, Location FROM issues WHERE ComicID=? AND Location IS NOT NULL AND Status='Downloaded'", [c['ComicID']])}
            for f in matching.walk(matching.series_dirs(c)):
                work.append((f['path'], c['ComicID'], linked.get(f['name'])))
        STATE['total'] = len(work)
        seen = set()
        for path, comicid, issueid in work:
            if STATE['stop']:
                break
            seen.add(path)
            STATE['done'] += 1
            try:
                size, mtime = _stat(path)
            except OSError:
                continue
            row = known.get(path)
            if row and row['size'] == size and row['mtime'] == mtime:
                myDB.action('UPDATE library_check SET comicid=?, issueid=? WHERE path=?', [comicid, issueid, path])
                continue
            read = webp_read.get(path)
            if read and read[:2] == (size, mtime):
                status, detail, inner = read[2], read[3], None
                STATE['trusted'] += 1
            else:
                try:
                    status, detail, inner = check_file(path)
                except Exception as e:
                    logger.warn('[LIBRARY-CHECK] Unable to check %s: %s' % (path, e))
                    status, detail, inner = 'unchecked', 'Couldn\'t be checked: %s' % e, None
                STATE['opened'] += 1
            myDB.upsert('library_check', {'size': size, 'mtime': mtime, 'status': status, 'detail': detail, 'inner': inner,
                                          'comicid': comicid, 'issueid': issueid,
                                          'checked': datetime.datetime.now().strftime('%Y-%m-%d %H:%M')}, {'path': path})
        if not STATE['stop'] and not comicid:
            for path in set(known) - seen:
                myDB.action('DELETE FROM library_check WHERE path=?', [path])
        logger.info('[LIBRARY-CHECK] Checked %s files (%s opened, %s already read through by WebP).' % (
            STATE['done'], STATE['opened'], STATE['trusted']))
    except Exception as e:
        logger.warn('[LIBRARY-CHECK] Stopped: %s' % e)
        STATE['error'] = '%s: %s' % (type(e).__name__, e)
    finally:
        STATE.update(state='done', finished=datetime.datetime.now().strftime('%Y-%m-%d %H:%M'))


def stop():
    STATE['stop'] = True


def status(comicid=None):
    """The check's progress and the files that need a look, or with comicid just that series' files."""
    out = {k: STATE[k] for k in ('state', 'done', 'total', 'opened', 'trusted', 'finished', 'error', 'comicid')}
    out['job'] = dict(STATE['job']) if STATE['job'] else None
    myDB = db.DBConnection()
    ensure(myDB)
    rows = myDB.select("SELECT l.*, c.ComicName, c.ComicYear, i.Issue_Number FROM library_check l "
                       "LEFT JOIN comics c ON c.ComicID=l.comicid LEFT JOIN issues i ON i.IssueID=l.issueid "
                       "WHERE l.status IN %s" % (LISTED,) + (" AND l.comicid=?" if comicid else "") +
                       " ORDER BY c.ComicSortName, l.path", [comicid] if comicid else [])
    out['files'] = [{'path': r['path'], 'name': os.path.basename(r['path']), 'status': r['status'], 'detail': r['detail'],
                     'comicid': r['comicid'], 'issueid': r['issueid'], 'series': r['ComicName'], 'year': r['ComicYear'],
                     'number': r['Issue_Number'], 'unwrap': r['status'] == 'nested' and bool(r['inner']),
                     'repack': r['status'] == 'repack',
                     'size': r['size']} for r in rows if os.path.isfile(r['path'])]
    out['unchecked'] = myDB.select("SELECT COUNT(*) AS n FROM library_check WHERE status='unchecked'")[0]['n']
    out['checked'] = myDB.select('SELECT COUNT(*) AS n FROM library_check')[0]['n']
    return out


def _row(myDB, path):
    ensure(myDB)
    return myDB.selectone('SELECT * FROM library_check WHERE path=?', [path]).fetchone()


def _trash(path):
    from mylar import attention
    dest_dir = os.path.join(attention.trash_dir(), datetime.date.today().isoformat())
    os.makedirs(dest_dir, exist_ok=True)
    dest = os.path.join(dest_dir, os.path.basename(path))
    if os.path.exists(dest):
        stem, ext = os.path.splitext(dest)
        dest = '%s (%s)%s' % (stem, int(datetime.datetime.now().timestamp()), ext)
    shutil.move(path, dest)
    return dest


def unwrap(path, rescan=True):
    """Replace a file that wraps one comic archive with that comic's pages, as a .cbz. Its own
    ComicInfo.xml is kept when the inner comic has none. The original goes to the trash."""
    from mylar import matching
    myDB = db.DBConnection()
    row = _row(myDB, path)
    if row is None or row['status'] != 'nested' or not row['inner'] or not os.path.isfile(path):
        return {'ok': False, 'note': 'That file isn\'t one listed to unwrap.'}
    folder = os.path.dirname(path)
    inner_tmp = os.path.join(folder, '.issuarr-unwrap-inner')
    out_tmp = os.path.join(folder, '.issuarr-unwrap.cbz')
    try:
        outer = zipfile.ZipFile(path) if zipfile.is_zipfile(path) else rarfile.RarFile(path)
        with outer:
            outer_names = [e.filename for e in _entries(outer)]
            info = next((n for n in outer_names if os.path.basename(n).lower() == 'comicinfo.xml'), None)
            outer_info = outer.read(info) if info else None
            with outer.open(row['inner']) as src, open(inner_tmp, 'wb') as dst:
                shutil.copyfileobj(src, dst, 1024 * 1024)
        inner = zipfile.ZipFile(inner_tmp) if zipfile.is_zipfile(inner_tmp) else rarfile.RarFile(inner_tmp)
        with inner, zipfile.ZipFile(out_tmp, 'w') as out:
            names = []
            for e in _entries(inner):
                kind = zipfile.ZIP_DEFLATED if e.filename.lower().endswith('.xml') else zipfile.ZIP_STORED
                stamp = tuple(getattr(e, 'date_time', None) or ())[:6]
                if len(stamp) < 6 or stamp[0] < 1980:
                    stamp = (1980, 1, 1, 0, 0, 0)
                out.writestr(zipfile.ZipInfo(e.filename, date_time=stamp), inner.read(e.filename), compress_type=kind)
                names.append(os.path.basename(e.filename).lower())
            if outer_info and 'comicinfo.xml' not in names:
                out.writestr('ComicInfo.xml', outer_info, compress_type=zipfile.ZIP_DEFLATED)
        status, detail, _ = check_file(out_tmp)
        if status != 'ok':
            raise ValueError('the unwrapped comic didn\'t check out: %s' % detail)
    except Exception as e:
        if os.path.exists(out_tmp):
            os.remove(out_tmp)
        if isinstance(e, rarfile.RarCannotExec):
            return {'ok': False, 'note': 'This one needs unrar, which isn\'t installed.'}
        logger.warn('[LIBRARY-CHECK] Could not unwrap %s: %s' % (path, e))
        return {'ok': False, 'note': 'Couldn\'t unwrap it: %s' % e}
    finally:
        if os.path.exists(inner_tmp):
            os.remove(inner_tmp)
    final = os.path.splitext(path)[0] + '.cbz'
    if final != path and os.path.exists(final):
        os.remove(out_tmp)
        return {'ok': False, 'note': '%s already exists next to it.' % os.path.basename(final)}
    trashed = _trash(path)
    os.replace(out_tmp, final)
    if final != path and row['comicid']:
        myDB.action('UPDATE issues SET Location=? WHERE ComicID=? AND Location=?',
                    [os.path.basename(final), row['comicid'], os.path.basename(path)])
    myDB.action('DELETE FROM library_check WHERE path=?', [path])
    logger.info('[LIBRARY-CHECK] Unwrapped %s (original in %s).' % (os.path.basename(final), trashed))
    if row['comicid'] and rescan:
        matching._rescan(row['comicid'])
    return {'ok': True, 'note': 'Unwrapped %s. The original is in the trash.' % os.path.basename(final), 'comicid': row['comicid']}


def redownload(path, rescan=True):
    """Send a damaged file to the trash and mark its issue Wanted so it's searched for again."""
    from mylar import matching
    myDB = db.DBConnection()
    row = _row(myDB, path)
    if row is None or row['status'] not in LISTED or not os.path.isfile(path):
        return {'ok': False, 'note': 'That file isn\'t one listed here.'}
    if not row['issueid']:
        return {'ok': False, 'note': 'That file isn\'t matched to an issue, so there\'s nothing to search for. Use Remove instead.'}
    _trash(path)
    myDB.action('DELETE FROM library_check WHERE path=?', [path])
    out = {'ok': True, 'note': '%s is in the trash and the issue is Wanted, so the next search looks for it.' % os.path.basename(path),
           'comicid': row['comicid'], 'issueid': row['issueid']}
    if not rescan:
        logger.info('[LIBRARY-CHECK] %s went to the trash; issue %s is to be Wanted again.' % (os.path.basename(path), row['issueid']))
        return out
    if row['comicid']:
        matching._rescan(row['comicid'])
    myDB.upsert('issues', {'Status': 'Wanted'}, {'IssueID': row['issueid']})
    logger.info('[LIBRARY-CHECK] %s went to the trash; issue %s is Wanted again.' % (os.path.basename(path), row['issueid']))
    return out


def remove(path, rescan=True):
    """Send a listed file to the trash without searching again."""
    from mylar import matching
    myDB = db.DBConnection()
    row = _row(myDB, path)
    if row is None or row['status'] not in LISTED or not os.path.isfile(path):
        return {'ok': False, 'note': 'That file isn\'t one listed here.'}
    _trash(path)
    myDB.action('DELETE FROM library_check WHERE path=?', [path])
    if row['comicid'] and rescan:
        matching._rescan(row['comicid'])
    return {'ok': True, 'note': '%s is in the trash.' % os.path.basename(path), 'comicid': row['comicid']}


def repack(path, rescan=True):
    """Repack a solid RAR as a .cbz with the same entries. The original goes to the trash."""
    from mylar import attention, matching, webp
    myDB = db.DBConnection()
    row = _row(myDB, path)
    if row is None or row['status'] != 'repack' or not os.path.isfile(path):
        return {'ok': False, 'note': 'That file isn\'t one listed to repack.'}
    trash = os.path.join(attention.trash_dir(), datetime.date.today().isoformat())
    res = webp.to_cbz(path, backup_dir=trash, backup_root=os.path.dirname(path))
    if res['status'] != 'converted':
        logger.warn('[LIBRARY-CHECK] Could not repack %s: %s' % (path, res['reason']))
        return {'ok': False, 'note': 'Couldn\'t repack it: %s' % res['reason']}
    myDB.action('DELETE FROM library_check WHERE path=?', [path])
    attention.forget(path)
    logger.info('[LIBRARY-CHECK] Repacked %s as %s (original in %s).' % (
        os.path.basename(path), os.path.basename(res['target']), res['backup']))
    if row['comicid'] and rescan:
        matching._rescan(row['comicid'])
    return {'ok': True, 'note': 'Repacked it as %s. The original is in the trash.' % os.path.basename(res['target']),
            'comicid': row['comicid']}


ACTIONS = {'unwrap': unwrap, 'repack': repack, 'redownload': redownload, 'remove': remove}
DONE_TEXT = {'redownload': 'Moved %s to the trash and marked %s Wanted, so the next search looks for them.',
             'remove': 'Moved %s to the trash.', 'unwrap': 'Unwrapped %s. The originals are in the trash.',
             'repack': 'Repacked %s as .cbz. The originals are in the trash.'}


def _job_running():
    return bool(STATE['job']) and STATE['job']['state'] == 'running'


def _files(n):
    return '1 file' if n == 1 else '%s files' % n


def _why_not(action, row, path):
    """Why a ticked file is left out of a batch, or None when the action applies to it."""
    if row is None or row['status'] not in LISTED or not os.path.isfile(path):
        return 'no longer listed'
    if action == 'redownload':
        if row['status'] == 'repack':
            return 'a solid RAR (use Repack to .cbz)'
        if not row['issueid']:
            return 'not matched to an issue'
    if action == 'unwrap' and (row['status'] != 'nested' or not row['inner']):
        return 'nothing to unwrap'
    if action == 'repack' and row['status'] != 'repack':
        return 'not a solid RAR'
    return None


def act_many(action, paths):
    """Run one action on several listed files in the background. False when a check or another batch is running."""
    if action not in ACTIONS:
        raise ValueError(action)
    with _LOCK:
        if STATE['state'] == 'running' or _job_running():
            return False
        STATE['stop'] = False
        STATE['job'] = {'state': 'running', 'action': action, 'done': 0, 'total': len(paths), 'ok': 0, 'failed': 0,
                        'skipped': {}, 'note': None}
    threading.Thread(target=_act_many, args=(action, list(paths)), name='LIBRARY-CHECK-ACT', daemon=True).start()
    return True


def _act_many(action, paths):
    from mylar import matching
    job = STATE['job']
    series, wanted = [], []
    try:
        myDB = db.DBConnection()
        for path in paths:
            if STATE['stop']:
                break
            job['done'] += 1
            why = _why_not(action, _row(myDB, path), path)
            if why:
                job['skipped'][why] = job['skipped'].get(why, 0) + 1
                continue
            try:
                res = ACTIONS[action](path, rescan=False)
            except Exception as e:
                logger.warn('[LIBRARY-CHECK] Unable to %s %s: %s' % (action, path, e))
                res = {'ok': False}
            if not res.get('ok'):
                job['failed'] += 1
                continue
            job['ok'] += 1
            if res.get('comicid') and res['comicid'] not in series:
                series.append(res['comicid'])
            if res.get('issueid'):
                wanted.append(res['issueid'])
        for comicid in series:
            try:
                matching._rescan(comicid)
            except Exception as e:
                logger.warn('[LIBRARY-CHECK] Unable to rescan series %s: %s' % (comicid, e))
        for issueid in wanted:
            myDB.upsert('issues', {'Status': 'Wanted'}, {'IssueID': issueid})
    except Exception as e:
        logger.warn('[LIBRARY-CHECK] The batch stopped: %s' % e)
        job['failed'] += len(paths) - job['done']
    finally:
        job['note'] = _summary(action, job, len(wanted), len(paths) - job['done'] if STATE['stop'] else 0)
        logger.info('[LIBRARY-CHECK] %s' % job['note'])
        job['state'] = 'done'


def _summary(action, job, wanted, left):
    parts = []
    if job['ok']:
        text = DONE_TEXT[action]
        parts.append(text % (_files(job['ok']), '1 issue' if wanted == 1 else '%s issues' % wanted) if action == 'redownload'
                     else text % _files(job['ok']))
    for why, n in sorted(job['skipped'].items()):
        parts.append('%s skipped: %s.' % (_files(n), why))
    if job['failed']:
        parts.append('%s couldn\'t be done; see the log.' % _files(job['failed']))
    if left:
        parts.append('Stopped with %s left untouched.' % _files(left))
    return ' '.join(parts) or 'Nothing was done.'
