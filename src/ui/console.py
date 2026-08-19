"""Utilidades de consola Rich."""

import random
import shutil
from datetime import datetime
from typing import Optional

from rich.align import Align
from rich.console import Console, Group
from rich.panel import Panel
from rich.text import Text
from rich import box

console = Console()

_EXIT_QUOTES = (
    "Tus archivos estan seguros. Device Backup se retira con clase.",
    "Backup completo. Tu informacion esta protegida.",
    "Copia finalizada. La leyenda del respaldo continua.",
    "De datos a seguridad: la sesion cierra en modo safe.",
    "Los archivos descansan. Tu tranquilo tambien.",
    "Copia exitosa. El guardian de datos apaga las luces.",
    "Un ultimo byte... y cortamos. Excelente sesion.",
    "No es un adiós: es un respaldo con estilo.",
    "Calidad legendaria no se improvisa. Se respalda.",
    "La seguridad se desvanece. Vuelve cuando quieras proteger.",
)

_ENTER_QUOTES = (
    "Los archivos despiertan. La leyenda del respaldo entra en escena.",
    "Dispositivo detectado. Hoy protegemos historia.",
    "Del silencio al backup: la sesion acaba de empezar.",
    "Tu escudo portatil esta listo. Que sea seguro.",
    "Un dispositivo, mil archivos. Elige tu destino.",
    "El escudo se enciende. Bienvenido al respaldador.",
    "Seguridad primero. Velocidad despues. Estilo siempre.",
    "USB, SD o disco externo: todo termina en oro protegido.",
    "No solo copias archivos. Forjas seguridad.",
    "Press start on safety. Device Backup online.",
)


def print_banner(app_name: str, version: str, username: str, device: str, total: int) -> None:
    banner = f"""
[bold cyan]{app_name}[/bold cyan]
[green]Version {version}[/green]
[dim]Usuario: {username} | Dispositivo: {device}[/dim]
[dim]Total de backups: {total}[/dim]
"""
    console.print(Panel(banner.strip(), box=box.DOUBLE_EDGE, expand=False))


def print_entrance_banner(
    app_name: str,
    version: str,
    username: str,
    *,
    env_name: str = "",
    data_path: str = "",
    total_backups: int = 0,
    target_console: Optional[Console] = None,
) -> None:
    out = target_console or console
    width = _panel_width(out)
    now = datetime.now()
    hour = now.hour
    if 5 <= hour < 12:
        moment = "Buenos dias"
        tone = "yellow"
        border = "yellow"
    elif 12 <= hour < 19:
        moment = "Buenas tardes"
        tone = "cyan"
        border = "bright_cyan"
    else:
        moment = "Buenas noches"
        tone = "magenta"
        border = "bright_magenta"

    quote = random.choice(_ENTER_QUOTES)
    art = _enter_art(width)
    title = Text(f"  {app_name}  ", style="bold bright_white")
    subtitle = Text(f"v{version}  .  inicio de sesion", style="dim")

    body_lines = [
        Text.from_markup(f"[{tone}]{moment}, [bold]{username}[/bold].[/{tone}]"),
        Text(""),
        Text.from_markup(art, justify="center"),
        Text(""),
        Text.from_markup(f"[italic bright_white]< {quote} >[/italic bright_white]"),
        Text(""),
        Text.from_markup(
            f"[green]Backups en historial:[/green] [bold]{total_backups}[/bold]"
        ),
    ]
    if env_name:
        body_lines.append(Text.from_markup(f"[dim]Entorno: {env_name}[/dim]"))
    if data_path:
        body_lines.append(Text.from_markup(f"[dim]Datos: {data_path}[/dim]"))
    body_lines.append(
        Text.from_markup(f"[dim]{now.strftime('%Y-%m-%d %H:%M:%S')} . listo para respaldar[/dim]")
    )

    content = Group(
        Align.center(title),
        Align.center(subtitle),
        Text(""),
        *body_lines,
    )
    out.print()
    out.print(
        Panel(
            content,
            box=box.DOUBLE_EDGE,
            border_style=border,
            padding=(1, 2),
            width=width,
        )
    )
    out.print(
        Align.center(Text.from_markup("[bold bright_cyan]  SESION INICIADA  [/bold bright_cyan]"))
    )
    out.print()


def print_exit_banner(
    app_name: str,
    version: str,
    username: str,
    total_backups: int,
    *,
    env_name: str = "",
    target_console: Optional[Console] = None,
) -> None:
    out = target_console or console
    width = _panel_width(out)
    now = datetime.now()
    hour = now.hour
    if 5 <= hour < 12:
        moment = "Buenos dias"
        tone = "yellow"
    elif 12 <= hour < 19:
        moment = "Buenas tardes"
        tone = "cyan"
    else:
        moment = "Buenas noches"
        tone = "magenta"

    quote = random.choice(_EXIT_QUOTES)
    art = _exit_art(width)
    title = Text(f"  {app_name}  ", style="bold bright_white")
    subtitle = Text(f"v{version}  .  cierre de sesion", style="dim")

    body_lines = [
        Text.from_markup(f"[{tone}]{moment}, [bold]{username}[/bold].[/{tone}]"),
        Text(""),
        Text.from_markup(art, justify="center"),
        Text(""),
        Text.from_markup(f"[italic bright_white]< {quote} >[/italic bright_white]"),
        Text(""),
        Text.from_markup(
            f"[green]Backups en historial:[/green] [bold]{total_backups}[/bold]"
        ),
    ]
    if env_name:
        body_lines.append(Text.from_markup(f"[dim]Entorno: {env_name}[/dim]"))
    body_lines.append(
        Text.from_markup(
            f"[dim]{now.strftime('%Y-%m-%d %H:%M:%S')} . que la seguridad te acompañe[/dim]"
        )
    )

    content = Group(
        Align.center(title),
        Align.center(subtitle),
        Text(""),
        *body_lines,
    )
    out.print()
    out.print(
        Panel(
            content,
            box=box.DOUBLE_EDGE,
            border_style="bright_cyan",
            padding=(1, 2),
            width=width,
        )
    )
    out.print(
        Align.center(Text.from_markup("[bold green]  SESION FINALIZADA  [/bold green]"))
    )
    out.print()


def _panel_width(out: Console) -> int:
    width = out.width or shutil.get_terminal_size((80, 24)).columns
    return max(40, min(width, 100))


def _enter_art(width: int) -> str:
    if width >= 72:
        return (
            "[bright_yellow]     *   █████╗ ███████╗ ██████╗[/bright_yellow]\n"
            "[yellow]    *   ██╔══██╗██╔════╝██╔════╝[/yellow]\n"
            "[bright_cyan]   *    ███████║█████╗  ██║     [/bright_cyan]\n"
            "[cyan]  *     ██╔══██║██╔══╝  ██║     [/cyan]\n"
            "[bright_green] *      ██║  ██║██║     ╚██████╗[/bright_green]\n"
            "[green]        ╚═╝  ╚═╝╚═╝      ╚═════╝[/green]\n"
            "[dim]     --- press start . backup . protect ---[/dim]"
        )
    if width >= 52:
        return (
            "[bright_yellow]  *  ╔═╗╔═╗╔═╗[/bright_yellow]\n"
            "[cyan] *   ╠═╣╠╣ ║  [/cyan]\n"
            "[bright_green]*    ╩ ╩╚  ╚═╝[/bright_green]\n"
            "[dim]  . legendary entrance .[/dim]"
        )
    return (
        "[bright_yellow]* DB *[/bright_yellow]\n"
        "[dim]in .[/dim]"
    )


def _exit_art(width: int) -> str:
    if width >= 72:
        return (
            "[bright_cyan]     *   █████╗ ███████╗ ██████╗[/bright_cyan]\n"
            "[cyan]    *   ██╔══██╗██╔════╝██╔════╝[/cyan]\n"
            "[bright_blue]   *    ███████║█████╗  ██║     [/bright_blue]\n"
            "[blue]  *     ██╔══██║██╔══╝  ██║     [/blue]\n"
            "[bright_magenta] *      ██║  ██║██║     ╚██████╗[/bright_magenta]\n"
            "[magenta]        ╚═╝  ╚═╝╚═╝      ╚═════╝[/magenta]\n"
            "[dim]     --- backup . forever . protected ---[/dim]"
        )
    if width >= 52:
        return (
            "[bright_cyan]  *  ╔═╗╔═╗╔═╗[/bright_cyan]\n"
            "[cyan] *   ╠═╣╠╣ ║  [/cyan]\n"
            "[bright_magenta]*    ╩ ╩╚  ╚═╝[/bright_magenta]\n"
            "[dim]  . legendary exit .[/dim]"
        )
    return (
        "[bright_cyan]* DB *[/bright_cyan]\n"
        "[dim]out .[/dim]"
    )


def print_success(message: str) -> None:
    console.print(f"[green]+[/green] {message}")


def print_error(message: str) -> None:
    console.print(f"[red]x[/red] {message}")


def print_warning(message: str) -> None:
    console.print(f"[yellow]![/yellow] {message}")


def print_info(message: str) -> None:
    console.print(f"[cyan]{message}[/cyan]")
