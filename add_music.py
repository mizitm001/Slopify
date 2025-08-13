#!/usr/bin/env python3
"""
Helper script to add music files from the muzix directory to Slopify
"""

import os
import json
import glob
from pathlib import Path

def add_music_from_directory():
    """Add all MP3 files from the muzix directory to the playlist"""
    
    # Find all MP3 files in the muzix directory
    muzix_dir = Path("muzix")
    if not muzix_dir.exists():
        print("❌ muzix directory not found!")
        return
    
    mp3_files = list(muzix_dir.glob("*.mp3"))
    
    if not mp3_files:
        print("❌ No MP3 files found in muzix directory!")
        return
    
    print(f"🎵 Found {len(mp3_files)} MP3 files in muzix directory")
    
    # Load existing playlist or create new one
    playlist_path = "playlist.json"
    if os.path.exists(playlist_path):
        try:
            with open(playlist_path, 'r') as f:
                data = json.load(f)
                existing_tracks = set(data.get('tracks', []))
        except:
            existing_tracks = set()
    else:
        existing_tracks = set()
    
    # Add new tracks
    new_tracks = []
    for mp3_file in mp3_files:
        file_path = str(mp3_file.absolute())
        if file_path not in existing_tracks:
            new_tracks.append(file_path)
            print(f"➕ Adding: {mp3_file.name}")
    
    if not new_tracks:
        print("✅ All music files are already in the playlist!")
        return
    
    # Save updated playlist
    all_tracks = list(existing_tracks) + new_tracks
    data = {'tracks': all_tracks}
    
    with open(playlist_path, 'w') as f:
        json.dump(data, f, indent=2)
    
    print(f"✅ Added {len(new_tracks)} new tracks to playlist!")
    print(f"📊 Total tracks in playlist: {len(all_tracks)}")

if __name__ == "__main__":
    add_music_from_directory()

