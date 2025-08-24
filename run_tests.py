import sys
import os

# Add the src directory to the Python path
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), 'src')))

# Now import and run pytest
import pytest

if __name__ == "__main__":
    # Run the tests with verbose output and show print statements
    sys.exit(pytest.main(["tests/test_main.py", "-v", "-s"]))
