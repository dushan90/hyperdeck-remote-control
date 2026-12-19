import subprocess
import webbrowser
import os
import time
import sys
from typing import List

# Determine the actual path of the running executable (launcher.exe)
actual_exe_path: str = sys.executable
# Get the directory containing the running executable
# Based on your feedback, if launcher.exe is at C:\Program Files (x86)\HyperDeckControl\launcher\launcher.exe
# then launcher_exe_dir will be C:\Program Files (x86)\HyperDeckControl\launcher
launcher_exe_dir: str = os.path.dirname(actual_exe_path)

# Determine the application root directory.
# Based on your feedback: launcher.exe is directly in 'YourAppRoot/launcher/'.
# So, to get to 'YourAppRoot/', we need to go up one level from launcher_exe_dir.
app_root_dir: str = os.path.abspath(os.path.join(launcher_exe_dir, '..')) # <--- CORRECTED: Go up only one level

print(f"DEBUG: Launcher executable path (sys.executable): {actual_exe_path}")
print(f"DEBUG: Directory containing launcher.exe: {launcher_exe_dir}")
print(f"DEBUG: Calculated application root directory: {app_root_dir}")

# Define the paths to your backend executable and frontend HTML file relative to the calculated application root.
backend_exe_path: str = os.path.join(app_root_dir, 'app', 'app.exe')
frontend_html_path: str = os.path.join(app_root_dir, 'index.html')


def start_backend_and_frontend() -> None:
    """
    Starts the backend server and opens the frontend HTML in the browser.
    """
    print(f"Launcher: Attempting to start backend at: {backend_exe_path}")
    print(f"Launcher: Attempting to open frontend at: {frontend_html_path}")

    # 1. Start the Flask Backend Server
    server_process: subprocess.Popen | None = None
    try:
        # Check if the backend executable actually exists before attempting to launch
        if not os.path.exists(backend_exe_path):
            raise FileNotFoundError(f"Backend executable not found at: {backend_exe_path}")

        # Use subprocess.Popen to run app.exe in a non-blocking way.
        if sys.platform == "win32":
            # subprocess.CREATE_NEW_CONSOLE ensures the backend runs in its own console window.
            server_process = subprocess.Popen(backend_exe_path, creationflags=subprocess.CREATE_NEW_CONSOLE)
        else:
            server_process = subprocess.Popen(backend_exe_path)

        print("Launcher: Flask backend server started. Giving it a moment to initialize...")
        time.sleep(3) # Give the server a few seconds to start up and bind to its port

    except FileNotFoundError as e:
        print(f"ERROR: {e}")
        print("Please ensure your installed deployment structure is:")
        print("YourAppRoot (e.g., C:\\Program Files (x86)\\HyperDeckControl\\)")
        print("├── app/ (contains app.exe and its dependencies)")
        print("├── launcher/ (contains launcher.exe and its dependencies)")
        print("└── index.html")
        print("Make sure 'app' and 'launcher' folders, and 'index.html', are direct siblings in 'YourAppRoot'.")
        input("Press Enter to exit...")
        sys.exit(1)
    except Exception as e:
        print(f"ERROR: Failed to start backend server: {e}")
        print("This might be a permissions issue. Try running the launcher as administrator,")
        print("or ensure your antivirus is not blocking 'app.exe'.")
        input("Press Enter to exit...")
        sys.exit(1)

    # 2. Open the Frontend HTML in the default web browser
    try:
        # Check if the HTML file exists at the determined path
        if os.path.exists(frontend_html_path):
            webbrowser.open_new_tab(f'file://{frontend_html_path}')
            print(f"Launcher: Opened frontend in browser: {frontend_html_path}")
        else:
            print(f"WARNING: Frontend HTML file not found at '{frontend_html_path}'. Cannot open browser.")
            print("Please ensure 'index.html' is correctly placed in the application root directory.")

    except Exception as e:
        print(f"ERROR: Failed to open browser: {e}")

    print("\nLauncher: Setup complete. The launcher will now exit.")
    sys.exit(0) # Exit the launcher script gracefully

if __name__ == "__main__":
    start_backend_and_frontend()
