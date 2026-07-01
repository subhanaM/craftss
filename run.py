import subprocess
import sys
import os
import time

def main():
    # Automatically locate the correct root folder (craftss)
    current_dir = os.path.abspath(os.getcwd())
    if current_dir.endswith("craftss_project") or current_dir.endswith("shop"):
        # Go up one level to the root 'craftss' folder
        os.chdir(os.path.dirname(current_dir))
        print(f"Directory adjusted to: {os.getcwd()}")
    
    print("\n==================================================")
    print("      🎨 Launching Craftify Project Servers        ")
    print("==================================================\n")
    
    # Define commands
    django_cmd = [sys.executable, "manage.py", "runserver"]
    streamlit_cmd = ["streamlit", "run", "admin_dashboard.py", "--server.port", "8501"]
    
    print("🚀 Starting Django Storefront on http://127.0.0.1:8000/ ...")
    django_proc = subprocess.Popen(django_cmd)
    
    time.sleep(1.5)  # Brief pause to let Django initialize
    
    print("🚀 Starting Streamlit Dashboard on http://localhost:8501 ...")
    streamlit_proc = subprocess.Popen(streamlit_cmd)
    
    print("\n[Press Ctrl + C in this terminal to stop both servers]\n")
    
    try:
        # Keep running
        while True:
            time.sleep(1)
    except KeyboardInterrupt:
        print("\nStopping all servers... Please wait...")
        django_proc.terminate()
        streamlit_proc.terminate()
        
        # Ensure cleanup
        django_proc.wait()
        streamlit_proc.wait()
        print("Servers stopped successfully. Goodbye!")

if __name__ == "__main__":
    main()
