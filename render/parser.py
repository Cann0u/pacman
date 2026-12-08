"""Configuration file parsing and Pydantic validation models for Pac-Man."""

from typing import Any
from dataclasses import dataclass
import json5
from pydantic import (
    BaseModel,
    Field,
    ValidationError,
    ValidationInfo,
    ValidatorFunctionWrapHandler,
    field_validator,
)
from pydantic.fields import FieldInfo
import sys
import os


class ParsingError(Exception):
    """Exception raised when configuration parsing fails."""

    ...


class PathCreator:
    @staticmethod
    def create_path(*args: str) -> str:
        if hasattr(sys, "_MEIPASS"):
            args = (sys._MEIPASS, ) + args
        else:
            args = (os.path.abspath("."),) + args
        return os.path.join(*args)


class Parser:
    """Load and validate the game configuration from a JSON file."""

    def __init__(self, file: str) -> None:
        """Initialize the parser and load configuration with default fallback.

        Args:
            file: Path to the JSON configuration file.
        """
        try:
            with open(PathCreator.create_path(file)) as f:
                if f.name[-5:] != ".json":
                    raise ValueError("Configuration file must be a json file")
                self.info = Info(**json5.load(f))
        except (
            ValidationError,
            ValueError,
            FileNotFoundError,
            TypeError,
            OSError,
        ) as e:
            self.info = Info(
                level=[Level(width=20, height=20) for _ in range(10)]
            )
            print(f"Error while loading configuration file:\n{e}")
        self.info.highscore_filename = PathCreator.create_path(
            self.info.highscore_filename)


@dataclass(order=True)
class Player:
    """Represent a player highscore entry."""

    name: str = ""
    scores: int = 0


class Level(BaseModel):
    """Validate maze dimensions for a single game level."""

    width: int = Field(le=35, ge=11, default=21)
    height: int = Field(le=24, ge=11, default=21)

    @classmethod
    def __field_info(
        cls: type[BaseModel], info: ValidationInfo
    ) -> FieldInfo | None:
        """Return the Pydantic FieldInfo for the field being validated.

        Args:
            info: Validation context containing the field name.

        Returns:
            The corresponding FieldInfo instance, or None if unavailable.
        """
        if info.field_name is None:
            return None
        return cls.model_fields.get(info.field_name)

    @staticmethod
    def __field_fork(field_info: FieldInfo) -> str:
        """Format the lower and upper bound constraints of a field.

        Args:
            field_info: Field metadata object to inspect.

        Returns:
            Human-readable string describing the field's valid range.
        """
        s = ""
        for meta in field_info.metadata:
            if getattr(meta, "ge", None):
                s += f"greater equal to {meta.ge}"
            if getattr(meta, "le", None):
                s += f", lower equal to {meta.le}"
        return s

    @field_validator("*", mode="wrap")
    @classmethod
    def fallback_all(
        cls,
        v: Any,
        handler: ValidatorFunctionWrapHandler,
        info: ValidationInfo,
    ) -> Any:
        """Fall back to the field default when validation fails.

        Args:
            v: Raw input value to validate.
            handler: Inner Pydantic validation handler.
            info: Validation context for the current field.

        Returns:
            The validated value, or the field's default on error.
        """
        try:
            return handler(v)
        except (ValueError, ValidationError):
            field_info = cls.__field_info(info)

            if field_info is None or field_info.is_required():
                raise

            print(
                f"Error while loading {info.field_name}: values ({v}) "
                f"not correct it must be {cls.__field_fork(field_info)}"
            )
            print(f"Loading the default value {field_info.default}\n")
            return field_info.get_default(call_default_factory=True)


class Info(BaseModel):
    highscore_filename: str = Field(default=PathCreator.create_path(
        "score", "score.json"))
    level: list[Level] = Field(min_length=10)
    lives: int = Field(le=10, ge=1, default=3)
    pacgum: int = Field(le=100, ge=1, default=42)
    points_per_pacgum: int = Field(ge=1, le=1000, default=10)
    points_per_super_pacgum: int = Field(ge=5, le=5000, default=50)
    points_per_ghost: int = Field(ge=1, le=10000, default=200)
    seed: int = Field(default=42)
    level_max_time: int = Field(ge=1, le=360, default=180)

    @classmethod
    def __field_info(
        cls: type[BaseModel], info: ValidationInfo
    ) -> FieldInfo | None:
        """Return the Pydantic FieldInfo for the field being validated.

        Args:
            info: Validation context containing the field name.

        Returns:
            The corresponding FieldInfo instance, or None if unavailable.
        """
        if info.field_name is None:
            return None
        return cls.model_fields.get(info.field_name)

    @staticmethod
    def __field_fork(field_info: FieldInfo) -> str:
        """Format the lower and upper bound constraints of a field.

        Args:
            field_info: Field metadata object to inspect.

        Returns:
            Human-readable string describing the field's valid range.
        """
        s = ""
        for meta in field_info.metadata:
            if getattr(meta, "ge", None):
                s += f"greater equal to {meta.ge}"
            if getattr(meta, "le", None):
                s += f", lower equal to {meta.le}"
        return s

    @field_validator("*", mode="wrap")
    @classmethod
    def fallback_all(
        cls,
        v: Any,
        handler: ValidatorFunctionWrapHandler,
        info: ValidationInfo,
    ) -> Any:
        """Pad short level lists and fall back to defaults on validation error.

        Args:
            v: Raw input value to validate.
            handler: Inner Pydantic validation handler.
            info: Validation context for the current field.

        Returns:
            The validated value, padded level list, or field default on error.
        """
        try:
            if info.field_name == "level" and len(v) < 10:
                print(
                    "Error while loading level: it must have minimum 10 level."
                )
                miss = 10 - len(v)
                new_v = [Level(**i) for i in v]
                for i in range(miss):
                    new_v.append(Level(width=20, height=20))
                return new_v
            return handler(v)
        except (ValueError, ValidationError):
            field_info = cls.__field_info(info)

            if field_info is None or field_info.is_required():
                raise

            print(
                f"Error while loading {info.field_name}: values ({v}) "
                f"not correct it must be {cls.__field_fork(field_info)}\n"
            )
            print(f"Loading the default value {field_info.default}\n")
            return field_info.get_default(call_default_factory=True)
