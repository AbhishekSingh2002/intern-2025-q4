import sys
import pytest

def run_tests():
    # Add the parent directory to the Python path
    import os
    sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '.')))
    
    # Run the tests with detailed output
    test_results = {}
    
    # Test 1: Basic model test
    print("\n=== Running test_tweet_response_model ===")
    result = pytest.main(['tests/test_tweet_generator.py::test_tweet_response_model', '-v'])
    test_results['test_tweet_response_model'] = 'PASSED' if result == 0 else 'FAILED'
    
    # Test 2: Test with mock API
    print("\n=== Running test_generate_structured_tweet_success ===")
    result = pytest.main(['tests/test_tweet_generator.py::test_generate_structured_tweet_success', '-v'])
    test_results['test_generate_structured_tweet_success'] = 'PASSED' if result == 0 else 'FAILED'
    
    # Test 3: Test invalid API key
    print("\n=== Running test_invalid_api_key ===")
    result = pytest.main(['tests/test_tweet_generator.py::test_invalid_api_key', '-v'])
    test_results['test_invalid_api_key'] = 'PASSED' if result == 0 else 'FAILED'
    
    # Print summary
    print("\n=== Test Summary ===")
    for test, status in test_results.items():
        print(f"{test}: {status}")

if __name__ == "__main__":
    run_tests()
