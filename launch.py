import sys
import os
import traceback

# Add src to path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'src'))

try:
    print("Python Launcher - Debug Mode")
    print(f"Python: {sys.version}")
    print(f"Working Dir: {os.getcwd()}")
    print()
    
    print("Checking data folder...")
    data_dir = os.path.join(os.path.dirname(__file__), 'data')
    if os.path.exists(data_dir):
        print(f"✓ Data folder found: {data_dir}")
    else:
        print(f"✗ Data folder NOT found: {data_dir}")
        sys.exit(1)
    
    print("\nImporting modules...")
    from main import main
    print("✓ Main module imported")
    
    print("\nStarting application...")
    main()
    
except Exception as e:
    print(f"\n✗ ERROR: {type(e).__name__}")
    print(f"  {str(e)}")
    print("\nFull traceback:")
    traceback.print_exc()
    input("\nPress Enter to close...")
    sys.exit(1)
