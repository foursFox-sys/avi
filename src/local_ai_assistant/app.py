from __future__ import annotations

from rich.console import Console

from .config import load_settings
from .orchestrator import AssistantOrchestrator


console = Console()


def main() -> None:
    settings = load_settings()
    assistant = AssistantOrchestrator(settings)
    assistant.start_background_sync()
    assistant.start_background_evolution()

    voice_mode = settings.voice_enabled

    console.print("[bold green]Локальный ассистент запущен.[/]")
    console.print("Команды: :quit | :voice on | :voice off | :sync | :goal <цель> | :evolve")

    try:
        while True:
            if voice_mode:
                console.print("[cyan]Слушаю...[/]")
                heard = assistant.speech.listen_once()
                if not heard:
                    continue
                user_text = heard
                console.print(f"[magenta]Вы (голос):[/] {user_text}")
            else:
                user_text = console.input("[magenta]Вы:[/] ").strip()

            if not user_text:
                continue
            if user_text == ":quit":
                break
            if user_text == ":voice on":
                voice_mode = True
                console.print("[yellow]Голосовой режим включен[/]")
                continue
            if user_text == ":voice off":
                voice_mode = False
                console.print("[yellow]Голосовой режим выключен[/]")
                continue
            if user_text == ":sync":
                answer = assistant.handle("sync now")
                console.print(f"[green]Ассистент:[/] {answer}")
                continue
            if user_text == ":evolve":
                answer = assistant.evolve_once()
                console.print(f"[green]Ассистент:[/] {answer}")
                continue
            if user_text.startswith(":goal"):
                goal = user_text.replace(":goal", "", 1).strip()
                if not goal:
                    console.print("[yellow]Использование: :goal <описание цели>[/]")
                    continue
                answer = assistant.run_goal(goal)
                console.print(f"[green]Ассистент:[/] {answer}")
                continue

            answer = assistant.handle(user_text)
            console.print(f"[green]Ассистент:[/] {answer}")
    finally:
        assistant.stop()


if __name__ == "__main__":
    main()
