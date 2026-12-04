"""Menu UI components (Image, Text, Button, Menu) for the Pac-Man game."""

from collections.abc import Callable

import pygame


class Image:
    """Represent a scaled image positioned relative to the window."""

    def __init__(
        self,
        image: pygame.surface.Surface,
        coord: tuple[int, int],
        size: float,
    ) -> None:
        """Initialize and scale the image.

        Args:
            image: Raw pygame surface to display.
            coord: Offset coordinates (x, y) relative to the anchor point.
            size: Scaling factor applied to both width and height.
        """
        self.image_raw = image
        self.coord = coord
        self.w, self.h = self.image_raw.get_size()
        self.size = size
        self.image = pygame.transform.scale(
            self.image_raw, (self.w * size, self.h * (size))
        )
        self.w, self.h = self.image.get_size()

    def draw(self, surface: pygame.surface.Surface) -> None:
        """Draw the image centered horizontally and at a quarter height.

        Args:
            surface: Target pygame surface to blit onto.
        """
        w_x, w_y = pygame.display.get_window_size()
        x, y = self.coord
        surface.blit(
            self.image,
            (
                w_x / 2 + x - self.w / 2,
                w_y / 4 + y - self.h / 2,
            ),
        )


class Text:
    """Represent a static text label positioned by window percentages."""

    def __init__(self, text: str, height: int, width: int):
        """Initialize a text element.

        Args:
            text: String content to render.
            height: Vertical position as a percentage of window height.
            width: Horizontal position as a percentage of window width.
        """
        self.text = text
        self.width = width
        self.height = height
        self.focus = False

    def draw(
        self, surface: pygame.surface.Surface, font: pygame.font.Font
    ) -> None:
        """Render and draw the text onto the given surface.

        Args:
            surface: Target pygame surface to blit onto.
            font: Pygame font used to render the text.
        """
        w_x, w_y = pygame.display.get_window_size()
        lenght, height = font.size(self.text)
        if self.focus:
            f_lenght, _f_height = font.size("> ")
            surface.blit(
                font.render("> " + self.text, False, "white"),
                (
                    w_x / (100 / self.width) - lenght / 2 - f_lenght,
                    w_y / (100 / self.height) - height / 2,
                ),
            )
        else:
            surface.blit(
                font.render(self.text, False, "white"),
                (
                    w_x / (100 / self.width) - lenght / 2,
                    w_y / (100 / self.height) - height / 2,
                ),
            )


class Button:
    """Represent an interactive menu button with a callback action."""

    def __init__(
        self, text: str, height: int, width: int, func: Callable[[], object]
    ):
        """Initialize a menu button.

        Args:
            text: Label displayed on the button.
            height: Vertical position as a percentage of window height.
            width: Horizontal position as a percentage of window width.
            func: Callback invoked when the button is activated.
        """
        self.text = text
        self.width = width
        self.height = height
        self.func = func
        self.focus = False

    def draw(
        self, surface: pygame.surface.Surface, font: pygame.font.Font
    ) -> None:
        """Render and draw the button, prefixing it with '>' when focused.

        Args:
            surface: Target pygame surface to blit onto.
            font: Pygame font used to render the button label.
        """
        w_x, w_y = pygame.display.get_window_size()
        lenght, height = font.size(self.text)
        if self.focus:
            f_lenght, _f_height = font.size("> ")
            surface.blit(
                font.render("> " + self.text, False, "white"),
                (
                    w_x / (100 / self.width) - lenght / 2 - f_lenght,
                    w_y / (100 / self.height) - height / 2,
                ),
            )
        else:
            surface.blit(
                font.render(self.text, False, "white"),
                (
                    w_x / (100 / self.width) - lenght / 2,
                    w_y / (100 / self.height) - height / 2,
                ),
            )


class Menu:
    """Manage a navigable screen composed of images, buttons, and texts."""

    def __init__(
        self,
        activate: bool,
        surface: pygame.surface.Surface,
        font: pygame.font.Font,
        file: str | None,
    ) -> None:
        """Initialize an empty menu screen.

        Args:
            activate: Whether the menu is initially active.
            surface: Target pygame surface for rendering.
            font: Pygame font used for buttons and text labels.
            file: Optional path to an associated file (e.g. highscores).
        """
        self.state = activate
        self.images: list[Image] = []
        self.button: list[Button] = []
        self.focus = 0
        self.font = font
        self.end = False
        self.surface = surface
        self.text: list[Text] = []

    def loop(self) -> None:
        """Update menu state each frame (no-op)."""
        pass

    def add_button(self, button: Button) -> None:
        """Append a button to the menu.

        Args:
            button: Button instance to add.
        """
        self.button.append(button)

    def add_image(self, image: Image) -> None:
        """Append an image to the menu.

        Args:
            image: Image instance to add.
        """
        self.images.append(image)

    def add_text(self, text: Text) -> None:
        """Append a text label to the menu.

        Args:
            text: Text instance to add.
        """
        self.text.append(text)

    def event(self, event: pygame.event.Event) -> None:
        """Handle keyboard navigation (Up/Down) and selection (Space).

        Args:
            event: Pygame event to process.
        """
        self.button[self.focus].focus = True
        if event.type == pygame.KEYDOWN:
            match event.key:
                case pygame.K_DOWN:
                    self.button[self.focus].focus = False
                    self.focus = (self.focus + 1) % len(self.button)
                    self.button[self.focus].focus = True
                case pygame.K_UP:
                    self.button[self.focus].focus = False
                    if self.focus == 0:
                        self.focus = len(self.button) - 1
                    else:
                        self.focus = self.focus - 1
                        self.button[self.focus].focus = True
                case pygame.K_SPACE:
                    self.button[self.focus].func()

    def draw(self) -> None:
        """Draw all images, buttons, and text labels in the menu."""
        for img in self.images:
            img.draw(self.surface)
        for button in self.button:
            button.draw(self.surface, self.font)
        for text in self.text:
            text.draw(self.surface, self.font)
