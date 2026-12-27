"""Summarize first party measurements at a fixed age; never invent a revenue estimate."""
import csv,sys,json
from factory import catalogue
from pathlib import Path

def report(rows):
    specs={s['id']:s for s in catalogue()}
    result=[]
    for row in rows:
        key=row['id']
        views=int(row['views'])
        follows=int(row['new_followers'])
        watch=float(row['average_seconds'])
        if key not in specs or row['platform'] not in ['tiktok','youtube'] or row['age_hours'] not in ['24','72']:
            raise ValueError('unknown group')
        if views<=0 or follows<0 or not 0<=watch<=10000:raise ValueError('invalid data')
        result.append(dict(id=key,platform=row['platform'],hours=int(row['age_hours']),views=views,
               watch_pct=round(100*watch/specs[key]['duration'],2),new_per_1000=round(follows*1000/views,2)))
    return sorted(result,key=lambda r:(r['platform'],r['hours'],-r['new_per_1000'],-r['watch_pct']))
if __name__=='__main__':
    with Path(sys.argv[1]).open(encoding='utf-8-sig',newline='') as f:print(json.dumps(report(csv.DictReader(f)),indent=2))

