import os
import re

def verify_modification():
    # Path to the modified file
    file_path = 'case_after/.github/workflows/test.yml'
    
    # Read the file
    try:
        with open(file_path, 'r') as f:
            content = f.read()
    except FileNotFoundError:
        return False, "File not found: case_after/.github/workflows/test.yml"
    
    # Find the python-version line
    match = re.search(r'python-version:\s*\[([^\]]+)\]', content)
    if not match:
        return False, "python-version array not found in the file"
    
    versions_str = match.group(1)
    # Split by comma and strip quotes and spaces
    versions = [v.strip().strip('"').strip("'") for v in versions_str.split(',')]
    
    expected_versions = ["pypy3", "3.6", "3.7", "3.8", "3.9", "3.10"]
    
    if versions == expected_versions:
        return True, "Modification successful: python-version array updated correctly from '3.10-dev' to '3.10'"
    else:
        return False, f"Modification failed: Expected {expected_versions}, but got {versions}"

def main():
    # Create logs directory if it doesn't exist
    os.makedirs('logs', exist_ok=True)
    
    # Run verification
    passed, message = verify_modification()
    
    # Prepare the result
    status = "PASS" if passed else "FAIL"
    result = f"Verification Result: {status}\n{message}\n"
    
    # Write to log file
    with open('logs/test_run.log', 'w') as f:
        f.write(result)
    
    print(result)

if __name__ == "__main__":
    main()