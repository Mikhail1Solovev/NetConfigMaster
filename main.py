import logging
from core.config_loader import ConfigLoader
from core.excel_parser import ExcelParser
from core.device import Device
from core.network_manager import NetworkManager
from core.reporter import Reporter


def setup_logging(config: dict):
    """Настраивает систему логирования."""
    logging.basicConfig(
        filename=config["logging"]["file"],
        level=config["logging"]["level"].upper(),
        format="%(asctime)s - %(levelname)s - %(message)s",
        encoding="utf-8"
    )


def main():
    """Основная функция программы."""
    try:
        # 1. Загрузка конфигурации
        config = ConfigLoader.load("configs/config.json")
        setup_logging(config)

        # 2. Парсинг Excel с устройствами
        devices_data = ExcelParser(config).parse()
        if not devices_data:
            logging.warning("Устройства не найдены в Excel, использую диапазон IP")
            devices_data = [{"name": f"Устройство-{i}", "ip": f"192.168.1.{i}"}
                            for i in range(1, 251)]

        # 3. Настройка устройств
        network_manager = NetworkManager(config)
        devices = []

        for device_data in devices_data:
            device = Device(device_data["name"], device_data["ip"], config)
            network_manager.configure_device(device)
            devices.append(device.to_dict())

        # 4. Генерация и сохранение отчета
        report = Reporter.generate_report(devices)
        print(report)
        Reporter.save_report(report)

    except Exception as e:
        logging.error(f"Критическая ошибка: {e}", exc_info=True)
        print(f"Ошибка: {e}")


if __name__ == "__main__":
    main()