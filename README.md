# Installation Options

## Option 1: Download Pre-built Executable

**For users who just want to run the application:**

1. **Download the latest release:**

   - [Download eht-auto-dungeon.zip](https://drive.google.com/file/d/1oB9ZD3O8o0ODgUqVPeJEDBz3-Mbmp7e8/view?usp=sharing)

2. **Run the application:**
   - Double-click `EHT Auto Dungeon.exe`

## Option 2: Compile from Source

### Prerequisites

- Python 3.7 or higher

### Dependencies

```bash
pip install tkinter pyautogui pygetwindow pyinstaller
```

### Steps

1. **Clone or download the repository:**

   ```bash
   git clone https://github.com/sultanviqor/eht-auto-dungeon.git
   cd eht-auto-dungeon
   ```

2. **Compile to executable:**

   ```bash
   pyinstaller --onefile --windowed --add-data "images;images" --name "EHT Auto Dungeon" eht-auto-dungeon.py
   ```

3. **Find your executable:**
   - Located in `dist/EHT Auto Dungeon.exe`

# Important Notes

## Required Images

You need to replace the following images with your own screenshots and save them in the `images` folder:

### Core Game Elements

- `assemble-dungeon.png` - Assemble dungeon button
- `enhance-reward.png` - Enhance reward option
- `discard-lower-equipment.png` - Discard equipment option
- `enter-dungeon.png` - Enter dungeon button
- `start-dungeon.png` - Start dungeon button
- `chest.png` - Treasure chest after completion
- `reopen-dungeon.png` - Dismiss dungeon button in menu
- `dismiss-raid.png` - Dismiss raid button

### Hunter States (for each hunter 1-5)

- `hunter-available-X.png` - Hunter in available state
- `hunter-tired-X.png` - Hunter in tired state
- `hunter-selected-X.png` - Hunter when selected

Replace `X` with numbers 1-5 for each hunter.
If you only use 1 hunter, images for hunters 2-5 are not required.

## Setup Instructions

- **Do not change your game window resolution**
- **Do not overlap the game window with another window**
- **Start the app at the assemble dungeon screen**
- **Place hunters in the first 5 cells**
- **Retake screenshots if there are any visual changes to your hunters**
