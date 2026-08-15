import sys
import os
import subprocess

def main():
    if len(sys.argv) < 3 or sys.argv[1] != "build":
        print("🦉 Owl Builder CLI")
        print("Usage: python -m owl build <script.py>")
        return

    target_file = sys.argv[2]

    if not os.path.exists(target_file):
        print(f"❌ Error: File '{target_file}' not found!")
        return

    print(f"🚀 Compiling native binary for: {target_file}...")

    cmd = [
        sys.executable, "-m", "nuitka",
        "--standalone",
        "--onefile",
        "--windows-disable-console",
        "--assume-yes-for-downloads",  
        target_file
    ]

    subprocess.run(cmd)
    print("✅ Build complete! Executable is ready.")

if __name__ == "__main__":
    main()