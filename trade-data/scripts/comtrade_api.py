"""Requests to the public preview service of UN Comtrade: no key, at most 500 rows an answer, limited request rate."""
import json
import os
import sys
import time
import urllib.error
import urllib.request

BASE = 'https://comtradeapi.un.org/public/v1/'
URL = (BASE + 'preview/C/A/HS?reporterCode={}&period={}&cmdCode={}'
       '&flowCode=M,X&partnerCode=0&partner2Code=0&customsCode=C00&motCode=0')
KEEP = ('reporterCode', 'period', 'classificationCode', 'cmdCode', 'flowCode', 'primaryValue', 'netWgt', 'isReported', 'isAggregate')


def get(url):
    wait = 3
    for _ in range(12):
        try:
            rows = json.load(urllib.request.urlopen(url, timeout=90))['data']
            time.sleep(1)
            return rows
        except urllib.error.HTTPError as e:
            time.sleep(int(e.headers.get('Retry-After') or wait))
        except OSError:
            time.sleep(wait)
        wait = min(wait * 1.5, 30)
    raise SystemExit(f'no answer: {url}')


def ask(rep, year, codes):
    """Total imports and exports of one country by code. Splits the request until nothing is cut off."""
    rows = get(URL.format(rep, year, ','.join(codes)))
    if len(rows) < 500:
        return rows
    half = len(codes) // 2
    return ask(rep, year, codes[:half]) + ask(rep, year, codes[half:])


def available(period, freq='A'):
    """Countries that have reported a year (A) or a month (M), with dates of release."""
    return get(f'{BASE}getDA/C/{freq}/HS?period={period}')


def total_trade(rep, year, codes, large):
    parts = (codes[::2], codes[1::2]) if large else (codes,)
    return [{k: x[k] for k in KEEP} for part in parts for x in ask(rep, year, part)]


def keyed(url):
    """Request with the free UN Comtrade key (500 a day, 100,000 rows an answer). The key is never written to a file.

    Set it in the environment variable COMTRADE_KEY, or let your network proxy add the header.
    """
    req = urllib.request.Request(url, headers={'Ocp-Apim-Subscription-Key': os.environ.get('COMTRADE_KEY', 'added-by-proxy')})
    for _ in range(8):
        try:
            return json.load(urllib.request.urlopen(req, timeout=300))['data']
        except urllib.error.HTTPError as e:
            if e.code == 401:
                sys.exit('The key is missing or not accepted.')
            if e.code == 403:
                sys.exit('Daily limit reached. Run again tomorrow.')
            time.sleep(int(e.headers.get('Retry-After') or 10))
        except OSError:
            time.sleep(10)
    sys.exit('no answer from UN Comtrade')
