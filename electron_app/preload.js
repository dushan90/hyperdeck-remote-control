const { contextBridge, ipcRenderer } = require('electron');

// Expose a safe API to the renderer process (your HTML/JS)
// This prevents the renderer from having direct Node.js access, enhancing security.
contextBridge.exposeInMainWorld('electronAPI', {
  // Function to connect to HyperDeck, sends message to main process
  connectHyperdeck: (ip) => ipcRenderer.invoke('connect-hyperdeck', ip),
  // Function to disconnect from HyperDeck
  disconnectHyperdeck: () => ipcRenderer.invoke('disconnect-hyperdeck'),
  // Function to send a command to HyperDeck
  sendHyperdeckCommand: (command) => ipcRenderer.invoke('send-hyperdeck-command', command),
  // Listener for responses/status updates from HyperDeck (via main process)
  onHyperdeckResponse: (callback) => ipcRenderer.on('hyperdeck-response', (event, response) => callback(response)),
  onHyperdeckStatusUpdate: (callback) => ipcRenderer.on('hyperdeck-status-update', (event, status) => callback(status)),
  // Listener for when the main process wants to show the about popover
  onShowAboutPopover: (callback) => ipcRenderer.on('show-about-popover', () => callback()),
  // Function to get app version and author from the main process
  getAppInfo: () => ipcRenderer.invoke('get-app-info'),
  // Function to get the path to the app icon from the main process
  getAppIconPath: () => ipcRenderer.invoke('get-app-icon-path')
});
