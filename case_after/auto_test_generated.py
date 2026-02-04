import os
import sys
from pathlib import Path

def main():
    repo = Path(__file__).parent
    target = repo / '.github' / 'workflows' / 'test.yml'
    logdir = repo / 'logs'
    logdir.mkdir(exist_ok=True)
    log = logdir / 'test_run.log'
    ok = False
    reason = ''
    if not target.exists():
        reason = f"Missing {target}"
    else:
        text = target.read_text()
        if '3.10-dev' in text:
            reason = 'Found 3.10-dev still present'
        elif '"3.10"' in text or "'3.10'" in text:
            ok = True
        else:
            reason = '3.10 not present with quotes'
    with log.open('w') as f:
        if ok:
            f.write('PASS: test.yml updated to "3.10"\n')
        else:
            f.write('FAIL: ' + reason + '\n')
    print(log)
    return 0 if ok else 1

if __name__=='__main__':
    sys.exit(main())