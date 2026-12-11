"""Delphi Evidence Mining: strictly read-only local account and market gate.
Reads public market list and (only if API key supplied locally) three GET evidence endpoints.
No POST, no evidence submissions, no terms acceptance, no trading, no keys in output.
"""
import datetime as dt
import json
import os
import sys
import urllib.error
import urllib.request
from pathlib import Path

BASE = 'https://delphi.fyi/v1'
MARKETS_URL = 'https://competition.delphi.fyi/markets.json'
TARGETS = [
 ('HuggingFace v5.28', '0x59e06230f8d86b1b0e35c87330c479012f2137b2'),
 ('Tokyo RJTT METAR', '0xd373c7b5ca850f5411146d394e777558c2167695'),
 ('French Biathlon Pursuit', '0x25b02550aac4ad2647a7a079dec2a69e164fcd1a'),
]


def get_json(url, key=None):
    assert url == MARKETS_URL or url.startswith(BASE+'/'), 'Blocked URL'
    headers = {'User-Agent': 'CoAi-EvidenceMiner-ReadOnly/1.0', 'Accept':'application/json'}
    if key:
        headers['Authorization'] = 'Bearer '+key
    req = urllib.request.Request(url, headers=headers, method='GET')
    try:
        with urllib.request.urlopen(req, timeout=12) as response:
            return response.status, json.load(response), None
    except urllib.error.HTTPError as err:
        return err.code, None, 'HTTP_ERROR'
    except (urllib.error.URLError, TimeoutError, ValueError, json.JSONDecodeError) as err:
        return None, None, type(err).__name__


def safe_market(m):
    return {
        'marketAddress':m.get('address'), 'question':m.get('question'),
        'evidenceOpen':m.get('evidenceOpen') is True,
        'evidenceCutoffAt':m.get('evidenceCutoffAt'),
        'closesAt':m.get('closesAt'),
        'remainingJudgementPotMicro': (m.get('potsRemaining') or {}).get('judgement'),
        'marketUrl':m.get('delphiUrl'),
    }


def main():
    out = {'generatedUtc':dt.datetime.now(dt.timezone.utc).isoformat(),
           'readOnly':True, 'submitAllowed':False, 'source':MARKETS_URL,
           'publicFeed':{}, 'account':{'status':'NOT_TESTED'}, 'markets':[]}
    status, data, err = get_json(MARKETS_URL)
    out['publicFeed'] = {'httpStatus':status,'errorType':err,'marketCount': len(data) if isinstance(data,list) else None}
    mapping = {str(v.get('address','')).lower():v for v in data if isinstance(v,dict)} if isinstance(data,list) else {}
    key = os.environ.get('DELPHI_API_ACCESS_KEY','').strip()
    if key:
        ls, limits, le = get_json(BASE+'/limits',key)
        ts, terms, te = get_json(BASE+'/terms',key)
        out['account'] = {'status':'READ_CHECK_PERFORMED', 'limitsHttpStatus':ls,
                          'limitsErrorType':le, 'termsHttpStatus':ts,'termsErrorType':te,
                          'termsAccepted':bool(terms.get('acceptedAt')) if isinstance(terms,dict) else None}
    for label,address in TARGETS:
        candidate = mapping.get(address)
        row = {'label':label, 'address':address,
               'listedInCompetitionFeed':candidate is not None}
        if candidate:
            row.update(safe_market(candidate))
        if key:
            s, state, e = get_json(BASE+'/markets/'+address+'/entry-state',key)
            row['entryHttpStatus'] = s
            row['entryErrorType'] = e
            if isinstance(state,dict):
                # The API may wrap the result in `data`.
                value = state.get('data',state)
                if isinstance(value,dict):
                    row['canSubmit'] = value.get('canSubmit') is True
                    row['reason'] = str(value.get('reason',''))[:80]
        out['markets'].append(row)
    path=Path('COAI_DELPHI_READONLY_GATE.json')
    path.write_text(json.dumps(out,indent=2,ensure_ascii=False),encoding='utf-8')
    print(f'WROTE={path.resolve()}')
    print(f'PUBLIC_MARKETS={out["publicFeed"].get("marketCount")}')
    print(f'ACCOUNT_CHECK={out["account"]["status"]}')
    print('NO_POST=TRUE; NO_TERMS_ACCEPTANCE=TRUE; NO_SUBMISSION=TRUE')
    if not key:
        print('INFO=No DELPHI_API_ACCESS_KEY in this process; account checks skipped')


if __name__=='__main__': main()
