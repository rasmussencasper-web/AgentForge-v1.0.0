"""Create a timestamped, non-overwriting Markdown checkpoint from stdin."""
import argparse
from datetime import datetime, timezone
from pathlib import Path
import sys


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--directory',type=Path,default=Path('.agentforge/checkpoints'))
    args=p.parse_args()
    body=sys.stdin.read()
    if not body.strip(): p.error('Checkpoint body required on stdin')
    args.directory.mkdir(parents=True,exist_ok=True)
    stamp=datetime.now(timezone.utc).strftime('%Y%m%dT%H%M%S%fZ')
    path=args.directory / f'{stamp}.md'
    with path.open('x',encoding='utf-8') as f: f.write(f'# Checkpoint {stamp}\n\n{body}\n')
    print(path)

if __name__=='__main__': main()
