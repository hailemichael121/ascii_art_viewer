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
    """
    # Find the actual coordinate data by looking for the pattern
    points = []
    i = 0

    while i + 2 < len(lines):
        try:
            # Look for pattern: number, character, number
            x = int(lines[i])
            char = lines[i + 1]
            y = int(lines[i + 2])

            # Only accept valid ASCII art characters
            if char and len(char) == 1:
                points.append((x, y, char))
                i += 3
            else:
                i += 1
        except (ValueError, IndexError):
            i += 1
            continue

    if not points:
        return None

    # Calculate grid dimensions
    max_x = max(x for x, _, _ in points) if points else 0
    max_y = max(y for _, y, _ in points) if points else 0

    # Create and fill grid
    grid = [[" " for _ in range(max_x + 1)] for _ in range(max_y + 1)]

    for x, y, char in points:
        if 0 <= y <= max_y and 0 <= x <= max_x:
            grid[y][x] = char

    # Convert grid to string
    return "\n".join("".join(row) for row in grid)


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
            task = progress.add_task("Downloading...", total=None)
            response = requests.get(url, timeout=10)
            response.raise_for_status()

        # Parse the HTML content
        parser = SimpleTextParser()
        parser.feed(response.text)

        # Debug: Show the coordinate data we found
        console.print("[yellow]Looking for coordinate data...[/yellow]")

        # Try to render as table
        ascii_art = extract_ascii_from_table(parser.text_content)

        if ascii_art:
            console.print(
                "[bold green]ASCII Art fetched successfully![/bold green]\n")
            console.print(ascii_art, style="bold white")
        else:
            console.print(
                "[red]Could not parse ASCII art from the document.[/red]")
            console.print(
                "\n[yellow]Looking for coordinate patterns in raw data:[/yellow]")

            # Show the specific coordinate data we're looking for
            for i, line in enumerate(parser.text_content):
                if i >= 10 and i < 30:  # Show lines around the coordinate data
                    try:
                        # Check if this could be part of coordinate data
                        if (i + 2 < len(parser.text_content) and
                            line.isdigit() and
                            len(parser.text_content[i + 1]) == 1 and
                                parser.text_content[i + 2].isdigit()):
                            console.print(
                                f"{i:2}: {line} → {parser.text_content[i+1]} → {parser.text_content[i+2]}")
                        else:
                            console.print(f"{i:2}: {line}")
                    except (IndexError, ValueError):
                        console.print(f"{i:2}: {line}")

        console.print("\n[magenta]Press Enter to return to menu...[/magenta]")
        input()

    except requests.exceptions.RequestException as error:
        console.print(f"[red]Network error: {error}[/red]")
        input("\n[magenta]Press Enter to return...[/magenta]")
    except Exception as error:
        console.print(f"[red]Error: {error}[/red]")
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
        console.print("3. Paste Custom URL")
        console.print("4. Clear Screen")
        console.print("5. Exit\n")

        choice = input("Enter your choice: ").strip()

        if choice == "1":
            fetch_ascii_art(test_url)
        elif choice == "2":
            fetch_ascii_art(challenge_url)
        elif choice == "3":
            url = input("\nPaste your Google Doc public URL: ").strip()
            if url:
                fetch_ascii_art(url)
            else:
                console.print("[red]Invalid input.[/red]")
                time.sleep(1)
        elif choice == "4":
            clear_screen()
        elif choice == "5":
            clear_screen()
            console.print("[green]Exiting... Goodbye![/green]")
            time.sleep(1)
            sys.exit()
        else:
            console.print("[red]Invalid choice![/red]")
            time.sleep(1)


if __name__ == "__main__":
    main()
