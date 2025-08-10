from typing import List, Dict
import logging


class Reporter:
    """Класс для генерации отчетов о выполнении."""

    @staticmethod
    def generate_report(devices: List[Dict]) -> str:
        """Генерирует текстовый отчет.

        Args:
            devices: Список устройств в формате словарей

        Returns:
            str: Форматированный отчет
        """
        success = sum(1 for d in devices if all(d['steps'].values()))

        report = [
            "=== Отчет NetConfigMaster ===",
            f"Всего устройств: {len(devices)}",
            f"Успешно настроено: {success}",
            f"С ошибками: {len(devices) - success}\n",
            "ДЕТАЛИ:"
        ]

        for device in devices:
            report.extend([
                f"\nУстройство: {device['device']} ({device['ip']})",
                f"Шлюз: {device['gateway']}",
                f"Аутентификация: {'✓' if device['steps']['login'] else '✗'}",
                f"Сеть: {'✓' if device['steps']['network'] else '✗'}",
                f"WiFi: {'✓' if device['steps']['wifi'] else '✗'}",
                f"Сохранение: {'✓' if device['steps']['save'] else '✗'}",
                f"Перезагрузка: {'✓' if device['steps']['reboot'] else '✗'}",
                f"Ошибка: {device['error'] or 'Нет'}",
                "-" * 60
            ])

        return "\n".join(report)

    @staticmethod
    def save_report(report: str, filename: str = "netconfig_report.txt"):
        """Сохраняет отчет в файл.

        Args:
            report: Текст отчета
            filename: Имя файла для сохранения
        """
        with open(filename, "w", encoding="utf-8") as f:
            f.write(report)
        logging.info(f"Отчет сохранен в {filename}")