"""
Setup script for development and testing.
"""

import subprocess
import sys
import os


def run_command(command, description):
    """Run a shell command and print output."""
    print(f"\n{'='*60}")
    print(f"{description}")
    print(f"{'='*60}")
    try:
        result = subprocess.run(
            command,
            shell=True,
            check=True,
            text=True,
            capture_output=True
        )
        print(result.stdout)
        return True
    except subprocess.CalledProcessError as e:
        print(f"Error: {e.stderr}")
        return False


def main():
    """Main setup function."""
    print("🚀 MotaData API Client - Development Setup")
    print("=" * 60)
    
    # Check Python version
    print(f"\n✓ Python version: {sys.version}")
    
    # Install dependencies
    print("\n📦 Installing dependencies...")
    if not run_command(
        "pip install -r requirements.txt",
        "Installing required packages"
    ):
        print("❌ Failed to install dependencies")
        return
    
    # Install development dependencies
    print("\n📦 Installing development dependencies...")
    run_command(
        "pip install pytest pytest-cov black mypy flake8 flask",
        "Installing development packages"
    )
    
    # Create .env file if it doesn't exist
    if not os.path.exists(".env"):
        print("\n📝 Creating .env file from template...")
        if os.path.exists(".env.example"):
            import shutil
            shutil.copy(".env.example", ".env")
            print("✓ Created .env file. Please update it with your credentials.")
        else:
            print("❌ .env.example not found")
    else:
        print("\n✓ .env file already exists")
    
    # Run tests
    print("\n🧪 Running tests...")
    run_command(
        "python -m pytest tests/ -v",
        "Running unit tests"
    )
    
    # Code formatting check
    print("\n🎨 Checking code formatting...")
    run_command(
        "black --check motadata/ examples/ tests/",
        "Checking code style with Black"
    )
    
    # Linting
    print("\n🔍 Running linter...")
    run_command(
        "flake8 motadata/ --max-line-length=100 --ignore=E203,W503",
        "Linting with flake8"
    )
    
    # Type checking
    print("\n🔍 Running type checker...")
    run_command(
        "mypy motadata/ --ignore-missing-imports",
        "Type checking with mypy"
    )
    
    print("\n" + "=" * 60)
    print("✅ Setup complete!")
    print("=" * 60)
    print("\n📚 Next steps:")
    print("  1. Update .env with your MotaData credentials")
    print("  2. Run examples: python examples/basic_usage.py")
    print("  3. Run Flask app: python examples/flask_app.py")
    print("  4. Run tests: pytest tests/")
    print("\n📖 Documentation: docs/API.md")


if __name__ == "__main__":
    main()
