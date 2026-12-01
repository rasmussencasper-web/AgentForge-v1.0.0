"""Lightweight structural check; not a full Agent Skills schema validator."""
from pathlib import Path
import re

ROOT=Path(__file__).resolve().parents[1]

def main():
    skill=(ROOT/'SKILL.md').read_text(encoding='utf-8')
    parts=skill.split('---',2)
    assert len(parts)==3 and not parts[0].strip(), 'Missing frontmatter'
    assert re.search(r'^name: agentforge$',parts[1],re.M), 'Invalid name'
    assert re.search(r'^description: .+',parts[1],re.M), 'Missing description'
    for link in re.findall(r'\]\((references/[^)]+)\)',parts[2]):
        assert (ROOT/link).is_file(), f'Missing reference: {link}'
    print('Structural checks passed')

if __name__=='__main__': main()
