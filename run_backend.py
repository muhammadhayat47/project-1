#!/usr/bin/env python
"""Direct backend starter with detailed error logging."""
import sys
import os
import subprocess

def main():
    print("=" * 50)
    print("CareerNova AI - Backend Starter")
    print("=" * 50)

    # Change to backend directory
    backend_dir = os.path.join(os.path.dirname(__file__), "backend")
    os.chdir(backend_dir)
    print(f"\n✓ Working directory: {os.getcwd()}")

    # Check Python version
    print(f"✓ Python version: {sys.version}")

    # Check if requirements.txt exists
    if not os.path.exists("requirements.txt"):
        print("✗ ERROR: requirements.txt not found!")
        return 1

    print("✓ requirements.txt found")

    # Try importing key packages
    print("\nChecking packages...")
    packages_to_check = [
        ("fastapi", "fastapi"),
        ("uvicorn", "uvicorn"),
        ("sqlalchemy", "sqlalchemy"),
        ("pydantic", "pydantic"),
    ]

    missing_packages = []
    for package_name, import_name in packages_to_check:
        try:
            __import__(import_name)
            print(f"  ✓ {package_name}")
        except ImportError:
            print(f"  ✗ {package_name} NOT installed")
            missing_packages.append(package_name)

    if missing_packages:
        print(f"\n⚠ Missing packages: {', '.join(missing_packages)}")
        print("\nInstalling requirements...")
        result = subprocess.run([sys.executable, "-m", "pip", "install", "-r", "requirements.txt"],
                              capture_output=False)
        if result.returncode != 0:
            print("✗ ERROR: Failed to install requirements")
            return 1
        print("✓ Requirements installed")

    # Try importing app
    print("\nImporting app...")
    try:
        from app.main import app
        print("✓ App imported successfully")
    except Exception as e:
        print(f"✗ ERROR importing app: {e}")
        import traceback
        traceback.print_exc()
        return 1

    # Start server
    print("\n" + "=" * 50)
    print("Starting CareerNova AI Backend...")
    print("=" * 50)
    print("\n✓ Server running on: http://127.0.0.1:8000")
    print("✓ API Docs at: http://127.0.0.1:8000/docs")
    print("\nPress CTRL+C to stop\n")

    try:
        import uvicorn
        uvicorn.run("app.main:app", host="127.0.0.1", port=8000, reload=True)
    except Exception as e:
        print(f"✗ ERROR starting server: {e}")
        import traceback
        traceback.print_exc()
        return 1

    return 0

if __name__ == "__main__":
    sys.exit(main())
