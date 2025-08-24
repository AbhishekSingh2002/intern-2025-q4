import pytest
import sys

def run_test():
    # Add the parent directory to the Python path
    import os
    sys.path.insert(0, os.path.abspath('.'))
    
    # Run a specific test
    test_path = 'tests/test_tweet_generator.py::test_tweet_response_model'
    print(f"Running test: {test_path}")
    
    # Run with detailed output
    result = pytest.main([test_path, '-v', '--tb=short'])
    print(f"\nTest completed with exit code: {result}")
    return result

if __name__ == "__main__":
    sys.exit(run_test())
