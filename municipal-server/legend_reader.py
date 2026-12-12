"""Extract explicit weekday labels, excluding prose and street names."""
import re
import unicodedata

DAYS = ('lundi','mardi','mercredi','jeudi','vendredi','samedi','dimanche')
PATTERN = re.compile(r'(?:'+'|'.join(DAYS)+r')(?:\s*(?:&|et|,)\s*(?:'+'|'.join(DAYS)+r'))*',re.I)

def weekday_labels(page, region):
    result=[]
    for block in page.get_text('dict')['blocks']:
        for line in block.get('lines',[]):
            value=' '.join(s['text'] for s in line['spans'])
            value=unicodedata.normalize('NFKC',value).strip().lower()
            box=line['bbox']
            if not (region[0]<=box[0]<=box[2]<=region[2] and region[1]<=box[1]<=box[3]<=region[3]):
                continue
            if not PATTERN.fullmatch(value):
                continue
            days=[i for i,d in enumerate(DAYS) if re.search(r'\b'+d+r'\b',value)]
            result.append({'weekdays':days,'box':list(box),'label':value})
    return result
