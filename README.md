# Phone Connect

Hey! This is a project I built called **Phone Connect**. Basically, I wanted a way to send files between my devices (like laptop to phone or laptop to laptop) without needing internet, cables, or uploading stuff to the cloud. It just works over your local Wi-Fi.

## What it does
It's a peer-to-peer file sharing app. When you open it, it automatically looks for other devices running the app on the same network. Once it finds someone, you can select a file and send it over directly.

## How it works (The tech stuff)
I built this using Python and PyQt5 for the interface. 
- **Discovery**: It uses UDP broadcasting (port 5000) to find other devices. Think of it like shouting "I'm here!" in a room full of people.
- **Transfer**: Once connected, it uses a standard TCP socket (port 5001) to actually send the file data. It's pretty fast since it's direct.

## Getting Started
If you want to run this yourself:

1. Make sure you have Python installed.
2. Install the requirements (mostly just PyQt5):
   ```bash
   pip install PyQt5
   ```
3. Run the main file:
   ```bash
   python main.py
   ```

## Project Structure
- `main.py`: The entry point to start the app.
- `ui/`: Contains all the interface code (buttons, progress bars, etc.).
- `core/`: The backend logic for finding devices (`discover.py`) and transferring files.

Feel free to break it or make it better! I'm still tweaking the transfer speeds and error handling.
