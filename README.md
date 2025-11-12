# Figma Frame Lister

A simple Python script to list all frames and artboards from a Figma file.

## Setup

1. Install dependencies:
```bash
pip install -r requirements.txt
```

2. Get your Figma access token:
   - Go to https://www.figma.com/settings
   - Scroll to "Personal access tokens"
   - Click "Generate new token"
   - Copy the token

3. Set the token as an environment variable:
```bash
export FIGMA_ACCESS_TOKEN='your-token-here'
```

## Usage

Run the script with the default URL:
```bash
python list_figma_frames.py
```

Or provide a custom Figma URL:
```bash
python list_figma_frames.py "https://www.figma.com/design/YOUR_FILE_KEY/..."
```

## Output

The script will:
- Display all frames/artboards in the console with their hierarchy
- Save detailed information to `figma_frames.json`
