#!/usr/bin/env python3
"""
Test runner script for the COVID-19 Surveillance System
"""

import pytest
import sys
import os
from pathlib import Path

def run_tests():
    """Run all tests with appropriate configuration"""
    
    # Add project root to Python path
    project_root = Path(__file__).parent.parent
    sys.path.insert(0, str(project_root))
    
    # Test configuration
    test_args = [
        "tests/",
        "-v",  # Verbose output
        "--tb=short",  # Short traceback format
        "--strict-markers",  # Strict marker checking
        "--disable-warnings",  # Disable warnings
        "--color=yes",  # Colored output
        "-x",  # Stop on first failure
        "--maxfail=5",  # Maximum failures before stopping
    ]
    
    # Add coverage if available
    try:
        import coverage
        test_args.extend([
            "--cov=api",
            "--cov=models", 
            "--cov=data_pipeline",
            "--cov-report=html:htmlcov",
            "--cov-report=term-missing",
            "--cov-fail-under=80"
        ])
    except ImportError:
        print("Coverage not available, running tests without coverage")
    
    # Run tests
    exit_code = pytest.main(test_args)
    
    if exit_code == 0:
        print("\n✅ All tests passed!")
    else:
        print(f"\n❌ Tests failed with exit code {exit_code}")
    
    return exit_code

def run_unit_tests():
    """Run only unit tests"""
    return pytest.main([
        "tests/test_models.py",
        "tests/test_data_pipeline.py",
        "-v",
        "--tb=short",
        "-m", "unit"
    ])

def run_integration_tests():
    """Run only integration tests"""
    return pytest.main([
        "tests/test_api.py",
        "-v",
        "--tb=short",
        "-m", "integration"
    ])

def run_performance_tests():
    """Run performance tests"""
    return pytest.main([
        "tests/",
        "-v",
        "--tb=short",
        "-m", "slow"
    ])

if __name__ == "__main__":
    import argparse
    
    parser = argparse.ArgumentParser(description="Run COVID-19 Surveillance System tests")
    parser.add_argument("--type", choices=["all", "unit", "integration", "performance"], 
                       default="all", help="Type of tests to run")
    
    args = parser.parse_args()
    
    if args.type == "all":
        exit_code = run_tests()
    elif args.type == "unit":
        exit_code = run_unit_tests()
    elif args.type == "integration":
        exit_code = run_integration_tests()
    elif args.type == "performance":
        exit_code = run_performance_tests()
    
    sys.exit(exit_code)