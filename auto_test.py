#!/usr/bin/env python3
"""
Automated testing script for PrettyTable CI configuration issue fix.

This script verifies whether the Python 3.10-dev to 3.10 update has been
correctly applied in the GitHub Actions workflow configuration.

Usage:
    python auto_test.py <project_directory>

Examples:
    python auto_test.py case_after   # Should pass (no vulnerabilities)
    python auto_test.py case_before  # Should detect the issue
"""

import json
import os
import re
import sys
from pathlib import Path
from typing import Dict, List, Tuple


class CIConfigValidator:
    """Validator for GitHub Actions CI configuration."""
    
    def __init__(self, project_dir: str):
        """Initialize validator with project directory.
        
        Args:
            project_dir: Path to the project directory to validate
        """
        self.project_dir = Path(project_dir)
        self.ci_config_path = self.project_dir / ".github" / "workflows" / "test.yml"
        self.vulnerabilities = []
        self.vulnerability_id = 1
        
    def validate(self) -> Dict:
        """Run all validation checks.
        
        Returns:
            Dictionary containing validation results
        """
        # Check if CI config file exists
        if not self.ci_config_path.exists():
            return self._generate_error_report(
                f"CI configuration file not found: {self.ci_config_path}"
            )
        
        # Read the CI configuration file
        try:
            with open(self.ci_config_path, 'r', encoding='utf-8') as f:
                content = f.read()
                lines = content.split('\n')
        except Exception as e:
            return self._generate_error_report(f"Failed to read CI config: {e}")
        
        # Run validation checks
        self._check_python_dev_version(lines)
        self._check_version_quotes(lines)
        
        # Generate report
        return self._generate_report()
    
    def _check_python_dev_version(self, lines: List[str]) -> None:
        """Check if development Python versions are used instead of stable.
        
        Args:
            lines: List of lines from the CI configuration file
        """
        for line_num, line in enumerate(lines, start=1):
            # Look for python-version configuration with -dev suffix
            if 'python-version:' in line and '-dev' in line:
                # Extract the full version specification
                match = re.search(r'python-version:\s*\[(.*?)\]', line)
                if match:
                    versions_str = match.group(1)
                    
                    # Check if any version has -dev suffix
                    if '-dev' in versions_str:
                        # Find which specific version has -dev
                        dev_versions = re.findall(r'"?(\d+\.\d+(?:\.\d+)?-dev)"?', versions_str)
                        
                        if dev_versions:
                            # Suggest the fixed version
                            fixed_line = line
                            for dev_ver in dev_versions:
                                stable_ver = dev_ver.replace('-dev', '')
                                fixed_line = fixed_line.replace(dev_ver, stable_ver)
                            
                            self.vulnerabilities.append({
                                "id": self.vulnerability_id,
                                "file": str(self.ci_config_path.relative_to(self.project_dir)),
                                "line_numbers": [line_num],
                                "original": line.strip(),
                                "updated": fixed_line.strip(),
                                "fix_explanation": (
                                    f"Python {', '.join(dev_versions)} development version(s) "
                                    f"should be replaced with stable release version(s). "
                                    f"Python 3.10 final was released and is now stable. "
                                    f"Using -dev versions in CI can lead to unpredictable "
                                    f"test results as the development branch continues to evolve."
                                ),
                                "severity": "high"
                            })
                            self.vulnerability_id += 1
    
    def _check_version_quotes(self, lines: List[str]) -> None:
        """Check if Python version numbers are properly quoted.
        
        This addresses the Python 3.1 problem where YAML parsers interpret
        unquoted 3.10 as 3.1 (floating point).
        
        Args:
            lines: List of lines from the CI configuration file
        """
        for line_num, line in enumerate(lines, start=1):
            if 'python-version:' in line:
                # Check for unquoted version numbers that could be misinterpreted
                # Match patterns like: 3.10, 3.9, etc. without quotes
                unquoted_pattern = r'[\[\s,](\d+\.\d+)(?=[\s,\]])'
                matches = list(re.finditer(unquoted_pattern, line))
                
                if matches:
                    # Found unquoted version numbers
                    fixed_line = line
                    for match in matches:
                        version = match.group(1)
                        # Replace unquoted version with quoted version
                        fixed_line = re.sub(
                            r'([\[\s,])(' + re.escape(version) + r')(?=[\s,\]])',
                            r'\1"\2"',
                            fixed_line
                        )
                    
                    self.vulnerabilities.append({
                        "id": self.vulnerability_id,
                        "file": str(self.ci_config_path.relative_to(self.project_dir)),
                        "line_numbers": [line_num],
                        "original": line.strip(),
                        "updated": fixed_line.strip(),
                        "fix_explanation": (
                            "Python version numbers must be quoted in YAML to prevent "
                            "misinterpretation. Without quotes, YAML parsers treat '3.10' "
                            "as a floating-point number 3.1 (losing the trailing zero). "
                            "This is known as the 'Python 3.1 problem' and can cause CI "
                            "to test against wrong Python versions. All version numbers "
                            "should be enclosed in double quotes."
                        ),
                        "severity": "medium"
                    })
                    self.vulnerability_id += 1
    
    def _generate_report(self) -> Dict:
        """Generate the validation report.
        
        Returns:
            Dictionary containing the validation report
        """
        # Count vulnerabilities by severity
        severity_counts = {
            "critical": 0,
            "high": 0,
            "medium": 0,
            "low": 0
        }
        
        for vuln in self.vulnerabilities:
            severity = vuln.get("severity", "low")
            severity_counts[severity] += 1
        
        # Build report
        report = {
            "summary": {
                "total_vulnerabilities": len(self.vulnerabilities),
                "critical": severity_counts["critical"],
                "high": severity_counts["high"],
                "medium": severity_counts["medium"],
                "low": severity_counts["low"]
            },
            "details": [
                {
                    "id": vuln["id"],
                    "file": vuln["file"],
                    "line_numbers": vuln["line_numbers"],
                    "original": vuln["original"],
                    "updated": vuln["updated"],
                    "fix_explanation": vuln["fix_explanation"]
                }
                for vuln in self.vulnerabilities
            ]
        }
        
        return report
    
    def _generate_error_report(self, error_message: str) -> Dict:
        """Generate an error report.
        
        Args:
            error_message: Description of the error
            
        Returns:
            Dictionary containing error report
        """
        return {
            "summary": {
                "total_vulnerabilities": 0,
                "critical": 0,
                "high": 0,
                "medium": 0,
                "low": 0
            },
            "details": [],
            "error": error_message
        }


def main():
    """Main entry point for the validation script."""
    # Check command line arguments
    if len(sys.argv) != 2:
        print("Usage: python auto_test.py <project_directory>")
        print("\nExamples:")
        print("  python auto_test.py case_after")
        print("  python auto_test.py case_before")
        sys.exit(1)
    
    project_dir = sys.argv[1]
    
    # Validate that the directory exists
    if not os.path.isdir(project_dir):
        print(f"Error: Directory '{project_dir}' does not exist")
        sys.exit(1)
    
    print(f"Validating CI configuration in: {project_dir}")
    print("=" * 70)
    
    # Run validation
    validator = CIConfigValidator(project_dir)
    report = validator.validate()
    
    # Save report to JSON file
    report_path = "report.json"
    with open(report_path, 'w', encoding='utf-8') as f:
        json.dump(report, indent=2, fp=f)
    
    print(f"\nReport saved to: {report_path}")
    
    # Print summary
    print("\n" + "=" * 70)
    print("VALIDATION SUMMARY")
    print("=" * 70)
    
    if "error" in report:
        print(f"\n❌ ERROR: {report['error']}")
        sys.exit(1)
    
    summary = report["summary"]
    total = summary["total_vulnerabilities"]
    
    print(f"\nTotal Issues Found: {total}")
    print(f"  - Critical: {summary['critical']}")
    print(f"  - High:     {summary['high']}")
    print(f"  - Medium:   {summary['medium']}")
    print(f"  - Low:      {summary['low']}")
    
    # Print details if there are vulnerabilities
    if total > 0:
        print("\n" + "=" * 70)
        print("ISSUE DETAILS")
        print("=" * 70)
        
        for detail in report["details"]:
            print(f"\n[Issue #{detail['id']}]")
            print(f"File: {detail['file']}")
            print(f"Lines: {', '.join(map(str, detail['line_numbers']))}")
            print(f"\nOriginal:")
            print(f"  {detail['original']}")
            print(f"\nSuggested Fix:")
            print(f"  {detail['updated']}")
            print(f"\nExplanation:")
            # Wrap explanation text
            explanation = detail['fix_explanation']
            words = explanation.split()
            line = ""
            for word in words:
                if len(line) + len(word) + 1 > 66:
                    print(f"  {line}")
                    line = word
                else:
                    line = line + " " + word if line else word
            if line:
                print(f"  {line}")
        
        print("\n" + "=" * 70)
        print("❌ VALIDATION FAILED: Issues detected")
        print("=" * 70)
        sys.exit(1)
    else:
        print("\n" + "=" * 70)
        print("✅ VALIDATION PASSED: No issues detected")
        print("=" * 70)
        sys.exit(0)


if __name__ == "__main__":
    main()
