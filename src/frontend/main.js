const { app, BrowserWindow, ipcMain, Menu, shell } = require('electron');
const path = require('path');
const net = require('net'); // Node.js built-in module for TCP sockets

// Read the package.json file to get the correct author and name
const packageJson = require(path.join(app.getAppPath(), 'package.json'));

// Constants for HyperDeck communication
const HYPERDECK_PORT = 9993;
const COMMAND_TERMINATOR = '\r\n';
const SOCKET_TIMEOUT = 5000; // 5 seconds

// Global variable to hold the active HyperDeck connection
let hyperdeckSocket = null;

// Global variable to hold the status polling interval ID
let statusIntervalId = null;

// Function to create the main Electron browser window
function createWindow() {
  const mainWindow = new BrowserWindow({
    width: 1000, // Adjusted width for a more modern layout
    height: 800, // Adjusted height
    minWidth: 800, // Minimum width
    minHeight: 600, // Minimum height
    webPreferences: {
      preload: path.join(__dirname, 'preload.js'), // Path to the preload script
      contextIsolation: true, // Recommended for security
      nodeIntegration: false, // Recommended for security
    },
    icon: path.join(__dirname, 'assets/icon.ico'), // Set app icon (Windows specific)
    autoHideMenuBar: false, // Ensures the menu bar is visible
    frame: true, // Shows the window frame (title bar, minimize/maximize/close buttons)
    maximized: true // Opens the window in a maximized state (initial setting)
  });

  // Load the index.html file into the window
  mainWindow.loadFile('index.html');

  // Explicitly maximize the window after it's created and loaded
  mainWindow.maximize();

  // Set the application menu to null to explicitly remove it
  Menu.setApplicationMenu(null);
}


// Event listener for when the Electron app is ready
app.whenReady().then(() => {
  createWindow();

  // On macOS, activate the app when no windows are open
  app.on('activate', () => {
    if (BrowserWindow.getAllWindows().length === 0) {
      createWindow();
    }
  });
});

// Event listener for when all windows are closed
app.on('window-all-closed', () => {
  // On macOS, quit the app only if the user explicitly quits
  if (process.platform !== 'darwin') {
    app.quit();
  }
  // Ensure any open socket is closed and the polling interval is cleared when the app quits
  if (hyperdeckSocket) {
    hyperdeckSocket.destroy();
    hyperdeckSocket = null;
  }
  if (statusIntervalId) {
    clearInterval(statusIntervalId);
    statusIntervalId = null;
  }
});

// --- IPC Main Handlers for HyperDeck Communication ---

/**
 * Handles the 'connect-hyperdeck' IPC message from the renderer process.
 * Establishes a TCP connection to the HyperDeck and starts status polling.
 */
ipcMain.handle('connect-hyperdeck', async (event, hyperdeckIp) => {
  return new Promise((resolve) => {
    // If already connected, resolve immediately
    if (hyperdeckSocket && !hyperdeckSocket.destroyed) {
      resolve({ success: true, message: 'Already connected.' });
      return;
    }

    // Create a new socket instance
    hyperdeckSocket = new net.Socket();
    hyperdeckSocket.setTimeout(SOCKET_TIMEOUT);

    // Event listener for successful connection
    hyperdeckSocket.connect(HYPERDECK_PORT, hyperdeckIp, () => {
      console.log(`Connected to HyperDeck at ${hyperdeckIp}`);
      // Start the status polling after a successful connection
      startStatusPolling(event.sender);
      resolve({ success: true, message: 'Connected to HyperDeck.' });
    });

    // Event listener for incoming data from HyperDeck
    hyperdeckSocket.on('data', (data) => {
      const response = data.toString('ascii');
      console.log('Received:', response);

      // Pass the raw response back to the renderer process
      event.sender.send('hyperdeck-response', { success: true, message: response });
      
      // Parse the response for "transport info" and broadcast a dedicated status update
      if (response.includes('105 transport info:')) {
        event.sender.send('hyperdeck-status-update', response);
      }
    });

    // Event listener for socket errors
    hyperdeckSocket.on('error', (error) => {
      console.error('Socket error:', error.message);
      // Ensure the socket is destroyed and the polling is stopped on error
      if (hyperdeckSocket && !hyperdeckSocket.destroyed) {
        hyperdeckSocket.destroy();
        hyperdeckSocket = null;
      }
      stopStatusPolling();
      // Inform the renderer about the connection failure
      resolve({ success: false, message: `Connection error: ${error.message}` });
    });

    // Event listener for timeout
    hyperdeckSocket.on('timeout', () => {
      console.error('Connection timed out.');
      // Ensure the socket is destroyed and the polling is stopped on timeout
      if (hyperdeckSocket && !hyperdeckSocket.destroyed) {
        hyperdeckSocket.destroy();
        hyperdeckSocket = null;
      }
      stopStatusPolling();
      resolve({ success: false, message: 'Connection timed out.' });
    });

    // Event listener for socket close
    hyperdeckSocket.on('close', () => {
      console.log('HyperDeck connection closed.');
      // Ensure the socket is null and the polling is stopped when closed
      hyperdeckSocket = null;
      stopStatusPolling();
      event.sender.send('hyperdeck-response', { success: false, message: 'Connection closed.' });
    });
  });
});


/**
 * IPC handler to provide app version and author to the renderer.
 */
ipcMain.handle('get-app-info', () => {
  // We're now using the packageJson object to get the correct name and author
  return {
    name: packageJson.name,
    version: packageJson.version,
    author: packageJson.author,
  };
});


/**
 * Handles the 'disconnect-hyperdeck' IPC message.
 * Destroys the TCP connection and stops the status polling.
 */
ipcMain.handle('disconnect-hyperdeck', async (event) => {
  return new Promise((resolve) => {
    if (hyperdeckSocket && !hyperdeckSocket.destroyed) {
      hyperdeckSocket.end(() => {
        hyperdeckSocket.destroy();
        hyperdeckSocket = null;
        console.log('Disconnected from HyperDeck.');
        // Stop the polling interval when disconnecting
        stopStatusPolling();
        resolve({ success: true, message: 'Disconnected from HyperDeck.' });
      });
    } else {
      resolve({ success: true, message: 'Not connected.' });
    }
  });
});

/**
 * Handles the 'send-hyperdeck-command' IPC message.
 * Sends a command to the HyperDeck via the active TCP connection.
 */
ipcMain.handle('send-hyperdeck-command', async (event, command) => {
  return new Promise((resolve) => {
    if (!hyperdeckSocket || hyperdeckSocket.destroyed) {
      resolve({ success: false, message: 'Not connected to HyperDeck.' });
      return;
    }

    try {
      hyperdeckSocket.write(`${command}${COMMAND_TERMINATOR}`, 'ascii', () => {
        console.log(`Command sent: ${command}`);
        resolve({ success: true, message: `Command '${command}' sent.` });
      });
    } catch (error) {
      console.error('Error sending command:', error.message);
      resolve({ success: false, message: `Failed to send command: ${error.message}` });
    }
  });
});

/**
 * IPC handler to get the app icon path for the about popover.
 * This is now more robust and works across platforms.
 */
ipcMain.handle('get-app-icon-path', () => {
  return path.join(__dirname, 'assets/icon.ico');
});

// --- Polling Functions ---

/**
 * Starts a polling interval to get status updates from the HyperDeck.
 * @param {Electron.WebContents} webContents - The renderer process to send updates to.
 */
function startStatusPolling(webContents) {
  // Clear any existing interval to prevent duplicates
  if (statusIntervalId) {
    clearInterval(statusIntervalId);
  }
  console.log('Starting status polling...');
  // Send the "transport info" command every 500ms
  statusIntervalId = setInterval(() => {
    if (hyperdeckSocket && !hyperdeckSocket.destroyed) {
      hyperdeckSocket.write(`transport info${COMMAND_TERMINATOR}`, 'ascii');
    } else {
      // If the socket is no longer valid, stop the polling
      stopStatusPolling();
    }
  }, 500); // Poll every 500ms
}

/**
 * Stops the status polling interval.
 */
function stopStatusPolling() {
  if (statusIntervalId) {
    console.log('Stopping status polling...');
    clearInterval(statusIntervalId);
    statusIntervalId = null;
  }
}
