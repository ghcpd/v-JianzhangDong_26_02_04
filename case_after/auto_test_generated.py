import os
import re
import ast
import sys

BASE_DIR = os.path.dirname(__file__)
WORKFLOW_FILE = os.path.join(BASE_DIR, '.github', 'workflows', 'test.yml')
LOG_DIR = os.path.join(BASE_DIR, 'logs')
LOG_FILE = os.path.join(LOG_DIR, 'test_run.log')

expected_versions = {'pypy3', '3.6', '3.7', '3.8', '3.9', '3.10'}

os.makedirs(LOG_DIR, exist_ok=True)

results = []
status = 'PASS'

if not os.path.exists(WORKFLOW_FILE):
    status = 'FAIL'
    results.append(f'Workflow file not found: {WORKFLOW_FILE}')
else:
    content = open(WORKFLOW_FILE, 'r', encoding='utf-8').read()
    m = re.search(r'python-version:\s*\[(.*?)\]', content, re.S)
    if not m:
        status = 'FAIL'
        results.append('Could not find python-version array in workflow file')
    else:
        list_text = '[' + m.group(1) + ']'
        try:
            parsed = ast.literal_eval(list_text)
            parsed_set = set(str(x) for x in parsed)
        except Exception as e:
            status = 'FAIL'
            results.append(f'Failed to parse python-version list: {e}')
            parsed_set = set()

        # Check presence of expected versions
        missing = expected_versions - parsed_set
        unexpected = parsed_set - expected_versions

        if missing:
            status = 'FAIL'
            results.append(f'Missing expected python versions: {sorted(missing)}')

        if '3.10-dev' in parsed_set:
            status = 'FAIL'
            results.append('Found "3.10-dev" in python-version list; should be "3.10"')

        # Ensure the 3.10 entry is quoted in the raw file
        if not re.search(r'["\"]3\.10["\"]', content):
            status = 'FAIL'
            results.append('The "3.10" entry is not quoted in the workflow file')

        # Ensure other versions unchanged (at least present)
        others_expected = {'pypy3', '3.6', '3.7', '3.8', '3.9'}
        others_missing = others_expected - parsed_set
        if others_missing:
            status = 'FAIL'
            results.append(f'Other expected python versions missing: {sorted(others_missing)}')

        # If there are unexpected extra entries (besides expected versions), warn but don't fail
        if unexpected:
            results.append(f'Unexpected python versions present (may be okay): {sorted(unexpected)}')

# Write log
with open(LOG_FILE, 'w', encoding='utf-8') as f:
    f.write('Auto-test verification for issue: switch 3.10-dev -> 3.10\n')
    f.write('Result: ' + status + '\n')
    if results:
        f.write('Details:\n')
        for line in results:
            f.write('- ' + line + '\n')
    else:
        f.write('All checks passed. The workflow python-version list contains: ' + ', '.join(sorted(expected_versions)) + '\n')

# Print final status for convenience
print(status)
if status != 'PASS':
    sys.exit(1)
