import sys
import os

def write_output(message, output_file='test_output.txt'):
    with open(output_file, 'a', encoding='utf-8') as f:
        f.write(message + '\n')
    print(message)  # Also print to console

def test_imports():
    output_file = 'test_output.txt'
    # Clear previous output file
    if os.path.exists(output_file):
        os.remove(output_file)
        
    write_output("=== Starting Import Test ===", output_file)
    write_output(f"Python version: {sys.version}", output_file)
    write_output(f"Executable: {sys.executable}", output_file)
    write_output(f"Current directory: {os.getcwd()}", output_file)
    
    # Test basic imports
    modules = [
        'pytest',
        'openai',
        'pydantic',
        'structlog'
    ]
    
    for module in modules:
        try:
            __import__(module)
            version = getattr(sys.modules[module], '__version__', 'unknown version')
            write_output(f"[OK] {module}: {version}", output_file)
        except ImportError as e:
            write_output(f"[FAIL] {module}: {str(e)}", output_file)
    
    # Check for src/main.py
    src_path = os.path.join(os.getcwd(), 'src')
    main_py = os.path.join(src_path, 'main.py')
    
    write_output("\n=== Checking Project Structure ===", output_file)
    write_output(f"src directory exists: {os.path.exists(src_path)}", output_file)
    write_output(f"main.py exists: {os.path.exists(main_py)}", output_file)
    
    if os.path.exists(main_py):
        try:
            with open(main_py, 'r', encoding='utf-8') as f:
                first_line = f.readline().strip()
                write_output(f"First line of main.py: {first_line}", output_file)
        except Exception as e:
            write_output(f"Error reading main.py: {str(e)}", output_file)
    
    write_output("\n=== Test Complete ===", output_file)
    print(f"\nTest results have been saved to: {os.path.abspath(output_file)}")

if __name__ == "__main__":
    test_imports()
