#!/usr/bin/env python
"""
Test runner script for Zorro API
"""

import sys
import subprocess
from pathlib import Path

def run_tests():
    """Run pytest with various options"""
    
    # Get the project root
    project_root = Path(__file__).parent
    
    # Default pytest arguments
    args = [
        "pytest",
        "-v",  # Verbose output
        "--tb=short",  # Short traceback format
        "--cov=app",  # Coverage for app module
        "--cov=worker",  # Coverage for worker module
        "--cov-report=term-missing",  # Show missing lines in terminal
        "--cov-report=html",  # Generate HTML coverage report
    ]
    
    # Add any command line arguments passed to this script
    if len(sys.argv) > 1:
        args.extend(sys.argv[1:])
    
    print(f"Running tests with command: {' '.join(args)}")
    print("-" * 60)
    
    # Run pytest
    result = subprocess.run(args, cwd=project_root)
    
    # Print coverage report location
    if result.returncode == 0:
        print("-" * 60)
        print("✅ All tests passed!")
        print(f"📊 Coverage report: file://{project_root}/htmlcov/index.html")
    else:
        print("-" * 60)
        print("❌ Some tests failed. Check the output above.")
    
    return result.returncode

if __name__ == "__main__":
    sys.exit(run_tests())