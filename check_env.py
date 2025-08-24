import sys
import os

print("Python version:", sys.version)
print("\nCurrent working directory:", os.getcwd())
print("\nPython path:")
for path in sys.path:
    print(f"  {path}")

print("\nAttempting to import required modules...")
try:
    import pytest
    print(f"pytest version: {pytest.__version__}")
except ImportError:
    print("pytest not installed")

try:
    from openai import OpenAI
    print("OpenAI module imported successfully")
except ImportError as e:
    print(f"Error importing OpenAI: {e}")

try:
    import pydantic
    # Handle different Pydantic versions
    if hasattr(pydantic, '__version__'):
        print(f"pydantic version: {pydantic.__version__}")
    elif hasattr(pydantic, 'BaseModel') and hasattr(pydantic.BaseModel, '__pydantic_version__'):
        print(f"pydantic version: {pydantic.BaseModel.__pydantic_version__}")
    else:
        print("pydantic version: (unknown, but successfully imported)")
except ImportError as e:
    print(f"Error importing pydantic: {e}")

try:
    import structlog
    print(f"structlog version: {structlog.__version__}")
except ImportError as e:
    print(f"Error importing structlog: {e}")

# Check if we can find the src directory and main.py
print("\nChecking for src directory and main.py...")
src_path = os.path.join(os.getcwd(), 'src')
if os.path.exists(src_path):
    print(f"Found src directory at: {src_path}")
    main_py = os.path.join(src_path, 'main.py')
    if os.path.exists(main_py):
        print(f"Found main.py at: {main_py}")
        # Try to read the first few lines of main.py
        try:
            with open(main_py, 'r', encoding='utf-8') as f:
                print("\nFirst 5 lines of main.py:")
                for i, line in enumerate(f):
                    if i < 5:
                        print(f"  {i+1}: {line.strip()}")
                    else:
                        break
        except Exception as e:
            print(f"Error reading main.py: {e}")
    else:
        print("main.py not found in src directory")
else:
    print("src directory not found")
