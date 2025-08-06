#!/usr/bin/env python3
"""
Installation script for Network Analyzer Pro

This script handles the installation process including dependency installation,
configuration setup, and initial application setup.
"""

import os
import sys
import subprocess
import platform
from pathlib import Path


def print_banner():
    """Print installation banner."""
    print("=" * 60)
    print("    Network Analyzer Pro - Installation Script")
    print("=" * 60)
    print()


def check_python_version():
    """Check if Python version is compatible."""
    print("Checking Python version...")
    
    version = sys.version_info
    if version.major < 3 or (version.major == 3 and version.minor < 8):
        print(f"❌ Python {version.major}.{version.minor} is not supported.")
        print("   Network Analyzer Pro requires Python 3.8 or higher.")
        print("   Please upgrade Python and try again.")
        return False
    
    print(f"✅ Python {version.major}.{version.minor}.{version.micro} is compatible.")
    return True


def check_system_requirements():
    """Check system requirements."""
    print("\nChecking system requirements...")
    
    system = platform.system()
    print(f"Operating System: {system} {platform.release()}")
    
    # Check if running as administrator/root for advanced features
    if system == "Windows":
        try:
            import ctypes
            is_admin = ctypes.windll.shell32.IsUserAnAdmin()
            if not is_admin:
                print("⚠️  Not running as administrator.")
                print("   Some features may require administrator privileges.")
        except:
            pass
    else:
        if os.geteuid() != 0:
            print("⚠️  Not running as root.")
            print("   Some features may require root privileges.")
    
    return True


def install_dependencies():
    """Install Python dependencies."""
    print("\nInstalling Python dependencies...")
    
    requirements_file = Path(__file__).parent.parent / "requirements.txt"
    
    if not requirements_file.exists():
        print("❌ requirements.txt not found.")
        return False
    
    try:
        # Upgrade pip first
        print("Upgrading pip...")
        subprocess.check_call([
            sys.executable, "-m", "pip", "install", "--upgrade", "pip"
        ])
        
        # Install requirements
        print("Installing dependencies from requirements.txt...")
        subprocess.check_call([
            sys.executable, "-m", "pip", "install", "-r", str(requirements_file)
        ])
        
        print("✅ Dependencies installed successfully.")
        return True
        
    except subprocess.CalledProcessError as e:
        print(f"❌ Failed to install dependencies: {e}")
        print("   Please check your internet connection and try again.")
        return False


def setup_directories():
    """Create necessary directories."""
    print("\nSetting up directories...")
    
    base_dir = Path(__file__).parent.parent
    directories = [
        base_dir / "logs",
        base_dir / "data",
        base_dir / "config"
    ]
    
    for directory in directories:
        try:
            directory.mkdir(exist_ok=True)
            print(f"✅ Created directory: {directory}")
        except Exception as e:
            print(f"❌ Failed to create directory {directory}: {e}")
            return False
    
    return True


def check_optional_dependencies():
    """Check for optional dependencies and provide installation instructions."""
    print("\nChecking optional dependencies...")
    
    optional_deps = {
        "fast-cli": {
            "command": ["fast", "--version"],
            "install": "npm install -g fast-cli",
            "description": "Required for speed testing feature"
        },
        "nmap": {
            "command": ["nmap", "--version"],
            "install": "Install from https://nmap.org/download.html",
            "description": "Enhanced network scanning (optional)"
        }
    }
    
    for name, info in optional_deps.items():
        try:
            subprocess.check_output(
                info["command"], 
                stderr=subprocess.STDOUT,
                timeout=5
            )
            print(f"✅ {name} is available")
        except (subprocess.CalledProcessError, subprocess.TimeoutExpired, FileNotFoundError):
            print(f"⚠️  {name} not found - {info['description']}")
            print(f"   Install with: {info['install']}")


def create_desktop_shortcut():
    """Create desktop shortcut (Windows only)."""
    if platform.system() != "Windows":
        return
    
    print("\nCreating desktop shortcut...")
    
    try:
        import winshell
        from win32com.client import Dispatch
        
        desktop = winshell.desktop()
        path = os.path.join(desktop, "Network Analyzer Pro.lnk")
        target = sys.executable
        wDir = str(Path(__file__).parent.parent / "src")
        arguments = "main.py"
        
        shell = Dispatch('WScript.Shell')
        shortcut = shell.CreateShortCut(path)
        shortcut.Targetpath = target
        shortcut.Arguments = arguments
        shortcut.WorkingDirectory = wDir
        shortcut.IconLocation = target
        shortcut.save()
        
        print("✅ Desktop shortcut created.")
        
    except ImportError:
        print("⚠️  Could not create desktop shortcut (winshell not available).")
    except Exception as e:
        print(f"⚠️  Could not create desktop shortcut: {e}")


def run_initial_test():
    """Run a basic test to ensure installation is working."""
    print("\nRunning installation test...")
    
    try:
        # Try to import main modules
        sys.path.insert(0, str(Path(__file__).parent.parent / "src"))
        
        from network_analyzer.utils.config import load_config
        from network_analyzer.utils.logger import setup_logging
        
        # Test configuration loading
        config = load_config()
        print("✅ Configuration system working.")
        
        # Test logging setup
        setup_logging()
        print("✅ Logging system working.")
        
        print("✅ Installation test passed.")
        return True
        
    except Exception as e:
        print(f"❌ Installation test failed: {e}")
        return False


def print_completion_message():
    """Print installation completion message."""
    print("\n" + "=" * 60)
    print("    Installation Complete!")
    print("=" * 60)
    print()
    print("Network Analyzer Pro has been successfully installed.")
    print()
    print("To start the application:")
    print(f"  cd {Path(__file__).parent.parent}")
    print("  python src/main.py")
    print()
    print("For more information, see:")
    print("  - README.md for general information")
    print("  - docs/USER_GUIDE.md for usage instructions")
    print("  - docs/API.md for developer documentation")
    print()
    print("If you encounter any issues:")
    print("  - Check the logs in the 'logs' directory")
    print("  - Visit our GitHub repository for support")
    print("  - Email: support@networkanalyzerpro.com")
    print()


def main():
    """Main installation function."""
    print_banner()
    
    # Check requirements
    if not check_python_version():
        sys.exit(1)
    
    if not check_system_requirements():
        sys.exit(1)
    
    # Install dependencies
    if not install_dependencies():
        sys.exit(1)
    
    # Setup directories
    if not setup_directories():
        sys.exit(1)
    
    # Check optional dependencies
    check_optional_dependencies()
    
    # Create desktop shortcut (Windows only)
    create_desktop_shortcut()
    
    # Run installation test
    if not run_initial_test():
        print("\n⚠️  Installation completed with warnings.")
        print("   The application may still work, but some features might be limited.")
    
    # Print completion message
    print_completion_message()


if __name__ == "__main__":
    main()