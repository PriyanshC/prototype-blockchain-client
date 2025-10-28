import gzip
import json
from typing import Dict

def file_read_json(path: str):
    if path.endswith('.json'):
        with open(path) as f:
            return json.load(f)
    elif path.endswith('.json.gz'):
        with gzip.open(path, 'rt', encoding='UTF-8') as zipfile:
            return json.load(zipfile)
    else:
        raise Exception('Bad file extension')

def file_write_json(path: str, obj: Dict[str, any]):
    if path.endswith('.json'):
        with open(path, 'w') as f:
            json.dump(obj, f)
    elif path.endswith('.json.gz'):
        with gzip.open(path, 'wt', encoding='UTF-8') as f:
            json.dump(obj, f)
    else:
        raise Exception('Bad file extension')
