"""
ASCII Art Viewer
A Python script that fetches and displays ASCII art from published Google Docs pages.
"""

import os
import sys
import time
from html.parser import HTMLParser

import requests
from rich.console import Console
from rich.progress import Progress, SpinnerColumn, TextColumn

console = Console()


class SimpleTextParser(HTMLParser):
    """Simple HTML parser to extract all text content."""

    def __init__(self):
        super().__init__()
        self.text_content = []

    def handle_data(self, data):
        if data.strip():
            self.text_content.append(data.strip())


def extract_ascii_from_table(lines):
    """
    Extract and render ASCII art from coordinate table format.
    Handles header marker and builds a proper Cartesian quadrant grid
    with y=0 at the bottom.
    """
    # Find table header marker
    table_start = -1
    for i in range(len(lines) - 2):
        if (lines[i].lower() == "x-coordinate" and
            lines[i + 1].lower() == "character" and
                lines[i + 2].lower() == "y-coordinate"):
            table_start = i
            break

    if table_start == -1:
        console.print("[red]Header not found in table.[/red]")
        return None

    # Process table rows starting after header
    points = []
    i = table_start + 3
    while i + 2 < len(lines):
        try:
            x = int(lines[i])
            char = lines[i + 1]
            y = int(lines[i + 2])
            points.append((x, y, char))
            i += 3
        except (ValueError, IndexError):
            break

    if not points:
        return None

    # Determine grid size
    max_x = max(x for x, _, _ in points)
    max_y = max(y for _, y, _ in points)

    # Create empty grid (rows = max_y+1, columns = max_x+1)
    grid = [[" " for _ in range(max_x + 1)] for _ in range(max_y + 1)]

    # Place characters at coordinates
    for x, y, char in points:
        if 0 <= x <= max_x and 0 <= y <= max_y:
            grid[y][x] = char  # grid[y][x] keeps correct quadrant mapping

    # Render grid in proper Cartesian orientation (y=0 at bottom)
    result = []
    for row in reversed(grid):  # reverse rows to make y=0 at bottom
        result.append("".join(row))

    return "\n".join(result)


def clear_screen():
    """Clear the terminal screen."""
    os.system("cls" if os.name == "nt" else "clear")


def fetch_ascii_art(url):
    """
    Fetch and display ASCII art from a Google Docs URL.
    """
    try:
        clear_screen()
        console.print("[bold cyan]Fetching ASCII art...[/bold cyan]\n")

        with Progress(
            SpinnerColumn(),
            TextColumn("[progress.description]{task.description}"),
            transient=True
        ) as progress:
            progress.add_task("Downloading...", total=None)
            response = requests.get(url, timeout=10)
            response.raise_for_status()

        # Parse the HTML content
        parser = SimpleTextParser()
        parser.feed(response.text)

        # Render ASCII art
        ascii_art = extract_ascii_from_table(parser.text_content)

        if ascii_art:
            console.print(
                "[bold green]ASCII Art fetched successfully![/bold green]\n")
            console.print(ascii_art, style="bold white")
        else:
            console.print(
                "[red]Could not parse ASCII art from the document.[/red]")

        console.print("\n[magenta]Press Enter to return to menu...[/magenta]")
        input()

    except requests.exceptions.RequestException as error:
        console.print(f"[red]Network error: {error}[/red]")
        input("\n[magenta]Press Enter to return...[/magenta]")
    except (ValueError, IndexError, KeyError) as error:
        console.print(f"[red]Processing error: {error}[/red]")
        input("\n[magenta]Press Enter to return...[/magenta]")


def main():
    """Main function to run the ASCII Art Viewer."""
    test_url = (
        "https://docs.google.com/document/d/e/"
        "2PACX-1vSmVmKxyqWZ-piMuUS251weVuIABoqm7tSyFP-GqpM9atKcV2ShZMmt5mA2-uDg_9kVFS7Q1jeB84m0/pub"
    )

    challenge_url = (
        "https://docs.google.com/document/d/e/"
        "2PACX-1vS6_z9WRAQj3MfAjR2_G0V72OQREUCN8CKGmHWsVBv4LG3N-VVOh4uIjgGNJ8ZwHxslmGp7F8_bhTuF/pub"
    )

    while True:
        clear_screen()
        console.print("[bold cyan]ASCII Art Viewer[/bold cyan]\n")
        console.print("[yellow]Choose an option:[/yellow]")
        console.print("1. Run Test (F ASCII)")
        console.print("2. Run Challenge (Task)")
        console.print("3. Clear Screen")
        console.print("4. Exit\n")

        choice = input("Enter your choice: ").strip()

        if choice == "1":
            fetch_ascii_art(test_url)
        elif choice == "2":
            fetch_ascii_art(challenge_url)
        elif choice == "3":
            clear_screen()
        elif choice == "4":
            clear_screen()
            console.print("[green]Exiting... Goodbye![/green]")
            time.sleep(1)
            sys.exit()
        else:
            console.print("[red]Invalid choice![/red]")
            time.sleep(1)


if __name__ == "__main__":
    main()
