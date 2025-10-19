import os
import sys

print(f"--- Context Verification ---")
print(f"Python Executable: {sys.executable}")
print(f"Current Working Directory: {os.getcwd()}")
try:
    print("Directory Contents:")
    for item in sorted(os.listdir('.')):
        print(f"  - {item}")
except Exception as e:
    print(f"Error listing directory: {e}")
print("--------------------------")
