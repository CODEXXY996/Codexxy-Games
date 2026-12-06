<img width="1112" height="763" alt="image" src="https://github.com/user-attachments/assets/099e745a-0a18-4eed-be4c-61957385993b" /># Codexxy-Games
Various Games that i have buit in Python

# 🎬 Whatcha Watchin' — Emoji Movie Guessing Game
<img width="1280" height="720" alt="image" src="https://github.com/user-attachments/assets/55da5fba-c947-45b1-9640-84eb8d626745" />


An arcade-style desktop game built with **Python, Tkinter and Pygame**. Emojis flash up on a retro CRT screen and you have 45 seconds to guess the movie. Clear Easy, Medium and Hard to reach the end.

![Gameplay screenshot](screenshot.png)

## Features

- 🎮 **Arcade CRT interface** – neon phosphor colours, scanlines, RGB-ghosted title and a blinking "insert coin" prompt
- ⌨️ **On-screen keyboard** – digits, A–Z, punctuation, space, delete and clear, so it works with a mouse or touch screen. The physical keyboard works too (Enter submits)
- 🎞️ **198 movies** across three difficulty levels (Easy 5 · Medium 82 · Hard 111)
- ⏱️ **45-second timer** per question that turns red in the last 10 seconds
- 💡 **Hints** – reveals the main genre/theme and the first word of the title
- 📊 **Score and stage progress bar** for the current difficulty
- 🔊 **Dynamic audio** – looping music for Medium and Hard. Correct, wrong and ending sounds briefly pause the music and it resumes right after they finish
- 🖥️ **Fullscreen** – press `F11` or use the button; `Esc` exits

## Requirements

- Python 3.8+
- Tkinter (bundled with the standard Python installer on Windows and macOS; on Linux: `sudo apt install python3-tk`)
- Pygame

```bash
pip install -r requirements.txt
```

## Sound files

The game looks for these files **in the same folder as the script**. If one is missing, the game still runs and just stays silent for that sound.

| File | Used for |
|------|----------|
| `click.wav` | Button and key clicks |
| `correct.wav` | Right answer |
| `error.wav` | Wrong answer / time up |
| `medium difficulty.wav` | Looping music for the Medium stage |
| `hard difficulty.wav` | Looping music for the Hard stage |
| `ending.wav` | Played when every question is finished |

## Run

```bash
python Whatcha_Watchin_Final.py
```

## How to play

1. Look at the emojis and type the movie title using the on-screen or physical keyboard.
2. Press **Submit** (or Enter). The title must match exactly, but capitalisation doesn't matter.
3. Use **Hint** if you're stuck.
4. Finish every movie in a level to move up. After Hard, the game restarts from Easy.

## Controls

| Key | Action |
|-----|--------|
| `Enter` | Submit answer |
| `F11` | Toggle fullscreen |
| `Esc` | Exit fullscreen |

## Adding your own movies

Add an entry to the `movie_data` dictionary in the script:

```python
"Movie Title": ("🎬🍿", "Genre, Theme", "Easy"),   # difficulty: Easy / Medium / Hard
```

## Built with

Python · Tkinter / ttk · Pygame (mixer)

## All game files ( audiofiles required for the game to work are added in this drive folder )
https://drive.google.com/drive/folders/1zzepdqlKMeS5ne_EglwlmCmAcJP8Ky6c?usp=drive_link


