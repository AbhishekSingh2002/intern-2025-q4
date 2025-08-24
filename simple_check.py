import sys
print("Python version:", sys.version)
print("Python executable:", sys.executable)
print("\nPython path:")
for p in sys.path:
    print(" ", p)

print("\nTrying to import modules...")
try:
    import pytest
    print("✓ pytest:", pytest.__version__)
except ImportError:
    print("✗ pytest not installed")

try:
    import openai
    print("✓ openai:", openai.__version__)
except ImportError:
    print("✗ openai not installed")

try:
    import pydantic
    print("✓ pydantic:", pydantic.__version__)
except ImportError:
    print("✗ pydantic not installed")

try:
    import structlog
    print("✓ structlog:", structlog.__version__)
except ImportError:
    print("✗ structlog not installed")
