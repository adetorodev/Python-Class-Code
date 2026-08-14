"""
Background Music Player

A simple audio player built using:
- Python
- Pygame mixer
- Tkinter GUI

Features:
Play, Pause, Resume, Stop, Volume Control
"""


import pygame
import tkinter as tk
from tkinter import filedialog
import os


# Initialize pygame mixer
pygame.mixer.init()


# Store current song path
current_song = ""


# -------------------------------
# Load Music Function
# -------------------------------

def load_music():
    """
    Opens file explorer and allows
    user to select an audio file.
    """

    global current_song

    # Open file dialog
    file = filedialog.askopenfilename(
        filetypes=[
            ("Audio Files", "*.mp3 *.wav")
        ]
    )

    # Check if file exists
    if file:

        # Save selected file
        current_song = file

        # Display song name
        song_label.config(
            text=os.path.basename(file)
        )


# -------------------------------
# Play Music Function
# -------------------------------

def play_music():
    """
    Plays the selected audio file.
    """

    # Check if music exists
    if current_song:

        # Load audio file
        pygame.mixer.music.load(current_song)

        # Play music
        pygame.mixer.music.play()


# -------------------------------
# Pause Music Function
# -------------------------------

def pause_music():
    """
    Pauses currently playing music.
    """

    pygame.mixer.music.pause()



# -------------------------------
# Resume Music Function
# -------------------------------

def resume_music():
    """
    Resumes paused music.
    """

    pygame.mixer.music.unpause()



# -------------------------------
# Stop Music Function
# -------------------------------

def stop_music():
    """
    Stops music playback.
    """

    pygame.mixer.music.stop()



# -------------------------------
# Volume Control
# -------------------------------

def change_volume(value):
    """
    Changes music volume.

    value:
    Volume level from 0 to 1
    """

    volume = float(value)

    pygame.mixer.music.set_volume(
        volume
    )



# -------------------------------
# GUI Creation
# -------------------------------

window = tk.Tk()


# Window title
window.title(
    "Python Background Music Player"
)


# Window size
window.geometry(
    "450x400"
)


# Application heading
title = tk.Label(
    window,
    text="🎵 Background Music Player",
    font=("Arial",18)
)

title.pack(
    pady=20
)



# Song display label

song_label = tk.Label(
    window,
    text="No Song Selected",
    font=("Arial",12)
)

song_label.pack(
    pady=10
)



# Load button

load_button = tk.Button(
    window,
    text="Load Music",
    width=20,
    command=load_music
)

load_button.pack(
    pady=5
)



# Play button

play_button = tk.Button(
    window,
    text="▶ Play",
    width=20,
    command=play_music
)

play_button.pack(
    pady=5
)



# Pause button

pause_button = tk.Button(
    window,
    text="⏸ Pause",
    width=20,
    command=pause_music
)

pause_button.pack(
    pady=5
)



# Resume button

resume_button = tk.Button(
    window,
    text="⏯ Resume",
    width=20,
    command=resume_music
)

resume_button.pack(
    pady=5
)



# Stop button

stop_button = tk.Button(
    window,
    text="⏹ Stop",
    width=20,
    command=stop_music
)

stop_button.pack(
    pady=5
)



# Volume label

volume_label = tk.Label(
    window,
    text="Volume"
)

volume_label.pack()



# Volume slider

volume_slider = tk.Scale(
    window,
    from_=0,
    to=1,
    resolution=0.1,
    orient=tk.HORIZONTAL,
    command=change_volume
)


# Default volume

volume_slider.set(
    0.5
)


volume_slider.pack(
    pady=10
)



# Start GUI

window.mainloop()