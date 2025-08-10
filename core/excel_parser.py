import openpyxl
import logging
import ipaddress
from typing import List, Dict


class ExcelParser:
    """Класс для парсинга Excel-файлов с сетевыми устройствами."""

    def __init__(self, config: Dict):
        """Инициализация с конфигурацией.

        Args:
            config: Словарь с настройками из config.json
        """
        self.config = config

    def parse(self) -> List[Dict]:
        """Парсит Excel-файл и возвращает список устройств.

        Returns:
            Список словарей с ключами 'name' и 'ip'

        Raises:
            Exception: При ошибках чтения файла
        """
        try:
            wb = openpyxl.load_workbook(self.config["excel_settings"]["file_name"])
            sheet = wb[self.config["excel_settings"]["sheet_name"]]
            devices = []

            for row in sheet.iter_rows(values_only=True):
                if not self._is_valid_row(row):
                    continue

                if self._is_gateway_row(row):
                    continue

                if self._validate_ip(row[1]):
                    devices.append({
                        "name": str(row[0]).strip(),
                        "ip": str(row[1]).strip()
                    })

            logging.info(f"Найдено устройств в Excel: {len(devices)}")
            return devices

        except Exception as e:
            logging.error(f"Ошибка парсинга Excel: {e}")
            return []

    def _is_valid_row(self, row) -> bool:
        """Проверяет, содержит ли строка данные об устройстве."""
        return row and len(row) >= 2 and row[0] and row[1]

    def _is_gateway_row(self, row) -> bool:
        """Определяет, является ли строка описанием шлюза."""
        return any(x in str(row[0]).lower() for x in ["шлюз", "gateway"])

    def _validate_ip(self, ip_str: str) -> bool:
        """Валидирует IP-адрес."""
        try:
            ipaddress.ip_address(ip_str.strip())
            return True
        except ValueError:
            return False