# HyperDeck Remote Control

A web-based interface to control Blackmagic Design HyperDeck devices over a local area network (LAN).

## Features
- **Connect/Disconnect**: Establish a connection to a HyperDeck device.
- **Live Status**: Monitor the current input source and format.
- **Clip Control**: Record and stop clips with optional naming.
- **SDI Configuration**: Quickly set the input to SDI.

## Technical Overview
- **Backend**: Python Flask server that communicates with HyperDeck via SDK/network commands.
- **Frontend**: HTML5, Tailwind CSS, and Vanilla JavaScript for a responsive, interactive UI.

## Setup & Installation

### Prerequisites
- Python 3.10 or later
- Node.js and npm (for building the desktop application)

### Backend Setup (Python)
1. Navigate to the project root.
2. Create a virtual environment:
   ```bash
   python -m venv venv
   ```
3. Activate the virtual environment:
   - Windows: `.\venv\Scripts\activate`
   - Linux/macOS: `source venv/bin/activate`
4. Install the required dependencies:
   ```bash
   pip install -r requirements.txt
   ```
5. Run the application:
   ```bash
   python python_app/launcher.py
   ```

### Desktop Application (Electron)
To build the standalone desktop application:
1. Navigate to the `electron_app` directory:
   ```bash
   cd electron_app
   ```
2. Install the dependencies:
   ```bash
   npm install
   ```
3. Build the Windows installer:
   ```bash
   npm run build-windows
   ```


## Contribution
Please open an issue to report bugs or submit a pull request for any improvements.

---
Co-Authored-By: Claude Code <noreply@anthropic.com>
