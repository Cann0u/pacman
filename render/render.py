"""Rendering and main application loop for the Pac-Man game."""

import json5
import pygame
from typing import Dict, List, Any

from game.game import End, Game, GameError

from .menu import Button, Image, Menu, Text
from .parser import Parser, PathCreator
from .sprites import Sprites
import sys


class Render:
    """Manage the pygame window, state transitions, and main game loop."""

    def __init__(self, file: str) -> None:
        """Initialize pygame, display surface, assets, and initial menu.

        Args:
            file: Path to the JSON configuration file.
        """
        pygame.init()
        info = pygame.display.Info()
        self.surface = pygame.display.set_mode(
            (info.current_w, info.current_h)
        )
        self.sprites = Sprites()
        pygame.display.set_caption("PACMAN")
        self.parser = Parser(file)
        self.run = True
        self.font = pygame.font.Font(
            PathCreator.create_path(
                    "font",
                    "ARCADE_I.TTF"),
            32)
        self.menu = Menu(
            True,
            self.surface,
            self.font,
            self.parser.info.highscore_filename,
        )
        self.state: Menu | Game | End = self.menu
        self.clock = pygame.time.Clock()

    def on_event(self, event: pygame.event.Event) -> None:
        """Handle a pygame event and forward it to the active state.

        Args:
            event: The pygame event to process.
        """
        if event.type == pygame.QUIT:
            self.run = False
        self.state.event(event)

    def on_render(self) -> None:
        """Draw the active state and cap the frame rate to 60 FPS."""
        self.state.draw()
        self.clock.tick(60)

    def launch1(self) -> None:
        """Start a new single-player game."""
        self.state = Game(
            1, True, self.surface, self.font, self.parser.info, self.sprites
        )

    def launch2(self) -> None:
        """Start a new two-player game."""
        self.state = Game(
            2, True, self.surface, self.font, self.parser.info, self.sprites
        )

    def skip(self) -> None:
        """Do nothing; placeholder callback."""
        pass

    def highscore(self) -> None:
        """Display the highscore menu loaded from the highscore file."""
        self.state = Menu(
            True,
            self.surface,
            self.font,
            self.parser.info.highscore_filename,
        )
        self.state.add_text(Text("HIGHSCORE :", 13, 50))
        try:
            with open(self.parser.info.highscore_filename, "r") as file:
                dict = json5.load(file)
                new_dict: Dict[str, List[Any]] = {
                    "hi_score": []}
                for i, user in enumerate(dict["hi_score"]):
                    try:
                        if len(new_dict["hi_score"]) >= 10:
                            break
                        user["scores"] = int(user["scores"])
                        if (len(user["name"]) <= 10
                                and user["name"].replace(" ", "").isalnum()):
                            new_dict["hi_score"].append(user)
                    except ValueError as e:
                        print(
                            f"Unexpected value {e}"
                        )
                for i, user in enumerate(new_dict["hi_score"]):
                    if user["scores"] < 0:
                        self.state.add_text(
                            Text(
                                f" {user['name']} : ERROR",
                                20 + 7 * i,
                                50,
                            )
                        )

                    else:
                        self.state.add_text(
                            Text(
                                f"{user['name']} : {user['scores']}",
                                20 + 7 * i,
                                50,
                            )
                        )
            with open(self.parser.info.highscore_filename, "w") as file:
                import json
                json.dump(new_dict, file, indent=4)
        except (FileNotFoundError, PermissionError, ValueError, KeyError) as e:
            print(e)
        self.state.add_button(Button("BACK", 90, 50, self.start))

    def info(self) -> None:
        """Display the controls and game rules screen."""
        self.state = Menu(True, self.surface, self.font, None)
        texts = [
            "Welcome to pacman.",
            "use wasd to move or arrows (player 2):",
            "'w' | 'up' go up",
            "'a' | 'left' go left",
            "'s' | 'down' go down",
            "'d' | 'right' go right",
            "",
            "'Esc' | 'Pause Screen'",
            "",
            "like the real pacman you die if you hit a ghost",
            "or if the time expire.",
            "Your goal was to eat every pacgum in the level,",
            "and finish all the level.",
            "Have fun.",
        ]
        for i, text in enumerate(texts):
            self.state.add_text(Text(text, 20 + 5 * i, 50))
        self.state.add_button(Button("BACK", 90, 50, self.start))

    def start(self) -> None:
        """Build and display the main menu."""
        self.state = Menu(
            True,
            self.surface,
            self.font,
            self.parser.info.highscore_filename,
        )
        self.state.add_button(Button("1 PLAYER", 45, 50, self.launch1))
        self.state.add_button(Button("2 PLAYERS", 55, 50, self.launch2))
        self.state.add_button(Button("INFO", 65, 50, self.info))
        self.state.add_button(Button("HIGHSCORE", 75, 50, self.highscore))
        self.state.add_button(Button("EXIT", 85, 50, self.quit))
        try:
            self.state.add_image(
                Image(
                    pygame.image.load(
                        PathCreator.create_path("sprite", "canvas.png")
                        ),
                    (0, 0),
                    1.5
                    )
            )
        except (FileNotFoundError, PermissionError) as e:
            print(f"ERROR while starting game: {e}")
            sys.exit(1)

    def on_loop(self) -> None:
        """Update the active state and handle state transitions."""
        self.state.loop()
        if self.state.end:
            if isinstance(self.state, Game):
                if self.state.end == "end":
                    self.state = End(self.state, False)
                elif self.state.end == "win":
                    self.state = End(self.state, True)
                elif self.state.end == "quit":
                    self.start()
                return
            if isinstance(self.state, End):
                self.start()
                return

    def on_exec(self) -> None:
        """Run the main application loop until exit or fatal GameError."""
        self.start()
        while self.run:
            try:
                for event in pygame.event.get():
                    self.on_event(event)
                self.on_loop()
            except GameError as e:
                print(e)
                return
            self.surface.fill("black")
            self.on_render()
            pygame.display.update()

    def quit(self) -> None:
        """Stop the main application loop."""
        self.run = False
