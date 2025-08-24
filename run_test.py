import sys
import os

# Add the src directory to the Python path
sys.path.append(os.path.join(os.path.dirname(__file__), 'src'))

# Import the test module
import unittest
import pytest

if __name__ == "__main__":
    # Run the tests with verbose output
    sys.exit(pytest.main(["tests/test_main.py", "-v"]))
