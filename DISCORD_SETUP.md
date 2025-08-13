# Discord Rich Presence Setup Guide

## Overview
Slopify now supports Discord Rich Presence, which shows your currently playing song on Discord with:
- Song title and artist
- Album cover (if available)
- Play/pause status
- Progress bar
- A button to open Slopify

## Setup Instructions

### 1. Install Dependencies
First, install the required Discord RPC library:
```bash
pip install discord-rpc
```

### 2. Create a Discord Application
1. Go to [Discord Developer Portal](https://discord.com/developers/applications)
2. Click "New Application"
3. Give your application a name (e.g., "Slopify")
4. Go to the "Rich Presence" section in the left sidebar
5. Click "Art Assets" and upload some images:
   - `music_note` - A music note icon (512x512px)
   - `play` - A play button icon (512x512px)
   - `pause` - A pause button icon (512x512px)
   - `album_art` - A default album art placeholder (512x512px)

### 3. Get Your Application ID
1. In your Discord application, go to the "General Information" section
2. Copy the "Application ID" (it's a long number)
3. Replace the placeholder in `slopify.py`:
   ```python
   self.client_id = "YOUR_APPLICATION_ID_HERE"  # Replace with your actual Discord app ID
   ```

### 4. Update the Repository URL
In the `DiscordRichPresence` class, update the URL in the buttons section:
```python
"url": "https://github.com/yourusername/slopify"  # Replace with your actual repo URL
```

### 5. Test the Integration
1. Make sure Discord is running
2. Start Slopify
3. Play a song
4. Check your Discord status - you should see the song information!

## Features

### What Discord Shows:
- **Song Title**: The name of the currently playing track
- **Artist**: The artist name
- **Album Art**: If available in the MP3 metadata
- **Status**: Playing/Paused
- **Progress**: A progress bar showing how much of the song has played
- **Button**: "Open Slopify" button that links to your repository

### When It Updates:
- When you start playing a song
- When you pause/unpause
- When you skip to next/previous track
- Every 5 seconds during playback (to update progress)
- When the song ends

## Troubleshooting

### Discord Not Showing Status:
1. Make sure Discord is running
2. Check that you're using the correct Application ID
3. Verify that the `discord-rpc` library is installed
4. Check the console for any error messages

### Discord Web Specific Issues:
1. **Keep Discord Web Active**: Make sure the Discord Web tab is open and not minimized
2. **Browser Permissions**: Some browsers may block local connections - try allowing permissions
3. **Alternative Browsers**: If using Firefox, try Chrome or Edge for better compatibility
4. **Refresh Discord**: Try refreshing the Discord Web page if status doesn't appear
5. **Check Console**: Look for any connection error messages in the Slopify console

### Images Not Showing:
1. Make sure you've uploaded the required images to your Discord application
2. Verify the image keys match exactly: `music_note`, `play`, `pause`, `album_art`
3. Images should be 512x512 pixels

### Library Not Found:
If you get an import error, install the library:
```bash
pip install discord-rpc
```

## Customization

You can customize the Discord presence by modifying the `update_presence` method in the `DiscordRichPresence` class:

- Change the button text and URL
- Modify the presence details and state text
- Add more buttons
- Change the image keys
- Adjust the update frequency

## Notes

- The integration is optional - if Discord is not available or the library is not installed, Slopify will continue to work normally
- Album art from MP3 metadata will be used when available, otherwise a default image will be shown
- The progress bar updates every 5 seconds to avoid spamming Discord's API
- When you close Slopify, the Discord presence will be automatically cleared
