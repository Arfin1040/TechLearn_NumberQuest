import random
import json
import os

from kivy.app import App
from kivy.core.window import Window
from kivy.metrics import dp
from kivy.utils import get_color_from_hex
from kivy.core.audio import SoundLoader
from kivy.clock import Clock
from kivy.animation import Animation

from kivy.graphics import Color, RoundedRectangle, Line
from kivy.uix.image import Image
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.label import Label
from kivy.uix.button import Button
from kivy.uix.textinput import TextInput
from kivy.uix.scrollview import ScrollView
from kivy.uix.anchorlayout import AnchorLayout


# ==========================================
# TECHLEARN GAMES - NUMBER QUEST
# ==========================================

BG = get_color_from_hex("#080D1B")
PANEL = get_color_from_hex("#111A35")
CARD = get_color_from_hex("#1B294B")

PURPLE = get_color_from_hex("#7955FF")
BLUE = get_color_from_hex("#287BFF")
CYAN = get_color_from_hex("#35DDF2")

WHITE = get_color_from_hex("#FFFFFF")
MUTED = get_color_from_hex("#C0CAE0")

GREEN = get_color_from_hex("#38E69B")
RED = get_color_from_hex("#FF5876")
YELLOW = get_color_from_hex("#FFD66B")

Window.clearcolor = BG


# ==========================================
# NEON PANEL
# ==========================================

class NeonPanel(BoxLayout):

    def __init__(self, **kwargs):
        super().__init__(**kwargs)

        self.orientation = "vertical"

        with self.canvas.before:
            Color(*PANEL)
            self.bg = RoundedRectangle(
                pos=self.pos,
                size=self.size,
                radius=[dp(22)]
            )

        with self.canvas.after:
            Color(*BLUE)
            self.border = Line(
                rounded_rectangle=(
                    self.x, self.y,
                    self.width, self.height,
                    dp(22)
                ),
                width=1.5
            )

        self.bind(
            pos=self.update_canvas,
            size=self.update_canvas
        )

    def update_canvas(self, *args):
        self.bg.pos = self.pos
        self.bg.size = self.size

        self.border.rounded_rectangle = (
            self.x, self.y,
            self.width, self.height,
            dp(22)
        )


# ==========================================
# NEON BUTTON
# ==========================================

class NeonButton(Button):

    def __init__(self, fill_color=BLUE, **kwargs):
        super().__init__(**kwargs)

        self.background_normal = ""
        self.background_down = ""
        self.background_color = (0, 0, 0, 0)

        self.color = WHITE
        self.bold = True
        self.font_size = dp(17)

        self.fill_color = fill_color

        with self.canvas.before:
            Color(*self.fill_color)
            self.shape = RoundedRectangle(
                pos=self.pos,
                size=self.size,
                radius=[dp(14)]
            )

        self.bind(
            pos=self.update_shape,
            size=self.update_shape
        )

        self.bind(on_press=self.animate_button)
        self.bind(on_press=self.play_click)

    def update_shape(self, *args):
        self.shape.pos = self.pos
        self.shape.size = self.size

    def animate_button(self, *args):
        Animation.cancel_all(self, "opacity")
        self.opacity = 0.75

        Animation(
            opacity=1,
            duration=0.15
        ).start(self)

    def play_click(self, *args):
        app = App.get_running_app()
        if app:
            app.play_sound("click")


# ==========================================
# MAIN APPLICATION
# ==========================================

class NumberQuestApp(App):

    # ======================================
    # BUILD APPLICATION
    # ======================================

    def build(self):
        self.title = "TECHLEARN GAMES - NUMBER QUEST"

        self.score = 0
        self.high_score = self.load_high_score()

        self.level = "EASY"
        self.secret_number = 0
        self.attempts = 0
        self.max_attempts = 7
        self.max_number = 20

        self.sounds = {}
        self.background_music = None

        self.sound_enabled = True
        self.music_enabled = True

        self.load_sounds()

        self.root_layout = BoxLayout(
            orientation="vertical",
            padding=[dp(12), dp(8), dp(12), dp(8)],
            spacing=dp(8)
        )

        self.show_splash()
        return self.root_layout

    # ======================================
    # SPLASH SCREEN
    # ======================================

    def show_splash(self):
        self.root_layout.clear_widgets()

        base_path = os.path.dirname(os.path.abspath(__file__))
        logo_path = os.path.join(base_path, "assets", "logo.png")

        if os.path.isfile(logo_path):
            logo = Image(
                source=logo_path,
                size_hint=(1, 1),
                fit_mode="contain"
            )
            self.root_layout.add_widget(logo)
        else:
            self.root_layout.add_widget(
                self.make_label("NUMBER QUEST", 38, CYAN, 100)
            )
            print("ERROR: logo.png not found:", logo_path)

        Clock.schedule_once(self.finish_splash, 3)

    def finish_splash(self, dt):
        print("SPLASH FINISHED")
        self.show_home()
        print("HOME SCREEN LOADED")

    # ======================================
    # LOAD AUDIO FILES
    # ======================================

    def load_sounds(self):
        base_path = os.path.dirname(os.path.abspath(__file__))
        sound_folder = os.path.join(base_path, "assets")

        sound_names = ["click", "win", "wrong", "gameover"]

        print("\n===== NUMBER QUEST AUDIO =====")

        if not os.path.isdir(sound_folder):
            print("ERROR: Assets folder not found!")
            print(sound_folder)
            return

        for name in sound_names:
            sound_path = os.path.join(sound_folder, name + ".wav")

            if not os.path.isfile(sound_path):
                print("MISSING SOUND:", name)
                continue

            try:
                sound = SoundLoader.load(sound_path)

                if sound:
                    sound.volume = 0.8
                    self.sounds[name] = sound
                    print("LOADED:", name)
                else:
                    print("FAILED:", name)

            except Exception as error:
                print("AUDIO ERROR:", name, error)

        music_path = os.path.join(sound_folder, "background.wav")

        if os.path.isfile(music_path):
            try:
                self.background_music = SoundLoader.load(music_path)

                if self.background_music:
                    self.background_music.loop = True
                    self.background_music.volume = 0.25
                    print("LOADED: background music")
                else:
                    print("BACKGROUND MUSIC FAILED")

            except Exception as error:
                print("MUSIC ERROR:", error)
        else:
            print("MISSING: background.wav")

        print("==============================\n")

    # ======================================
    # PLAY SOUND EFFECT
    # ======================================

    def play_sound(self, name):
        if not self.sound_enabled:
            return

        sound = self.sounds.get(name)
        if sound is None:
            return

        try:
            sound.stop()
            sound.play()
        except Exception as error:
            print("PLAYBACK ERROR:", name, error)

    # ======================================
    # BACKGROUND MUSIC CONTROL
    # ======================================

    def play_background_music(self):
        if not self.music_enabled or self.background_music is None:
            return

        try:
            if self.background_music.state != "play":
                self.background_music.play()
        except Exception as error:
            print("BACKGROUND MUSIC ERROR:", error)

    def stop_background_music(self):
        if self.background_music is None:
            return

        try:
            self.background_music.stop()
        except Exception as error:
            print("MUSIC STOP ERROR:", error)

    # ======================================
    # LOAD HIGH SCORE
    # ======================================

    def load_high_score(self):
        path = os.path.join(
            self.user_data_dir,
            "number_quest_score.json"
        )

        try:
            with open(path, "r") as file:
                data = json.load(file)
            return int(data.get("high_score", 0))

        except (OSError, ValueError, TypeError, json.JSONDecodeError):
            return 0

    # ======================================
    # SAVE HIGH SCORE
    # ======================================

    def save_high_score(self):
        path = os.path.join(
            self.user_data_dir,
            "number_quest_score.json"
        )

        try:
            os.makedirs(self.user_data_dir, exist_ok=True)

            with open(path, "w") as file:
                json.dump({"high_score": self.high_score}, file)

        except OSError:
            print("Unable to save high score.")

    # ======================================
    # LABEL
    # ======================================

    def make_label(
        self,
        text,
        size=20,
        color=WHITE,
        height=45,
        markup=False
    ):
        label = Label(
            text=str(text),
            font_size=dp(size),
            color=color,
            markup=markup,
            halign="center",
            valign="middle",
            size_hint=(1, None),
            height=dp(height),
            padding=(dp(5), dp(4))
        )

        label.bind(
            width=lambda instance, value: setattr(
                instance,
                "text_size",
                (max(0, value - dp(10)), None)
            )
        )

        return label

    # ======================================
    # HEADER
    # ======================================

    def add_header(self):
        # No header text on any screen.
        pass

    # ======================================
    # FOOTER
    # ======================================

    def add_footer(self):
        self.root_layout.add_widget(
            self.make_label(
                "DEVELOPED BY TECHLEARN",
                9,
                MUTED,
                24
            )
        )

    # ======================================
    # CREATE PANEL
    # ======================================

    def create_panel(self):
        return NeonPanel(
            orientation="vertical",
            spacing=dp(8),
            padding=dp(12),
            size_hint=(1, None)
        )

    # ======================================
    # SCREEN + VERTICAL CENTERING
    # ======================================

    def show_screen(self, panel):
        self.root_layout.clear_widgets()
        self.add_header()

        # Let the panel height fit all its contents.
        panel.size_hint = (1, None)
        panel.bind(minimum_height=panel.setter("height"))

        # ScrollView keeps the screen usable on smaller devices.
        area = ScrollView(
            size_hint=(1, 1),
            do_scroll_x=False,
            do_scroll_y=True,
            bar_width=dp(4)
        )

        # AnchorLayout centres short panels vertically.
        # If a panel is taller than the available area,
        # it keeps its natural height and can be scrolled.
        center_holder = AnchorLayout(
            anchor_x="center",
            anchor_y="center",
            size_hint=(1, None)
        )

        def update_holder_height(*args):
            center_holder.height = max(panel.height, area.height)

        panel.bind(height=update_holder_height)
        area.bind(height=update_holder_height)

        center_holder.add_widget(panel)
        area.add_widget(center_holder)

        panel.opacity = 0

        self.root_layout.add_widget(area)
        self.add_footer()

        Clock.schedule_once(update_holder_height, 0)

        Animation(
            opacity=1,
            duration=0.4,
            transition="out_quad"
        ).start(panel)

    # ======================================
    # HOME SCREEN
    # ======================================

    def show_home(self):
        self.play_background_music()

        panel = self.create_panel()

        panel.add_widget(
            self.make_label("WELCOME TO", 19, CYAN, 35)
        )

        panel.add_widget(
            self.make_label("NUMBER QUEST", 42, WHITE, 65, True)
        )

        panel.add_widget(
            self.make_label(
                "Can you find the secret number?",
                18,
                MUTED,
                40
            )
        )

        panel.add_widget(
            self.make_label(
                "Use your logic. Follow the hints.",
                16,
                PURPLE,
                35
            )
        )

        panel.add_widget(
            self.make_label(
                f"YOUR TOTAL SCORE: {self.score}",
                18,
                YELLOW,
                42
            )
        )

        panel.add_widget(
            self.make_label(
                f"BEST SCORE: {self.high_score}",
                20,
                GREEN,
                45
            )
        )

        start = NeonButton(
            text="START GAME",
            fill_color=PURPLE,
            size_hint=(1, None),
            height=dp(58)
        )
        start.bind(on_release=lambda x: self.show_levels())
        panel.add_widget(start)

        settings = NeonButton(
            text="SETTINGS",
            fill_color=CARD,
            size_hint=(1, None),
            height=dp(48)
        )
        settings.bind(on_release=lambda x: self.show_settings())
        panel.add_widget(settings)

        self.show_screen(panel)

    # ======================================
    # SETTINGS SCREEN
    # ======================================

    def show_settings(self):
        self.play_background_music()

        panel = self.create_panel()

        panel.add_widget(
            self.make_label("GAME SETTINGS", 32, CYAN, 60, True)
        )

        panel.add_widget(
            self.make_label(
                "Customize your gaming experience",
                16,
                MUTED,
                40
            )
        )

        music_text = "MUSIC: ON" if self.music_enabled else "MUSIC: OFF"
        music_color = GREEN if self.music_enabled else RED

        music_button = NeonButton(
            text=music_text,
            fill_color=music_color,
            size_hint=(1, None),
            height=dp(60)
        )
        music_button.bind(on_release=lambda x: self.toggle_music())
        panel.add_widget(music_button)

        sound_text = (
            "SOUND EFFECTS: ON"
            if self.sound_enabled
            else "SOUND EFFECTS: OFF"
        )
        sound_color = GREEN if self.sound_enabled else RED

        sound_button = NeonButton(
            text=sound_text,
            fill_color=sound_color,
            size_hint=(1, None),
            height=dp(60)
        )
        sound_button.bind(on_release=lambda x: self.toggle_sound())
        panel.add_widget(sound_button)

        back = NeonButton(
            text="BACK TO HOME",
            fill_color=PURPLE,
            size_hint=(1, None),
            height=dp(52)
        )
        back.bind(on_release=lambda x: self.show_home())
        panel.add_widget(back)

        self.show_screen(panel)

    # ======================================
    # TOGGLE MUSIC
    # ======================================

    def toggle_music(self):
        self.music_enabled = not self.music_enabled

        if self.music_enabled:
            self.play_background_music()
        else:
            self.stop_background_music()

        self.show_settings()

    # ======================================
    # TOGGLE SOUND
    # ======================================

    def toggle_sound(self):
        self.sound_enabled = not self.sound_enabled
        self.show_settings()

    # ======================================
    # LEVEL SELECTION
    # ======================================

    def show_levels(self):
        self.play_background_music()

        panel = self.create_panel()

        panel.add_widget(
            self.make_label("SELECT YOUR LEVEL", 30, WHITE, 55, True)
        )

        panel.add_widget(
            self.make_label("Choose your challenge!", 16, MUTED, 35)
        )

        levels = [
            ("EASY", "1 - 20  |  7 Attempts", GREEN),
            ("MEDIUM", "1 - 50  |  7 Attempts", BLUE),
            ("HARD", "1 - 100  |  8 Attempts", PURPLE)
        ]

        for name, details, color in levels:
            btn = NeonButton(
                text=f"{name}\n{details}",
                fill_color=color,
                size_hint=(1, None),
                height=dp(75)
            )
            btn.bind(
                on_release=lambda instance, n=name: self.start_game(n)
            )
            panel.add_widget(btn)

        back = NeonButton(
            text="BACK TO HOME",
            fill_color=CARD,
            size_hint=(1, None),
            height=dp(48)
        )
        back.bind(on_release=lambda x: self.show_home())
        panel.add_widget(back)

        self.show_screen(panel)

    # ======================================
    # START GAME
    # ======================================

    def start_game(self, level):
        self.play_background_music()
        self.level = level

        if level == "EASY":
            self.max_number = 20
            self.max_attempts = 7
        elif level == "MEDIUM":
            self.max_number = 50
            self.max_attempts = 7
        else:
            self.max_number = 100
            self.max_attempts = 8

        self.secret_number = random.randint(1, self.max_number)
        self.attempts = 0

        self.show_game()

    # ======================================
    # GAME SCREEN
    # ======================================

    def show_game(self):
        self.play_background_music()

        panel = self.create_panel()

        panel.add_widget(
            self.make_label(
                f"{self.level} MODE",
                28,
                CYAN,
                48,
                True
            )
        )

        panel.add_widget(
            self.make_label(
                f"Guess a number between 1 and {self.max_number}",
                17,
                MUTED,
                40
            )
        )

        panel.add_widget(
            self.make_label("ENTER YOUR GUESS", 17, PURPLE, 35)
        )

        self.guess_input = TextInput(
            hint_text="Type your number here...",
            multiline=False,
            input_filter="int",
            halign="center",
            font_size=dp(25),
            size_hint=(1, None),
            height=dp(55),
            background_normal="",
            background_active="",
            background_color=CARD,
            foreground_color=WHITE,
            cursor_color=CYAN,
            padding=[dp(10), dp(12)]
        )
        self.guess_input.bind(on_text_validate=self.check_guess)
        panel.add_widget(self.guess_input)

        guess_button = NeonButton(
            text="CHECK NUMBER",
            fill_color=PURPLE,
            size_hint=(1, None),
            height=dp(55)
        )
        guess_button.bind(on_release=self.check_guess)
        panel.add_widget(guess_button)

        self.hint_label = self.make_label(
            "Your hint will appear here!",
            17,
            YELLOW,
            45
        )
        panel.add_widget(self.hint_label)

        self.attempt_label = self.make_label(
            f"Attempts: 0 / {self.max_attempts}",
            16,
            WHITE,
            35
        )
        panel.add_widget(self.attempt_label)

        back_button = NeonButton(
            text="BACK TO LEVELS",
            fill_color=CARD,
            size_hint=(1, None),
            height=dp(48)
        )
        back_button.bind(on_release=lambda x: self.show_levels())
        panel.add_widget(back_button)

        self.show_screen(panel)

    # ======================================
    # CHECK GUESS
    # ======================================

    def check_guess(self, instance):
        value = self.guess_input.text.strip()

        if not value:
            self.hint_label.text = "Please enter a number!"
            self.hint_label.color = RED
            return

        try:
            guess = int(value)
        except ValueError:
            self.hint_label.text = "Enter a valid number!"
            self.hint_label.color = RED
            return

        if guess < 1 or guess > self.max_number:
            self.hint_label.text = (
                f"Enter between 1 and {self.max_number}!"
            )
            self.hint_label.color = RED
            return

        self.attempts += 1
        self.attempt_label.text = (
            f"Attempts: {self.attempts} / {self.max_attempts}"
        )

        if guess == self.secret_number:
            self.score += 10
            new_record = self.score > self.high_score

            if new_record:
                self.high_score = self.score
                self.save_high_score()

            self.play_sound("win")

            message = (
                "NEW HIGH SCORE! Congratulations!"
                if new_record
                else "Correct! You found the secret number!"
            )
            self.show_result(True, message)

        elif self.attempts >= self.max_attempts:
            self.play_sound("gameover")
            self.show_result(
                False,
                f"Game Over! The number was {self.secret_number}"
            )

        elif guess < self.secret_number:
            self.play_sound("wrong")
            self.hint_label.text = "TOO LOW! Try a HIGHER number."
            self.hint_label.color = CYAN
            self.guess_input.text = ""

        else:
            self.play_sound("wrong")
            self.hint_label.text = "TOO HIGH! Try a LOWER number."
            self.hint_label.color = PURPLE
            self.guess_input.text = ""

    # ======================================
    # RESULT SCREEN
    # ======================================

    def show_result(self, won, message):
        self.stop_background_music()

        panel = self.create_panel()

        if won:
            title = "YOU WIN!"
            color = GREEN
        else:
            title = "GAME OVER"
            color = RED

        result_title = self.make_label(
            title,
            38,
            color,
            70,
            True
        )
        panel.add_widget(result_title)

        if won:
            result_title.opacity = 0
            Animation(
                opacity=1,
                duration=0.6,
                transition="out_back"
            ).start(result_title)

        panel.add_widget(
            self.make_label(message, 18, WHITE, 65)
        )

        panel.add_widget(
            self.make_label(
                f"Attempts Used: {self.attempts}",
                17,
                MUTED,
                35
            )
        )

        panel.add_widget(
            self.make_label(
                f"YOUR SCORE: {self.score}",
                21,
                YELLOW,
                45
            )
        )

        panel.add_widget(
            self.make_label(
                f"BEST SCORE: {self.high_score}",
                19,
                GREEN,
                40
            )
        )

        again = NeonButton(
            text="PLAY AGAIN",
            fill_color=PURPLE,
            size_hint=(1, None),
            height=dp(55)
        )
        again.bind(on_release=lambda x: self.start_game(self.level))
        panel.add_widget(again)

        levels = NeonButton(
            text="CHANGE LEVEL",
            fill_color=BLUE,
            size_hint=(1, None),
            height=dp(50)
        )
        levels.bind(on_release=lambda x: self.show_levels())
        panel.add_widget(levels)

        home = NeonButton(
            text="HOME",
            fill_color=CARD,
            size_hint=(1, None),
            height=dp(45)
        )
        home.bind(on_release=lambda x: self.show_home())
        panel.add_widget(home)

        self.show_screen(panel)


# ==========================================
# RUN APPLICATION
# ==========================================

if __name__ == "__main__":
    NumberQuestApp().run()