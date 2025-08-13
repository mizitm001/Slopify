#!/usr/bin/env python3
"""
Slopify - A Modern Local Music Player with Spotify-like Interface
"""

import sys
import os
import json
import threading
import time
import random
from pathlib import Path
from typing import List, Dict, Optional

from PyQt6.QtWidgets import (
    QApplication, QMainWindow, QWidget, QVBoxLayout, QHBoxLayout,
    QListWidget, QListWidgetItem, QLabel, QPushButton, QSlider,
    QFrame, QScrollArea, QGridLayout, QFileDialog, QMessageBox,
    QProgressBar, QSplitter, QTextEdit, QGraphicsDropShadowEffect,
    QDialog, QLineEdit, QTextEdit as QTextEditWidget, QComboBox,
    QMenu, QInputDialog, QListWidget as QListWidgetBase
)
from PyQt6.QtCore import (
    Qt, QTimer, QThread, pyqtSignal, QPropertyAnimation,
    QEasingCurve, QRect, QSize, QPoint
)
from PyQt6.QtGui import (
    QFont, QFontDatabase, QPixmap, QPainter, QColor,
    QPalette, QLinearGradient, QIcon, QBrush, QAction
)
import pygame
from mutagen.mp3 import MP3
from mutagen.id3 import ID3
from PIL import Image, ImageDraw, ImageFont
import io
import threading
import time

class MusicPlayer:
    """Handles music playback using pygame"""
    
    def __init__(self):
        try:
            pygame.mixer.init()
        except Exception as e:
            print(f"Warning: Could not initialize pygame mixer: {e}")
        self.current_track = None
        self.is_playing = False
        self.volume = 0.7
        self.position = 0
        self.duration = 0
        
    def load_track(self, file_path: str) -> bool:
        """Load a music track"""
        try:
            pygame.mixer.music.load(file_path)
            self.current_track = file_path
            # Get duration using mutagen
            try:
                audio = MP3(file_path)
                self.duration = audio.info.length
            except Exception as e:
                print(f"Warning: Could not get duration: {e}")
                self.duration = 0.0
            return True
        except Exception as e:
            print(f"Error loading track: {e}")
            return False
    
    def play(self):
        """Play the loaded track"""
        if self.current_track:
            pygame.mixer.music.play()
            self.is_playing = True
    
    def pause(self):
        """Pause the current track"""
        pygame.mixer.music.pause()
        self.is_playing = False
    
    def unpause(self):
        """Unpause the current track"""
        pygame.mixer.music.unpause()
        self.is_playing = True
    
    def stop(self):
        """Stop the current track"""
        pygame.mixer.music.stop()
        self.is_playing = False
        self.position = 0
    
    def set_volume(self, volume: float):
        """Set volume (0.0 to 1.0)"""
        self.volume = max(0.0, min(1.0, volume))
        pygame.mixer.music.set_volume(self.volume)
    
    def get_position(self) -> float:
        """Get current playback position"""
        try:
            if self.is_playing:
                return pygame.mixer.music.get_pos() / 1000.0
        except:
            pass
        return self.position
    
    def set_position(self, position: float):
        """Set playback position"""
        if self.current_track:
            try:
                pygame.mixer.music.stop()
                pygame.mixer.music.play(start=position)
                self.position = position
            except Exception as e:
                print(f"Warning: Could not set position: {e}")

class TrackInfo:
    """Represents a music track with metadata"""
    
    def __init__(self, file_path: str):
        self.file_path = file_path
        self.filename = os.path.basename(file_path)
        self.title = self._extract_title()
        self.artist = self._extract_artist()
        self.album = self._extract_album()
        self.duration = self._get_duration()
        self.album_art = self._generate_album_art()
    
    def _generate_album_art(self) -> QPixmap:
        """Load album art from MP3 metadata or generate fallback"""
        try:
            # First, try to load album art from MP3 metadata
            audio = MP3(self.file_path, ID3=ID3)
            if audio.tags:
                # Look for album art in various ID3 tags
                for tag_name in ['APIC:', 'APIC:0', 'APIC:1', 'APIC:2', 'APIC:3']:
                    if tag_name in audio.tags:
                        apic = audio.tags[tag_name]
                        if hasattr(apic, 'data'):
                            pixmap = QPixmap()
                            if pixmap.loadFromData(apic.data):
                                print(f"Loaded album art from metadata for: {self.filename}")
                                return pixmap
                
                # Try alternative method - iterate through all tags
                for tag_name, tag_value in audio.tags.items():
                    if tag_name.startswith('APIC'):
                        if hasattr(tag_value, 'data'):
                            pixmap = QPixmap()
                            if pixmap.loadFromData(tag_value.data):
                                print(f"Loaded album art from {tag_name} for: {self.filename}")
                                return pixmap
        except Exception as e:
            print(f"Could not load album art from metadata for {self.filename}: {e}")
        
        # Fallback: Generate modern album art
        try:
            # Create a 200x200 image with modern gradient
            img = Image.new('RGB', (200, 200), color='#1a1a1a')
            draw = ImageDraw.Draw(img)
            
            # Create a modern gradient background
            for y in range(200):
                # Create a subtle gradient from dark to slightly lighter
                color_value = int(26 + (y / 200) * 30)  # 26 to 56
                draw.rectangle([0, y, 200, y+1], fill=(color_value, color_value, color_value))
            
            # Add a subtle accent color overlay
            accent_color = (100, 50, 150)  # Purple accent
            for y in range(200):
                alpha = int(20 * (1 - y / 200))  # Fade from top to bottom
                current_color = draw.getpixel((100, y))
                new_color = tuple(min(255, c + int(ac * alpha / 255)) for c, ac in zip(current_color, accent_color))
                draw.rectangle([0, y, 200, y+1], fill=new_color)
            
            # Add text with modern typography
            try:
                # Try to use a system font
                font_large = ImageFont.truetype("/usr/share/fonts/TTF/DejaVuSans-Bold.ttf", 28)
                font_small = ImageFont.truetype("/usr/share/fonts/TTF/DejaVuSans.ttf", 14)
            except:
                # Fallback to default font
                font_large = ImageFont.load_default()
                font_small = ImageFont.load_default()
            
            # Draw artist name (first letter) with modern styling
            if self.artist and self.artist != "Unknown Artist":
                artist_initial = self.artist[0].upper()
                # Center the text
                bbox = draw.textbbox((0, 0), artist_initial, font=font_large)
                text_width = bbox[2] - bbox[0]
                text_height = bbox[3] - bbox[1]
                x = (200 - text_width) // 2
                y = (200 - text_height) // 2 - 25
                draw.text((x, y), artist_initial, fill='#ffffff', font=font_large)
            
            # Draw title (first few words) with modern styling
            if self.title:
                title_words = self.title.split()[:3]  # First 3 words
                title_text = ' '.join(title_words)
                if len(title_text) > 18:
                    title_text = title_text[:15] + "..."
                
                bbox = draw.textbbox((0, 0), title_text, font=font_small)
                text_width = bbox[2] - bbox[0]
                text_height_small = bbox[3] - bbox[1]
                x = (200 - text_width) // 2
                y = (200 - text_height_small) // 2 + 35
                draw.text((x, y), title_text, fill='#cccccc', font=font_small)
            
            # Convert to QPixmap
            buffer = io.BytesIO()
            img.save(buffer, format='PNG')
            buffer.seek(0)
            
            pixmap = QPixmap()
            pixmap.loadFromData(buffer.getvalue())
            return pixmap
            
        except Exception as e:
            print(f"Could not generate album art: {e}")
            # Return a modern colored square
            pixmap = QPixmap(200, 200)
            pixmap.fill(QColor('#1a1a1a'))
            return pixmap
        
    def _extract_title(self) -> str:
        """Extract title from filename or ID3 tags"""
        try:
            audio = MP3(self.file_path, ID3=ID3)
            if audio.tags and 'TIT2' in audio.tags:
                return str(audio.tags['TIT2'])
        except Exception as e:
            print(f"Warning: Could not extract title from {self.file_path}: {e}")
        
        # Fallback to filename without extension
        name = os.path.splitext(self.filename)[0]
        # Clean up common patterns
        name = name.replace('_', ' ').replace('-', ' - ')
        return name
    
    def _extract_artist(self) -> str:
        """Extract artist from ID3 tags"""
        try:
            audio = MP3(self.file_path, ID3=ID3)
            if audio.tags and 'TPE1' in audio.tags:
                return str(audio.tags['TPE1'])
        except Exception as e:
            print(f"Warning: Could not extract artist from {self.file_path}: {e}")
        return "Unknown Artist"
    
    def _extract_album(self) -> str:
        """Extract album from ID3 tags"""
        try:
            audio = MP3(self.file_path, ID3=ID3)
            if audio.tags and 'TALB' in audio.tags:
                return str(audio.tags['TALB'])
        except Exception as e:
            print(f"Warning: Could not extract album from {self.file_path}: {e}")
        return "Unknown Album"
    
    def _get_duration(self) -> float:
        """Get track duration"""
        try:
            audio = MP3(self.file_path)
            return audio.info.length
        except Exception as e:
            print(f"Warning: Could not get duration from {self.file_path}: {e}")
            return 0.0
    
    def format_duration(self) -> str:
        """Format duration as MM:SS"""
        minutes = int(self.duration // 60)
        seconds = int(self.duration % 60)
        return f"{minutes:02d}:{seconds:02d}"

class Playlist:
    """Represents a single playlist"""
    
    def __init__(self, name: str, tracks: List[TrackInfo] = None):
        self.name = name
        self.tracks = tracks or []
        self.created_date = time.time()
        self.modified_date = time.time()
        self.description = ""
    
    def add_track(self, track: TrackInfo):
        """Add a track to the playlist"""
        self.tracks.append(track)
        self.modified_date = time.time()
    
    def remove_track(self, index: int):
        """Remove a track from the playlist"""
        if 0 <= index < len(self.tracks):
            self.tracks.pop(index)
            self.modified_date = time.time()
    
    def move_track(self, from_index: int, to_index: int):
        """Move a track from one position to another"""
        if 0 <= from_index < len(self.tracks) and 0 <= to_index < len(self.tracks):
            track = self.tracks.pop(from_index)
            self.tracks.insert(to_index, track)
            self.modified_date = time.time()
    
    def to_dict(self) -> Dict:
        """Convert playlist to dictionary for saving"""
        return {
            'name': self.name,
            'description': self.description,
            'created_date': self.created_date,
            'modified_date': self.modified_date,
            'tracks': [track.file_path for track in self.tracks]
        }
    
    @classmethod
    def from_dict(cls, data: Dict, track_lookup: Dict[str, TrackInfo]) -> 'Playlist':
        """Create playlist from dictionary"""
        playlist = cls(data['name'])
        playlist.description = data.get('description', '')
        playlist.created_date = data.get('created_date', time.time())
        playlist.modified_date = data.get('modified_date', time.time())
        
        # Load tracks using file paths
        for file_path in data.get('tracks', []):
            if file_path in track_lookup:
                playlist.tracks.append(track_lookup[file_path])
        
        return playlist

class PlaylistManager:
    """Manages multiple playlists and track collections"""
    
    def __init__(self):
        self.playlists: List[Playlist] = []
        self.current_playlist_index = -1
        self.current_track_index = -1
        self.playlists_dir = "playlists"
        self.shuffle_mode = False
        self.repeat_mode = False  # False=no repeat, True=repeat all, "one"=repeat one
        self.original_order = []  # Store original order for shuffle
        
        # Create playlists directory if it doesn't exist
        os.makedirs(self.playlists_dir, exist_ok=True)
        
        self.load_playlists()
        
        # Create default "All Music" playlist if no playlists exist
        if not self.playlists:
            self.create_playlist("All Music", "All your music files")
        
        # Auto-scan muzix folder for music files
        self.scan_muzix_folder()
    
    def get_current_playlist(self) -> Optional[Playlist]:
        """Get the currently active playlist"""
        if 0 <= self.current_playlist_index < len(self.playlists):
            return self.playlists[self.current_playlist_index]
        return None
    
    def get_current_track(self) -> Optional[TrackInfo]:
        """Get current track from current playlist"""
        current_playlist = self.get_current_playlist()
        if current_playlist and 0 <= self.current_track_index < len(current_playlist.tracks):
            return current_playlist.tracks[self.current_track_index]
        return None
    
    def create_playlist(self, name: str, description: str = "") -> Playlist:
        """Create a new playlist"""
        playlist = Playlist(name)
        playlist.description = description
        self.playlists.append(playlist)
        self.save_playlists()
        return playlist
    
    def delete_playlist(self, index: int):
        """Delete a playlist"""
        if 0 <= index < len(self.playlists):
            # Don't delete if it's the last playlist
            if len(self.playlists) > 1:
                self.playlists.pop(index)
                # Adjust current playlist index
                if self.current_playlist_index >= index:
                    self.current_playlist_index = max(0, self.current_playlist_index - 1)
                self.save_playlists()
    
    def rename_playlist(self, index: int, new_name: str):
        """Rename a playlist"""
        if 0 <= index < len(self.playlists):
            self.playlists[index].name = new_name
            self.playlists[index].modified_date = time.time()
            self.save_playlists()
    
    def add_tracks_to_playlist(self, playlist_index: int, file_paths: List[str]):
        """Add tracks to a specific playlist"""
        if 0 <= playlist_index < len(self.playlists):
            playlist = self.playlists[playlist_index]
            for path in file_paths:
                if path.lower().endswith('.mp3'):
                    track = TrackInfo(path)
                    playlist.add_track(track)
            self.save_playlists()
    
    def remove_track_from_playlist(self, playlist_index: int, track_index: int):
        """Remove a track from a specific playlist"""
        if 0 <= playlist_index < len(self.playlists):
            playlist = self.playlists[playlist_index]
            playlist.remove_track(track_index)
            # Adjust current track index if needed
            if playlist_index == self.current_playlist_index and self.current_track_index >= track_index:
                self.current_track_index = max(0, self.current_track_index - 1)
            self.save_playlists()
    
    def set_current_playlist(self, index: int):
        """Set the current active playlist"""
        if 0 <= index < len(self.playlists):
            self.current_playlist_index = index
            self.current_track_index = -1
            # Reset shuffle state when changing playlists
            self.shuffle_mode = False
            self.original_order = []
    
    def load_playlists(self):
        """Load all playlists from disk"""
        try:
            # Load playlist metadata
            metadata_file = os.path.join(self.playlists_dir, "metadata.json")
            if os.path.exists(metadata_file):
                with open(metadata_file, 'r') as f:
                    metadata = json.load(f)
            else:
                metadata = {'playlists': []}
            
            # Create a lookup dictionary for all tracks
            track_lookup = {}
            
            # Load all playlists
            for playlist_data in metadata.get('playlists', []):
                playlist_file = os.path.join(self.playlists_dir, f"{playlist_data['name']}.json")
                if os.path.exists(playlist_file):
                    try:
                        with open(playlist_file, 'r') as f:
                            playlist_dict = json.load(f)
                        
                        # Build track lookup for this playlist
                        for file_path in playlist_dict.get('tracks', []):
                            if file_path not in track_lookup and os.path.exists(file_path):
                                track_lookup[file_path] = TrackInfo(file_path)
                        
                        playlist = Playlist.from_dict(playlist_dict, track_lookup)
                        self.playlists.append(playlist)
                    except Exception as e:
                        print(f"Error loading playlist {playlist_data['name']}: {e}")
        except Exception as e:
            print(f"Error loading playlists: {e}")
    
    def save_playlists(self):
        """Save all playlists to disk"""
        try:
            # Save each playlist individually
            for playlist in self.playlists:
                playlist_file = os.path.join(self.playlists_dir, f"{playlist.name}.json")
                with open(playlist_file, 'w') as f:
                    json.dump(playlist.to_dict(), f, indent=2)
            
            # Save metadata
            metadata = {
                'playlists': [{'name': playlist.name} for playlist in self.playlists]
            }
            metadata_file = os.path.join(self.playlists_dir, "metadata.json")
            with open(metadata_file, 'w') as f:
                json.dump(metadata, f, indent=2)
        except Exception as e:
            print(f"Error saving playlists: {e}")
    
    def next_track(self) -> Optional[TrackInfo]:
        """Get next track from current playlist"""
        current_playlist = self.get_current_playlist()
        if not current_playlist or not current_playlist.tracks:
            return None
            
        if self.repeat_mode == "one":
            # Repeat current track
            return self.get_current_track()
        elif self.repeat_mode == True:
            # Repeat all - loop back to beginning
            self.current_track_index = (self.current_track_index + 1) % len(current_playlist.tracks)
        else:
            # No repeat - stop at end
            if self.current_track_index >= len(current_playlist.tracks) - 1:
                return None
            self.current_track_index += 1
            
        return self.get_current_track()
    
    def previous_track(self) -> Optional[TrackInfo]:
        """Get previous track from current playlist"""
        current_playlist = self.get_current_playlist()
        if not current_playlist or not current_playlist.tracks:
            return None
            
        if self.repeat_mode == "one":
            # Repeat current track
            return self.get_current_track()
        elif self.repeat_mode == True:
            # Repeat all - loop back to end
            self.current_track_index = (self.current_track_index - 1) % len(current_playlist.tracks)
        else:
            # No repeat - stop at beginning
            if self.current_track_index <= 0:
                return None
            self.current_track_index -= 1
            
        return self.get_current_track()
    
    def toggle_shuffle(self):
        """Toggle shuffle mode for current playlist"""
        current_playlist = self.get_current_playlist()
        if not current_playlist:
            return
            
        if self.shuffle_mode:
            # Turn off shuffle - restore original order
            if self.original_order:
                current_playlist.tracks = self.original_order.copy()
            self.shuffle_mode = False
        else:
            # Turn on shuffle - save current order and shuffle
            if not self.original_order:
                self.original_order = current_playlist.tracks.copy()
            shuffled_tracks = current_playlist.tracks.copy()
            random.shuffle(shuffled_tracks)
            current_playlist.tracks = shuffled_tracks
            self.shuffle_mode = True
    
    def toggle_repeat(self):
        """Toggle repeat mode: no repeat -> repeat all -> repeat one -> no repeat"""
        if self.repeat_mode == False:
            self.repeat_mode = True  # Repeat all
        elif self.repeat_mode == True:
            self.repeat_mode = "one"  # Repeat one
        else:
            self.repeat_mode = False  # No repeat
    
    def scan_muzix_folder(self):
        """Scan the muzix folder for music files and add them to the All Music playlist"""
        muzix_path = "muzix"
        if os.path.exists(muzix_path) and os.path.isdir(muzix_path):
            # Find the All Music playlist
            all_music_playlist = None
            for playlist in self.playlists:
                if playlist.name == "All Music":
                    all_music_playlist = playlist
                    break
            
            if all_music_playlist:
                # Scan for MP3 files
                music_files = []
                for root, dirs, files in os.walk(muzix_path):
                    for file in files:
                        if file.lower().endswith('.mp3'):
                            file_path = os.path.join(root, file)
                            music_files.append(file_path)
                
                # Add music files to the playlist if they're not already there
                existing_paths = {track.file_path for track in all_music_playlist.tracks}
                new_files_added = 0
                
                for file_path in music_files:
                    if file_path not in existing_paths:
                        try:
                            track = TrackInfo(file_path)
                            all_music_playlist.add_track(track)
                            new_files_added += 1
                        except Exception as e:
                            print(f"Error loading track {file_path}: {e}")
                
                if new_files_added > 0:
                    print(f"🎵 Added {new_files_added} new music files from muzix folder")
                    self.save_playlists()
    


class TrackListWidget(QListWidget):
    """Custom list widget for displaying tracks with modern styling"""
    
    track_selected = pyqtSignal(int)
    
    def __init__(self):
        super().__init__()
        self.setup_ui()
    
    def setup_ui(self):
        """Setup the UI with modern styling"""
        self.setAlternatingRowColors(False)
        self.setSelectionMode(QListWidget.SelectionMode.SingleSelection)
        self.itemClicked.connect(self._on_item_clicked)
        
        # Modern styling
        self.setStyleSheet("""
            QListWidget {
                background-color: #000000;
                border: none;
                outline: none;
                font-size: 14px;
                color: #e0e0e0;
                padding: 8px;
                margin: 0px;
            }
            QListWidget::item {
                padding: 0px;
                border: none;
                background-color: transparent;
                margin: 0px;
            }
            QListWidget::item:selected {
                background-color: transparent;
                color: #ffffff;
            }
            QListWidget::item:hover {
                background-color: transparent;
            }
            QScrollBar:vertical {
                background-color: #1a1a1a;
                width: 8px;
                border-radius: 4px;
            }
            QScrollBar::handle:vertical {
                background-color: #333333;
                border-radius: 4px;
                min-height: 20px;
            }
            QScrollBar::handle:vertical:hover {
                background-color: #444444;
            }
            QScrollBar::add-line:vertical, QScrollBar::sub-line:vertical {
                height: 0px;
            }
        """)
    
    def _on_item_clicked(self, item):
        """Handle item click"""
        index = self.row(item)
        self.track_selected.emit(index)

class TrackItemWidget(QWidget):
    """Modern widget for displaying track information"""
    
    def __init__(self, track: TrackInfo, is_playing: bool = False):
        super().__init__()
        self.track = track
        self.is_playing = is_playing
        self.setup_ui()
    
    def setup_ui(self):
        """Setup the UI with modern design"""
        # Main container with modern styling
        self.setFixedHeight(120)
        self.setStyleSheet("""
            QWidget {
                background-color: #0a0a0a;
                border-radius: 16px;
                border: 2px solid #333333;
                margin: 4px 8px;
            }
            QWidget:hover {
                background-color: #0a0a0a;
                border: 2px solid #555555;
            }
        """)
        
        # Main layout
        layout = QHBoxLayout(self)
        layout.setContentsMargins(16, 16, 16, 16)
        layout.setSpacing(16)
        
        # Album art with modern rounded design
        if hasattr(self.track, 'album_art') and self.track.album_art:
            album_art_label = QLabel()
            album_art_label.setFixedSize(88, 88)
            scaled_pixmap = self.track.album_art.scaled(88, 88, Qt.AspectRatioMode.KeepAspectRatio, Qt.TransformationMode.SmoothTransformation)
            
            # Create rounded pixmap with modern corners
            rounded_pixmap = self.create_rounded_pixmap(scaled_pixmap, 12)
            album_art_label.setPixmap(rounded_pixmap)
            album_art_label.setStyleSheet("background-color: transparent; border: none; padding: 0px; margin: 0px;")
            layout.addWidget(album_art_label)
        else:
            placeholder = QLabel("🎵")
            placeholder.setFixedSize(88, 88)
            placeholder.setStyleSheet("""
                color: #666666; 
                font-size: 36px; 
                border-radius: 12px; 
                background-color: #1a1a1a;
                border: none;
            """)
            placeholder.setAlignment(Qt.AlignmentFlag.AlignCenter)
            layout.addWidget(placeholder)
        
        # Track info container with modern typography
        info_container = QWidget()
        info_container.setStyleSheet("background-color: transparent; border: none;")
        info_layout = QVBoxLayout(info_container)
        info_layout.setContentsMargins(0, 0, 0, 0)
        info_layout.setSpacing(8)
        
        # Title with modern styling
        title_label = QLabel(self.track.title)
        title_label.setStyleSheet("""
            color: #ffffff; 
            font-weight: 600; 
            font-size: 16px;
            background-color: transparent;
            border: none;
            padding: 0px;
            margin: 0px;
        """)
        title_label.setWordWrap(True)
        title_label.setMinimumHeight(22)
        title_label.setMaximumHeight(44)
        
        # Artist with modern styling
        artist_label = QLabel(self.track.artist)
        artist_label.setStyleSheet("""
            color: #888888; 
            font-size: 14px;
            background-color: transparent;
            border: none;
            padding: 0px;
            margin: 0px;
        """)
        artist_label.setWordWrap(True)
        artist_label.setMinimumHeight(18)
        artist_label.setMaximumHeight(36)
        
        info_layout.addWidget(title_label)
        info_layout.addWidget(artist_label)
        info_layout.addStretch()
        
        layout.addWidget(info_container, 1)
        
        # Duration container
        duration_container = QWidget()
        duration_container.setFixedWidth(60)
        duration_container.setStyleSheet("background-color: transparent; border: none;")
        duration_layout = QVBoxLayout(duration_container)
        duration_layout.setContentsMargins(0, 0, 0, 0)
        
        duration_label = QLabel(self.track.format_duration())
        duration_label.setStyleSheet("""
            color: #666666; 
            font-size: 14px; 
            font-weight: 500;
            background-color: transparent;
            border: none;
            padding: 0px;
            margin: 0px;
        """)
        duration_label.setAlignment(Qt.AlignmentFlag.AlignRight | Qt.AlignmentFlag.AlignVCenter)
        duration_label.setMinimumHeight(20)
        
        duration_layout.addWidget(duration_label)
        duration_layout.addStretch()
        
        layout.addWidget(duration_container)
    
    def create_rounded_pixmap(self, pixmap, radius):
        """Create a pixmap with rounded corners"""
        from PyQt6.QtGui import QPainter, QPainterPath, QBrush, QColor
        from PyQt6.QtCore import Qt
        
        # Create a new pixmap with the same size
        rounded_pixmap = QPixmap(pixmap.size())
        rounded_pixmap.fill(Qt.GlobalColor.transparent)
        
        # Create painter and path
        painter = QPainter(rounded_pixmap)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)
        
        # Create rounded rectangle path
        path = QPainterPath()
        path.addRoundedRect(0, 0, pixmap.width(), pixmap.height(), radius, radius)
        
        # Set the path as clipping region
        painter.setClipPath(path)
        
        # Draw the original pixmap
        painter.drawPixmap(0, 0, pixmap)
        painter.end()
        
        return rounded_pixmap

class ControlPanel(QWidget):
    """Modern music control panel with improved design"""
    
    play_clicked = pyqtSignal()
    pause_clicked = pyqtSignal()
    next_clicked = pyqtSignal()
    previous_clicked = pyqtSignal()
    shuffle_clicked = pyqtSignal()
    repeat_clicked = pyqtSignal()
    volume_changed = pyqtSignal(float)
    position_changed = pyqtSignal(float)
    
    def __init__(self):
        super().__init__()
        self.setup_ui()
    
    def setup_ui(self):
        """Setup the UI with modern controls"""
        self.setFixedHeight(120)
        layout = QVBoxLayout(self)
        layout.setContentsMargins(20, 10, 20, 20)
        layout.setSpacing(10)
        
        # Modern progress bar
        self.progress_bar = QSlider(Qt.Orientation.Horizontal)
        self.progress_bar.setStyleSheet("""
            QSlider::groove:horizontal {
                border: none;
                height: 6px;
                background: #333333;
                border-radius: 3px;
            }
            QSlider::handle:horizontal {
                background: #ffffff;
                border: none;
                width: 16px;
                height: 16px;
                border-radius: 8px;
                margin: -5px 0;
            }
            QSlider::handle:horizontal:hover {
                background: #f0f0f0;
            }
            QSlider::sub-page:horizontal {
                background: #ffffff;
                border-radius: 3px;
            }
        """)
        self.progress_bar.setTracking(True)
        self.progress_bar.sliderPressed.connect(self._on_slider_pressed)
        self.progress_bar.sliderReleased.connect(self._on_slider_released)
        self.progress_bar.sliderMoved.connect(self._on_slider_moved)
        self._slider_pressed = False
        layout.addWidget(self.progress_bar)
        
        # Time labels with modern styling
        time_layout = QHBoxLayout()
        self.current_time_label = QLabel("0:00")
        self.current_time_label.setStyleSheet("color: #cccccc; font-size: 12px; font-weight: 500;")
        self.total_time_label = QLabel("0:00")
        self.total_time_label.setStyleSheet("color: #cccccc; font-size: 12px; font-weight: 500;")
        self.total_time_label.setAlignment(Qt.AlignmentFlag.AlignRight)
        
        time_layout.addWidget(self.current_time_label)
        time_layout.addStretch()
        time_layout.addWidget(self.total_time_label)
        layout.addLayout(time_layout)
        
        # Modern control buttons
        controls_layout = QHBoxLayout()
        controls_layout.setSpacing(20)
        
        # Previous button with modern icon
        self.prev_button = QPushButton("⬳")
        self.prev_button.setStyleSheet("""
            QPushButton {
                background-color: transparent;
                border: none;
                color: #cccccc;
                font-size: 20px;
                border-radius: 20px;
                font-weight: bold;
            }
            QPushButton:hover {
                background-color: #333333;
                color: #ffffff;
            }
        """)
        self.prev_button.setFixedSize(40, 40)
        self.prev_button.clicked.connect(self.previous_clicked.emit)
        
        # Play/Pause button with modern design
        self.play_button = QPushButton("▶")
        self.play_button.setStyleSheet("""
            QPushButton {
                background-color: #ffffff;
                border: none;
                color: #000000;
                font-size: 24px;
                border-radius: 25px;
                font-weight: bold;
            }
            QPushButton:hover {
                background-color: #f0f0f0;
            }
        """)
        self.play_button.setFixedSize(50, 50)
        self.play_button.clicked.connect(self.play_clicked.emit)
        
        # Next button with modern icon
        self.next_button = QPushButton("⟿")
        self.next_button.setStyleSheet("""
            QPushButton {
                background-color: transparent;
                border: none;
                color: #cccccc;
                font-size: 20px;
                border-radius: 20px;
                font-weight: bold;
            }
            QPushButton:hover {
                background-color: #333333;
                color: #ffffff;
            }
        """)
        self.next_button.setFixedSize(40, 40)
        self.next_button.clicked.connect(self.next_clicked.emit)
        
        controls_layout.addStretch()
        controls_layout.addWidget(self.prev_button)
        controls_layout.addWidget(self.play_button)
        controls_layout.addWidget(self.next_button)
        controls_layout.addStretch()
        
        # Modern shuffle and repeat buttons
        self.shuffle_button = QPushButton("⥄")
        self.shuffle_button.setStyleSheet("""
            QPushButton {
                background-color: transparent;
                border: none;
                color: #cccccc;
                font-size: 16px;
                border-radius: 15px;
            }
            QPushButton:hover {
                background-color: #333333;
                color: #ffffff;
            }
        """)
        self.shuffle_button.setFixedSize(30, 30)
        self.shuffle_button.clicked.connect(self.shuffle_clicked.emit)
        
        self.repeat_button = QPushButton("⥁")
        self.repeat_button.setStyleSheet("""
            QPushButton {
                background-color: transparent;
                border: none;
                color: #cccccc;
                font-size: 16px;
                border-radius: 15px;
            }
            QPushButton:hover {
                background-color: #333333;
                color: #ffffff;
            }
        """)
        self.repeat_button.setFixedSize(30, 30)
        self.repeat_button.clicked.connect(self.repeat_clicked.emit)
        
        controls_layout.addWidget(self.shuffle_button)
        controls_layout.addWidget(self.repeat_button)
        
        # Modern volume control
        volume_layout = QHBoxLayout()
        volume_layout.setSpacing(10)
        
        volume_icon = QLabel("🕬")
        volume_icon.setStyleSheet("color: #cccccc; font-size: 16px;")
        
        self.volume_slider = QSlider(Qt.Orientation.Horizontal)
        self.volume_slider.setRange(0, 100)
        self.volume_slider.setValue(70)
        self.volume_slider.setFixedWidth(100)
        self.volume_slider.setStyleSheet("""
            QSlider::groove:horizontal {
                border: none;
                height: 4px;
                background: #333333;
                border-radius: 2px;
            }
            QSlider::handle:horizontal {
                background: #cccccc;
                border: none;
                width: 12px;
                height: 12px;
                border-radius: 6px;
                margin: -4px 0;
            }
            QSlider::sub-page:horizontal {
                background: #cccccc;
                border-radius: 2px;
            }
        """)
        self.volume_slider.valueChanged.connect(
            lambda v: self.volume_changed.emit(v / 100.0)
        )
        
        volume_layout.addStretch()
        volume_layout.addWidget(volume_icon)
        volume_layout.addWidget(self.volume_slider)
        
        layout.addLayout(controls_layout)
        layout.addLayout(volume_layout)
    
    def set_playing_state(self, is_playing: bool):
        """Set play/pause button state with modern icons"""
        if is_playing:
            self.play_button.setText("⏸")
        else:
            self.play_button.setText("▶")
    
    def set_shuffle_state(self, is_shuffled: bool):
        """Set shuffle button state with modern styling"""
        if is_shuffled:
            self.shuffle_button.setText("⥄")
            self.shuffle_button.setStyleSheet("""
                QPushButton {
                    background-color: #333333;
                    border: none;
                    color: #ffffff;
                    font-size: 16px;
                    border-radius: 15px;
                }
                QPushButton:hover {
                    background-color: #444444;
                    color: #ffffff;
                }
            """)
        else:
            self.shuffle_button.setText("⥄")
            self.shuffle_button.setStyleSheet("""
                QPushButton {
                    background-color: transparent;
                    border: none;
                    color: #cccccc;
                    font-size: 16px;
                    border-radius: 15px;
                }
                QPushButton:hover {
                    background-color: #333333;
                    color: #ffffff;
                }
            """)
    
    def set_repeat_state(self, repeat_mode):
        """Set repeat button state with modern styling"""
        if repeat_mode == True:
            # Repeat all
            self.repeat_button.setText("⥁")
            self.repeat_button.setStyleSheet("""
                QPushButton {
                    background-color: #333333;
                    border: none;
                    color: #ffffff;
                    font-size: 16px;
                    border-radius: 15px;
                }
                QPushButton:hover {
                    background-color: #444444;
                    color: #ffffff;
                }
            """)
        elif repeat_mode == "one":
            # Repeat one
            self.repeat_button.setText("⥁")
            self.repeat_button.setStyleSheet("""
                QPushButton {
                    background-color: #333333;
                    border: none;
                    color: #ffffff;
                    font-size: 16px;
                    border-radius: 15px;
                }
                QPushButton:hover {
                    background-color: #444444;
                    color: #ffffff;
                }
            """)
        else:
            # No repeat
            self.repeat_button.setText("⥁")
            self.repeat_button.setStyleSheet("""
                QPushButton {
                    background-color: transparent;
                    border: none;
                    color: #cccccc;
                    font-size: 16px;
                    border-radius: 15px;
                }
                QPushButton:hover {
                    background-color: #333333;
                    color: #ffffff;
                }
            """)
    
    def update_progress(self, current: float, total: float):
        """Update progress bar with modern styling"""
        if total > 0 and not self._slider_pressed:
            # Only update range if it changed
            if self.progress_bar.maximum() != int(total):
                self.progress_bar.setRange(0, int(total))
            
            # Only update value if not being dragged
            self.progress_bar.setValue(int(current))
            
            # Update time labels
            current_min = int(current // 60)
            current_sec = int(current % 60)
            total_min = int(total // 60)
            total_sec = int(total % 60)
            
            self.current_time_label.setText(f"{current_min}:{current_sec:02d}")
            self.total_time_label.setText(f"{total_min}:{total_sec:02d}")
    
    def _on_slider_pressed(self):
        """Handle slider press event"""
        self._slider_pressed = True
    
    def _on_slider_released(self):
        """Handle slider release event"""
        self._slider_pressed = False
        position = self.progress_bar.value()
        self.position_changed.emit(position)
    
    def _on_slider_moved(self, position):
        """Handle slider move event"""
        if self._slider_pressed:
            # Update time label while dragging
            current_min = int(position // 60)
            current_sec = int(position % 60)
            self.current_time_label.setText(f"{current_min}:{current_sec:02d}")

class NowPlayingWidget(QWidget):
    """Modern widget showing currently playing track info"""
    
    def __init__(self):
        super().__init__()
        self.setup_ui()
    
    def setup_ui(self):
        """Setup the UI with modern design"""
        self.setFixedHeight(100)
        self.setStyleSheet("""
            QWidget {
                background-color: #1a1a1a;
                border-radius: 12px;
                border: none;
                margin: 8px;
            }
        """)
        layout = QHBoxLayout(self)
        layout.setContentsMargins(16, 12, 16, 12)
        layout.setSpacing(12)
        
        # Modern album art placeholder
        self.album_art = QLabel()
        self.album_art.setFixedSize(76, 76)
        self.album_art.setStyleSheet("""
            QLabel {
                background-color: #2a2a2a;
                border-radius: 10px;
                color: #666666;
                font-size: 32px;
                font-weight: bold;
                border: none;
            }
        """)
        self.album_art.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.album_art.setText("🎵")
        layout.addWidget(self.album_art)
        
        # Track info container with modern typography
        info_container = QWidget()
        info_container.setStyleSheet("background-color: transparent; border: none;")
        info_layout = QVBoxLayout(info_container)
        info_layout.setContentsMargins(0, 0, 0, 0)
        info_layout.setSpacing(6)
        
        self.title_label = QLabel("No track playing")
        self.title_label.setStyleSheet("""
            color: #ffffff; 
            font-weight: 600; 
            font-size: 16px;
            background-color: transparent;
            border: none;
            padding: 0px;
            margin: 0px;
        """)
        self.title_label.setWordWrap(True)
        self.title_label.setMinimumHeight(22)
        self.title_label.setMaximumHeight(44)
        
        self.artist_label = QLabel("")
        self.artist_label.setStyleSheet("""
            color: #888888; 
            font-size: 14px;
            background-color: transparent;
            border: none;
            padding: 0px;
            margin: 0px;
        """)
        self.artist_label.setWordWrap(True)
        self.artist_label.setMinimumHeight(18)
        self.artist_label.setMaximumHeight(36)
        
        info_layout.addWidget(self.title_label)
        info_layout.addWidget(self.artist_label)
        info_layout.addStretch()
        layout.addWidget(info_container, 1)
    
    def update_track(self, track: TrackInfo):
        """Update displayed track info with modern styling"""
        if track:
            self.title_label.setText(track.title)
            self.artist_label.setText(track.artist)
            # Set album art
            if hasattr(track, 'album_art') and track.album_art:
                scaled_pixmap = track.album_art.scaled(76, 76, Qt.AspectRatioMode.KeepAspectRatio, Qt.TransformationMode.SmoothTransformation)
                # Create rounded pixmap with modern corners
                rounded_pixmap = self.create_rounded_pixmap(scaled_pixmap, 10)
                self.album_art.setPixmap(rounded_pixmap)
            else:
                self.album_art.setText("🎵")
        else:
            self.title_label.setText("No track playing")
            self.artist_label.setText("")
            self.album_art.setText("🎵")
    
    def create_rounded_pixmap(self, pixmap, radius):
        """Create a pixmap with rounded corners"""
        from PyQt6.QtGui import QPainter, QPainterPath, QBrush, QColor
        from PyQt6.QtCore import Qt
        
        # Create a new pixmap with the same size
        rounded_pixmap = QPixmap(pixmap.size())
        rounded_pixmap.fill(Qt.GlobalColor.transparent)
        
        # Create painter and path
        painter = QPainter(rounded_pixmap)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)
        
        # Create rounded rectangle path
        path = QPainterPath()
        path.addRoundedRect(0, 0, pixmap.width(), pixmap.height(), radius, radius)
        
        # Set the path as clipping region
        painter.setClipPath(path)
        
        # Draw the original pixmap
        painter.drawPixmap(0, 0, pixmap)
        painter.end()
        
        return rounded_pixmap

class PlaylistDialog(QDialog):
    """Dialog for creating and editing playlists"""
    
    def __init__(self, parent=None, playlist_name="", playlist_description=""):
        super().__init__(parent)
        self.playlist_name = playlist_name
        self.playlist_description = playlist_description
        self.setup_ui()
    
    def setup_ui(self):
        """Setup the dialog UI"""
        self.setWindowTitle("Create Playlist" if not self.playlist_name else "Edit Playlist")
        self.setFixedSize(400, 300)
        self.setStyleSheet("""
            QDialog {
                background-color: #1a1a1a;
                color: #ffffff;
            }
            QLabel {
                color: #ffffff;
                font-size: 14px;
                font-weight: 500;
            }
            QLineEdit, QTextEdit {
                background-color: #333333;
                border: 1px solid #555555;
                border-radius: 6px;
                color: #ffffff;
                padding: 8px;
                font-size: 14px;
            }
            QLineEdit:focus, QTextEdit:focus {
                border: 1px solid #ffffff;
            }
            QPushButton {
                background-color: #ffffff;
                color: #000000;
                border: none;
                border-radius: 6px;
                padding: 10px 20px;
                font-size: 14px;
                font-weight: 600;
            }
            QPushButton:hover {
                background-color: #f0f0f0;
            }
            QPushButton#cancel {
                background-color: #333333;
                color: #ffffff;
            }
            QPushButton#cancel:hover {
                background-color: #444444;
            }
        """)
        
        layout = QVBoxLayout(self)
        layout.setSpacing(16)
        layout.setContentsMargins(20, 20, 20, 20)
        
        # Title
        title_label = QLabel("Playlist Name:")
        layout.addWidget(title_label)
        
        # Name input
        self.name_edit = QLineEdit(self.playlist_name)
        self.name_edit.setPlaceholderText("Enter playlist name...")
        layout.addWidget(self.name_edit)
        
        # Description label
        desc_label = QLabel("Description (optional):")
        layout.addWidget(desc_label)
        
        # Description input
        self.desc_edit = QTextEditWidget()
        self.desc_edit.setPlainText(self.playlist_description)
        self.desc_edit.setMaximumHeight(100)
        self.desc_edit.setPlaceholderText("Enter playlist description...")
        layout.addWidget(self.desc_edit)
        
        layout.addStretch()
        
        # Buttons
        button_layout = QHBoxLayout()
        button_layout.addStretch()
        
        cancel_button = QPushButton("Cancel")
        cancel_button.setObjectName("cancel")
        cancel_button.clicked.connect(self.reject)
        button_layout.addWidget(cancel_button)
        
        save_button = QPushButton("Save")
        save_button.clicked.connect(self.accept)
        button_layout.addWidget(save_button)
        
        layout.addLayout(button_layout)
    
    def get_playlist_data(self):
        """Get the playlist name and description"""
        return {
            'name': self.name_edit.text().strip(),
            'description': self.desc_edit.toPlainText().strip()
        }

class DiscordRichPresence:
    """Handles Discord Rich Presence integration"""
    
    def __init__(self):
        self.rpc = None
        self.is_connected = False
        self.client_id = "1234567890123456789"  # You'll need to replace this with your Discord app ID
        self.start_time = None
        self.current_track = None
        
    def connect(self):
        """Connect to Discord RPC"""
        try:
            import discord_rpc
            self.rpc = discord_rpc.DiscordRPC(self.client_id)
            self.rpc.connect()
            self.is_connected = True
            print("🎵 Connected to Discord Rich Presence")
            
            # Try alternative connection method for web compatibility
            if not self.is_connected:
                try:
                    # Alternative connection approach
                    self.rpc = discord_rpc.DiscordRPC(self.client_id)
                    self.rpc.connect()
                    self.is_connected = True
                    print("🎵 Connected to Discord Rich Presence (alternative method)")
                except Exception as e2:
                    print(f"⚠️  Alternative connection also failed: {e2}")
                    self.is_connected = False
                    
        except ImportError:
            print("⚠️  discord-rpc library not installed. Discord integration disabled.")
            self.is_connected = False
        except Exception as e:
            print(f"⚠️  Could not connect to Discord: {e}")
            self.is_connected = False
    
    def disconnect(self):
        """Disconnect from Discord RPC"""
        if self.rpc and self.is_connected:
            try:
                self.rpc.disconnect()
                self.is_connected = False
                print("🎵 Disconnected from Discord Rich Presence")
            except Exception as e:
                print(f"⚠️  Error disconnecting from Discord: {e}")
    
    def update_presence(self, track_info=None, is_playing=False, position=0, duration=0):
        """Update Discord Rich Presence with current track info"""
        if not self.is_connected or not self.rpc:
            return
        
        try:
            if track_info and is_playing:
                # Start time for progress tracking
                if not self.start_time:
                    self.start_time = int(time.time()) - int(position)
                
                # Create presence data
                presence = {
                    "details": track_info.title,
                    "state": f"by {track_info.artist}",
                    "large_image_key": "music_note",  # Default image key
                    "large_image_text": f"{track_info.title} - {track_info.artist}",
                    "small_image_key": "play" if is_playing else "pause",
                    "small_image_text": "Playing" if is_playing else "Paused",
                    "start_timestamp": self.start_time,
                    "end_timestamp": self.start_time + int(duration) if duration > 0 else None,
                    "buttons": [
                        {
                            "label": "Open Slopify",
                            "url": "https://github.com/yourusername/slopify"  # Replace with your repo URL
                        }
                    ]
                }
                
                # Try to set album art as large image if available
                if hasattr(track_info, 'album_art') and track_info.album_art:
                    # For now, we'll use a default image key
                    # In a full implementation, you'd upload the album art to Discord
                    presence["large_image_key"] = "album_art"
                
                self.rpc.update_presence(**presence)
                self.current_track = track_info
                
            elif not is_playing and self.current_track:
                # Show paused state
                presence = {
                    "details": self.current_track.title,
                    "state": f"by {self.current_track.artist} (Paused)",
                    "large_image_key": "music_note",
                    "large_image_text": f"{self.current_track.title} - {self.current_track.artist}",
                    "small_image_key": "pause",
                    "small_image_text": "Paused",
                    "start_timestamp": self.start_time,
                    "buttons": [
                        {
                            "label": "Open Slopify",
                            "url": "https://github.com/yourusername/slopify"
                        }
                    ]
                }
                self.rpc.update_presence(**presence)
                
            else:
                # Clear presence when no track is playing
                self.rpc.clear_presence()
                self.start_time = None
                self.current_track = None
                
        except Exception as e:
            print(f"⚠️  Error updating Discord presence: {e}")
    
    def clear_presence(self):
        """Clear Discord Rich Presence"""
        if self.is_connected and self.rpc:
            try:
                self.rpc.clear_presence()
                self.start_time = None
                self.current_track = None
            except Exception as e:
                print(f"⚠️  Error clearing Discord presence: {e}")

class PlaylistListWidget(QListWidgetBase):
    """Widget for displaying and managing playlists"""
    
    playlist_selected = pyqtSignal(int)
    playlist_renamed = pyqtSignal(int, str)
    playlist_deleted = pyqtSignal(int)
    
    def __init__(self):
        super().__init__()
        self.setup_ui()
    
    def setup_ui(self):
        """Setup the UI with modern styling"""
        self.setAlternatingRowColors(False)
        self.setSelectionMode(QListWidgetBase.SelectionMode.SingleSelection)
        self.itemClicked.connect(self._on_item_clicked)
        self.setContextMenuPolicy(Qt.ContextMenuPolicy.CustomContextMenu)
        self.customContextMenuRequested.connect(self._show_context_menu)
        
        # Modern styling
        self.setStyleSheet("""
            QListWidget {
                background-color: #000000;
                border: none;
                outline: none;
                font-size: 14px;
                color: #e0e0e0;
                padding: 8px;
                margin: 0px;
            }
            QListWidget::item {
                padding: 8px 12px;
                border: none;
                background-color: transparent;
                margin: 2px 0px;
                border-radius: 6px;
            }
            QListWidget::item:selected {
                background-color: #333333;
                color: #ffffff;
            }
            QListWidget::item:hover {
                background-color: #1a1a1a;
            }
            QScrollBar:vertical {
                background-color: #1a1a1a;
                width: 8px;
                border-radius: 4px;
            }
            QScrollBar::handle:vertical {
                background-color: #333333;
                border-radius: 4px;
                min-height: 20px;
            }
            QScrollBar::handle:vertical:hover {
                background-color: #444444;
            }
            QScrollBar::add-line:vertical, QScrollBar::sub-line:vertical {
                height: 0px;
            }
        """)
    
    def _on_item_clicked(self, item):
        """Handle item click"""
        index = self.row(item)
        self.playlist_selected.emit(index)
    
    def _show_context_menu(self, position):
        """Show context menu for playlist management"""
        item = self.itemAt(position)
        if item:
            index = self.row(item)
            menu = QMenu(self)
            menu.setStyleSheet("""
                QMenu {
                    background-color: #1a1a1a;
                    border: 1px solid #333333;
                    color: #ffffff;
                    padding: 4px;
                }
                QMenu::item {
                    padding: 8px 16px;
                    border-radius: 4px;
                }
                QMenu::item:selected {
                    background-color: #333333;
                }
            """)
            
            rename_action = QAction("✏️ Rename", self)
            rename_action.triggered.connect(lambda: self._rename_playlist(index))
            menu.addAction(rename_action)
            
            delete_action = QAction("🗑️ Delete", self)
            delete_action.triggered.connect(lambda: self._delete_playlist(index))
            menu.addAction(delete_action)
            
            menu.exec(self.mapToGlobal(position))
    
    def _rename_playlist(self, index):
        """Rename a playlist"""
        current_name = self.item(index).text()
        new_name, ok = QInputDialog.getText(
            self, "Rename Playlist", "Enter new name:", 
            text=current_name
        )
        if ok and new_name.strip():
            self.playlist_renamed.emit(index, new_name.strip())
    
    def _delete_playlist(self, index):
        """Delete a playlist"""
        playlist_name = self.item(index).text()
        reply = QMessageBox.question(
            self, "Delete Playlist", 
            f"Are you sure you want to delete '{playlist_name}'?",
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No
        )
        if reply == QMessageBox.StandardButton.Yes:
            self.playlist_deleted.emit(index)
    
    def update_playlists(self, playlists):
        """Update the playlist list"""
        self.clear()
        for playlist in playlists:
            item = QListWidgetItem(f"🗂 {playlist.name}")
            if playlist.description:
                item.setToolTip(playlist.description)
            self.addItem(item)

class SlopifyPlayer(QMainWindow):
    """Main application window with modern design"""
    
    def __init__(self):
        super().__init__()
        self.player = MusicPlayer()
        self.playlist_manager = PlaylistManager()
        self.discord_rpc = DiscordRichPresence()
        self.update_timer = QTimer()
        self.update_timer.timeout.connect(self.update_progress)
        self.update_timer.start(100)  # Update every 100ms
        
        # Connect to Discord Rich Presence
        self.discord_rpc.connect()
        
        self.setup_ui()
        self.setup_connections()
        self.refresh_playlist_list()
        self.refresh_track_list()
        
        # Set the first playlist as current if available
        if self.playlist_manager.playlists:
            self.playlist_manager.set_current_playlist(0)
            self.playlist_list.setCurrentRow(0)
            current_playlist = self.playlist_manager.get_current_playlist()
            if current_playlist:
                self.header_title.setText(f"🗂 {current_playlist.name}")
        
        # Play a random song when the program starts
        self.play_random_song()
    
    def closeEvent(self, event):
        """Handle application close event"""
        # Disconnect from Discord Rich Presence
        self.discord_rpc.disconnect()
        event.accept()
    
    def setup_ui(self):
        """Setup the main UI with modern design"""
        self.setWindowTitle("Slopify - Modern Music Player")
        self.setMinimumSize(800, 600)
        self.resize(1000, 700)
        
        # Set modern window style
        self.setStyleSheet("""
            QMainWindow {
                background-color: #0a0a0a;
            }
        """)
        
        # Central widget
        central_widget = QWidget()
        self.setCentralWidget(central_widget)
        
        # Main layout
        main_layout = QVBoxLayout(central_widget)
        main_layout.setContentsMargins(0, 0, 0, 0)
        main_layout.setSpacing(0)
        
        # Splitter for sidebar and main content
        splitter = QSplitter(Qt.Orientation.Horizontal)
        
        # Sidebar
        sidebar = self.create_sidebar()
        splitter.addWidget(sidebar)
        
        # Main content area
        content_area = self.create_content_area()
        splitter.addWidget(content_area)
        
        # Set splitter proportions
        splitter.setSizes([250, 750])
        
        main_layout.addWidget(splitter)
        
        # Control panel at bottom
        self.control_panel = ControlPanel()
        main_layout.addWidget(self.control_panel)
    
    def create_sidebar(self) -> QWidget:
        """Create the modern sidebar with playlist management"""
        sidebar = QWidget()
        sidebar.setFixedWidth(250)
        sidebar.setStyleSheet("""
            QWidget {
                background-color: #000000;
                border-right: 1px solid #333333;
            }
        """)
        
        layout = QVBoxLayout(sidebar)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(0)
        
        # Modern logo
        logo_label = QLabel("🎵 Slopify")
        logo_label.setStyleSheet("""
            color: #ffffff;
            font-size: 24px;
            font-weight: bold;
            padding: 20px;
            background-color: #000000;
        """)
        logo_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.addWidget(logo_label)
        
        # Modern navigation buttons
        nav_layout = QVBoxLayout()
        nav_layout.setSpacing(5)
        nav_layout.setContentsMargins(10, 0, 10, 0)
        
        # Add music button with modern styling
        add_button = QPushButton("🗔 Add Music")
        add_button.setStyleSheet("""
            QPushButton {
                background-color: transparent;
                border: none;
                color: #cccccc;
                font-size: 14px;
                font-weight: 500;
                text-align: left;
                padding: 12px 16px;
                border-radius: 6px;
            }
            QPushButton:hover {
                background-color: #1a1a1a;
                color: #ffffff;
            }
        """)
        add_button.clicked.connect(self.add_music)
        nav_layout.addWidget(add_button)
        
        # Scan muzix folder button
        scan_button = QPushButton("🗟 Scan Muzix Folder")
        scan_button.setStyleSheet("""
            QPushButton {
                background-color: transparent;
                border: none;
                color: #cccccc;
                font-size: 14px;
                font-weight: 500;
                text-align: left;
                padding: 12px 16px;
                border-radius: 6px;
            }
            QPushButton:hover {
                background-color: #1a1a1a;
                color: #ffffff;
            }
        """)
        scan_button.clicked.connect(self.scan_muzix_folder_manual)
        nav_layout.addWidget(scan_button)
        
        # Create playlist button
        create_playlist_button = QPushButton("📾 Create Playlist")
        create_playlist_button.setStyleSheet("""
            QPushButton {
                background-color: transparent;
                border: none;
                color: #cccccc;
                font-size: 14px;
                font-weight: 500;
                text-align: left;
                padding: 12px 16px;
                border-radius: 6px;
            }
            QPushButton:hover {
                background-color: #1a1a1a;
                color: #ffffff;
            }
        """)
        create_playlist_button.clicked.connect(self.create_playlist)
        nav_layout.addWidget(create_playlist_button)
        
        # Library button with modern icon
        library_button = QPushButton("🗃 Library")
        library_button.setStyleSheet("""
            QPushButton {
                background-color: transparent;
                border: none;
                color: #cccccc;
                font-size: 14px;
                font-weight: 500;
                text-align: left;
                padding: 12px 16px;
                border-radius: 8px;
            }
            QPushButton:hover {
                background-color: #333333;
                color: #ffffff;
            }
        """)
        library_button.clicked.connect(self.show_library)
        nav_layout.addWidget(library_button)
        
        layout.addLayout(nav_layout)
        
        # Playlists section
        playlists_label = QLabel("🗂 Playlists")
        playlists_label.setStyleSheet("""
            color: #888888;
            font-size: 12px;
            font-weight: 600;
            padding: 16px 16px 8px 16px;
            text-transform: uppercase;
            letter-spacing: 1px;
        """)
        layout.addWidget(playlists_label)
        
        # Playlist list
        self.playlist_list = PlaylistListWidget()
        layout.addWidget(self.playlist_list)
        
        return sidebar
    
    def create_content_area(self) -> QWidget:
        """Create the main content area with modern design"""
        content = QWidget()
        content.setStyleSheet("background-color: #000000;")
        
        layout = QVBoxLayout(content)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(0)
        
        # Modern header
        header = QWidget()
        header.setFixedHeight(100)
        header.setStyleSheet("background-color: #000000; border-bottom: 1px solid #1a1a1a;")
        
        header_layout = QHBoxLayout(header)
        header_layout.setContentsMargins(20, 0, 20, 0)
        
        self.header_title = QLabel("🗃 Library")
        self.header_title.setStyleSheet("color: #ffffff; font-size: 24px; font-weight: bold;")
        header_layout.addWidget(self.header_title)
        header_layout.addStretch()
        
        # Now playing widget
        self.now_playing = NowPlayingWidget()
        header_layout.addWidget(self.now_playing)
        
        layout.addWidget(header)
        
        # Track list
        self.track_list = TrackListWidget()
        layout.addWidget(self.track_list)
        
        return content
    
    def setup_connections(self):
        """Setup signal connections"""
        self.track_list.track_selected.connect(self.play_track)
        self.control_panel.play_clicked.connect(self.toggle_playback)
        self.control_panel.pause_clicked.connect(self.toggle_playback)
        self.control_panel.next_clicked.connect(self.next_track)
        self.control_panel.previous_clicked.connect(self.previous_track)
        self.control_panel.shuffle_clicked.connect(self.toggle_shuffle)
        self.control_panel.repeat_clicked.connect(self.toggle_repeat)
        self.control_panel.volume_changed.connect(self.player.set_volume)
        self.control_panel.position_changed.connect(self.player.set_position)
        
        # Playlist management connections
        self.playlist_list.playlist_selected.connect(self.select_playlist)
        self.playlist_list.playlist_renamed.connect(self.rename_playlist)
        self.playlist_list.playlist_deleted.connect(self.delete_playlist)
    
    def add_music(self):
        """Add music files to current playlist"""
        file_dialog = QFileDialog()
        file_dialog.setFileMode(QFileDialog.FileMode.ExistingFiles)
        file_dialog.setNameFilter("Music Files (*.mp3)")
        
        if file_dialog.exec():
            file_paths = file_dialog.selectedFiles()
            current_playlist = self.playlist_manager.get_current_playlist()
            if current_playlist:
                self.playlist_manager.add_tracks_to_playlist(
                    self.playlist_manager.current_playlist_index, 
                    file_paths
                )
                self.refresh_track_list()
                self.refresh_playlist_list()
    
    def scan_muzix_folder_manual(self):
        """Manually scan the muzix folder for new music files"""
        self.playlist_manager.scan_muzix_folder()
        self.refresh_track_list()
        self.refresh_playlist_list()
        
        # Show a message about the scan
        current_playlist = self.playlist_manager.get_current_playlist()
        if current_playlist and current_playlist.name == "All Music":
            track_count = len(current_playlist.tracks)
            QMessageBox.information(
                self, 
                "Scan Complete", 
                f"Found {track_count} music files in the muzix folder.\n\nAll music has been added to the 'All Music' playlist."
            )
    
    def create_playlist(self):
        """Create a new playlist"""
        dialog = PlaylistDialog(self)
        if dialog.exec() == QDialog.DialogCode.Accepted:
            data = dialog.get_playlist_data()
            if data['name']:
                self.playlist_manager.create_playlist(data['name'], data['description'])
                self.refresh_playlist_list()
                # Select the newly created playlist
                self.playlist_manager.set_current_playlist(len(self.playlist_manager.playlists) - 1)
                self.playlist_list.setCurrentRow(len(self.playlist_manager.playlists) - 1)
                self.refresh_track_list()
    
    def select_playlist(self, index: int):
        """Select a playlist"""
        self.playlist_manager.set_current_playlist(index)
        self.refresh_track_list()
        current_playlist = self.playlist_manager.get_current_playlist()
        if current_playlist:
            self.header_title.setText(f"🗂 {current_playlist.name}")
    
    def rename_playlist(self, index: int, new_name: str):
        """Rename a playlist"""
        self.playlist_manager.rename_playlist(index, new_name)
        self.refresh_playlist_list()
        # Update header if this is the current playlist
        if index == self.playlist_manager.current_playlist_index:
            current_playlist = self.playlist_manager.get_current_playlist()
            if current_playlist:
                self.header_title.setText(f"🗂 {current_playlist.name}")
    
    def delete_playlist(self, index: int):
        """Delete a playlist"""
        self.playlist_manager.delete_playlist(index)
        self.refresh_playlist_list()
        self.refresh_track_list()
        # Update header
        current_playlist = self.playlist_manager.get_current_playlist()
        if current_playlist:
            self.header_title.setText(f"🗂 {current_playlist.name}")
        else:
            self.header_title.setText("🗃 Library")
    
    def show_library(self):
        """Show library view"""
        self.header_title.setText("🗃 Library")
        self.refresh_track_list()
    
    def refresh_playlist_list(self):
        """Refresh the playlist list"""
        self.playlist_list.update_playlists(self.playlist_manager.playlists)
    
    def refresh_track_list(self):
        """Refresh the track list with modern styling"""
        self.track_list.clear()
        
        current_playlist = self.playlist_manager.get_current_playlist()
        if not current_playlist:
            return
        
        for i, track in enumerate(current_playlist.tracks):
            is_playing = (i == self.playlist_manager.current_track_index and self.player.is_playing)
            item_widget = TrackItemWidget(track, is_playing)
            
            # Modern styling for playing vs non-playing tracks
            if is_playing:
                item_widget.setStyleSheet("""
                    QWidget {
                        background-color: #0a0a0a;
                        border-radius: 16px;
                        border: 3px solid #ffffff;
                        margin: 4px 8px;
                    }
                    QWidget:hover {
                        background-color: #0a0a0a;
                        border: 3px solid #ffffff;
                    }
                """)
            else:
                item_widget.setStyleSheet("""
                    QWidget {
                        background-color: #0a0a0a;
                        border-radius: 16px;
                        border: 2px solid #333333;
                        margin: 4px 8px;
                    }
                    QWidget:hover {
                        background-color: #0a0a0a;
                        border: 2px solid #555555;
                    }
                """)
            
            item = QListWidgetItem()
            item.setSizeHint(QSize(0, 128))  # Fixed height for consistent display
            
            self.track_list.addItem(item)
            self.track_list.setItemWidget(item, item_widget)
        
        # Update control panel states
        self.control_panel.set_shuffle_state(self.playlist_manager.shuffle_mode)
        self.control_panel.set_repeat_state(self.playlist_manager.repeat_mode)
    
    def play_track(self, index: int):
        """Play a track at the given index"""
        current_playlist = self.playlist_manager.get_current_playlist()
        if current_playlist and 0 <= index < len(current_playlist.tracks):
            self.playlist_manager.current_track_index = index
            track = current_playlist.tracks[index]
            
            if self.player.load_track(track.file_path):
                self.player.play()
                self.control_panel.set_playing_state(True)
                self.now_playing.update_track(track)
                self.refresh_track_list()
                
                # Update Discord Rich Presence
                self.discord_rpc.update_presence(
                    track_info=track,
                    is_playing=True,
                    position=0,
                    duration=track.duration
                )
    
    def toggle_playback(self):
        """Toggle play/pause"""
        current_track = self.playlist_manager.get_current_track()
        
        if self.player.is_playing:
            self.player.pause()
            self.control_panel.set_playing_state(False)
            # Update Discord presence to show paused state
            if current_track:
                self.discord_rpc.update_presence(
                    track_info=current_track,
                    is_playing=False,
                    position=self.player.get_position(),
                    duration=current_track.duration
                )
        else:
            if self.player.current_track:
                self.player.unpause()
                self.control_panel.set_playing_state(True)
                # Update Discord presence to show playing state
                if current_track:
                    self.discord_rpc.update_presence(
                        track_info=current_track,
                        is_playing=True,
                        position=self.player.get_position(),
                        duration=current_track.duration
                    )
            else:
                # Start playing current track if none is loaded
                if current_track:
                    self.player.play()
                    self.control_panel.set_playing_state(True)
                    # Update Discord presence
                    self.discord_rpc.update_presence(
                        track_info=current_track,
                        is_playing=True,
                        position=0,
                        duration=current_track.duration
                    )
        
        self.refresh_track_list()
    
    def next_track(self):
        """Play next track"""
        track = self.playlist_manager.next_track()
        if track:
            self.play_track(self.playlist_manager.current_track_index)
        else:
            # Clear Discord presence when no more tracks
            self.discord_rpc.clear_presence()
    
    def previous_track(self):
        """Play previous track"""
        track = self.playlist_manager.previous_track()
        if track:
            self.play_track(self.playlist_manager.current_track_index)
        else:
            # Clear Discord presence when no more tracks
            self.discord_rpc.clear_presence()
    
    def toggle_shuffle(self):
        """Toggle shuffle mode"""
        self.playlist_manager.toggle_shuffle()
        self.control_panel.set_shuffle_state(self.playlist_manager.shuffle_mode)
        self.refresh_track_list()
    
    def toggle_repeat(self):
        """Toggle repeat mode"""
        self.playlist_manager.toggle_repeat()
        self.control_panel.set_repeat_state(self.playlist_manager.repeat_mode)
    
    def play_random_song(self):
        """Play a random song from the current playlist"""
        current_playlist = self.playlist_manager.get_current_playlist()
        if current_playlist and current_playlist.tracks:
            # Select a random track index
            random_index = random.randint(0, len(current_playlist.tracks) - 1)
            self.play_track(random_index)
            print(f"🎵 Started playing random song: {current_playlist.tracks[random_index].title}")
    
    def update_progress(self):
        """Update progress bar and time"""
        if self.player.is_playing and self.player.current_track:
            current_track = self.playlist_manager.get_current_track()
            if current_track:
                current_pos = self.player.get_position()
                self.control_panel.update_progress(current_pos, current_track.duration)
                
                # Update Discord presence with current position (every 5 seconds to avoid spam)
                if int(current_pos) % 5 == 0:
                    self.discord_rpc.update_presence(
                        track_info=current_track,
                        is_playing=True,
                        position=current_pos,
                        duration=current_track.duration
                    )
                
                # Auto-advance to next track when current ends
                if current_pos >= current_track.duration - 0.5:
                    self.next_track()

def main():
    """Main application entry point"""
    app = QApplication(sys.argv)
    
    # Set application properties
    app.setApplicationName("Slopify")
    app.setApplicationVersion("2.0.0")
    app.setOrganizationName("Slopify")
    
    # Create and show main window
    window = SlopifyPlayer()
    window.show()
    
    # Start the application
    sys.exit(app.exec())

if __name__ == "__main__":
    main()
