"""
Quick setup script to verify installation and configuration
"""
import sys
import os


def check_python_version():
    """Verify Python version is 3.10+"""
    version = sys.version_info
    if version.major < 3 or (version.major == 3 and version.minor < 10):
        print("❌ Python 3.10+ required")
        print(f"   Current version: {version.major}.{version.minor}.{version.micro}")
        return False
    print(f"✅ Python {version.major}.{version.minor}.{version.micro}")
    return True


def check_dependencies():
    """Check if required packages are installed"""
    required = [
        "langchain",
        "langchain_openai",
        "langgraph",
        "chromadb",
        "dotenv"
    ]
    
    missing = []
    for package in required:
        try:
            __import__(package)
            print(f"✅ {package}")
        except ImportError:
            print(f"❌ {package} (missing)")
            missing.append(package)
    
    if missing:
        print("\n⚠️  Install missing packages:")
        print("   pip install -r requirements.txt")
        return False
    
    return True


def check_env_file():
    """Verify .env file exists and has API key"""
    if not os.path.exists(".env"):
        print("❌ .env file not found")
        print("   Copy .env.example to .env and add your API key")
        return False
    
    with open(".env", "r") as f:
        content = f.read()
        if "your_openai_api_key_here" in content or "OPENAI_API_KEY=" not in content:
            print("⚠️  .env file exists but API key not configured")
            print("   Edit .env and add your OpenAI API key")
            return False
    
    print("✅ .env file configured")
    return True


def main():
    """Run all setup checks"""
    print("=" * 60)
    print("Grid07 AI Cognitive Routing - Setup Verification")
    print("=" * 60)
    print()
    
    checks = [
        ("Python Version", check_python_version),
        ("Dependencies", check_dependencies),
        ("Environment Config", check_env_file)
    ]
    
    results = []
    for name, check_fn in checks:
        print(f"\n{name}:")
        print("-" * 60)
        results.append(check_fn())
    
    print("\n" + "=" * 60)
    if all(results):
        print("✅ Setup complete! Run: python main.py")
    else:
        print("⚠️  Setup incomplete. Fix issues above and re-run.")
    print("=" * 60)


if __name__ == "__main__":
    main()
