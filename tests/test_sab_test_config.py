import json
import types

import pytest

import mylar
from mylar import webserve


class Resp:
    status_code = 200

    def __init__(self, body):
        self.body = body
        self.text = json.dumps(body)

    def json(self):
        return self.body


@pytest.fixture
def sab(monkeypatch):
    answers = {}

    def get(url, params=None, verify=None, timeout=None):
        if params.get('mode') == 'version':
            return Resp({'version': '4.3.2'})
        return Resp(answers['config'])

    written = {}
    config = types.SimpleNamespace(SAB_HOST='http://sab:8080', SAB_USERNAME=None, SAB_PASSWORD=None,
                                   SAB_APIKEY='fullkey', SAB_VERSION=None,
                                   writeconfig=lambda values: written.update(values))
    monkeypatch.setattr(webserve.requests, 'get', get)
    monkeypatch.setattr(mylar, 'LOG_LEVEL', 0, raising=False)
    monkeypatch.setattr(mylar, 'CONFIG', config, raising=False)
    return answers, written


def run():
    return json.loads(webserve.WebInterface().SABtest())


@pytest.mark.unit
def test_sabnzbd_answer_with_the_key_passes(sab):
    answers, written = sab
    answers['config'] = {'config': {'misc': {'api_key': 'fullkey'}}}
    assert run()['status'] is True
    assert written['sab_apikey'] == 'fullkey'


@pytest.mark.unit
def test_nzbfast_answer_without_the_key_passes(sab):
    answers, written = sab
    answers['config'] = {'config': {'nzbfast': {'has_apikey': True, 'has_nzbkey': True}}}
    assert run()['status'] is True
    assert written['sab_apikey'] == 'fullkey'


@pytest.mark.unit
@pytest.mark.parametrize('body', [{'status': False, 'error': 'API Key Incorrect'},
                                  {'status': False, 'error': 'API Key Required'},
                                  'not json object'])
def test_an_error_answer_still_fails(sab, body):
    answers, written = sab
    answers['config'] = body
    result = run()
    assert result['status'] is False
    assert result['message'] == 'Invalid API Key provided.'
    assert written == {}
