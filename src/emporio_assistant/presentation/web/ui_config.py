"""Identidade da página e personas de demonstração, lidas de um arquivo JSON."""

from pathlib import Path
from typing import Annotated

from pydantic import BaseModel, ConfigDict, Field, ValidationError

from ..config import ConfigError

HexColor = Annotated[str, Field(pattern=r"^#[0-9a-fA-F]{6}$")]
ThemeName = Annotated[str, Field(pattern=r"^[a-z][a-z-]{0,30}$")]


class _Strict(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True)


class Persona(_Strict):
    key: str = Field(pattern=r"^[a-z0-9-]{1,30}$")
    label: str = Field(min_length=1, max_length=40)
    customer_id: int = Field(ge=1)  # fica no servidor
    hint: str = Field(max_length=160)
    suggestions: tuple[str, ...] = Field(default=(), max_length=8)


class UiConfig(_Strict):
    store_name: str = Field(min_length=1, max_length=80)
    tagline: str = Field(max_length=120)
    assistant_name: str = Field(min_length=1, max_length=40)
    greeting: str = Field(min_length=1, max_length=400)
    notice: str = Field(min_length=1, max_length=400)
    theme: dict[ThemeName, HexColor]
    personas: tuple[Persona, ...] = Field(min_length=1, max_length=6)

    def persona(self, key: str) -> Persona | None:
        return next((persona for persona in self.personas if persona.key == key), None)


def load_ui_config(path: Path) -> UiConfig:
    try:
        config = UiConfig.model_validate_json(path.read_text(encoding="utf-8"))
    except OSError:
        raise ConfigError(f"Arquivo de identidade não encontrado: {path.name}.") from None
    except ValidationError as error:
        first = error.errors()[0]
        field = ".".join(str(part) for part in first["loc"])
        raise ConfigError(f"Arquivo de identidade inválido em '{field}': {first['msg']}.") from None
    keys = [persona.key for persona in config.personas]
    if len(keys) != len(set(keys)):
        raise ConfigError("Arquivo de identidade com chaves de persona repetidas.")
    return config
