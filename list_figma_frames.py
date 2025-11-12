#!/usr/bin/env python3
"""
Script to list frames/artboards from a Figma file.
"""
import os
import sys
import json
import re
from urllib.parse import urlparse, parse_qs
import requests


def extract_file_key(figma_url):
    """Extract the file key from a Figma URL."""
    # Pattern: https://www.figma.com/design/{file_key}/...
    match = re.search(r'/design/([a-zA-Z0-9]+)', figma_url)
    if match:
        return match.group(1)

    # Alternative pattern: https://www.figma.com/file/{file_key}/...
    match = re.search(r'/file/([a-zA-Z0-9]+)', figma_url)
    if match:
        return match.group(1)

    raise ValueError("Could not extract file key from URL")


def get_figma_file(file_key, access_token):
    """Fetch Figma file data using the API."""
    url = f"https://api.figma.com/v1/files/{file_key}"
    headers = {
        "X-Figma-Token": access_token
    }

    response = requests.get(url, headers=headers)

    if response.status_code == 403:
        raise Exception("Access denied. Please check your Figma access token.")
    elif response.status_code == 404:
        raise Exception("File not found. Please check the file key.")
    elif response.status_code != 200:
        raise Exception(f"API request failed with status {response.status_code}: {response.text}")

    return response.json()


def list_frames(node, depth=0, frames_list=None):
    """Recursively traverse the node tree and list all frames/artboards."""
    if frames_list is None:
        frames_list = []

    node_type = node.get('type', '')
    node_name = node.get('name', 'Unnamed')

    # Frames, components, and artboards are typically FRAME or COMPONENT types
    if node_type in ['FRAME', 'COMPONENT', 'INSTANCE', 'GROUP']:
        frames_list.append({
            'name': node_name,
            'type': node_type,
            'id': node.get('id', ''),
            'depth': depth
        })

    # Recursively process children
    if 'children' in node:
        for child in node['children']:
            list_frames(child, depth + 1, frames_list)

    return frames_list


def main():
    # Get Figma access token from environment variable
    access_token = os.environ.get('FIGMA_ACCESS_TOKEN')

    if not access_token:
        print("Error: FIGMA_ACCESS_TOKEN environment variable not set.")
        print("\nTo get a Figma access token:")
        print("1. Go to https://www.figma.com/settings")
        print("2. Scroll to 'Personal access tokens'")
        print("3. Click 'Generate new token'")
        print("4. Set the token: export FIGMA_ACCESS_TOKEN='your-token-here'")
        sys.exit(1)

    # Get Figma URL from command line or use default
    if len(sys.argv) > 1:
        figma_url = sys.argv[1]
    else:
        figma_url = "https://www.figma.com/design/hpuhJwipOcxhD5kKhveKvf/%C3%93perenci%C3%A1s-webdesign?node-id=0-1&p=f&m=dev"

    try:
        # Extract file key from URL
        file_key = extract_file_key(figma_url)
        print(f"File key: {file_key}")
        print(f"Fetching file data from Figma API...\n")

        # Fetch file data
        file_data = get_figma_file(file_key, access_token)

        # Extract basic file info
        file_name = file_data.get('name', 'Unknown')
        print(f"File: {file_name}")
        print("=" * 80)

        # List all frames/artboards
        document = file_data.get('document', {})
        all_frames = list_frames(document)

        # Filter to show only top-level frames (depth 0 or 1 typically)
        print("\nAll Frames/Artboards:")
        print("-" * 80)

        for frame in all_frames:
            indent = "  " * frame['depth']
            print(f"{indent}[{frame['type']}] {frame['name']} (id: {frame['id']})")

        print(f"\nTotal frames/artboards found: {len(all_frames)}")

        # Save to JSON file
        output_file = 'figma_frames.json'
        with open(output_file, 'w', encoding='utf-8') as f:
            json.dump({
                'file_name': file_name,
                'file_key': file_key,
                'frames': all_frames
            }, f, indent=2, ensure_ascii=False)

        print(f"\nDetailed output saved to: {output_file}")

    except Exception as e:
        print(f"Error: {e}")
        sys.exit(1)


if __name__ == "__main__":
    main()
