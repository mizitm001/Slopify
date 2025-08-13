#!/usr/bin/env python3
"""
Slopify - A Local Music Player with Spotify-like Interface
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
    QProgressBar, QSplitter, QTextEdit, QGraphicsDropShadowEffect
)
from PyQt6.QtCore import (
    Qt, QTimer, QThread, pyqtSignal, QPropertyAnimation,
    QEasingCurve, QRect, QSize, QPoint
)
from PyQt6.QtGui import (
    QFont, QFontDatabase, QPixmap, QPainter, QColor,
    QPalette, QLinearGradient, QIcon, QBrush
)
import pygame
from mutagen.mp3 import MP3
from mutagen.id3 import ID3
from PIL import Image, ImageDraw, ImageFont
import io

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
        
        # Debug: Print available tags for first few files
        try:
            if self.filename in ["A. G. Cook - Britpop.mp3", "Ayesha Erotica - Expensive.mp3", "Britney Spears - Get Back.mp3"]:
                audio = MP3(self.file_path, ID3=ID3)
                if audio.tags:
                    print(f"Available tags for {self.filename}: {list(audio.tags.keys())}")
        except:
            pass
        
        # Fallback: Generate simple album art
        try:
            # Create a 200x200 image
            img = Image.new('RGB', (200, 200), color='#333333')
            draw = ImageDraw.Draw(img)
            
            # Add a gradient background
            for y in range(200):
                color_value = int(51 + (y / 200) * 51)  # 51 to 102
                draw.rectangle([0, y, 200, y+1], fill=(color_value, color_value, color_value))
            
            # Add text
            try:
                # Try to use a system font
                font_large = ImageFont.truetype("/usr/share/fonts/TTF/DejaVuSans-Bold.ttf", 24)
                font_small = ImageFont.truetype("/usr/share/fonts/TTF/DejaVuSans.ttf", 16)
            except:
                # Fallback to default font
                font_large = ImageFont.load_default()
                font_small = ImageFont.load_default()
            
            # Draw artist name (first letter)
            if self.artist and self.artist != "Unknown Artist":
                artist_initial = self.artist[0].upper()
                # Center the text
                bbox = draw.textbbox((0, 0), artist_initial, font=font_large)
                text_width = bbox[2] - bbox[0]
                text_height = bbox[3] - bbox[1]
                x = (200 - text_width) // 2
                y = (200 - text_height) // 2 - 20
                draw.text((x, y), artist_initial, fill='#ffffff', font=font_large)
            
            # Draw title (first few words)
            if self.title:
                title_words = self.title.split()[:3]  # First 3 words
                title_text = ' '.join(title_words)
                if len(title_text) > 20:
                    title_text = title_text[:17] + "..."
                
                bbox = draw.textbbox((0, 0), title_text, font=font_small)
                text_width = bbox[2] - bbox[0]
                text_height_small = bbox[3] - bbox[1]
                x = (200 - text_width) // 2
                y = (200 - text_height_small) // 2 + 30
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
            # Return a simple colored square
            pixmap = QPixmap(200, 200)
            pixmap.fill(QColor('#333333'))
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

class PlaylistManager:
    """Manages playlists and track collections"""
    
    def __init__(self):
        self.tracks: List[TrackInfo] = []
        self.current_index = -1
        self.playlist_path = "playlist.json"
        self.shuffle_mode = False
        self.repeat_mode = False  # False=no repeat, True=repeat all, "one"=repeat one
        self.original_order = []  # Store original order for shuffle
        self.load_playlist()
    
    def load_playlist(self):
        """Load playlist from file"""
        try:
            if os.path.exists(self.playlist_path):
                with open(self.playlist_path, 'r') as f:
                    data = json.load(f)
                    self.tracks = [TrackInfo(path) for path in data.get('tracks', [])]
        except Exception as e:
            print(f"Error loading playlist: {e}")
    
    def save_playlist(self):
        """Save playlist to file"""
        try:
            data = {
                'tracks': [track.file_path for track in self.tracks]
            }
            with open(self.playlist_path, 'w') as f:
                json.dump(data, f, indent=2)
        except Exception as e:
            print(f"Error saving playlist: {e}")
    
    def add_tracks(self, file_paths: List[str]):
        """Add tracks to playlist"""
        for path in file_paths:
            if path.lower().endswith('.mp3'):
                track = TrackInfo(path)
                self.tracks.append(track)
        self.save_playlist()
    
    def remove_track(self, index: int):
        """Remove track from playlist"""
        if 0 <= index < len(self.tracks):
            self.tracks.pop(index)
            if self.current_index >= index:
                self.current_index = max(0, self.current_index - 1)
            self.save_playlist()
    
    def get_current_track(self) -> Optional[TrackInfo]:
        """Get current track"""
        if 0 <= self.current_index < len(self.tracks):
            return self.tracks[self.current_index]
        return None
    
    def next_track(self) -> Optional[TrackInfo]:
        """Get next track"""
        if not self.tracks:
            return None
            
        if self.repeat_mode == "one":
            # Repeat current track
            return self.get_current_track()
        elif self.repeat_mode == True:
            # Repeat all - loop back to beginning
            self.current_index = (self.current_index + 1) % len(self.tracks)
        else:
            # No repeat - stop at end
            if self.current_index >= len(self.tracks) - 1:
                return None
            self.current_index += 1
            
        return self.get_current_track()
    
    def toggle_shuffle(self):
        """Toggle shuffle mode"""
        if self.shuffle_mode:
            # Turn off shuffle - restore original order
            self.tracks = self.original_order.copy()
            self.shuffle_mode = False
        else:
            # Turn on shuffle - save current order and shuffle
            if not self.original_order:
                self.original_order = self.tracks.copy()
            import random
            shuffled_tracks = self.tracks.copy()
            random.shuffle(shuffled_tracks)
            self.tracks = shuffled_tracks
            self.shuffle_mode = True
    
    def toggle_repeat(self):
        """Toggle repeat mode: no repeat -> repeat all -> repeat one -> no repeat"""
        if self.repeat_mode == False:
            self.repeat_mode = True  # Repeat all
        elif self.repeat_mode == True:
            self.repeat_mode = "one"  # Repeat one
        else:
            self.repeat_mode = False  # No repeat
    
    def previous_track(self) -> Optional[TrackInfo]:
        """Get previous track"""
        if not self.tracks:
            return None
            
        if self.repeat_mode == "one":
            # Repeat current track
            return self.get_current_track()
        elif self.repeat_mode == True:
            # Repeat all - loop back to end
            self.current_index = (self.current_index - 1) % len(self.tracks)
        else:
            # No repeat - stop at beginning
            if self.current_index <= 0:
                return None
            self.current_index -= 1
            
        return self.get_current_track()

class TrackListWidget(QListWidget):
    """Custom list widget for displaying tracks"""
    
    track_selected = pyqtSignal(int)
    
    def __init__(self):
        super().__init__()
        self.setup_ui()
    
    def setup_ui(self):
        """Setup the UI"""
        self.setAlternatingRowColors(False)
        self.setSelectionMode(QListWidget.SelectionMode.SingleSelection)
        self.itemClicked.connect(self._on_item_clicked)
        
        # Style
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
            QListWidget::item:alternate {
                background-color: transparent;
            }
            QListWidget::item:odd {
                background-color: transparent;
            }
            QListWidget::item:even {
                background-color: transparent;
            }
            QScrollBar:vertical {
                background-color: #1a1a1a;
                width: 12px;
                border-radius: 6px;
            }
            QScrollBar::handle:vertical {
                background-color: #3a3a3a;
                border-radius: 6px;
                min-height: 20px;
            }
            QScrollBar::handle:vertical:hover {
                background-color: #4a4a4a;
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
    """Custom widget for displaying track information"""
    
    def __init__(self, track: TrackInfo, is_playing: bool = False):
        super().__init__()
        self.track = track
        self.is_playing = is_playing
        self.setup_ui()
    
    def setup_ui(self):
        """Setup the UI"""
        # Main container with fixed height and rounded design
        self.setFixedHeight(120)
        self.setStyleSheet("""
            QWidget {
                background-color: #000000;
                border-radius: 16px;
                border: 2px solid #ffffff;
                margin: 4px 8px;
            }
            QWidget:hover {
                background-color: #000000;
                border: 2px solid #ffffff;
            }
        """)
        
        # Main layout
        layout = QHBoxLayout(self)
        layout.setContentsMargins(16, 16, 16, 16)
        layout.setSpacing(16)
        
        # Album art - direct rounded image without container
        if hasattr(self.track, 'album_art') and self.track.album_art:
            album_art_label = QLabel()
            album_art_label.setFixedSize(88, 88)
            scaled_pixmap = self.track.album_art.scaled(88, 88, Qt.AspectRatioMode.KeepAspectRatio, Qt.TransformationMode.SmoothTransformation)
            
            # Create rounded pixmap with actual rounded corners
            rounded_pixmap = self.create_rounded_pixmap(scaled_pixmap, 12)
            album_art_label.setPixmap(rounded_pixmap)
            album_art_label.setStyleSheet("background-color: transparent; border: none; padding: 0px; margin: 0px;")
            layout.addWidget(album_art_label)
        else:
            placeholder = QLabel("")
            placeholder.setFixedSize(88, 88)
            placeholder.setStyleSheet("""
                color: #666666; 
                font-size: 36px; 
                border-radius: 12px; 
                background-color: #2a2a2a;
                border: none;
                font-family: 'SF-Symbols';
            """)
            # Use SF Symbols sound icon (Unicode: U+FD1F)
            placeholder.setText("")
            placeholder.setAlignment(Qt.AlignmentFlag.AlignCenter)
            layout.addWidget(placeholder)
        
        # Track info container
        info_container = QWidget()
        info_container.setStyleSheet("background-color: transparent; border: none;")
        info_layout = QVBoxLayout(info_container)
        info_layout.setContentsMargins(0, 0, 0, 0)
        info_layout.setSpacing(8)
        
        # Title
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
        
        # Artist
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
    """Music control panel"""
    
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
        """Setup the UI"""
        self.setFixedHeight(120)
        layout = QVBoxLayout(self)
        layout.setContentsMargins(20, 10, 20, 20)
        layout.setSpacing(10)
        
        # Progress bar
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
        
        # Time labels
        time_layout = QHBoxLayout()
        self.current_time_label = QLabel("0:00")
        self.current_time_label.setStyleSheet("color: #cccccc; font-size: 12px;")
        self.total_time_label = QLabel("0:00")
        self.total_time_label.setStyleSheet("color: #cccccc; font-size: 12px;")
        self.total_time_label.setAlignment(Qt.AlignmentFlag.AlignRight)
        
        time_layout.addWidget(self.current_time_label)
        time_layout.addStretch()
        time_layout.addWidget(self.total_time_label)
        layout.addLayout(time_layout)
        
        # Control buttons
        controls_layout = QHBoxLayout()
        controls_layout.setSpacing(20)
        
        # Previous button
        self.prev_button = QPushButton("﵉")
        self.prev_button.setStyleSheet("""
            QPushButton {
                background-color: transparent;
                border: none;
                color: #cccccc;
                font-size: 18px;
                border-radius: 20px;
                font-family: 'SF-Symbols';
            }
            QPushButton:hover {
                background-color: #333333;
                color: #ffffff;
            }
        """)
        self.prev_button.setFixedSize(40, 40)
        self.prev_button.clicked.connect(self.previous_clicked.emit)
        self.prev_button.setStyleSheet("""
            QPushButton {
                background-color: transparent;
                border: none;
                color: #cccccc;
                font-size: 20px;
                border-radius: 20px;
            }
            QPushButton:hover {
                background-color: #333333;
                color: #ffffff;
            }
        """)
        
        # Play/Pause button
        self.play_button = QPushButton("ﵣ")
        self.play_button.setStyleSheet("""
            QPushButton {
                background-color: transparent;
                border: none;
                color: #ffffff;
                font-size: 24px;
                border-radius: 25px;
                font-family: 'SF-Symbols';
            }
            QPushButton:hover {
                background-color: #333333;
                color: #ffffff;
            }
        """)
        self.play_button.setFixedSize(50, 50)
        self.play_button.clicked.connect(self.play_clicked.emit)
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
        
        # Next button
        self.next_button = QPushButton("﵅")
        self.next_button.setStyleSheet("""
            QPushButton {
                background-color: transparent;
                border: none;
                color: #cccccc;
                font-size: 18px;
                border-radius: 20px;
                font-family: 'SF-Symbols';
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
        
        # Shuffle and Repeat buttons
        self.shuffle_button = QPushButton("")
        self.shuffle_button.setStyleSheet("""
            QPushButton {
                background-color: transparent;
                border: none;
                color: #cccccc;
                font-size: 20px;
                border-radius: 20px;
                font-family: 'SF-Symbols';
            }
            QPushButton:hover {
                background-color: #333333;
                color: #ffffff;
            }
        """)
        self.shuffle_button.setFixedSize(30, 30)
        self.shuffle_button.clicked.connect(self.shuffle_clicked.emit)

        
        self.repeat_button = QPushButton("")
        self.repeat_button.setStyleSheet("""
            QPushButton {
                background-color: transparent;
                border: none;
                color: #cccccc;
                font-size: 20px;
                border-radius: 20px;
                font-family: 'SF-Symbols';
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
        
        # Volume control
        volume_layout = QHBoxLayout()
        volume_layout.setSpacing(10)
        
        volume_icon = QLabel("ﴟ")
        volume_icon.setStyleSheet("color: #cccccc; font-size: 16px; font-family: 'SF-Symbols';")
        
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
        """Set play/pause button state"""
        if is_playing:
            self.play_button.setText("")
        else:
            self.play_button.setText("")
    
    def set_shuffle_state(self, is_shuffled: bool):
        """Set shuffle button state"""
        if is_shuffled:
            self.shuffle_button.setText("")
            self.shuffle_button.setStyleSheet("""
                QPushButton {
                    background-color: #333333;
                    border: none;
                    color: #ffffff;
                    font-size: 16px;
                    border-radius: 15px;
                    font-family: 'SF-Symbols';
                }
                QPushButton:hover {
                    background-color: #444444;
                    color: #ffffff;
                }
            """)
        else:
            self.shuffle_button.setText("")
            self.shuffle_button.setStyleSheet("""
                QPushButton {
                    background-color: transparent;
                    border: none;
                    color: #cccccc;
                    font-size: 16px;
                    border-radius: 15px;
                    font-family: 'SF-Symbols';
                }
                QPushButton:hover {
                    background-color: #333333;
                    color: #ffffff;
                }
            """)
    
    def set_repeat_state(self, repeat_mode):
        """Set repeat button state"""
        if repeat_mode == True:
            # Repeat all
            self.repeat_button.setText("")
            self.repeat_button.setStyleSheet("""
                QPushButton {
                    background-color: #333333;
                    border: none;
                    color: #ffffff;
                    font-size: 16px;
                    border-radius: 15px;
                    font-family: 'SF-Symbols';
                }
                QPushButton:hover {
                    background-color: #444444;
                    color: #ffffff;
                }
            """)
        elif repeat_mode == "one":
            # Repeat one
            self.repeat_button.setText("")
            self.repeat_button.setStyleSheet("""
                QPushButton {
                    background-color: #333333;
                    border: none;
                    color: #ffffff;
                    font-size: 16px;
                    border-radius: 15px;
                    font-family: 'SF-Symbols';
                }
                QPushButton:hover {
                    background-color: #444444;
                    color: #ffffff;
                }
            """)
        else:
            # No repeat
            self.repeat_button.setText("")
            self.repeat_button.setStyleSheet("""
                QPushButton {
                    background-color: transparent;
                    border: none;
                    color: #cccccc;
                    font-size: 16px;
                    border-radius: 15px;
                    font-family: 'SF-Symbols';
                }
                QPushButton:hover {
                    background-color: #333333;
                    color: #ffffff;
                }
            """)
    
    def update_progress(self, current: float, total: float):
        """Update progress bar"""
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
    """Widget showing currently playing track info"""
    
    def __init__(self):
        super().__init__()
        self.setup_ui()
    
    def setup_ui(self):
        """Setup the UI"""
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
        
        # Album art - direct rounded image without container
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
        self.album_art.setText("")
        self.album_art.setStyleSheet("""
            QLabel {
                background-color: #2a2a2a;
                border-radius: 10px;
                color: #666666;
                font-size: 32px;
                font-weight: bold;
                border: none;
                font-family: 'SF-Symbols';
            }
        """)
        layout.addWidget(self.album_art)
        
        # Track info container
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
        """Update displayed track info"""
        if track:
            self.title_label.setText(track.title)
            self.artist_label.setText(track.artist)
            # Set album art
            if hasattr(track, 'album_art') and track.album_art:
                scaled_pixmap = track.album_art.scaled(76, 76, Qt.AspectRatioMode.KeepAspectRatio, Qt.TransformationMode.SmoothTransformation)
                # Create rounded pixmap with actual rounded corners
                rounded_pixmap = self.create_rounded_pixmap(scaled_pixmap, 10)
                self.album_art.setPixmap(rounded_pixmap)
            else:
                self.album_art.setText("")
        else:
            self.title_label.setText("No track playing")
            self.artist_label.setText("")
            self.album_art.setText("")
    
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

class SlopifyPlayer(QMainWindow):
    """Main application window"""
    
    def __init__(self):
        super().__init__()
        self.player = MusicPlayer()
        self.playlist_manager = PlaylistManager()
        self.update_timer = QTimer()
        self.update_timer.timeout.connect(self.update_progress)
        self.update_timer.start(100)  # Update every 100ms
        
        self.setup_ui()
        self.setup_connections()
        self.load_fonts()
        self.refresh_track_list()
        
        # Play a random song when the program starts
        self.play_random_song()
    
    def setup_ui(self):
        """Setup the main UI"""
        self.setWindowTitle("Slopify - Local Music Player")
        self.setMinimumSize(800, 600)
        self.resize(1000, 700)
        
        # Set window icon and style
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
        """Create the sidebar"""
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
        
        # Logo
        logo_label = QLabel("Slopify")
        logo_label.setStyleSheet("""
            color: #ffffff;
            font-size: 24px;
            font-weight: bold;
            padding: 20px;
            background-color: #000000;
        """)
        logo_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.addWidget(logo_label)
        
        # Navigation buttons
        nav_layout = QVBoxLayout()
        nav_layout.setSpacing(5)
        nav_layout.setContentsMargins(10, 0, 10, 0)
        
        # Add music button
        add_button = QPushButton("+ Add Music")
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
        
        # Library button
        library_button = QPushButton("")
        library_button.setStyleSheet("""
            QPushButton {
                background-color: transparent;
                border: none;
                color: #cccccc;
                font-size: 16px;
                text-align: left;
                padding: 12px 16px;
                border-radius: 8px;
                font-family: 'SF-Symbols', 'SF Pro Rounded';
            }
            QPushButton:hover {
                background-color: #333333;
                color: #ffffff;
            }
        """)
        library_button.clicked.connect(self.show_library)
        nav_layout.addWidget(library_button)
        
        layout.addLayout(nav_layout)
        layout.addStretch()
        
        return sidebar
    
    def create_content_area(self) -> QWidget:
        """Create the main content area"""
        content = QWidget()
        content.setStyleSheet("background-color: #000000;")
        
        layout = QVBoxLayout(content)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(0)
        
        # Header
        header = QWidget()
        header.setFixedHeight(100)
        header.setStyleSheet("background-color: #000000; border-bottom: 1px solid #1a1a1a;")
        
        header_layout = QHBoxLayout(header)
        header_layout.setContentsMargins(20, 0, 20, 0)
        
        self.header_title = QLabel("Library")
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
    
    def load_fonts(self):
        """Load custom fonts"""
        # Load SF Pro Rounded fonts if available
        font_paths = [
            "SF-Pro-Rounded-Regular.otf",
            "SF-Pro-Rounded-Semibold.otf",
            "SF-Symbols-6.ttf"  # SF Symbols font
        ]
        
        for font_path in font_paths:
            if os.path.exists(font_path):
                try:
                    font_id = QFontDatabase.addApplicationFont(font_path)
                    if font_id != -1:
                        print(f"Loaded font: {font_path}")
                except Exception as e:
                    print(f"Could not load font {font_path}: {e}")
    
    def add_music(self):
        """Add music files to playlist"""
        file_dialog = QFileDialog()
        file_dialog.setFileMode(QFileDialog.FileMode.ExistingFiles)
        file_dialog.setNameFilter("Music Files (*.mp3)")
        
        if file_dialog.exec():
            file_paths = file_dialog.selectedFiles()
            self.playlist_manager.add_tracks(file_paths)
            self.refresh_track_list()
    
    def show_library(self):
        """Show library view"""
        self.header_title.setText("Library")
        self.refresh_track_list()
    
    def refresh_track_list(self):
        """Refresh the track list"""
        self.track_list.clear()
        
        for i, track in enumerate(self.playlist_manager.tracks):
            is_playing = (i == self.playlist_manager.current_index and self.player.is_playing)
            item_widget = TrackItemWidget(track, is_playing)
            
            # Set base styling for all tracks with white borders
            if is_playing:
                item_widget.setStyleSheet("""
                    QWidget {
                        background-color: #000000;
                        border-radius: 16px;
                        border: 3px solid #ffffff;
                        margin: 4px 8px;
                    }
                    QWidget:hover {
                        background-color: #000000;
                        border: 3px solid #ffffff;
                    }
                """)
            else:
                item_widget.setStyleSheet("""
                    QWidget {
                        background-color: #000000;
                        border-radius: 16px;
                        border: 2px solid #ffffff;
                        margin: 4px 8px;
                    }
                    QWidget:hover {
                        background-color: #000000;
                        border: 2px solid #ffffff;
                    }
                """)
            
            item = QListWidgetItem()
            item.setSizeHint(QSize(0, 128))  # Fixed height for consistent display (120 + 8px margin)
            
            self.track_list.addItem(item)
            self.track_list.setItemWidget(item, item_widget)
        
        # Update control panel states
        self.control_panel.set_shuffle_state(self.playlist_manager.shuffle_mode)
        self.control_panel.set_repeat_state(self.playlist_manager.repeat_mode)
    
    def play_track(self, index: int):
        """Play a track at the given index"""
        if 0 <= index < len(self.playlist_manager.tracks):
            self.playlist_manager.current_index = index
            track = self.playlist_manager.tracks[index]
            
            if self.player.load_track(track.file_path):
                self.player.play()
                self.control_panel.set_playing_state(True)
                self.now_playing.update_track(track)
                self.refresh_track_list()
    
    def toggle_playback(self):
        """Toggle play/pause"""
        if self.player.is_playing:
            self.player.pause()
            self.control_panel.set_playing_state(False)
        else:
            if self.player.current_track:
                self.player.unpause()
                self.control_panel.set_playing_state(True)
            else:
                # Start playing current track if none is loaded
                current_track = self.playlist_manager.get_current_track()
                if current_track:
                    self.player.play()
                    self.control_panel.set_playing_state(True)
        
        self.refresh_track_list()
    
    def next_track(self):
        """Play next track"""
        track = self.playlist_manager.next_track()
        if track:
            self.play_track(self.playlist_manager.current_index)
    
    def previous_track(self):
        """Play previous track"""
        track = self.playlist_manager.previous_track()
        if track:
            self.play_track(self.playlist_manager.current_index)
    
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
        """Play a random song from the playlist"""
        if self.playlist_manager.tracks:
            # Select a random track index
            random_index = random.randint(0, len(self.playlist_manager.tracks) - 1)
            self.play_track(random_index)
            print(f"🎵 Started playing random song: {self.playlist_manager.tracks[random_index].title}")
    
    def update_progress(self):
        """Update progress bar and time"""
        if self.player.is_playing and self.player.current_track:
            current_track = self.playlist_manager.get_current_track()
            if current_track:
                current_pos = self.player.get_position()
                self.control_panel.update_progress(current_pos, current_track.duration)
                
                # Auto-advance to next track when current ends
                if current_pos >= current_track.duration - 0.5:
                    self.next_track()

def main():
    """Main application entry point"""
    app = QApplication(sys.argv)
    
    # Set application properties
    app.setApplicationName("Slopify")
    app.setApplicationVersion("1.0.0")
    app.setOrganizationName("Slopify")
    
    # Create and show main window
    window = SlopifyPlayer()
    window.show()
    
    # Start the application
    sys.exit(app.exec())

if __name__ == "__main__":
    main()
