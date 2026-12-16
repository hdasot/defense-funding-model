"""Optional one-contract lookup and provenance checks. No automatic verdicts."""
import json
import re
import hashlib
from urllib.request import urlopen
from urllib.parse import urlsplit
from pathlib import Path
from datetime import datetime, timezone

CACHE=Path('data/2b/cache')


def provenance(url):
    host=urlsplit(url).hostname or ''
    if host=='sbir.gov' or host.endswith('.sbir.gov'):
        return 'SBA'
    if host in ('www.usaspending.gov','api.usaspending.gov','sam.gov','www.fpds.gov'):
        return 'federal contract reporting'
    return 'verify original document'


def dedup(urls):
    return list(dict.fromkeys(u.split('#')[0] for u in urls))


def fetch(piid):
    piid=piid.replace('-','').upper()
    if not re.fullmatch('[A-Z0-9]+',piid):
        raise ValueError('invalid PIID')
    url=f'https://api.usaspending.gov/api/v2/awards/CONT_AWD_{piid}_9700_-NONE-_-NONE-/'
    CACHE.mkdir(parents=True,exist_ok=True)
    file=CACHE/(piid+'.json')
    if not file.exists():
        with urlopen(url,timeout=30) as response:
            data=response.read()
        record=dict(url=url,origin=provenance(url),retrieved=datetime.now(timezone.utc).isoformat(),
                    sha256=hashlib.sha256(data).hexdigest(),data=json.loads(data))
        tmp=file.with_suffix('.part')
        tmp.write_text(json.dumps(record))
        tmp.replace(file)
    return file


def facing(row,lead):
    output=[row['case']]
    for side in ('i','j'):
        if side+' Contract' in row:
            output.extend(row[side+' '+k] for k in ('Company','Award Title','Contract','Proposal Award Date','Topic Code'))
    output.extend([lead.get('url',''),lead.get('date',''),lead.get('note',''),
        'Check alternate names, branches and late awards.' if len(output)==6 else
        'Check competing projects, amendments and later funding.'])
    return output


if __name__=='__main__':
    import sys
    print(fetch(sys.argv[1]))
