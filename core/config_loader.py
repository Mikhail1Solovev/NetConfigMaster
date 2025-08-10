import json
import logging
from typing import Dict


class ConfigLoader:
    """Класс для загрузки конфигурации из JSON-файла."""

    @staticmethod
    def load(config_path: str) -> Dict:
        """Загружает конфигурацию из файла.

        Args:
            config_path: Путь к файлу config.json

        Returns:
            Словарь с конфигурацией

        Raises:
            Exception: Если файл не найден или некорректен
        """
        try:
            with open(config_path, encoding="utf-8") as f:
                config = json.load(f)
            logging.info("Конфигурация загружена успешно")
            return config
        except Exception as e:
            logging.error(f"Ошибка загрузки конфигурации: {e}")
            raise