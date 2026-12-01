"""Single-writer persistent task queue, with bounded retries and explicit recovery."""
import argparse
import json
import os
from pathlib import Path
import tempfile
import uuid


def load(path):
    if not path.exists():
        return []
    data = json.loads(path.read_text(encoding='utf-8'))
    if not isinstance(data, list):
        raise ValueError('Invalid queue: expected a list')
    return data


def save(path, tasks):
    path.parent.mkdir(parents=True, exist_ok=True)
    name = None
    try:
        with tempfile.NamedTemporaryFile(mode='w', encoding='utf-8', dir=path.parent, delete=False) as f:
            name = f.name
            json.dump(tasks, f, indent=2)
            f.write('\n')
            f.flush()
            os.fsync(f.fileno())
        os.replace(name, path)
    finally:
        if name and os.path.exists(name):
            os.unlink(name)


def apply(tasks, action, *, title=None, task_id=None, deps=(), limit=3, note=''):
    by_id = {t['id']: t for t in tasks}
    if action == 'add':
        if not title or not title.strip() or limit < 1 or any(d not in by_id for d in deps):
            raise ValueError('Nonempty title, existing dependencies and positive retry limit required')
        t = dict(id=uuid.uuid4().hex, title=title, status='pending', dependencies=list(deps), attempts=0, limit=limit, note='')
        tasks.append(t)
        return t
    if action == 'claim':
        if any(t['status']=='running' for t in tasks):
            raise ValueError('A task is already running; complete, fail or recover it first')
        for t in tasks:
            if t['status']=='pending' and all(by_id[d]['status']=='done' for d in t['dependencies']):
                t['status']='running'
                t['attempts']+=1
                return t
        return None
    if action == 'list':
        return tasks
    t = by_id.get(task_id)
    if t is None or t['status'] != 'running':
        raise ValueError('Task must exist and be running')
    if action == 'done':
        t['status']='done'
    elif action == 'fail':
        t['status']='failed'
    elif action in ('retry', 'recover'):
        t['status']='pending' if t['attempts'] < t['limit'] else 'failed'
    else:
        raise ValueError('Unknown action')
    t['note']=note
    return t


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--file', type=Path, default=Path('.agentforge/queue.json'))
    sub=p.add_subparsers(dest='action', required=True)
    add=sub.add_parser('add'); add.add_argument('title'); add.add_argument('--dep', action='append', default=[]); add.add_argument('--limit', type=int, default=3)
    for action in ('claim','list'):
        sub.add_parser(action)
    for action in ('done','fail','retry','recover'):
        cmd=sub.add_parser(action); cmd.add_argument('task_id'); cmd.add_argument('--note', required=True)
    args=p.parse_args()
    try:
        tasks=load(args.file)
        result=apply(tasks,args.action,title=getattr(args,'title',None),task_id=getattr(args,'task_id',None),deps=getattr(args,'dep',[]),limit=getattr(args,'limit',3),note=getattr(args,'note',''))
        if args.action!='list': save(args.file,tasks)
        print(json.dumps(result,indent=2))
    except (ValueError, OSError, KeyError, TypeError) as e:
        p.exit(1,f'Error: {e}\n')

if __name__=='__main__': main()
