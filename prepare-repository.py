#!/usr/bin/env python3
"""Set your own public repository links before the initial commit."""
import json, re, sys
from pathlib import Path
if len(sys.argv)!=2 or not re.fullmatch(r'[A-Za-z0-9-]+/[A-Za-z0-9_.-]+',sys.argv[1]):
    raise SystemExit('Usage: python3 prepare-repository.py GITHUB-OWNER/orange-refurbished-monitor')
repo=sys.argv[1]; owner=repo.split('/')[0]; base='https://github.com/'+repo
path=Path(__file__).resolve().parent/'custom_components/orange_refurbished_monitor/manifest.json'
data=json.loads(path.read_text()); data.update(documentation=base,issue_tracker=base+'/issues',codeowners=['@'+owner]); path.write_text(json.dumps(data,indent=2)+'\n');print('Repository metadata:',base)
