# ASCII Art Viewer 🎨

A clean, elegant Python tool that transforms coordinate tables from Google Docs into beautiful ASCII art displays.

## ✨ Features

- **📊 Coordinate-Based Rendering** - Converts (x,y) coordinate tables into ASCII art
- **🖼️ Cartesian Grid System** - Proper mathematical quadrant with y=0 at the bottom
- **🎯 Smart Filtering** - Optional dash/underscore removal for cleaner visuals
- **📏 Coordinate Labels** - Toggle axis labels for educational purposes
- **🌐 Google Docs Integration** - Works with published Google Docs URLs
- **⚡ Clean Interface** - Minimal, user-friendly menu system

## 🚀 Quick Start

### Prerequisites
```bash
pip install requests rich
```

## Usage

### Run the script:

```bash
python ascii_viewer.py
```

## Choose from the menu:

-  Test - See a demo letter "F"

-  Challenge - View the challenge artwork

-  Custom URL - Use your own Google Doc

## 📋 Required Table Format


Your Google Doc must contain a table with this exact structure:

```text
__________________________________________
| x-coordinate | Character | y-coordinate |
------------------------------------------
|      0       |     █     |      0       |
|      0       |     █     |      1       |
|      0       |     █     |      2       |
|      1       |     ▀     |      1       |
|      1       |     ▀     |      2       |
------------------------------------------

```
🎮 How It Works
 - Fetch - Downloads published Google Doc content

-  Parse - Extracts coordinate data from table format

-  Render - Builds ASCII art on Cartesian grid (y=0 at bottom)

-  Display - Shows artwork with optional coordinate labels

# 📁 Project Structure
``` text
ascii_viewer.py
├── TextExtractor (HTML parsing)
├── extract_ascii_from_table (Rendering engine)
├── fetch_ascii_art (Main display logic)
└── Main menu (User interface)

```
## 🎯 Example Output
### Normal View:
![ASCII Art Normal View](images/normal_view.png)

### With Coordinates:
![ASCII Art With Coordinates](images/coordinates_view.png)



# 🔧 Technical Details
- Pure Python - No external dependencies beyond requests and rich

- Error Resilient - Handles network issues and malformed data gracefully

- Cartesian Coordinates - True mathematical grid system

- Flexible Input - Works with any properly formatted Google Doc

#👨‍💻 Author
``` text
 Yihun Shekuri
```

