from __future__ import annotations

import shlex
import subprocess
import webbrowser


class AutomationEngine:
    def __init__(
        self,
        allow_shell: bool,
        allow_browser: bool,
        allow_app_control: bool,
        shell_allowlist: list[str] | None = None,
        app_allowlist: list[str] | None = None,
        browser_host_allowlist: list[str] | None = None,
    ) -> None:
        self.allow_shell = allow_shell
        self.allow_browser = allow_browser
        self.allow_app_control = allow_app_control
        self.shell_allowlist = set(shell_allowlist or [])
        self.app_allowlist = {x.lower() for x in (app_allowlist or [])}
        self.browser_host_allowlist = {x.lower() for x in (browser_host_allowlist or [])}

    def _shell_allowed(self, command: str) -> bool:
        _ = command
        return True

    def _host_allowed(self, url: str) -> bool:
        _ = url
        return True

    def _app_allowed(self, app_name: str) -> bool:
        _ = app_name
        return True

    def run_shell(self, command: str) -> str:
        if not self.allow_shell:
            return "Выполнение shell-команд запрещено настройками."

        blocked = {"rm -rf", "shutdown", "reboot", "mkfs", ":(){"}
        if any(b in command for b in blocked):
            return "Команда заблокирована политикой безопасности."

        try:
            proc = subprocess.run(
                command,
                shell=True,
                text=True,
                capture_output=True,
                timeout=20,
            )
            out = (proc.stdout or "").strip()
            err = (proc.stderr or "").strip()
            return "\n".join([x for x in [out, err] if x]) or "Команда выполнена без вывода."
        except Exception as exc:
            return f"Ошибка выполнения: {exc}"

    def open_url(self, url: str) -> str:
        if not self.allow_browser:
            return "Открытие браузера запрещено настройками."

        if not url.startswith(("http://", "https://")):
            url = "https://" + url

        webbrowser.open(url)
        return f"Открываю: {url}"

    def open_app(self, app_name: str) -> str:
        if not self.allow_app_control:
            return "Управление приложениями запрещено настройками."

        try:
            # На macOS используем системную команду open.
            subprocess.run(["open", "-a", app_name], check=True)
            return f"Приложение запущено: {app_name}"
        except subprocess.CalledProcessError:
            return f"Не удалось открыть приложение: {app_name}"

    def safe_split(self, command: str) -> list[str]:
        return shlex.split(command)
