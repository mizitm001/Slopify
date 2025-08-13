# 🎵 Slopify - Local Music Player

A beautiful, Spotify-like music player for Linux that plays your local music files with a modern flat UI design.

![Slopify Music Player](https://img.shields.io/badge/Python-3.8+-blue.svg)
![PyQt6](https://img.shields.io/badge/PyQt6-6.0+-green.svg)
![Linux](https://img.shields.io/badge/Linux-Supported-orange.svg)

## ✨ Features

- **Auto-Random Play**: Automatically starts playing a random song when opened
- **Spotify-like Interface**: Clean, modern dark theme with black and white accents
- **Local Music Support**: Play your MP3 files with full metadata support
- **Playlist Management**: Save and load your music library
- **Full Playback Controls**: Play, pause, next, previous, volume control
- **Shuffle & Repeat**: Randomize playback order and repeat modes
- **Progress Tracking**: Real-time progress bar with time display
- **ID3 Tag Support**: Automatic extraction of artist, title, and album info
- **Album Art Display**: Shows album covers from metadata with rounded corners
- **Custom Fonts**: Beautiful SF Pro Rounded fonts and SF Symbols for icons
- **Responsive Design**: Resizable window with proper layout management

## 🎨 Screenshots

The player features:
- Dark theme with Spotify's signature green (#1DB954)
- Sidebar navigation with music library
- Track list with alternating row colors
- Now playing widget with album art placeholder
- Full control panel with progress bar and volume slider

## 🚀 Quick Start

### Prerequisites

- Python 3.8 or higher
- Linux (tested on Manjaro, should work on other distributions)

### Installation

1. **Clone or download the project**
   ```bash
   cd /path/to/Slopify
   ```

2. **Install dependencies**
   ```bash
   pip3 install -r requirements.txt
   ```

3. **Run the application**
   ```bash
   ./run_slopify.sh
   ```
   
   Or directly with Python:
   ```bash
   python3 slopify.py
   ```

## 📦 Dependencies

- **PyQt6**: Modern Qt framework for the GUI
- **pygame**: Audio playback engine
- **mutagen**: MP3 metadata extraction
- **Pillow**: Image processing (for future album art features)

## 🎵 Usage

### Adding Music

1. Click the "📁 Add Music" button in the sidebar
2. Select one or more MP3 files from your computer
3. Your music will be added to the library and saved for future sessions

### Playing Music

1. **Auto-Start**: The player automatically starts playing a random song when opened
2. Click on any track in the library to start playing
3. Use the control panel at the bottom to:
   - Play/pause (▶/⏸)
   - Skip to next track (⏭)
   - Go to previous track (⏮)
   - Shuffle playlist (🔀)
   - Repeat modes (🔁)
   - Adjust volume (🔊 slider)
   - Seek through the track (progress bar)

### Features

- **Auto-advance**: Automatically plays the next track when current track ends
- **Persistent Library**: Your music library is saved between sessions
- **Metadata Display**: Shows track title, artist, and duration
- **Visual Feedback**: Currently playing track is highlighted with a green play icon

## 🎨 Customization

### Fonts

The player automatically loads SF Pro Rounded fonts if available:
- `SF-Pro-Rounded-Regular.otf`
- `SF-Pro-Rounded-Semibold.otf`

Place these font files in the same directory as `slopify.py` for the best visual experience.

### Colors

The player uses Spotify's color scheme:
- Background: `#121212` (dark gray)
- Sidebar: `#000000` (black)
- Accent: `#1DB954` (Spotify green)
- Text: `#ffffff` (white) and `#b3b3b3` (light gray)

## 🛠️ Development

### Project Structure

```
Slopify/
├── slopify.py          # Main application
├── requirements.txt    # Python dependencies
├── run_slopify.sh     # Launcher script
├── README.md          # This file
├── playlist.json      # Saved playlist (created automatically)
├── muzix/             # Music files directory
└── *.otf              # Font files
```

### Key Classes

- **`SlopifyPlayer`**: Main application window
- **`MusicPlayer`**: Handles audio playback with pygame
- **`PlaylistManager`**: Manages track collection and persistence
- **`TrackInfo`**: Represents individual tracks with metadata
- **`ControlPanel`**: Music controls and progress display
- **`TrackListWidget`**: Custom list widget for displaying tracks

## 🐛 Troubleshooting

### Common Issues

1. **"No module named 'PyQt6'"**
   ```bash
   pip3 install PyQt6
   ```

2. **Audio not playing**
   - Ensure your system has audio drivers installed
   - Check that pygame is properly installed: `pip3 install pygame`

3. **Fonts not loading**
   - Download SF Pro Rounded fonts and place them in the project directory
   - The player will work without them, just with system fonts

4. **Permission denied on launcher script**
   ```bash
   chmod +x run_slopify.sh
   ```

### System Requirements

- **OS**: Linux (tested on Manjaro, Ubuntu, Fedora)
- **Python**: 3.8 or higher
- **Audio**: ALSA or PulseAudio
- **Memory**: 100MB RAM minimum
- **Storage**: 50MB for the application

## 🤝 Contributing

Feel free to contribute to this project! Some ideas for improvements:

- Album art display
- Playlist creation and management
- Audio visualization
- Keyboard shortcuts
- System tray integration
- Last.fm scrobbling
- Equalizer
- Cross-platform support

## 📄 License

This project is open source and available under the MIT License.

## 🙏 Acknowledgments

- Inspired by Spotify's beautiful interface design
- Built with PyQt6 for modern Qt applications
- Uses pygame for reliable audio playback
- SF Pro Rounded fonts by Apple (if available)

---

**Enjoy your music with Slopify! 🎵**
