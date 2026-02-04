#!/usr/bin/env python
"""
Auto-generated test script to verify that the modifications in case_after
correctly satisfy the issue requirements:
- Change "3.10-dev" to "3.10" in .github/workflows/test.yml
- Keep the version quoted
- Verify no other changes to python-version array
"""

import os
import sys
import yaml
from pathlib import Path

def create_logs_directory():
    """Create logs directory if it doesn't exist."""
    logs_dir = Path("logs")
    logs_dir.mkdir(exist_ok=True)
    return logs_dir

def read_yaml_file(file_path):
    """Read and parse a YAML file."""
    try:
        with open(file_path, 'r') as f:
            return yaml.safe_load(f)
    except Exception as e:
        return None, str(e)

def verify_modifications():
    """Verify all modifications meet the requirements."""
    test_results = []
    logs_dir = create_logs_directory()
    log_file = logs_dir / "test_run.log"
    
    case_after_path = Path("case_after")
    case_before_path = Path("case_before")
    test_yml_path = case_after_path / ".github" / "workflows" / "test.yml"
    test_yml_before_path = case_before_path / ".github" / "workflows" / "test.yml"
    
    # Test 1: Verify case_after directory exists
    test_results.append({
        "test": "case_after directory exists",
        "passed": case_after_path.exists(),
        "details": f"Directory found at {case_after_path.absolute()}" if case_after_path.exists() else "Directory not found"
    })
    
    # Test 2: Verify test.yml file exists in case_after
    test_results.append({
        "test": "test.yml exists in case_after/.github/workflows/",
        "passed": test_yml_path.exists(),
        "details": f"File found at {test_yml_path}" if test_yml_path.exists() else "File not found"
    })
    
    if not test_yml_path.exists():
        # Cannot continue with other tests
        summary = "FAIL: test.yml not found in case_after"
        write_log_file(log_file, test_results, False, summary)
        return False
    
    # Test 3: Verify YAML is valid
    with open(test_yml_path, 'r') as f:
        content = f.read()
    
    try:
        data = yaml.safe_load(content)
        yaml_valid = True
        yaml_error = None
    except Exception as e:
        yaml_valid = False
        yaml_error = str(e)
    
    test_results.append({
        "test": "YAML syntax is valid in case_after",
        "passed": yaml_valid,
        "details": yaml_error if yaml_error else "YAML parsed successfully"
    })
    
    if not yaml_valid:
        summary = "FAIL: YAML syntax error in test.yml"
        write_log_file(log_file, test_results, False, summary)
        return False
    
    # Test 4: Extract python-version array from case_after
    case_after_versions = None
    try:
        if 'jobs' in data and 'build' in data['jobs']:
            if 'strategy' in data['jobs']['build']:
                if 'matrix' in data['jobs']['build']['strategy']:
                    case_after_versions = data['jobs']['build']['strategy']['matrix'].get('python-version')
    except Exception as e:
        pass
    
    test_results.append({
        "test": "python-version array found in case_after",
        "passed": case_after_versions is not None,
        "details": f"Found versions: {case_after_versions}" if case_after_versions else "python-version not found"
    })
    
    if case_after_versions is None:
        summary = "FAIL: python-version array not found in case_after"
        write_log_file(log_file, test_results, False, summary)
        return False
    
    # Test 5: Verify 3.10-dev is changed to 3.10
    has_3_10_dev = "3.10-dev" in case_after_versions
    has_3_10 = "3.10" in case_after_versions
    
    test_results.append({
        "test": "3.10-dev is NOT present in case_after",
        "passed": not has_3_10_dev,
        "details": f"3.10-dev found: {has_3_10_dev}"
    })
    
    test_results.append({
        "test": "3.10 (stable) IS present in case_after",
        "passed": has_3_10,
        "details": f"3.10 found: {has_3_10}"
    })
    
    # Test 6: Verify the version is quoted by checking raw YAML
    version_quoted = '"3.10"' in content or "'3.10'" in content
    test_results.append({
        "test": "3.10 is quoted in YAML",
        "passed": version_quoted,
        "details": f"Quoted version found in YAML content: {version_quoted}"
    })
    
    # Test 7: Verify other versions are unchanged from case_before
    with open(test_yml_before_path, 'r') as f:
        before_content = f.read()
    
    try:
        before_data = yaml.safe_load(before_content)
        case_before_versions = before_data['jobs']['build']['strategy']['matrix'].get('python-version')
        
        # Create a copy of before versions, replace 3.10-dev with 3.10
        expected_after_versions = [v if v != "3.10-dev" else "3.10" for v in case_before_versions]
        
        versions_match = case_after_versions == expected_after_versions
        test_results.append({
            "test": "python-version array matches expected (only 3.10-dev → 3.10)",
            "passed": versions_match,
            "details": f"Before: {case_before_versions}\nExpected after: {expected_after_versions}\nActual after: {case_after_versions}"
        })
    except Exception as e:
        test_results.append({
            "test": "python-version array matches expected (only 3.10-dev → 3.10)",
            "passed": False,
            "details": f"Error comparing versions: {str(e)}"
        })
        versions_match = False
    
    # Determine overall result
    all_passed = all(result["passed"] for result in test_results)
    summary = "PASS" if all_passed else "FAIL"
    
    # Write results to log file
    write_log_file(log_file, test_results, all_passed, summary)
    
    return all_passed

def write_log_file(log_file, test_results, all_passed, summary):
    """Write test results to log file."""
    with open(log_file, 'w', encoding='utf-8') as f:
        f.write("=" * 80 + "\n")
        f.write("VERIFICATION TEST RESULTS\n")
        f.write("=" * 80 + "\n\n")
        
        for idx, result in enumerate(test_results, 1):
            status = "[PASS]" if result["passed"] else "[FAIL]"
            f.write(f"Test {idx}: {result['test']}\n")
            f.write(f"Status: {status}\n")
            f.write(f"Details: {result['details']}\n")
            f.write("-" * 80 + "\n")
        
        f.write("\n" + "=" * 80 + "\n")
        f.write(f"OVERALL RESULT: {summary}\n")
        f.write("=" * 80 + "\n")

def main():
    """Main entry point."""
    try:
        passed = verify_modifications()
        sys.exit(0 if passed else 1)
    except Exception as e:
        logs_dir = Path("logs")
        logs_dir.mkdir(exist_ok=True)
        log_file = logs_dir / "test_run.log"
        
        with open(log_file, 'w', encoding='utf-8') as f:
            f.write("=" * 80 + "\n")
            f.write("VERIFICATION TEST RESULTS\n")
            f.write("=" * 80 + "\n\n")
            f.write(f"OVERALL RESULT: FAIL\n")
            f.write(f"Error: {str(e)}\n")
            f.write("=" * 80 + "\n")
        
        sys.exit(1)

if __name__ == "__main__":
    main()
