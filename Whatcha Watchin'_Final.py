import tkinter as tk
import tkinter.font as tkfont
import random
from tkinter import messagebox
from tkinter import ttk # Import ttk for the progress bar
import pygame

# Initialize pygame mixer for sound
pygame.mixer.init()

# ---------------------------------------------------------------------
#  AUDIO SYSTEM
#   * Difficulty music -> pygame.mixer.music  (loops in the background)
#   * Sound effects    -> pygame.mixer.Sound  (separate channels, so they
#                         never replace / cut off the background music)
#   * Correct / wrong / ending effects "duck" the music: the music pauses
#     while the effect plays and resumes by itself the moment it finishes.
#   * Click sounds just layer on top (no ducking, so typing on the
#     on-screen keyboard doesn't keep interrupting the music).
# ---------------------------------------------------------------------
pygame.mixer.set_num_channels(8)
pygame.mixer.set_reserved(2)                 # keep channels 0 and 1 for us
_sfx_channel = pygame.mixer.Channel(0)       # correct / wrong / ending
_click_channel = pygame.mixer.Channel(1)     # button + key clicks
_sound_cache = {}
_audio_root = None       # tkinter root, used to poll "has the effect finished?"
_bg_file = None          # background music currently assigned (None = silence)
_duck_poll_id = None


def set_audio_root(root):
    global _audio_root
    _audio_root = root


def _get_sound(filename):
    if filename not in _sound_cache:
        _sound_cache[filename] = pygame.mixer.Sound(filename)
    return _sound_cache[filename]


def _resume_music_when_sfx_done():
    """Polls every 50 ms; un-pauses the background music once the effect ends."""
    global _duck_poll_id
    _duck_poll_id = None
    if _sfx_channel.get_busy():
        if _audio_root is not None:
            _duck_poll_id = _audio_root.after(50, _resume_music_when_sfx_done)
        return
    if _bg_file is not None:
        pygame.mixer.music.unpause()


def _play_ducking_sfx(filename):
    """Play an effect while the background music is paused, then resume it."""
    global _duck_poll_id
    try:
        sound = _get_sound(filename)
        pygame.mixer.music.pause()
        _sfx_channel.play(sound)
        if _audio_root is not None:
            if _duck_poll_id is not None:
                _audio_root.after_cancel(_duck_poll_id)
            _duck_poll_id = _audio_root.after(50, _resume_music_when_sfx_done)
    except Exception as e:
        # print(f"Error playing {filename}: {e}") # Optional: for debugging
        if _bg_file is not None:
            pygame.mixer.music.unpause()


def _stop_background():
    global _bg_file
    try:
        pygame.mixer.music.stop()
    except Exception:
        pass
    _bg_file = None


def _start_background(filename):
    """Loop a difficulty track. If an effect is mid-play, wait for it to finish."""
    global _bg_file
    _stop_background()
    try:
        pygame.mixer.music.load(filename)
        pygame.mixer.music.play(-1)          # -1 = loop forever
        _bg_file = filename
        if _sfx_channel.get_busy():
            pygame.mixer.music.pause()       # resumed by _resume_music_when_sfx_done
    except Exception as e:
        # print(f"Error playing {filename}: {e}") # Optional: for debugging
        pass


# Define functions for specific sounds (same names as before)
def play_click_sound():
    try:
        _click_channel.play(_get_sound("click.wav"))
    except Exception as e:
        # print(f"Error playing click sound: {e}") # Optional: for debugging
        pass

def play_correct_sound():
    _play_ducking_sfx("correct.wav")      # music pauses, then resumes after it

def play_wrong_sound():
    _play_ducking_sfx("error.wav")        # music pauses, then resumes after it

def play_medium_difficulty_sound():
    _start_background("medium difficulty.wav")   # loops through Medium section

def play_hard_difficulty_sound():
    _start_background("hard difficulty.wav")     # loops through Hard section

def play_ending_sound():
    _stop_background()                    # game is over -> no more level music
    _play_ducking_sfx("ending.wav")


# Game Data (your existing movie_data dictionary would go here)
movie_data = {
    # ... (your extensive movie_data dictionary) ...
    "Interstellar": ("🧑‍🚀🌌✨", "Sci-Fi, Space Travel", "Hard"),
    "Titanic": ("🚢💔🌊", "Romance, Ship", "Easy"),
    "The Lion King": ("🦁👑🌅", "Animation, Jungle", "Easy"),
    "The Matrix": ("🕶️💊💻", "Sci-Fi, Simulation", "Medium"),
    "Frozen": ("❄️👭☃", "Disney, Sisters", "Easy"),
    "Avengers": ("🦸‍♂️🦸‍♀️💥", "Superheroes, Marvel", "Medium"),
    "Joker": ("🤡🃏🚬", "Crime, DC", "Medium"),
    "Finding Nemo": ("🐟🌊👨‍👦", "Animation, Fish", "Easy"),
    "Up": ("🎈🏠👴", "Pixar, Balloons", "Easy"),
    "Harry Potter": ("🧙‍♂️⚡🧞", "Magic, Wizard", "Medium"),
    "Transformers": ("🤖🚘", "Robots, Action", "Hard"),
    "Pulp Fiction": ("🤠🔫🕶️", "Crime, Neo-Noir", "Hard"),
    "Forrest Gump": ("🏃‍♂️ feather 🍤", "Drama, Historical", "Hard"),
    "Inglourious Basterds": ("🇩🇪✡️🔫", "War, Action", "Hard"),
    "Avatar": ("🌳💙 Na'vi", "Sci-Fi, Fantasy", "Hard"),
    "Inception": ("🧠💭 dreams", "Sci-Fi, Thriller", "Hard"),
    "Parasite": ("🏠🐛🍜", "Thriller, Social Satire", "Hard"),
    "Spirited Away": ("👧🐉🌸", "Animation, Fantasy", "Hard"),
    "Whiplash": ("🥁🤬 jazz", "Drama, Music", "Hard"),
    "La La Land": ("🎶💃🕺", "Musical, Romance", "Hard"),
    "Goodfellas": ("🍝💵 gangster", "Crime, Biography", "Hard"),
    "The Dark Knight": ("🦇🃏 Gotham", "Superheroes, Crime", "Hard"),
    "Gladiator": ("⚔️🛡️ Rome", "Historical, Action", "Hard"),
    "The Shawshank Redemption": ("⛓️ hopeful escape", "Drama, Prison", "Hard"),
    "Fight Club": ("👊💥 soap", "Drama, Psychological", "Hard"),
    "Lord of the Rings": ("🧙‍♂️💍🗡️", "Fantasy, Adventure", "Hard"),
    "Back to the Future": (" DeLorean ⚡🕰️", "Sci-Fi, Comedy", "Hard"),
    "E.T. the Extra-Terrestrial": ("👽🚲🌕", "Sci-Fi, Family", "Hard"),
    "Jurassic Park": ("🦖🧬🌴", "Sci-Fi, Adventure", "Hard"),
    "Alien": ("👽🥚 spaceship", "Sci-Fi, Horror", "Hard"),
    "Terminator 2: Judgment Day": ("🤖🦾 molten", "Sci-Fi, Action", "Hard"),
    "Blade Runner 2049": ("🏙️☔ android", "Sci-Fi, Neo-Noir", "Hard"),
    "Mad Max: Fury Road": ("🚗🔥 wasteland", "Action, Sci-Fi", "Hard"),
    "Amelie": ("🇫🇷❤️ quirky", "Romance, Comedy", "Hard"),
    "Eternal Sunshine of the Spotless Mind": ("🧠💔 erase", "Romance, Sci-Fi", "Hard"),
    "Django Unchained": ("🤠⛓️ revenge", "Western, Action", "Hard"),
    "The Silence of the Lambs": ("🐑🧠 killer", "Thriller, Horror", "Hard"),
    "Seven": ("7️⃣ sins 🕵️‍♂️", "Thriller, Crime", "Hard"),
    "Get Out": ("🍵👀 sunken", "Horror, Thriller", "Hard"),
    "Coco": ("💀🎸 familia", "Animation, Music", "Hard"),
    "Toy Story": ("🤠🚀 playtime", "Animation, Family", "Hard"),
    "Inside Out": ("😊😢😡 disgust", "Animation, Emotion", "Hard"),
    "Moana": ("🌊🌺 journey", "Animation, Adventure", "Hard"),
    "Zootopia": ("🐰🦊 city", "Animation, Comedy", "Hard"),
    "Spider-Man: Into the Spider-Verse": ("🕸️🕷️ multiverse", "Animation, Superheroes", "Hard"),
    "Despicable Me": ("😈🍌 minion", "Animation, Comedy", "Hard"),
    "Minions": ("🍌👖 chaotic", "Animation, Comedy", "Hard"),
    "Shrek": ("💚👂 swamp", "Animation, Comedy", "Hard"),
    "How to Train Your Dragon": ("🐉 riders friendship", "Animation, Fantasy", "Hard"),
    "Kung Fu Panda": ("🐼🥋 martial", "Animation, Comedy", "Hard"),
    "Ice Age": ("❄️🐿️ nutty", "Animation, Adventure", "Hard"),
    "Madagascar": ("🦁🦓🐧", "Animation, Comedy", "Hard"),
    "The Secret Life of Pets": ("🐶🐱 city", "Animation, Comedy", "Hard"),
    "Trolls": ("🌈🎤 happy", "Animation, Musical", "Hard"),
    "Sing": ("🎤🎶 animals", "Animation, Musical", "Hard"),
    "The Croods": ("👨‍👩‍👧‍👦 prehistoric", "Animation, Adventure", "Hard"),
    "Hotel Transylvania": ("🧛‍♂️👻 monster", "Animation, Comedy", "Hard"),
    "Ralph Breaks the Internet": ("👾💻 internet", "Animation, Comedy", "Hard"),
    "The Incredibles": ("🦸‍♂️👩‍👦‍👦 family", "Animation, Superheroes", "Hard"),
    "Ratatouille": ("🐀👨‍🍳 food", "Animation, Comedy", "Hard"),
    "Wall-E": ("🗑️❤️🤖", "Animation, Sci-Fi", "Hard"),
    "Finding Dory": ("🐠🌊 short-term", "Animation, Fish", "Hard"),
    "A Bug's Life": ("🐜🐞 grasshopper", "Animation, Adventure", "Hard"),
    "Monsters, Inc.": ("🚪😱 monster", "Animation, Comedy", "Hard"),
    "Brave": ("🏹👸 bear", "Animation, Fantasy", "Hard"),
    "Cars": ("🚗💨 racing", "Animation, Comedy", "Hard"),
    "Onward": ("✨🧙‍♂️ brothers", "Animation, Fantasy", "Hard"),
    "Soul": ("🎹🌌 jazz", "Animation, Drama", "Hard"),
    "Luca": ("🐠🌊 friendship", "Animation, Adventure", "Hard"),
    "Encanto": ("🦋🎶 magic", "Animation, Musical", "Hard"),
    "Turning Red": ("🐼🔴 teenager", "Animation, Comedy", "Hard"),
    "Spider-Man: Across the Spider-Verse": ("🕸️🌌 more", "Animation, Superheroes", "Hard"),
    "The Goonies": ("🏴‍☠️ treasure map", "Adventure, Family", "Hard"),
    "Indiana Jones: Raiders of the Lost Ark": ("🤠🗺️ ark", "Adventure, Action", "Hard"),
    "Star Wars: A New Hope": ("🌌💫 lightsaber", "Sci-Fi, Adventure", "Hard"),
    "Star Wars: The Empire Strikes Back": ("❄️ Vader father", "Sci-Fi, Adventure", "Hard"),
    "Star Wars: Return of the Jedi": ("🐻‍❄️ death star", "Sci-Fi, Adventure", "Hard"),
    "The Princess Bride": ("👸🤺 true love", "Fantasy, Romance", "Hard"),
    "Labyrinth": ("👑🔮 goblin", "Fantasy, Musical", "Hard"),
    "Edward Scissorhands": ("✂️🖤 lonely", "Fantasy, Romance", "Hard"),
    "Beetlejuice": ("👻 stripe afterlife", "Comedy, Fantasy", "Hard"),
    "Ghostbusters": ("👻🚫 slime", "Comedy, Sci-Fi", "Hard"),
    "Men in Black": ("🕶️👽 neuralyzer", "Sci-Fi, Comedy", "Hard"),
    "Groundhog Day": ("🗓️⏰ repeat", "Comedy, Romance", "Hard"),
    "Dumb and Dumber": ("🐶 van 🤡", "Comedy, Road Trip", "Hard"),
    "Ace Ventura: Pet Detective": ("🐾🌴 talking", "Comedy, Mystery", "Hard"),
    "The Mask": ("🎭💚 zoot", "Comedy, Fantasy", "Hard"),
    "Mrs. Doubtfire": ("👵🏼🍼 nanny", "Comedy, Drama", "Hard"),
    "Home Alone": ("🏠👦 traps", "Comedy, Family", "Hard"),
    "Elf": ("🎄🎅 candy", "Comedy, Family", "Hard"),
    "Christmas Vacation": ("🎄💡 squirrel", "Comedy, Family", "Hard"),
    "Ferris Bueller's Day Off": ("🏫🚘 skip", "Comedy, Teen", "Hard"),
    "The Breakfast Club": ("🏫 detention 🗣️", "Drama, Teen", "Hard"),
    "Stand by Me": ("🛤️ friends journey", "Drama, Adventure", "Hard"),
    "Dead Poets Society": ("📚 Oh Captain", "Drama, School", "Hard"),
    "Good Will Hunting": ("🧠📝 math", "Drama, Romance", "Hard"),
    "A Beautiful Mind": ("🤯🔢 genius", "Biography, Drama", "Hard"),
    "The Social Network": ("💻🤝 Facebook", "Biography, Drama", "Hard"),
    "The King's Speech": ("🗣️👑 stutter", "Biography, Drama", "Hard"),
    "Bohemian Rhapsody": ("🎤🎶 Queen", "Biography, Music", "Hard"),
    "Rocketman": ("🎹🚀 Elton", "Biography, Music", "Hard"),
    "Walk the Line": ("🎸💔 Johnny", "Biography, Music", "Hard"),
    "Ray": ("🎹🎶 soul", "Biography, Music", "Hard"),
    "La Vie en Rose": ("🎤🇫🇷 Edith", "Biography, Music", "Hard"),
    "Frida": ("🎨🌺 pain", "Biography, Art", "Hard"),
    "The Theory of Everything": (" wheelchair 💫 physicist", "Biography, Romance", "Hard"),
    "Darkest Hour": ("🇬🇧 Churchill war", "Biography, Historical", "Hard"),
    "Schindler's List": ("📜 Schindler 🔴", "Historical, Drama", "Hard"),
    "12 Years a Slave": ("⛓️ violin freedom", "Historical, Drama", "Hard"),
    "The Pianist": ("🎹🎶 survival", "Historical, Drama", "Hard"),
    "Saving Private Ryan": (" солдат beach", "War, Drama", "Hard"),
    "Apocalypse Now": ("🛶🌴 war", "War, Drama", "Hard"),
    "Platoon": ("🇻🇳 jungle war", "War, Drama", "Hard"),
    "Jumanji: Welcome to the Jungle": ("🎮🌳 video game", "Adventure, Comedy", "Hard"),
    "Jumanji: The Next Level": ("🏔️🏜️ game glitch", "Adventure, Comedy", "Hard"),
    "Night at the Museum": ("🌃🦖 living exhibits", "Comedy, Fantasy", "Hard"),
    "Night at the Museum: Battle of the Smithsonian": ("🏛️🚀 historical battle", "Comedy, Fantasy", "Hard"),
    "Mary Poppins": ("☂️🎶 nanny magic", "Musical, Fantasy", "Hard"),
    "Enchanted": (" fairytale city", "Musical, Fantasy", "Hard"),
    "Maleficent": ("😈🏰 sleeping curse", "Fantasy, Dark Fantasy", "Hard"),
    "Beauty and the Beast": ("🥀👑 cursed prince", "Fantasy, Romance", "Hard"),
    "Aladdin": ("🧞‍♂️ magic lamp", "Fantasy, Musical", "Hard"),
    "The Jungle Book": ("🐒🐯 wild boy", "Adventure, Family", "Hard"),
    "Pete's Dragon": ("🐉🌲 boy's friend", "Fantasy, Adventure", "Hard"),
    "Christopher Robin": ("🐻🍯 grown-up friend", "Fantasy, Family", "Hard"),
    "Dumbo": ("🐘👂 flying elephant", "Fantasy, Family", "Hard"),
    "Lady and the Tramp": ("🐶🍝 dog romance", "Romance, Animation", "Hard"),
    "101 Dalmatians": ("🐶🐾 spots fur", "Comedy, Family", "Hard"),
    "Alice in Wonderland": ("🐰⏱️ curious girl", "Fantasy, Adventure", "Hard"),
    "The Chronicles of Narnia: The Lion, the Witch and the Wardrobe": ("🦁🚪 wardrobe magic", "Fantasy, Adventure", "Hard"),
    "Hook": ("🏴‍☠️ Lost Boys grown-up", "Fantasy, Adventure", "Hard"),
    "Oz the Great and Powerful": ("🧙‍♂️ balloon wizard", "Fantasy, Adventure", "Hard"),
    "Peter Pan": ("🧚‍♂️ Neverland boy", "Fantasy, Adventure", "Hard"),
    "Mary Poppins Returns": ("☂️🪁 banker's family", "Musical, Fantasy", "Hard"),
    "Cinderella": (" Cinderella glass slipper", "Fantasy, Romance", "Hard"),


    # --- Movies Moved from Easy to MEDIUM Difficulty ---
    "Home Alone 2: Lost in New York": ("🗽🚕 pizza", "Comedy, Christmas", "Medium"),
    "The Parent Trap": ("👧👧 camp switch", "Comedy, Family", "Medium"),
    "Freaky Friday": ("👩‍👧 body switch", "Comedy, Family", "Medium"),
    "High School Musical": ("🎶🏀 school", "Musical, Teen", "Medium"),
    "Camp Rock": ("🎸🏕️ summer", "Musical, Teen", "Medium"),
    "Descendants": ("👑🍎 villain kids", "Fantasy, Musical", "Medium"),
    "Halloweentown": ("🎃👻 witch", "Fantasy, Family", "Medium"),
    "Twitches": ("👯‍♀️✨ magic sisters", "Fantasy, Family", "Medium"),
    "Smart House": ("🏠🤖 smart home", "Sci-Fi, Family", "Medium"),
    "Zenon: Girl of the 21st Century": ("🚀👽 space teen", "Sci-Fi, Family", "Medium"),
    "Cadet Kelly": ("🎖️👗 military school", "Comedy, Teen", "Medium"),
    "Lizzie McGuire Movie": ("🇮🇹🎤 Rome", "Comedy, Teen", "Medium"),
    "Princess Diaries": ("👑👓 princess makeover", "Comedy, Romance", "Medium"),
    "Princess Diaries 2: Royal Engagement": ("💍👑 royal wedding", "Comedy, Romance", "Medium"),
    "Cheetah Girls": ("🐆🎤 singing group", "Musical, Teen", "Medium"),
    "Hannah Montana: The Movie": ("🎤 farm secret", "Musical, Teen", "Medium"),
    "Teen Beach Movie": ("🏄‍♂️🎶 beach movie", "Musical, Teen", "Medium"),
    "Zombies": ("🧟‍♀️📣 monster musical", "Musical, Teen", "Medium"),
    "Cloudy with a Chance of Meatballs": ("🍔🌧️ food rain", "Animation, Comedy", "Medium"),
    "Surf's Up": ("🐧🏄‍♂️ surfing", "Animation, Comedy", "Medium"),
    "Open Season": ("🐻🦌 forest friends", "Animation, Comedy", "Medium"),
    "Barnyard": ("🐮🎶 singing animals", "Animation, Comedy", "Medium"),
    "Over the Hedge": ("🐿️🐢 suburban animals", "Animation, Comedy", "Medium"),
    "Flushed Away": ("🐀🚽 sewer adventure", "Animation, Comedy", "Medium"),
    "Arthur Christmas": ("🎅📦 presents", "Animation, Christmas", "Medium"),
    "Rise of the Guardians": ("❄️🐰 holiday heroes", "Animation, Fantasy", "Medium"),
    "Epic": ("🍃🧚‍♀️ tiny world", "Animation, Fantasy", "Medium"),
    "Ferdinand": ("🐂🌸 gentle bull", "Animation, Adventure", "Medium"),
    "Smallfoot": (" yeti human", "Animation, Comedy", "Medium"),
    "The Grinch": ("🎄🎁 green grump", "Animation, Christmas", "Medium"),
    "Scoob!": ("🐶🕵️‍♂️ mystery gang", "Animation, Mystery", "Medium"),
    "Tom & Jerry": ("🐭😼 chase", "Animation, Comedy", "Medium"),
    "Space Jam": ("🏀🐰 Looney Tunes", "Animation, Sports", "Medium"),
    "Looney Tunes: Back in Action": ("🐰🦆 spy", "Animation, Comedy", "Medium"),
    "Wreck-It Ralph": ("👾🎮 arcade", "Animation, Comedy", "Medium"),
    "Big Hero 6": ("🤖❤️🩹 Baymax", "Animation, Superheroes", "Medium"),
    "The Lorax": ("🌳 Truffula speaks", "Animation, Environmental", "Medium"),
    "Curious George": ("🐵🎈 adventure", "Animation, Family", "Medium"),
    "Peter Rabbit": ("🐰🥕 garden", "Animation, Comedy", "Medium"),
    "Paddington": ("🐻🇬🇧 marmalade", "Animation, Family", "Medium"),
    "Paddington 2": ("🐻🔍 prison", "Animation, Family", "Medium"),
    "Hotel Transylvania 2": ("🧛‍♂️👵🏻 baby", "Animation, Comedy", "Medium"),
    "Hotel Transylvania 3: Summer Vacation": ("🚢🏖️ cruise", "Animation, Comedy", "Medium"),
    "The Lego Movie": ("🧱👨‍💻 everything awesome", "Animation, Comedy", "Medium"),
    "The Lego Batman Movie": ("🦇🎤 gloomy hero", "Animation, Superheroes", "Medium"),
    "The Lego Ninjago Movie": ("🥷🐉 ninja", "Animation, Action", "Medium"),
    "Storks": ("🐦👶 baby delivery", "Animation, Comedy", "Medium"),
    "Wonder Park": ("🎢🐻‍❄️ magical park", "Animation, Fantasy", "Medium"),
    "Playmobil: The Movie": ("🤖🎶 tiny adventure", "Animation, Fantasy", "Medium"),
    "UglyDolls": ("🌈💖 singing toys", "Animation, Musical", "Medium"),
    "Scooby-Doo": ("🐶👻 mystery machine", "Comedy, Mystery", "Medium"),
    "Scooby-Doo 2: Monsters Unleashed": ("👻🔍 villain museum", "Comedy, Mystery", "Medium"),
    "Fat Albert": ("👨‍🦱 junkyard friends", "Comedy, Family", "Medium"),
    "Garfield: The Movie": ("🐈🍝 lazy cat", "Comedy, Animation", "Medium"),
    "Alvin and the Chipmunks": ("🐿️🎤 singing chipmunks", "Comedy, Family", "Medium"),
    "The Smurfs": ("🔵🍄 tiny blue", "Comedy, Fantasy", "Medium"),
    "The Smurfs 2": ("🗼 mischievous Smurfette", "Comedy, Fantasy", "Medium"),
    "Hop": ("🐰🥁 Easter Bunny", "Comedy, Family", "Medium"),
    "Dora and the Lost City of Gold": ("🗺️🐒 adventure", "Adventure, Family", "Medium"),
    "A Wrinkle in Time": ("🌌✨ dimension travel", "Fantasy, Sci-Fi", "Medium"),
    "Goosebumps": ("👻📚 monster books", "Comedy, Horror", "Medium"),
    "Goosebumps 2: Haunted Halloween": ("🎃👻 living dummies", "Comedy, Horror", "Medium"),
    "Monster Trucks": ("🚛👽 alien truck", "Sci-Fi, Family", "Medium"),
    "Jumanji: Welcome to the Jungle": ("🎮🌳 video game", "Adventure, Comedy", "Medium"),
    "Jumanji: The Next Level": ("🏔️🏜️ game glitch", "Adventure, Comedy", "Medium"),
    "Night at the Museum": ("🌃🦖 living exhibits", "Comedy, Fantasy", "Medium"),
    "Night at the Museum: Battle of the Smithsonian": ("🏛️🚀 historical battle", "Comedy, Fantasy", "Medium"),
    "Mary Poppins": ("☂️🎶 nanny magic", "Musical, Fantasy", "Medium"),
    "Enchanted": (" fairytale city", "Musical, Fantasy", "Medium"),
    "Maleficent": ("😈🏰 sleeping curse", "Fantasy, Dark Fantasy", "Medium"),
    "Beauty and the Beast": ("🥀👑 cursed prince", "Fantasy, Romance", "Medium"),
    "Aladdin": ("🧞‍♂️ magic lamp", "Fantasy, Musical", "Medium"),
    "The Jungle Book": ("🐒🐯 wild boy", "Adventure, Family", "Medium"),
    "Pete's Dragon": ("🐉🌲 boy's friend", "Fantasy, Adventure", "Medium"),
    "Christopher Robin": ("🐻🍯 grown-up friend", "Fantasy, Family", "Medium"),
    "Dumbo": ("🐘👂 flying elephant", "Fantasy, Family", "Medium"),
    "Lady and the Tramp": ("🐶🍝 dog romance", "Romance, Animation", "Medium"),
    "101 Dalmatians": ("🐶🐾 spots fur", "Comedy, Family", "Medium")
}


# ---------- Arcade colour palette ----------
BG      = "#030803"   # near-black CRT
PANEL   = "#061406"
GREEN   = "#39ff14"   # phosphor green
CYAN    = "#00ffff"
MAGENTA = "#ff00ff"
YELLOW  = "#ffee00"
RED     = "#ff2244"
DIMGRN  = "#0d3d0d"


class EmojiGame:
    def __init__(self, root):
        self.root = root
        set_audio_root(root)   # lets the audio system resume music after effects
        self.root.title("🚀 Emoji Movie Guessing Game")
        self.root.configure(bg=BG)
        self.root.resizable(True, True)   # allows maximize button
        self.is_fullscreen = False
        self.root.bind("<F11>", lambda e: self.toggle_fullscreen())
        self.root.bind("<Escape>", lambda e: self.exit_fullscreen())

        # ---------- pick an arcade-ish font that exists on this machine ----------
        families = set(tkfont.families())
        self.ui_font = "Courier New"
        self.font_scale = 1.0
        for name, scale in (("Press Start 2P", 0.62), ("VT323", 1.3),
                            ("Consolas", 1.0), ("Courier New", 1.0)):
            if name in families:
                self.ui_font, self.font_scale = name, scale
                break
        self.emoji_font = "Segoe UI Emoji" if "Segoe UI Emoji" in families else self.ui_font

        # ---------- CORE GAME STATE (unchanged) ----------
        self.time_left = 45
        self.current_question_key = None
        self.current_difficulty = "Easy"
        self.difficulties = ["Easy", "Medium", "Hard"]
        self.difficulty_index = 0
        self.timer_id = None
        self.score = 0 # Initialize score

        self.movies_by_difficulty = {
            "Easy": [k for k, v in movie_data.items() if v[2] == "Easy"],
            "Medium": [k for k, v in movie_data.items() if v[2] == "Medium"],
            "Hard": [k for k, v in movie_data.items() if v[2] == "Hard"]
        }
        self.answered_movies = {
            "Easy": [],
            "Medium": [],
            "Hard": []
        }
        # To determine the total number of questions for the progress bar
        self.total_movies_in_current_difficulty = len(self.movies_by_difficulty[self.current_difficulty])

        # =================== UI ===================
        self.blink_on = True
        self.build_header()

        # ---- HUD: score | level | timer ----
        self.info_frame = tk.Frame(root, bg=BG)
        self.info_frame.pack(pady=(4, 6))

        self.score_label = self.hud_box(self.info_frame, f"SCORE  {self.score:04d}", YELLOW)
        self.diff_label = self.hud_box(self.info_frame, "LEVEL  EASY", CYAN)
        self.timer_label = self.hud_box(self.info_frame, f"TIME  {self.time_left:02d}", YELLOW)

        # ---- Progress bar ----
        self.progress_label = tk.Label(root, text="STAGE PROGRESS", font=self.f(9),
                                       fg=GREEN, bg=BG)
        self.progress_label.pack(pady=(2, 0))

        s = ttk.Style()
        s.theme_use('clam')
        s.configure("TProgressbar", foreground=GREEN, background=GREEN,
                    troughcolor="#0a1a0a", bordercolor=GREEN,
                    lightcolor=GREEN, darkcolor=GREEN)

        self.progress_bar = ttk.Progressbar(root, orient="horizontal", length=420,
                                            mode="determinate", style="TProgressbar")
        self.progress_bar.pack(pady=4)
        self.progress_bar['maximum'] = self.total_movies_in_current_difficulty

        # ---- Emoji "screen" ----
        screen = tk.Frame(root, bg=BG, highlightbackground=CYAN, highlightthickness=2)
        screen.pack(padx=40, pady=(6, 6), fill='x')
        self.title_label = tk.Label(screen, text="▌ GUESS THE MOVIE ▐", font=self.f(9),
                                    fg=MAGENTA, bg=BG)
        self.title_label.pack(pady=(6, 0))
        self.emoji_label = tk.Label(screen, text="", font=(self.emoji_font, 40),
                                    fg=GREEN, bg=BG, wraplength=760, height=2)
        self.emoji_label.pack(pady=(2, 8))

        # ---- Answer display (also accepts the physical keyboard) ----
        entry_row = tk.Frame(root, bg=BG)
        entry_row.pack(padx=40, pady=(4, 2), fill='x')
        tk.Label(entry_row, text="►", font=self.f(18), fg=YELLOW, bg=BG).pack(side=tk.LEFT, padx=(0, 8))
        self.entry = tk.Entry(entry_row, font=(self.ui_font, int(20 * self.font_scale), "bold"),
                              fg=GREEN, bg="#071407", insertbackground=YELLOW,
                              relief="flat", highlightthickness=2,
                              highlightbackground=DIMGRN, highlightcolor=GREEN,
                              justify="center")
        self.entry.pack(side=tk.LEFT, ipady=8, fill='x', expand=True)
        self.entry.bind("<Return>", lambda event: self.check_answer()) # Bind Enter key

        # ---- Action buttons ----
        self.buttons_frame = tk.Frame(root, bg=BG)
        self.buttons_frame.pack(pady=(10, 6))

        self.hint_button = self.make_button("HINT", self.show_hint, accent=CYAN)
        self.submit_button = self.make_button("SUBMIT", self.check_answer, accent=GREEN)
        self.fs_button = self.make_button("FULLSCREEN", self.toggle_fullscreen, accent=MAGENTA)
        self.exit_button = self.make_button("EXIT", root.quit, accent=RED)

        # ---- On-screen keyboard ----
        self.build_keyboard()

        self.entry.focus_set()
        self.blink_cursor()
        self.next_question()

    # ------------------------------------------------------------------
    #  UI helpers
    # ------------------------------------------------------------------
    def f(self, size, bold=True):
        """Font tuple that respects whichever arcade font was found."""
        return (self.ui_font, max(7, int(size * self.font_scale)), "bold" if bold else "normal")

    def hud_box(self, parent, text, color):
        lbl = tk.Label(parent, text=text, font=self.f(13), fg=color, bg=PANEL,
                       highlightbackground=color, highlightthickness=1,
                       padx=16, pady=6, width=14)
        lbl.pack(side=tk.LEFT, padx=10)
        return lbl

    def build_header(self):
        w, h = 880, 96
        c = tk.Canvas(self.root, width=w, height=h, bg=BG, highlightthickness=0)
        c.pack(pady=(6, 0))
        title = "EMOJI MOVIE ARCADE"
        size = int(30 * self.font_scale)
        fnt = (self.ui_font, size, "bold")
        # RGB chromatic aberration: magenta + cyan ghosts behind the green text
        c.create_text(w // 2 - 3, h // 2 - 4, text=title, font=fnt, fill=MAGENTA)
        c.create_text(w // 2 + 3, h // 2 - 4, text=title, font=fnt, fill=CYAN)
        c.create_text(w // 2, h // 2 - 4, text=title, font=fnt, fill=GREEN)
        # CRT scanlines
        for y in range(0, h, 4):
            c.create_line(0, y, w, y, fill="#000000")
        # Insert-coin prompt (blinks)
        self.coin_text = c.create_text(w // 2, h - 8, text=">> INSERT COIN TO START <<",
                                       font=self.f(9), fill=YELLOW)
        self.header_canvas = c

    def blink_cursor(self):
        """Pure-cosmetic blink of the header prompt."""
        self.blink_on = not self.blink_on
        self.header_canvas.itemconfig(self.coin_text, fill=YELLOW if self.blink_on else BG)
        self.root.after(550, self.blink_cursor)

    def toggle_fullscreen(self):
        self.is_fullscreen = not self.is_fullscreen
        self.root.attributes("-fullscreen", self.is_fullscreen)
        self.entry.focus_set()

    def exit_fullscreen(self):
        if self.is_fullscreen:
            self.is_fullscreen = False
            self.root.attributes("-fullscreen", False)

    def make_button(self, text, command, accent=CYAN, bg="#101010"):
        btn = tk.Button(self.buttons_frame, text=text, font=self.f(11), fg=accent, bg=bg,
                        activebackground=accent, activeforeground="#000000",
                        relief="flat", width=10, pady=6,
                        highlightbackground=accent, highlightthickness=2,
                        command=lambda: [play_click_sound(), command()])
        btn.pack(side=tk.LEFT, padx=12)
        btn.bind("<Enter>", lambda e: btn.config(bg=accent, fg="#000000"))
        btn.bind("<Leave>", lambda e: btn.config(bg=bg, fg=accent))
        return btn

    # ---------------- on-screen keyboard ----------------
    def build_keyboard(self):
        kb = tk.Frame(self.root, bg=BG, highlightbackground=DIMGRN, highlightthickness=2)
        kb.pack(pady=(6, 10), padx=30)

        rows = ["1234567890", "QWERTYUIOP", "ASDFGHJKL", "ZXCVBNM", "':.,-&"]
        for chars in rows:
            r = tk.Frame(kb, bg=BG)
            r.pack(pady=2)
            for ch in chars:
                self.make_key(r, ch, lambda c=ch: self.type_char(c))

        bottom = tk.Frame(kb, bg=BG)
        bottom.pack(pady=(2, 6))
        self.make_key(bottom, "⌫ DEL", self.backspace, width=8, accent=YELLOW)
        self.make_key(bottom, "SPACE", lambda: self.type_char(" "), width=20, accent=CYAN)
        self.make_key(bottom, "CLEAR", self.clear_entry, width=8, accent=RED)

    def make_key(self, parent, text, command, width=4, accent=GREEN):
        btn = tk.Button(parent, text=text, font=self.f(12), width=width, pady=4,
                        fg=accent, bg="#0a120a", relief="flat",
                        activebackground=accent, activeforeground="#000000",
                        highlightbackground=accent, highlightthickness=1,
                        takefocus=0,
                        command=lambda: [play_click_sound(), command()])
        btn.pack(side=tk.LEFT, padx=2)
        btn.bind("<Enter>", lambda e: btn.config(bg=accent, fg="#000000"))
        btn.bind("<Leave>", lambda e: btn.config(bg="#0a120a", fg=accent))
        return btn

    def type_char(self, ch):
        self.entry.insert(tk.END, ch)
        self.entry.focus_set()

    def backspace(self):
        text = self.entry.get()
        self.entry.delete(0, tk.END)
        self.entry.insert(0, text[:-1])
        self.entry.focus_set()

    def clear_entry(self):
        self.entry.delete(0, tk.END)
        self.entry.focus_set()

    # ---------------- arcade pop-up (replaces native messagebox) ----------------
    def arcade_popup(self, title, message, kind="info"):
        """Modal neon dialog. Blocks until closed, just like messagebox did."""
        color = {"info": CYAN, "good": GREEN, "bad": RED}.get(kind, CYAN)
        top = tk.Toplevel(self.root)
        top.title(title)
        top.configure(bg=color)
        top.transient(self.root)
        top.resizable(False, False)

        inner = tk.Frame(top, bg=BG)
        inner.pack(padx=3, pady=3)
        tk.Label(inner, text=title.upper(), font=self.f(16), fg=color, bg=BG).pack(padx=50, pady=(22, 8))
        tk.Label(inner, text=message, font=self.f(11), fg="#ffffff", bg=BG,
                 wraplength=440, justify="center").pack(padx=30, pady=(0, 16))

        ok = tk.Button(inner, text="OK", font=self.f(12), width=10, pady=4,
                       fg=color, bg="#101010", relief="flat",
                       activebackground=color, activeforeground="#000000",
                       highlightbackground=color, highlightthickness=2,
                       command=lambda: [play_click_sound(), top.destroy()])
        ok.pack(pady=(0, 20))
        ok.bind("<Enter>", lambda e: ok.config(bg=color, fg="#000000"))
        ok.bind("<Leave>", lambda e: ok.config(bg="#101010", fg=color))

        top.bind("<Return>", lambda e: top.destroy())
        top.bind("<Escape>", lambda e: top.destroy())

        top.update_idletasks()
        x = self.root.winfo_rootx() + (self.root.winfo_width() - top.winfo_width()) // 2
        y = self.root.winfo_rooty() + (self.root.winfo_height() - top.winfo_height()) // 2
        top.geometry(f"+{x}+{y}")

        top.grab_set()
        ok.focus_set()
        top.wait_window()
        self.entry.focus_set()

    # ------------------------------------------------------------------
    #  CORE GAME LOGIC  (same behaviour as your original)
    # ------------------------------------------------------------------
    def get_next_movie(self):
        available_movies = [
            movie for movie in self.movies_by_difficulty[self.current_difficulty]
            if movie not in self.answered_movies[self.current_difficulty]
        ]

        if not available_movies:
            if self.difficulty_index < len(self.difficulties) - 1:
                self.difficulty_index += 1
                self.current_difficulty = self.difficulties[self.difficulty_index]
                self.arcade_popup("Difficulty Up!", f"Moving to {self.current_difficulty} questions!")

                # Play specific sound for medium/hard difficulty
                if self.current_difficulty == "Medium":
                    play_medium_difficulty_sound()
                elif self.current_difficulty == "Hard":
                    play_hard_difficulty_sound()

                self.answered_movies[self.current_difficulty] = [] # Reset answered for new difficulty
                self.total_movies_in_current_difficulty = len(self.movies_by_difficulty[self.current_difficulty]) # Update total for new difficulty
                self.progress_bar['maximum'] = self.total_movies_in_current_difficulty # Update progress bar max
                self.update_progress_bar() # Reset progress bar display

                # Ensure there are movies in the *new* difficulty, otherwise try next
                if not self.movies_by_difficulty[self.current_difficulty]:
                    return self.get_next_movie() # Try next difficulty or end game
                return self.get_next_movie()
            else:
                # All difficulties completed, game over
                self.arcade_popup("Game Over!", "You've answered all questions! Starting over from Easy.")
                play_ending_sound() # Play ending sound
                self.difficulty_index = 0
                self.current_difficulty = self.difficulties[self.difficulty_index]
                self.answered_movies = {d: [] for d in self.difficulties} # Reset all answered movies
                self.score = 0 # Reset score
                self.score_label.config(text=f"SCORE  {self.score:04d}") # Update score display
                self.total_movies_in_current_difficulty = len(self.movies_by_difficulty[self.current_difficulty]) # Update total for restarted Easy
                self.progress_bar['maximum'] = self.total_movies_in_current_difficulty # Update progress bar max
                self.update_progress_bar() # Reset progress bar display

                if not self.movies_by_difficulty[self.current_difficulty]:
                     self.arcade_popup("Error", "No Easy movies found to restart the game!", kind="bad")
                     self.root.quit()
                return self.get_next_movie()

        chosen_movie = random.choice(available_movies)
        self.answered_movies[self.current_difficulty].append(chosen_movie)
        return chosen_movie

    def update_progress_bar(self):
        """Updates the progress bar based on answered movies in current difficulty."""
        current_answered = len(self.answered_movies[self.current_difficulty])
        self.progress_bar['value'] = current_answered


    def next_question(self):
        if self.timer_id:
            self.root.after_cancel(self.timer_id)
            self.timer_id = None

        self.time_left = 45
        self.timer_label.config(text=f"TIME  {self.time_left:02d}", fg=YELLOW)

        # This re-initialization is crucial after changing movie_data
        self.movies_by_difficulty = {
            "Easy": [k for k, v in movie_data.items() if v[2] == "Easy"],
            "Medium": [k for k, v in movie_data.items() if v[2] == "Medium"],
            "Hard": [k for k, v in movie_data.items() if v[2] == "Hard"]
        }

        self.current_question_key = self.get_next_movie()

        emoji, hint_data, difficulty = movie_data[self.current_question_key]
        self.emoji_label.config(text=emoji)
        self.diff_label.config(text=f"LEVEL  {difficulty.upper()}")
        self.entry.delete(0, tk.END)
        self.update_timer()
        self.update_progress_bar() # Ensure progress bar is updated for new question
        self.entry.focus_set()

    def update_timer(self):
        self.time_left -= 1
        # Arcade warning: timer turns red in the last 10 seconds
        self.timer_label.config(text=f"TIME  {max(self.time_left, 0):02d}",
                                fg=RED if self.time_left <= 10 else YELLOW)
        if self.time_left <= 0:
            if self.timer_id:
                self.root.after_cancel(self.timer_id)
                self.timer_id = None
            self.arcade_popup("Time's up!", f"Answer was: {self.current_question_key}", kind="bad")
            play_wrong_sound()
            self.next_question()
        else:
            self.timer_id = self.root.after(1000, self.update_timer)

    def check_answer(self):
        if self.timer_id:
            self.root.after_cancel(self.timer_id)
            self.timer_id = None

        answer = self.entry.get().strip().lower()
        correct = self.current_question_key.lower()
        if answer == correct:
            self.arcade_popup("Correct!", "🎉 Great job!", kind="good")
            play_correct_sound()
            self.score += 1 # Increment score
            self.score_label.config(text=f"SCORE  {self.score:04d}") # Update score display
        else:
            self.arcade_popup("Wrong!", f"❌ The correct answer was: {correct}", kind="bad")
            play_wrong_sound()
        self.next_question()

    def show_hint(self):
        primary_hint = movie_data[self.current_question_key][1].split(',')[0]
        movie_title_parts = self.current_question_key.split(' ')
        first_word_of_title = movie_title_parts[0]

        full_hint = f"Hint: The genre/theme is '{primary_hint}'. The first word of the title is '{first_word_of_title}'."

        self.arcade_popup("Hint", full_hint)

if __name__ == "__main__":
    root = tk.Tk()
    root.geometry(f"880x{min(800, root.winfo_screenheight() - 100)}+200+0")
    game = EmojiGame(root)
    root.mainloop()
