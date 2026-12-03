import json5
import pygame

from game.game import End, Game, GameError

from .menu import Button, Image, Menu, Text
from .parser import Parser
from .sprites import Sprites


class Render:
    def __init__(self, file: str) -> None:
        pygame.init()
        info = pygame.display.Info()
        self.surface = pygame.display.set_mode(
            (info.current_w, info.current_h)
        )
        self.sprites = Sprites()
        pygame.display.set_caption("PACMAN")
        self.parser = Parser(file)
        self.run = True
        self.font = pygame.font.Font("font/ARCADE_N.TTF", 32)
        self.menu = Menu(
            True,
            self.surface,
            self.font,
            self.parser.info.highscore_filename,
        )
        self.state: Menu | Game | End = self.menu
        self.clock = pygame.time.Clock()

    def on_event(self, event: pygame.event.Event) -> None:
        if event.type == pygame.QUIT:
            self.run = False
        self.state.event(event)

    def on_render(self) -> None:
        self.state.draw()
        self.clock.tick(60)

    def launch1(self) -> None:
        self.state = Game(
            1, True, self.surface, self.font, self.parser.info, self.sprites
        )

    def launch2(self) -> None:
        self.state = Game(
            2, True, self.surface, self.font, self.parser.info, self.sprites
        )

    def skip(self) -> None:
        pass

    def highscore(self) -> None:
        self.state = Menu(
            True,
            self.surface,
            self.font,
            self.parser.info.highscore_filename,
        )
        self.state.add_text(Text("HIGHSCORE :", 13, 50))
        try:
            with open(self.parser.info.highscore_filename) as file:
                dict = json5.load(file)
                for i, user in enumerate(dict["hi_score"]):

                    if user['scores'] < 0:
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
        except (FileNotFoundError, PermissionError, ValueError, KeyError) as e:
            print(e)
        self.state.add_button(Button("BACK", 90, 50, self.start))

    def info(self) -> None:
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
        self.state.add_image(
            Image(pygame.image.load("sprite/canvas.png"), (0, 0), 1.5)
        )

    def on_loop(self) -> None:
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
        self.run = False
