import ipaddress
from typing import Dict


class Device:
    """Класс для представления сетевого устройства и его параметров."""

    def __init__(self, name: str, ip: str, config: Dict):
        """
        Args:
            name: Название устройства (например, 'Точка WiFi-1')
            ip: IP-адрес устройства
            config: Словарь с конфигурацией из config.json
        """
        self.name = name
        self.ip = ip
        self.config = config
        self.gateway = self._calculate_gateway()
        self.steps = {
            'login': False,
            'network': False,
            'wifi': False,
            'save': False,
            'reboot': False
        }
        self.error = None

    def _calculate_gateway(self) -> str:
        """Вычисляет адрес шлюза по умолчанию для устройства.

        Returns:
            Строка с IP-адресом шлюза (первый адрес в подсети)
        """
        network = ipaddress.IPv4Network(
            f"{self.ip}/{self.config['network']['subnet_mask']}",
            strict=False
        )
        return str(network[1])

    def to_dict(self) -> Dict:
        """Преобразует объект Device в словарь для отчетов.

        Returns:
            Словарь с ключами: device, ip, gateway, steps, error
        """
        return {
            'device': self.name,
            'ip': self.ip,
            'gateway': self.gateway,
            'steps': self.steps,
            'error': self.error
        }