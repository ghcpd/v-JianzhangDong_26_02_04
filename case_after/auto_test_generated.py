import os

repo_root = os.path.dirname(__file__)
workflow = os.path.join(repo_root, '.github', 'workflows', 'test.yml')
logs_dir = os.path.join(repo_root, 'logs')
log_file = os.path.join(logs_dir, 'test_run.log')

os.makedirs(logs_dir, exist_ok=True)

result = {'passed': False, 'errors': []}

if not os.path.exists(workflow):
    result['errors'].append(f'Missing workflow file: {workflow}')
else:
    with open(workflow, 'r', encoding='utf-8') as fh:
        content = fh.read()
    if '"3.10-dev"' in content or "'3.10-dev'" in content:
        result['errors'].append('Found "3.10-dev" in workflow; expected "3.10"')
    if '"3.10"' not in content and "'3.10'" not in content:
        result['errors'].append('Did not find quoted "3.10" in workflow python-version list')

if not result['errors']:
    result['passed'] = True

with open(log_file, 'w', encoding='utf-8') as lf:
    if result['passed']:
        lf.write('PASS: workflow updated correctly.\n')
    else:
        lf.write('FAIL: workflow did not meet requirements.\n')
        lf.write('\n'.join(result['errors']) + '\n')

print('PASS' if result['passed'] else 'FAIL')
