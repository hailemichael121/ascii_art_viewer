"""
ASCII Art Viewer
Fetches and displays ASCII art from Google Docs tables.
"""

import os
import time
from html.parser import HTMLParser
import requests
from rich.console import Console
from rich.progress import Progress, SpinnerColumn, TextColumn

console = Console()


class TextExtractor(HTMLParser):
    """Extract text content from HTML"""

    def __init__(self):
        super().__init__()
        self.lines = []

    def handle_data(self, data):
        if data.strip():
            self.lines.append(data.strip())


def extract_ascii_from_table(lines, show_coordinates=False, filter_dashes=False):
    """Extract and render ASCII art from coordinate table"""
    table_start = -1
    for i in range(len(lines) - 2):
        if (lines[i].lower() == "x-coordinate" and
            lines[i + 1].lower() == "character" and
                lines[i + 2].lower() == "y-coordinate"):
            table_start = i
            break

    if table_start == -1:
        return None

    points = []
    i = table_start + 3
    while i + 2 < len(lines):
        try:
            x = int(lines[i])
            char = lines[i + 1]
            y = int(lines[i + 2])

            if filter_dashes and char in ['-', '_']:
                i += 3
                continue

            points.append((x, y, char))
            i += 3
        except (ValueError, IndexError):
            break

    if not points:
        return None

    max_x = max(x for x, _, _ in points)
    max_y = max(y for _, y, _ in points)

    grid = [[" " for _ in range(max_x + 1)] for _ in range(max_y + 1)]

    for x, y, char in points:
        if 0 <= x <= max_x and 0 <= y <= max_y:
            grid[y][x] = char

    if show_coordinates:
        block_width = 2
        stretched_grid = [
            [" " * block_width for _ in range(max_x + 1)]
            for _ in range(max_y + 1)
        ]
        for x, y, char in points:
            if 0 <= x <= max_x and 0 <= y <= max_y:
                stretched_grid[y][x] = char * block_width

        y_label_width = len(str(max_y))
        result = []
        for row_index, row in enumerate(reversed(stretched_grid)):
            y_label = str(max_y - row_index).rjust(y_label_width)
            result.append(f"{y_label} " + "".join(row))

        x_labels = " " * (y_label_width + 1)
        for x in range(max_x + 1):
            x_label = str(x).center(block_width)
            x_labels += x_label
        result.append(x_labels)
    else:
        result = ["".join(row) for row in reversed(grid)]

    return "\n".join(result)


def show_table_format_demo():
    """Show the required table format to users"""
    console.print("\n[bold cyan]Required Table Format:[/bold cyan]")
    console.print("Your Google Doc must contain a table like this:\n")

    console.print("_" * 40)
    console.print("| x-coordinate | Character | y-coordinate |")
    console.print("‾" * 40)
    console.print("|      0       |     █     |      0       |")
    console.print("|      0       |     █     |      1       |")
    console.print("|      0       |     █     |      2       |")
    console.print("‾" * 40)

    console.print("\n[bold yellow]URL Format:[/bold yellow]")
    console.print("Your Google Doc URL should look like:")
    console.print("https://docs.google.com/document/d/e/.../pub")
    console.print("\nMake sure your document is published to the web.\n")


def clear_screen():
    """Clear the terminal screen"""
    os.system("cls" if os.name == "nt" else "clear")


def wait_for_enter():
    """Wait for Enter key to continue"""
    console.print("\n[magenta]Press Enter to continue...[/magenta]")
    input()


def fetch_ascii_art(url):
    """Fetch and display ASCII art from URL"""
    try:
        clear_screen()
        console.print("[bold cyan]Fetching ASCII art...[/bold cyan]\n")

        with Progress(
            SpinnerColumn(),
            TextColumn("[progress.description]{task.description}"),
            transient=True
        ) as progress:
            progress.add_task("Downloading document...", total=None)
            response = requests.get(url, timeout=10)

        response.raise_for_status()

        with Progress(
            SpinnerColumn(),
            TextColumn("[progress.description]{task.description}"),
            transient=True
        ) as progress:
            progress.add_task("Parsing content...", total=None)
            parser = TextExtractor()
            parser.feed(response.text)

        # Check if rendered art contains dashes or underscores
        art = extract_ascii_from_table(parser.lines)
        has_dashes = art and any(char in ['-', '_'] for char in art)

        with Progress(
            SpinnerColumn(),
            TextColumn("[progress.description]{task.description}"),
            transient=True
        ) as progress:
            progress.add_task("Rendering ASCII art...", total=None)
            art = extract_ascii_from_table(parser.lines)

        clear_screen()

        if art:
            console.print("[bold green]ASCII Art:[/bold green]\n")
            console.print(art, style="bold white")

            console.print("\n[yellow]View options:[/yellow]")
            console.print("1. With coordinates")
            if has_dashes:
                console.print("2. Without dashes/underscores")
                console.print("3. Return to menu")
                max_choice = 3
            else:
                console.print("2. Return to menu")
                max_choice = 2

            choice = input(f"\nChoose (1-{max_choice}): ").strip()

            if choice == "1":
                clear_screen()
                console.print(
                    "[bold green]ASCII Art with Coordinates:[/bold green]\n")
                art_with_coords = extract_ascii_from_table(parser.lines, True)
                console.print(art_with_coords, style="bold white")
                wait_for_enter()
            elif choice == "2" and has_dashes:
                clear_screen()
                console.print(
                    "[bold green]ASCII Art (No Dashes):[/bold green]\n")
                art_no_dashes = extract_ascii_from_table(
                    parser.lines, False, True)
                console.print(art_no_dashes, style="bold white")
                wait_for_enter()
        else:
            console.print("[red]No ASCII art found.[/red]")
            wait_for_enter()

    except requests.exceptions.RequestException as e:
        console.print(f"[red]Network error: {e}[/red]")
        wait_for_enter()
    except (ValueError, IndexError, KeyError) as e:
        console.print(f"[red]Error: {e}[/red]")
        wait_for_enter()


def get_custom_url():
    """Get and validate custom URL from user"""
    clear_screen()
    show_table_format_demo()

    console.print("\n[bold cyan]Paste your Google Doc URL:[/bold cyan]")
    console.print("[yellow]URL should end with '/pub'[/yellow]")

    url = input("\nURL: ").strip()

    if not url:
        console.print("[red]No URL provided.[/red]")
        wait_for_enter()
        return None

    if not url.startswith('http'):
        console.print("[red]Invalid URL format.[/red]")
        wait_for_enter()
        return None

    if not url.endswith('/pub'):
        console.print("[yellow]Warning: URL should end with '/pub'[/yellow]")
        console.print("[yellow]Continue? (y/n): [/yellow]", end="")
        if input().strip().lower() not in ['y', 'yes']:
            return None

    return url


def main():
    """Main menu"""
    test_url = ("https://docs.google.com/document/d/e/"
                "2PACX-1vSmVmKxyqWZ-piMuUS251weVuIABoqm7tSyFP"
                "-GqpM9atKcV2ShZMmt5mA2-uDg_9kVFS7Q1jeB84m0/pub")
    challenge_url = ("https://docs.google.com/document/d/e/"
                     "2PACX-1vS6_z9WRAQj3MfAjR2_G0V72OQREUCN8CKGmHWsVBv4LG3N"
                     "-VVOh4uIjgGNJ8ZwHxslmGp7F8_bhTuF/pub")

    while True:
        clear_screen()
        console.print("[bold cyan]=== ASCII Art Viewer ===[/bold cyan]\n")
        console.print("[yellow]Choose an option:[/yellow]")
        console.print("1. Run Test (Letter F)")
        console.print("2. Run Challenge")
        console.print("3. Use Custom URL")
        console.print("4. Exit\n")

        choice = input("Enter your choice (1-4): ").strip()

        if choice == "1":
            fetch_ascii_art(test_url)
        elif choice == "2":
            fetch_ascii_art(challenge_url)
        elif choice == "3":
            custom_url = get_custom_url()
            if custom_url:
                fetch_ascii_art(custom_url)
        elif choice == "4":
            clear_screen()
            console.print(
                "[green]Thank you for using ASCII Art Viewer![/green]")
            console.print("[bold blue]Made by Yihun Shekuri[/bold blue]")
            time.sleep(2)
            break
        else:
            console.print("[red]Invalid choice![/red]")
            time.sleep(1)


if __name__ == "__main__":
    main()
