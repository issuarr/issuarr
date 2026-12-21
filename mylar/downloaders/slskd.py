# -*- coding: utf-8 -*-
# This file is part of Issuarr.
#
# Issuarr is free software: you can redistribute it and/or modify
# it under the terms of the GNU General Public License as published by
# the Free Software Foundation, either version 3 of the License, or
# (at your option) any later version.
#
# Issuarr is distributed in the hope that it will be useful,
# but WITHOUT ANY WARRANTY; without even the implied warranty of
# MERCHANTABILITY or FITNESS FOR A PARTICULAR PURPOSE. See the
# GNU General Public License for more details.
#
# You should have received a copy of the GNU General Public License
# along with Issuarr. If not, see <http://www.gnu.org/licenses/>.

"""
Soulseek, through slskd (https://github.com/slskd/slskd).

A search asks slskd to search the Soulseek network, waits for it to finish, and runs the
comic files peers answered with through the usual issue matching. A match is queued at slskd
from the peer that shared it, its issue is marked Snatched, and the transfer is remembered in
the slskd_grabs table. Every minute tick() asks slskd how Issuarr's own transfers are doing:
a finished file goes to post-processing, a failed one puts its issue back to Wanted (or Failed,
with failed download handling on). Transfers Issuarr didn't queue are never touched.
"""

import datetime
import hashlib
import os
import re
import time
import urllib.parse
import uuid

import requests

import mylar
from mylar import db, helpers, logger

SITE = 'Soulseek'
COMIC_EXTENSIONS = ('cbz', 'cbr', 'cb7')
SEARCH_TIMEOUT = 20          # seconds slskd listens for answers to one search
SEARCH_WAIT = 60             # seconds Issuarr waits for slskd to call a search done
RESPONSE_LIMIT = 200
FILE_LIMIT = 10000
MISSING_LIMIT = 60 * 60      # seconds a finished file may stay out of sight before the grab counts as failed
FAILED_STATES = ('Errored', 'Rejected', 'Cancelled', 'TimedOut', 'Aborted')
TICK = 1                     # minutes between looks at slskd's transfers


def enabled():
    return bool(getattr(mylar.CONFIG, 'ENABLE_SLSKD', False)) and bool(getattr(mylar.CONFIG, 'SLSKD_HOST', None))


def api_url(host=None):
    host = (host if host is not None else getattr(mylar.CONFIG, 'SLSKD_HOST', '')) or ''
    host = host.strip().rstrip('/')
    if host and not re.match(r'^https?://', host, re.I):
        host = 'http://' + host
    if not host.endswith('/api/v0'):
        host += '/api/v0'
    return host


def make_session(apikey=None):
    s = requests.Session()
    key = apikey if apikey is not None else getattr(mylar.CONFIG, 'SLSKD_APIKEY', '')
    s.headers.update({'Accept': 'application/json'})
    if key:
        s.headers.update({'X-API-Key': key})
    return s


def user_path(username):
    return urllib.parse.quote(username, safe='')


def basename(remote):
    """A peer's path ends in the file name; Soulseek paths usually use backslashes."""
    return re.split(r'[\\/]', remote or '')[-1]


def parent_folder(remote):
    parts = [p for p in re.split(r'[\\/]', remote or '') if p]
    return parts[-2] if len(parts) > 1 else ''


def grab_id(username, filename):
    """A stable id for one file from one peer, so failed download handling can skip it next time."""
    return hashlib.sha1(('%s\n%s' % (username, filename)).encode('utf-8')).hexdigest()[:20]


def _human(size):
    try:
        return '%.1f MB' % (float(size) / (1024 * 1024))
    except (TypeError, ValueError):
        return str(size)


def entries(responses):
    """Search results for search_filer from slskd's responses, best peers first.

    Peers with a free upload slot come first, then the shortest queue, then the fastest upload.
    Locked files (shared only with friends) can't be downloaded, so they're left out.
    """
    def rank(r):
        return (0 if r.get('hasFreeUploadSlot') else 1, r.get('queueLength') or 0, -(r.get('uploadSpeed') or 0))

    out = []
    for resp in sorted([r for r in responses or [] if isinstance(r, dict)], key=rank):
        username = resp.get('username')
        if not username:
            continue
        for f in resp.get('files') or []:
            remote = f.get('filename') or ''
            name = basename(remote)
            ext = (f.get('extension') or os.path.splitext(name)[1]).lstrip('.').lower()
            if f.get('isLocked') or ext not in COMIC_EXTENSIONS:
                continue
            gid = grab_id(username, remote)
            size = f.get('size') or 0
            out.append({'title': name,
                        'filename': name,
                        'link': gid,
                        'id': gid,
                        'download': gid,
                        'size': _human(size),
                        'size_bytes': size,
                        'pubdate': None,
                        'site': SITE,
                        'mode': 'direct',
                        'pack': False,
                        'issues': None,
                        'username': username,
                        'remote_filename': remote,
                        'free_slot': bool(resp.get('hasFreeUploadSlot')),
                        'queue_length': resp.get('queueLength') or 0,
                        'upload_speed': resp.get('uploadSpeed') or 0})
    return out


class Slskd(object):
    def __init__(self, query=None, provider_stat=None, session=None, sleep=time.sleep):
        self.query = query
        self.provider_stat = provider_stat
        self.api = api_url()
        self.session = session or make_session()
        self.sleep = sleep

    def queries(self):
        """Search texts, most exact first. Soulseek matches every word, so punctuation is dropped."""
        name = re.sub(r'[^\w\s\-]', ' ', self.query['comicname'] or '')
        name = re.sub(r'\s+', ' ', name).strip()
        issue = self.query.get('issue')
        year = self.query.get('year')
        out = []
        if issue not in (None, '', 'None'):
            if year not in (None, '', 'None'):
                out.append('%s %s %s' % (name, issue, year))
            out.append('%s %s' % (name, issue))
            if str(issue).isdigit() and len(str(issue)) < 3:
                out.append('%s %s' % (name, str(issue).zfill(3)))
        else:
            if year not in (None, '', 'None'):
                out.append('%s %s' % (name, year))
            out.append(name)
        return list(dict.fromkeys(out))

    def search(self, is_info=None):
        from mylar import search_filer
        try:
            for text in self.queries():
                logger.info('[SLSKD] Searching Soulseek for: %s' % text)
                results = self.run_search(text)
                if results is None:
                    return 'no results'
                logger.info('[SLSKD] %s comic file(s) came back for "%s".' % (len(results), text))
                if not results:
                    continue
                sfs = search_filer.search_check()
                match = sfs.check_for_first_result(results, is_info, prefer_pack=mylar.CONFIG.PACK_PRIORITY)
                if match is not None:
                    e = match.get('entry') or {}
                    logger.info('[SLSKD] Accepted %s from %s (free slot: %s, queue: %s).'
                                % (e.get('title'), e.get('username'), 'yes' if e.get('free_slot') else 'no', e.get('queue_length')))
                    return [match]
                logger.info('[SLSKD] None of the results for "%s" matched the issue; reasons are in the debug log.' % text)
            return 'no results'
        except requests.exceptions.ConnectionError as e:
            logger.warn('[SLSKD] Unable to reach slskd: %s' % e)
            helpers.disable_provider(SITE, 'Connection refused.')
            return 'no results'
        except Exception as e:
            logger.warn('[SLSKD] Soulseek search failed: %s' % e)
            return 'no results'

    def run_search(self, text):
        """The comic files peers offered for `text`, or None when slskd wouldn't search."""
        sid = str(uuid.uuid4())
        payload = {'id': sid, 'searchText': text, 'searchTimeout': SEARCH_TIMEOUT * 1000,
                   'responseLimit': RESPONSE_LIMIT, 'fileLimit': FILE_LIMIT, 'filterResponses': True}
        r = None
        for attempt in range(3):
            r = self.session.post('%s/searches' % self.api, json=payload, timeout=30)
            if r.status_code != 429:
                break
            self.sleep(5)   # slskd starts one search at a time
        if r.status_code not in (200, 201):
            logger.warn('[SLSKD] slskd refused the search (%s): %s' % (r.status_code, (r.text or '')[:200]))
            return None
        try:
            done = False
            waited = 0
            while waited < SEARCH_TIMEOUT + SEARCH_WAIT:
                self.sleep(2)
                waited += 2
                s = self.session.get('%s/searches/%s' % (self.api, sid), timeout=30)
                if s.status_code == 200 and s.json().get('isComplete'):
                    done = True
                    break
            if not done:
                logger.info('[SLSKD] slskd hadn\'t finished searching for "%s" after %s seconds; using what came back.' % (text, waited))
            r = self.session.get('%s/searches/%s/responses' % (self.api, sid), timeout=30)
            if r.status_code != 200:
                logger.warn('[SLSKD] Couldn\'t read the answers to "%s" (%s).' % (text, r.status_code))
                return []
            responses = r.json() or []
            found = entries(responses)
            logger.fdebug('[SLSKD] %s peer(s) answered "%s"; %s comic file(s) can be downloaded.' % (len(responses), text, len(found)))
            for e in found[:50]:
                logger.fdebug('[SLSKD] Result: %s from %s (%s, free slot: %s, queue: %s)'
                              % (e['remote_filename'], e['username'], e['size'], 'yes' if e['free_slot'] else 'no', e['queue_length']))
            return found
        finally:
            try:
                self.session.delete('%s/searches/%s' % (self.api, sid), timeout=10)   # keep slskd's search list for the owner's own searches
            except Exception:
                pass

    def enqueue(self, username, filename, size):
        """Queue one file at slskd. Returns the transfer id, or None when slskd didn't take it."""
        url = '%s/transfers/downloads/%s' % (self.api, user_path(username))
        r = self.session.post(url, json=[{'filename': filename, 'size': int(size or 0)}], timeout=60)
        if r.status_code not in (200, 201):
            logger.warn('[SLSKD] slskd didn\'t queue %s from %s (%s): %s' % (basename(filename), username, r.status_code, (r.text or '')[:200]))
            return None
        body = None
        try:
            body = r.json()
        except ValueError:
            pass
        if isinstance(body, dict):
            for t in body.get('enqueued') or []:
                if isinstance(t, dict) and t.get('filename') == filename and t.get('id'):
                    return str(t['id'])
            for t in body.get('failed') or []:
                if (t.get('filename') if isinstance(t, dict) else t) == filename:
                    logger.warn('[SLSKD] slskd couldn\'t queue %s from %s.' % (basename(filename), username))
                    return None
        # older slskd answers 201 with no body: find the transfer it just made
        latest = None
        for t in self.user_transfers(username) or []:
            if t.get('filename') == filename and (latest is None or str(t.get('requestedAt') or '') > str(latest.get('requestedAt') or '')):
                latest = t
        return str(latest['id']) if latest and latest.get('id') else None

    def user_transfers(self, username):
        r = self.session.get('%s/transfers/downloads/%s' % (self.api, user_path(username)), timeout=30)
        if r.status_code != 200:
            return []
        return [f for d in (r.json() or {}).get('directories') or [] for f in d.get('files') or []]

    def transfer(self, username, tid):
        """slskd's record of one transfer; 'gone' when slskd no longer has it, None when it can't be asked."""
        try:
            r = self.session.get('%s/transfers/downloads/%s/%s' % (self.api, user_path(username), tid), timeout=30)
        except requests.exceptions.RequestException as e:
            logger.fdebug('[SLSKD] Couldn\'t ask slskd about transfer %s: %s' % (tid, e))
            return None
        if r.status_code == 404:
            return 'gone'
        if r.status_code != 200:
            return None
        return r.json()

    def all_transfers(self):
        """Every download slskd has, keyed by transfer id."""
        r = self.session.get('%s/transfers/downloads' % self.api, timeout=10)
        r.raise_for_status()
        out = {}
        for u in r.json() or []:
            for d in u.get('directories') or []:
                for f in d.get('files') or []:
                    if f.get('id'):
                        out[str(f['id'])] = f
        return out


# ---- state ------------------------------------------------------------------

def state_kind(state):
    """'done', 'failed' or 'active' for a transfer state such as 'Completed, Succeeded'."""
    parts = {p.strip() for p in str(state or '').split(',')}
    if 'Completed' in parts:
        if 'Succeeded' in parts:
            return 'done'
        return 'failed'
    return 'active'


def queue_job(t):
    """A slskd transfer as the Downloads queue shows it."""
    from mylar import downloadqueue
    state = str(t.get('state') or '')
    kind = state_kind(state)
    name = basename(t.get('filename'))
    total = t.get('size') or None
    done = t.get('bytesTransferred') or 0
    if kind == 'done':
        return downloadqueue._job('slskd', 'Processing', name, total, total, message='Finished downloading. Waiting to be filed.')
    if kind == 'failed':
        return downloadqueue._job('slskd', 'Failed', name, message='slskd reported %s' % state.replace('Completed, ', '').lower())
    if 'InProgress' in state:
        speed = t.get('averageSpeed') or None
        left = t.get('bytesRemaining')
        eta = int(left / speed) if speed and left is not None else None
        return downloadqueue._job('slskd', 'Downloading', name, done, total, speed, eta)
    place = t.get('placeInQueue')
    msg = 'Waiting in %s queue%s' % ('the peer\'s' if 'Remotely' in state else 'slskd\'s', ' (place %s)' % place if place else '')
    return downloadqueue._job('slskd', 'Queued', name, done, total, message=msg)


def ensure_table(myDB):
    myDB.action('CREATE TABLE IF NOT EXISTS slskd_grabs (TransferID TEXT PRIMARY KEY, Username TEXT, Filename TEXT, Size INTEGER, '
                'IssueID TEXT, IssueArcID TEXT, ComicID TEXT, ComicName TEXT, NZBID TEXT, Oneoff INTEGER, Status TEXT, '
                'Path TEXT, Message TEXT, DateAdded TEXT, FinishedAt TEXT)')


def track(tid, username, filename, size, issueid, issuearcid, comicid, comicname, nzbid, oneoff=False):
    myDB = db.DBConnection()
    ensure_table(myDB)
    myDB.action('INSERT OR REPLACE INTO slskd_grabs (TransferID, Username, Filename, Size, IssueID, IssueArcID, ComicID, ComicName, NZBID, '
                'Oneoff, Status, DateAdded) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)',
                [str(tid), username, filename, int(size or 0), None if issueid is None else str(issueid),
                 None if issuearcid is None else str(issuearcid), None if comicid is None else str(comicid),
                 comicname, nzbid, 1 if oneoff else 0, 'Queued', helpers.now()])


def waiting(myDB):
    try:
        return myDB.select("SELECT * FROM slskd_grabs WHERE Status IN ('Queued', 'Finished')")
    except Exception:
        return []


def grab(comicinfo, issueid, issuearcid, comicid, nzbid, link=None):
    """Queue the matched file at slskd and start following it. Returns the transfer id or None."""
    info = next((c for c in comicinfo or [] if link and (c.get('entry') or {}).get('id') == link), None) or (comicinfo[0] if comicinfo else {})
    entry = info.get('entry') or {}
    username, remote, size = entry.get('username'), entry.get('remote_filename'), entry.get('size_bytes')
    if not username or not remote:
        logger.warn('[SLSKD] The match carried no peer or file name, so it can\'t be queued.')
        return None
    if not download_folder():
        logger.warn('[SLSKD] Set slskd\'s download folder, as Issuarr sees it, in Settings > Search providers > Soulseek first.')
        return None
    client = Slskd()
    try:
        tid = client.enqueue(username, remote, size)
    except requests.exceptions.RequestException as e:
        logger.warn('[SLSKD] Unable to reach slskd to queue %s: %s' % (basename(remote), e))
        return None
    if tid is None:
        return None
    track(tid, username, remote, size, issueid, issuearcid, comicid, info.get('ComicName'), nzbid,
          info.get('oneoff') is True)
    logger.info('[SLSKD] Queued %s from %s at slskd (transfer %s).' % (basename(remote), username, tid))
    return tid


# ---- finding the finished file ---------------------------------------------

def download_folder():
    path = getattr(mylar.CONFIG, 'SLSKD_DOWNLOAD_DIR', None)
    if path in (None, '', 'None'):
        return None
    return path


def _sanitize(name):
    return re.sub(r'[\\/:*?"<>|]', '_', name)


def find_file(local_dir, remote, since=None, max_depth=3):
    """Where slskd put a finished file, from Issuarr's side.

    slskd saves into its download folder, by default in a subfolder named after the peer's folder,
    and adds _<number> to the name when a file of that name is already there. The usual spot is
    tried first, then the folder is looked through a few levels deep; the newest match wins.
    """
    if not local_dir or not os.path.isdir(local_dir):
        return None
    name = basename(remote)
    names = {name, _sanitize(name)}
    parent = parent_folder(remote)
    for folder in ([parent, _sanitize(parent)] if parent else []) + ['']:
        for n in names:
            p = os.path.join(local_dir, folder, n)
            if os.path.isfile(p):
                return p
    pattern = re.compile(r'^(%s)(_\d+)?(%s)$' % ('|'.join(re.escape(os.path.splitext(n)[0]) for n in names),
                                                 re.escape(os.path.splitext(name)[1])), re.I)
    best = None
    base_depth = os.path.normpath(local_dir).count(os.sep)
    for root, dirs, files in os.walk(local_dir):
        if os.path.normpath(root).count(os.sep) - base_depth >= max_depth:
            dirs[:] = []
        for f in files:
            if pattern.match(f):
                p = os.path.join(root, f)
                try:
                    m = os.path.getmtime(p)
                except OSError:
                    continue
                if since is not None and m < since - 60:
                    continue
                if best is None or m > best[0]:
                    best = (m, p)
    return best[1] if best else None


def tag_issue(path, issueid):
    """Add the [__issueid__] mark post-processing looks for, as other direct downloads do."""
    if not issueid:
        return path
    folder, name = os.path.split(path)
    stem, ext = os.path.splitext(name)
    if '[__%s__]' % issueid in stem:
        return path
    tagged = os.path.join(folder, '%s[__%s__]%s' % (stem, issueid, ext))
    try:
        os.rename(path, tagged)
        return tagged
    except OSError as e:
        logger.warn('[SLSKD] Unable to rename %s: %s' % (path, e))
        return path


# ---- following Issuarr's transfers -------------------------------------------

def _set(myDB, tid, **vals):
    keys = list(vals)
    myDB.action('UPDATE slskd_grabs SET %s WHERE TransferID=?' % ', '.join('%s=?' % k for k in keys), [vals[k] for k in keys] + [str(tid)])


def _epoch(at):
    try:
        return time.mktime(datetime.datetime.strptime(str(at)[:19], '%Y-%m-%d %H:%M:%S').timetuple())
    except (TypeError, ValueError):
        return None


def fail(myDB, row, reason):
    """A grab slskd couldn't finish: its issue is searched again, and with failed download handling
    on, this file from this peer is skipped next time."""
    _set(myDB, row['TransferID'], Status='Failed', Message=reason, FinishedAt=helpers.now())
    name = basename(row['Filename'])
    logger.info('[SLSKD] %s from %s didn\'t download: %s' % (name, row['Username'], reason))
    iid = row['IssueID']
    if mylar.CONFIG.FAILED_DOWNLOAD_HANDLING and iid and not row['IssueArcID'] and not row['Oneoff']:
        try:
            from mylar import Failed
            Failed.FailedProcessor(nzb_name=name, id=row['NZBID'], issueid=iid, comicid=row['ComicID'],
                                   prov=SITE, reason=reason).markFailed()
            return
        except Exception as e:
            logger.warn('[SLSKD] Couldn\'t mark %s as a failed download: %s' % (name, e))
    from mylar import downloadqueue
    ids = [iid] if iid else []
    if row['IssueArcID']:
        ids.append('S%s' % row['IssueArcID'])
    if downloadqueue.unsnatch(myDB, ids):
        logger.info('[SLSKD] Put %s back to Wanted.' % (row['ComicName'] or iid))


def finished(myDB, row):
    """A transfer slskd finished: find the file and hand it to post-processing."""
    since = _epoch(row['DateAdded'])
    path = find_file(download_folder(), row['Filename'], since=since)
    if path is None:
        first = _epoch(row['FinishedAt']) if row['FinishedAt'] else None
        if first is None:
            _set(myDB, row['TransferID'], Status='Finished', FinishedAt=helpers.now())
            logger.warn('[SLSKD] %s finished at slskd but isn\'t in %s yet. Check that it is slskd\'s download folder as Issuarr sees it.'
                        % (basename(row['Filename']), download_folder()))
        elif time.time() - first > MISSING_LIMIT:
            fail(myDB, row, 'finished at slskd, but the file never showed up in %s' % download_folder())
        return None
    issueid = row['IssueID'] or row['IssueArcID']
    path = tag_issue(path, issueid)
    _set(myDB, row['TransferID'], Status='Done', Path=path, FinishedAt=helpers.now())
    logger.info('[SLSKD] Downloaded %s from %s.' % (os.path.basename(path), row['Username']))
    if mylar.CONFIG.POST_PROCESSING is True:
        mylar.PP_QUEUE.put({'nzb_name': os.path.basename(path), 'nzb_folder': os.path.dirname(path),
                            'issueid': issueid, 'comicid': row['ComicID'], 'failed': False,
                            'apicall': True, 'ddl': False})
        logger.info('[SLSKD] Added %s to the post-processing queue.' % os.path.basename(path))
    return path


def check(client=None):
    """Look at every transfer Issuarr queued at slskd that hasn't finished yet."""
    myDB = db.DBConnection()
    ensure_table(myDB)
    rows = waiting(myDB)
    if not rows:
        return
    client = client or Slskd()
    for row in rows:
        t = client.transfer(row['Username'], row['TransferID'])
        if t is None:
            continue
        if t == 'gone':
            if row['Status'] == 'Finished':
                finished(myDB, row)
            else:
                fail(myDB, row, 'slskd no longer has the transfer (removed there)')
            continue
        kind = state_kind(t.get('state'))
        if kind == 'done':
            finished(myDB, row)
        elif kind == 'failed':
            reason = str(t.get('state') or '').replace('Completed, ', '')
            if t.get('exception'):
                reason += ': %s' % t['exception']
            fail(myDB, row, 'slskd reported %s' % reason)


def tick():
    if not enabled():
        return
    try:
        check()
    except Exception as e:
        logger.warn('[SLSKD] Checking slskd\'s transfers failed: %s' % e)


def queue_status():
    """Live status of Issuarr's slskd transfers for the Downloads queue, keyed by transfer id."""
    if not enabled():
        return {}
    myDB = db.DBConnection()
    rows = waiting(myDB)
    if not rows:
        return {}
    mine = {str(r['TransferID']) for r in rows}
    return {tid: queue_job(t) for tid, t in Slskd().all_transfers().items() if tid in mine}


def test(host, apikey):
    """(ok, message, version) for Settings' Test button."""
    s = make_session(apikey)
    url = '%s/application' % api_url(host)
    try:
        r = s.get(url, timeout=15)
    except requests.exceptions.RequestException as e:
        return False, 'Unable to reach slskd at %s: %s' % (api_url(host), e), None
    if r.status_code in (401, 403):
        return False, 'slskd refused the API key.', None
    if r.status_code != 200:
        return False, 'slskd answered with status %s.' % r.status_code, None
    try:
        data = r.json()
    except ValueError:
        return False, 'That address answered, but not as slskd.', None
    version = ((data.get('version') or {}).get('current') or (data.get('version') or {}).get('full')) if isinstance(data, dict) else None
    server = (data.get('server') or {}) if isinstance(data, dict) else {}
    if not server.get('isLoggedIn'):
        return True, 'Connected to slskd, but it isn\'t logged in to Soulseek yet.', version
    return True, 'Connected to slskd, logged in to Soulseek as %s.' % (server.get('username') or 'its user'), version
