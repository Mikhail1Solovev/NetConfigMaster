import requests
import time
import logging
from typing import Dict, Optional


class NetworkManager:
    """Класс для управления сетевыми устройствами через HTTP API."""

    def __init__(self, config: Dict):
        """Инициализация с конфигурацией.

        Args:
            config: Словарь с настройками из config.json
        """
        self.config = config
        self.auth = (
            config["auth"]["login"],
            config["auth"]["password"]
        )

    def configure_device(self, device: 'Device') -> bool:
        """Выполняет полную настройку устройства.

        Args:
            device: Объект Device для настройки

        Returns:
            bool: True если все этапы выполнены успешно
        """
        try:
            # Этап 1: Аутентификация
            device.steps['login'] = self._login(device.ip)
            time.sleep(1)

            # Этап 2: Настройка сети
            device.steps['network'] = self._configure_network(device)
            time.sleep(2)

            # Этап 3: Настройка WiFi
            device.steps['wifi'] = self._configure_wifi(device.ip)
            time.sleep(1)

            # Этап 4: Сохранение конфигурации
            device.steps['save'] = self._save_config(device.ip)
            time.sleep(self.config["network"]["config_save_delay"])

            # Этап 5: Перезагрузка
            device.steps['reboot'] = self._reboot(device.ip)

            return all(device.steps.values())

        except Exception as e:
            device.error = str(e)
            logging.error(f"Ошибка настройки {device.ip}: {e}")
            return False

    def _login(self, ip: str) -> bool:
        """Аутентификация на устройстве."""
        url = self.config["urls"]["login"].format(ip=ip)
        return self._make_request(url)

    def _configure_network(self, device: 'Device') -> bool:
        """Настройка сетевых параметров (IP, маска, шлюз, VLAN)."""
        url = self.config["urls"]["network"].format(ip=device.ip)
        data = {
            "ipaddr": device.ip,
            "netmask": self.config["network"]["subnet_mask"],
            "gateway": device.gateway,
            "dns1": self.config["network"]["dns_servers"][0],
            "dns2": self.config["network"]["dns_servers"][1],
            "vlan": self.config["network"]["vlan"]["network"],
            "action": "Apply"
        }
        return self._make_request(url, data)

    def _configure_wifi(self, ip: str) -> bool:
        """Настройка параметров WiFi (SSID, пароль, VLAN)."""
        # Базовые настройки
        basic_url = self.config["urls"]["wifi_basic"].format(ip=ip)
        basic_data = {
            "ssid": self.config["wifi"]["ssid"],
            "vlan": self.config["network"]["vlan"]["ssid"],
            "channel": self.config["wifi"]["channel"],
            "bandwidth": self.config["wifi"]["bandwidth"],
            "apply": "Apply"
        }

        # Настройки безопасности
        encrypt_url = self.config["urls"]["wifi_encrypt"].format(ip=ip)
        encrypt_data = {
            "security_mode": self.config["wifi"]["security"],
            "wpa_key": self.config["wifi"]["password"],
            "action": "Apply"
        }

        return (self._make_request(basic_url, basic_data) and
                self._make_request(encrypt_url, encrypt_data))

    def _save_config(self, ip: str) -> bool:
        """Сохранение конфигурации на устройстве."""
        url = self.config["urls"]["save_config"].format(ip=ip)
        return self._make_request(url)

    def _reboot(self, ip: str) -> bool:
        """Перезагрузка устройства."""
        url = self.config["urls"]["reboot"].format(ip=ip)
        return self._make_request(url)

    def _make_request(self, url: str, data: Optional[Dict] = None) -> bool:
        """Отправка HTTP-запроса с повторными попытками.

        Args:
            url: URL для запроса
            data: Данные для POST-запроса (опционально)

        Returns:
            bool: True если получен код 200 OK
        """
        for attempt in range(self.config["timeouts"]["retries"]):
            try:
                timestamp = int(time.time() * 1000)
                url = f"{url}?v={timestamp}" if "?" not in url else f"{url}&v={timestamp}"

                if data:
                    response = requests.post(
                        url,
                        data=data,
                        auth=self.auth,
                        timeout=self.config["timeouts"]["request"]
                    )
                else:
                    response = requests.get(
                        url,
                        auth=self.auth,
                        timeout=self.config["timeouts"]["request"]
                    )

                if response.status_code == 200:
                    return True

                logging.warning(f"Попытка {attempt + 1} не удалась: {url}")
                time.sleep(self.config["timeouts"]["between_attempts"])

            except Exception as e:
                logging.error(f"Ошибка запроса: {e}")
                time.sleep(self.config["timeouts"]["between_attempts"])

        return False