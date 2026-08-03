# Secure Chat Application

A real-time, multi-threaded chat application built with Python using **Tkinter** for the graphical user interface and **Socket** programming for network communication. The project is designed with a separate client-server architecture and bundled into standalone executables using **PyInstaller**.

---

## 🛠️ Prerequisites

Before compiling or running from source, ensure you have Python 3.x installed along with the required bundling dependency:

```bash
pip install pyinstaller
```
*Note: `tkinter`, `socket`, and `threading` are part of the Python Standard Library and do not require separate installation.*

---

## 🚀 How to Build the Executables

You can compile the scripts into standalone `.exe` files using the following PyInstaller configurations:

### 1. Build the Server Executable
The server requires a terminal window to display status logs (e.g., listening ports, incoming connections). Run:
```bash
pyinstaller --onefile server.py
```

### 2. Build the Client Executable
The client uses a Tkinter GUI. To prevent a blank command prompt window from opening behind the interface, use the `--noconsole` flag:

```bash
pyinstaller --onefile --noconsole client.py
```

---

## 🖥️ How to Run

1. **Start the Server:**
   * Navigate to the `dist/` directory and launch `server.exe`.
   * The console will boot and display: `Server listening on 0.0.0.0:5001`.

2. **Launch the Client:**
   * Run `dist/client.exe`.
   * A dialog window will appear prompting you to enter the **Server IP Address**.
   * Input `127.0.0.1` (for local testing) or the server's network IP address, then click **OK** to access the chat application interface.
