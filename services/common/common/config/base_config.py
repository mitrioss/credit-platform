from pathlib import Path

import yaml
from pydantic import BaseModel


class BaseConfig(BaseModel):
    """Базовый класс конфигурации"""
    @classmethod
    def from_yaml(cls, file_path: Path | str):
        """Загрузка YAML в pydantic-модель"""
        path=Path(file_path)
        if not path.exists():
            raise FileNotFoundError(f'Config файл не найден: {path}')
        config_raw = yaml.safe_load(path.read_text(encoding='utf8'))
        return cls(**config_raw)