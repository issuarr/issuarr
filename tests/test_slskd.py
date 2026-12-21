import os
import queue
import types

import pytest

import mylar
from mylar import db, search
from mylar.downloaders import slskd


class Resp:
    def __init__(self, data=None, status_code=200, text=''):
        self._data = data
        self.status_code = status_code
        self.text = text

    def json(self):
        if self._data is None:
            raise ValueError('no body')
        return self._data

    def raise_for_status(self):
        if self.status_code >= 400:
            raise RuntimeError(self.status_code)


class FakeSlskd:
    """Answers the slskd API calls Issuarr makes, from canned data."""
    def __init__(self, responses=(), enqueue=None, transfers=None, search_status=200):
        self.responses = list(responses)
        self.enqueue_body = enqueue
        self.transfers = transfers or {}
        self.search_status = search_status
        self.calls = []

    def post(self, url, json=None, timeout=None):
        self.calls.append(('POST', url, json))
        if url.endswith('/searches'):
            return Resp({'id': json['id']}, self.search_status)
        return Resp(self.enqueue_body, 201)

    def get(self, url, timeout=None):
        self.calls.append(('GET', url, None))
        if url.endswith('/responses'):
            return Resp(self.responses)
        if '/searches/' in url:
            return Resp({'isComplete': True})
        tid = url.rsplit('/', 1)[-1]
        if tid in self.transfers:
            t = self.transfers[tid]
            return Resp(t) if t != 404 else Resp(None, 404)
        user = url.rsplit('/', 1)[-1]
        files = [t for t in self.transfers.values() if isinstance(t, dict) and t.get('username') == user]
        return Resp({'username': user, 'directories': [{'directory': 'x', 'files': files}]})

    def delete(self, url, timeout=None):
        self.calls.append(('DELETE', url, None))
        return Resp(None, 204)


def file(name, size=30 * 1024 * 1024, locked=False):
    return {'filename': 'Comics\\Absolute Flash (2025)\\' + name, 'size': size, 'extension': os.path.splitext(name)[1].lstrip('.'),
            'isLocked': locked}


@pytest.fixture
def conf(monkeypatch, tmp_path):
    c = types.SimpleNamespace(ENABLE_SLSKD=True, SLSKD_HOST='http://slskd:5030', SLSKD_APIKEY='key-key-key-key-key',
                              SLSKD_DOWNLOAD_DIR=str(tmp_path / 'dl'), POST_PROCESSING=True, FAILED_DOWNLOAD_HANDLING=False,
                              PACK_PRIORITY=False)
    monkeypatch.setattr(mylar, 'CONFIG', c, raising=False)
    monkeypatch.setattr(mylar, 'LOG_LEVEL', 0, raising=False)
    monkeypatch.setattr(mylar, 'DATA_DIR', str(tmp_path), raising=False)
    monkeypatch.setattr(mylar, 'PP_QUEUE', queue.Queue(), raising=False)
    os.makedirs(c.SLSKD_DOWNLOAD_DIR)
    return c


@pytest.mark.unit
def test_api_url_adds_scheme_and_path():
    assert slskd.api_url('slskd:5030/') == 'http://slskd:5030/api/v0'
    assert slskd.api_url('https://x.example/api/v0') == 'https://x.example/api/v0'


@pytest.mark.unit
def test_entries_keep_comics_skip_locked_and_rank_free_slots_first():
    responses = [
        {'username': 'slow', 'hasFreeUploadSlot': False, 'queueLength': 9, 'uploadSpeed': 10,
         'files': [file('Absolute Flash 022 (2026).cbz')]},
        {'username': 'fast', 'hasFreeUploadSlot': True, 'queueLength': 0, 'uploadSpeed': 900,
         'files': [file('Absolute Flash 022 (2026).cbr'), file('cover.jpg'), file('Absolute Flash 023 (2026).cbz', locked=True)]},
    ]
    out = slskd.entries(responses)
    assert [(e['username'], e['title']) for e in out] == [('fast', 'Absolute Flash 022 (2026).cbr'),
                                                         ('slow', 'Absolute Flash 022 (2026).cbz')]
    e = out[0]
    assert e['site'] == 'Soulseek' and e['link'] == e['id'] == slskd.grab_id('fast', e['remote_filename'])
    assert e['remote_filename'].startswith('Comics\\') and e['size_bytes'] == 30 * 1024 * 1024


@pytest.mark.unit
def test_queries_go_from_exact_to_loose(conf):
    q = slskd.Slskd(query={'comicname': 'Absolute Flash: Year One', 'issue': '2', 'year': '2025'}, session=FakeSlskd())
    assert q.queries() == ['Absolute Flash Year One 2 2025', 'Absolute Flash Year One 2', 'Absolute Flash Year One 002']


@pytest.mark.unit
def test_run_search_reads_answers_and_removes_its_search(conf):
    fake = FakeSlskd(responses=[{'username': 'u', 'hasFreeUploadSlot': True, 'files': [file('Absolute Flash 022.cbz')]}])
    out = slskd.Slskd(query={}, session=fake, sleep=lambda s: None).run_search('Absolute Flash 22')
    assert [e['title'] for e in out] == ['Absolute Flash 022.cbz']
    posted = fake.calls[0][2]
    assert posted['searchText'] == 'Absolute Flash 22' and posted['searchTimeout'] == slskd.SEARCH_TIMEOUT * 1000
    assert fake.calls[-1][0] == 'DELETE' and fake.calls[-1][1].endswith('/searches/%s' % posted['id'])


@pytest.mark.unit
def test_refused_search_gives_none(conf):
    fake = FakeSlskd(search_status=409)
    assert slskd.Slskd(query={}, session=fake, sleep=lambda s: None).run_search('x') is None


@pytest.mark.unit
def test_enqueue_takes_the_id_from_the_answer(conf):
    remote = 'Comics\\Absolute Flash 022.cbz'
    fake = FakeSlskd(enqueue={'enqueued': [{'id': 'abc', 'filename': remote}], 'failed': []})
    assert slskd.Slskd(session=fake).enqueue('peer one', remote, 5) == 'abc'
    assert fake.calls[0][1].endswith('/transfers/downloads/peer%20one')
    assert fake.calls[0][2] == [{'filename': remote, 'size': 5}]


@pytest.mark.unit
def test_enqueue_looks_up_the_id_on_older_slskd(conf):
    remote = 'Comics\\Absolute Flash 022.cbz'
    fake = FakeSlskd(enqueue=None, transfers={
        'old': {'id': 'old', 'username': 'peer', 'filename': remote, 'requestedAt': '2026-01-01T00:00:00'},
        'new': {'id': 'new', 'username': 'peer', 'filename': remote, 'requestedAt': '2026-12-21T00:00:00'}})
    assert slskd.Slskd(session=fake).enqueue('peer', remote, 5) == 'new'


@pytest.mark.unit
def test_state_kind():
    assert slskd.state_kind('Completed, Succeeded') == 'done'
    assert slskd.state_kind('Completed, Rejected') == 'failed'
    assert slskd.state_kind('Queued, Remotely') == 'active'
    assert slskd.state_kind('InProgress') == 'active'


@pytest.mark.unit
def test_find_file_in_peer_folder_or_renamed(tmp_path):
    remote = 'share\\Comics\\Absolute Flash (2025)\\Absolute Flash 022.cbz'
    (tmp_path / 'Absolute Flash (2025)').mkdir()
    p = tmp_path / 'Absolute Flash (2025)' / 'Absolute Flash 022.cbz'
    p.write_bytes(b'x')
    assert slskd.find_file(str(tmp_path), remote) == str(p)
    p.unlink()
    (tmp_path / 'other').mkdir()
    renamed = tmp_path / 'other' / 'Absolute Flash 022_639000000000000000.cbz'
    renamed.write_bytes(b'x')
    assert slskd.find_file(str(tmp_path), remote) == str(renamed)
    assert slskd.find_file(str(tmp_path), 'x\\Something Else 001.cbz') is None


def tracked(conf, issue_status='Snatched'):
    d = db.DBConnection()
    d.action('CREATE TABLE IF NOT EXISTS issues (IssueID TEXT, ComicID TEXT, Issue_Number TEXT, Status TEXT)')
    d.action("INSERT INTO issues VALUES ('555', '100', '22', ?)", [issue_status])
    slskd.track('t1', 'peer', 'Comics\\Absolute Flash (2025)\\Absolute Flash 022.cbz', 5, '555', None, '100',
                'Absolute Flash', 'nzb1')
    return d


@pytest.mark.unit
def test_finished_transfer_goes_to_post_processing(conf):
    d = tracked(conf)
    folder = os.path.join(conf.SLSKD_DOWNLOAD_DIR, 'Absolute Flash (2025)')
    os.makedirs(folder)
    open(os.path.join(folder, 'Absolute Flash 022.cbz'), 'wb').close()
    slskd.check(slskd.Slskd(session=FakeSlskd(transfers={'t1': {'id': 't1', 'state': 'Completed, Succeeded'}})))
    item = mylar.PP_QUEUE.get_nowait()
    assert item['nzb_name'] == 'Absolute Flash 022[__555__].cbz' and item['nzb_folder'] == folder
    assert item['issueid'] == '555' and item['comicid'] == '100' and item['apicall'] is True
    assert d.selectone("SELECT Status FROM slskd_grabs WHERE TransferID='t1'").fetchone()[0] == 'Done'
    slskd.check(slskd.Slskd(session=FakeSlskd(transfers={'t1': {'id': 't1', 'state': 'Completed, Succeeded'}})))
    assert mylar.PP_QUEUE.empty()


@pytest.mark.unit
def test_finished_but_missing_waits_then_fails(conf, monkeypatch):
    d = tracked(conf)
    client = slskd.Slskd(session=FakeSlskd(transfers={'t1': {'id': 't1', 'state': 'Completed, Succeeded'}}))
    slskd.check(client)
    assert d.selectone("SELECT Status FROM slskd_grabs").fetchone()[0] == 'Finished'
    d.action("UPDATE slskd_grabs SET FinishedAt='2000-01-01 00:00:00'")
    slskd.check(client)
    assert d.selectone("SELECT Status FROM slskd_grabs").fetchone()[0] == 'Failed'
    assert d.selectone("SELECT Status FROM issues").fetchone()[0] == 'Wanted'


@pytest.mark.unit
def test_rejected_transfer_puts_the_issue_back_to_wanted(conf):
    d = tracked(conf)
    slskd.check(slskd.Slskd(session=FakeSlskd(transfers={'t1': {'id': 't1', 'state': 'Completed, Rejected'}})))
    assert d.selectone("SELECT Status, Message FROM slskd_grabs").fetchone()[0] == 'Failed'
    assert d.selectone("SELECT Status FROM issues").fetchone()[0] == 'Wanted'
    assert mylar.PP_QUEUE.empty()


@pytest.mark.unit
def test_removed_in_slskd_counts_as_failed(conf):
    d = tracked(conf)
    slskd.check(slskd.Slskd(session=FakeSlskd(transfers={'t1': 404})))
    assert d.selectone("SELECT Status FROM issues").fetchone()[0] == 'Wanted'


@pytest.mark.unit
def test_still_queued_is_left_alone(conf):
    d = tracked(conf)
    slskd.check(slskd.Slskd(session=FakeSlskd(transfers={'t1': {'id': 't1', 'state': 'Queued, Remotely'}})))
    assert d.selectone("SELECT Status FROM slskd_grabs").fetchone()[0] == 'Queued'
    assert d.selectone("SELECT Status FROM issues").fetchone()[0] == 'Snatched'


@pytest.mark.unit
def test_queue_job_shows_progress_and_place():
    j = slskd.queue_job({'state': 'InProgress', 'filename': 'a\\b.cbz', 'size': 100, 'bytesTransferred': 40,
                         'averageSpeed': 10, 'bytesRemaining': 60})
    assert (j['state'], j['percent'], j['eta'], j['client']) == ('Downloading', 40, 6, 'slskd')
    j = slskd.queue_job({'state': 'Queued, Remotely', 'filename': 'a\\b.cbz', 'size': 100, 'placeInQueue': 7})
    assert j['state'] == 'Queued' and 'place 7' in j['message']


@pytest.mark.unit
def test_generate_id_uses_the_link(monkeypatch):
    monkeypatch.setattr(mylar, 'LOG_LEVEL', 0, raising=False)
    assert search.generate_id({'type': 'soulseek'}, 'abc123', 'Absolute Flash') == 'abc123'


@pytest.mark.unit
def test_grab_queues_and_tracks(conf, monkeypatch):
    fake = FakeSlskd(enqueue={'enqueued': [{'id': 'tx', 'filename': 'C\\Absolute Flash 022.cbz'}]})
    monkeypatch.setattr(slskd, 'make_session', lambda apikey=None: fake)
    entry = {'username': 'peer', 'remote_filename': 'C\\Absolute Flash 022.cbz', 'size_bytes': 9}
    tid = slskd.grab([{'entry': entry, 'ComicName': 'Absolute Flash', 'oneoff': False}], '555', None, '100', 'nzb1')
    assert tid == 'tx'
    row = db.DBConnection().selectone("SELECT Username, IssueID, Status, NZBID FROM slskd_grabs").fetchone()
    assert tuple(row) == ('peer', '555', 'Queued', 'nzb1')


@pytest.mark.unit
def test_test_button_reports_login(monkeypatch):
    class S(FakeSlskd):
        headers = {}

        def get(self, url, timeout=None):
            return Resp({'version': {'current': '0.24.1'}, 'server': {'isLoggedIn': True, 'username': 'me'}})
    monkeypatch.setattr(slskd, 'make_session', lambda apikey=None: S())
    ok, msg, version = slskd.test('slskd:5030', 'k')
    assert ok and version == '0.24.1' and 'as me' in msg
