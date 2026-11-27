import json5
from pydantic import (
    BaseModel,
    Field,
    field_validator,
    ValidatorFunctionWrapHandler,
    ValidationInfo,
    ValidationError,
)
from pydantic.fields import FieldInfo
from typing import Any, List, Optional


class ParsingError(Exception):
    ...

class Parser:
    def __init__(self, file: str) -> None:
        try:
            with open(file) as f:
                self.info = Info(**json5.load(f))
        except Exception as e:
            self.info = Info(
                level=[Level(width=20, height=20) for _ in range(10)]
            )
            print(f"Error while loading configuration file:\n{e}")


class Level(BaseModel):
    width: int = Field(le=35, ge=11, default=21)
    height: int = Field(le=24, ge=11, default=21)

    @staticmethod
    def __field_info(
            cls: type[BaseModel], info: ValidationInfo
    ) -> Optional[FieldInfo]:
        if info.field_name is None:
            return None
        return cls.model_fields.get(info.field_name)


    @staticmethod
    def __field_fork(field_info: FieldInfo):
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
        try:
            return handler(v)
        except (ValueError, ValidationError) as e:
            field_info = cls.__field_info(cls, info)
            print(f"Error while loading {info.field_name}: values ({v}) not correct it must be {cls.__field_fork(field_info)}")
            print(f"Loading the default value {field_info.default}\n")

            if field_info is None or field_info.is_required():
                raise

            return field_info.get_default(call_default_factory=True)


class Info(BaseModel):
    highscore_filename: str = Field(default="score/score.json")
    level: List[Level] = Field(min_length=10)
    lives: int = Field(le=10, ge=1, default=3)
    pacgum: int = Field(le=100, ge=1, default=42)
    points_per_pacgum: int = Field(ge=1, le=1000, default=10)
    points_per_super_pacgum: int = Field(ge=5, le=5000, default=50)
    points_per_ghost: int = Field(ge=1, le=10000, default=200)
    seed: int = Field(default=42)
    level_max_time: int = Field(ge=1, le=360, default=90)

    @staticmethod
    def __field_info(
            cls: type[BaseModel], info: ValidationInfo
    ) -> Optional[FieldInfo]:
        if info.field_name is None:
            return None
        return cls.model_fields.get(info.field_name)

    @staticmethod
    def __field_fork(field_info: FieldInfo):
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
        try:
            if info.field_name == "level" and len(v) < 10:
                print("Error while loading level: it must have minimum 10 level.")
                miss = 10 - len(v)
                new_v = [Level(**i) for i in v]
                for i in range(miss):
                    new_v.append(Level(width=20, height=20))
                return new_v
            return handler(v)
        except (ValueError, ValidationError) as e:
            field_info = cls.__field_info(cls, info)
            print(f"Error while loading {info.field_name}: values ({v}) not correct it must be {cls.__field_fork(field_info)}\n")
            print(f"Loading the default value {field_info.default}\n")

            if field_info is None or field_info.is_required():
                raise

            return field_info.get_default(call_default_factory=True)
