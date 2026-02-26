#!/usr/bin/env python3
"""
Download iSign Dataset from Hugging Face

Usage:
    python download_isign_dataset.py --token YOUR_HF_TOKEN
    
Options:
    --metadata-only: Download only CSV files (fast)
    --full: Download full dataset (170GB, very slow)
    --sample: Download small sample for testing
"""

import os
import argparse
import sys
from pathlib import Path
import requests
from tqdm import tqdm

# Hugging Face dataset info
REPO = "Exploration-Lab/iSign"
BASE_URL = f"https://huggingface.co/datasets/{REPO}/resolve/main"

# Files to download
METADATA_FILES = [
    "iSign_v1.1.csv",
    "word-description-dataset_v1.1.csv",
    "word-presence-dataset_v1.1.csv"
]

VIDEO_FILES = [
    "iSign-videos_v1.1_part_aa",
    "iSign-videos_v1.1_part_ab"
]

POSE_FILES = [
    "iSign-poses_v1.1_part_aa",
    "iSign-poses_v1.1_part_ab",
    "iSign-poses_v1.1_part_ac",
    "iSign-poses_v1.1_part_ad"
]


def download_file(url, output_path, token=None):
    """Download a file with progress bar"""
    headers = {}
    if token:
        headers['Authorization'] = f'Bearer {token}'
    
    response = requests.get(url, headers=headers, stream=True)
    
    if response.status_code == 401:
        print(f"\n❌ Authentication failed. Please:")
        print("   1. Login to Hugging Face")
        print("   2. Accept dataset terms at: https://huggingface.co/datasets/Exploration-Lab/iSign")
        print("   3. Get your token from: https://huggingface.co/settings/tokens")
        sys.exit(1)
    
    if response.status_code != 200:
        print(f"\n❌ Failed to download: {response.status_code}")
        return False
    
    total_size = int(response.headers.get('content-length', 0))
    
    output_path.parent.mkdir(parents=True, exist_ok=True)
    
    with open(output_path, 'wb') as f:
        with tqdm(total=total_size, unit='B', unit_scale=True, desc=output_path.name) as pbar:
            for chunk in response.iter_content(chunk_size=8192):
                if chunk:
                    f.write(chunk)
                    pbar.update(len(chunk))
    
    return True


def download_metadata(output_dir, token):
    """Download metadata CSV files"""
    print("\n📊 Downloading metadata files...")
    
    for filename in METADATA_FILES:
        url = f"{BASE_URL}/{filename}"
        output_path = output_dir / filename
        
        if output_path.exists():
            print(f"✓ {filename} already exists")
            continue
        
        print(f"\n⬇️  Downloading {filename}...")
        if download_file(url, output_path, token):
            print(f"✓ Downloaded {filename}")
        else:
            print(f"✗ Failed to download {filename}")


def download_videos(output_dir, token):
    """Download video files (WARNING: 57GB)"""
    print("\n🎥 Downloading video files (57GB total)...")
    print("⚠️  This will take several hours!")
    
    for filename in VIDEO_FILES:
        url = f"{BASE_URL}/{filename}"
        output_path = output_dir / filename
        
        if output_path.exists():
            print(f"✓ {filename} already exists")
            continue
        
        print(f"\n⬇️  Downloading {filename}...")
        if download_file(url, output_path, token):
            print(f"✓ Downloaded {filename}")


def download_poses(output_dir, token):
    """Download pose files (WARNING: 170GB)"""
    print("\n🦴 Downloading pose files (170GB total)...")
    print("⚠️  This will take MANY hours!")
    
    for filename in POSE_FILES:
        url = f"{BASE_URL}/{filename}"
        output_path = output_dir / filename
        
        if output_path.exists():
            print(f"✓ {filename} already exists")
            continue
        
        print(f"\n⬇️  Downloading {filename}...")
        if download_file(url, output_path, token):
            print(f"✓ Downloaded {filename}")


def main():
    parser = argparse.ArgumentParser(description='Download iSign dataset')
    parser.add_argument('--token', required=True, help='Hugging Face token')
    parser.add_argument('--metadata-only', action='store_true', help='Download only metadata')
    parser.add_argument('--full', action='store_true', help='Download full dataset (170GB)')
    parser.add_argument('--output', default='/app/backend/data/isign', help='Output directory')
    
    args = parser.parse_args()
    
    output_dir = Path(args.output)
    output_dir.mkdir(parents=True, exist_ok=True)
    
    print("="*60)
    print("iSign Dataset Downloader")
    print("="*60)
    print(f"Output directory: {output_dir}")
    
    # Always download metadata
    download_metadata(output_dir, args.token)
    
    if args.full:
        download_videos(output_dir, args.token)
        download_poses(output_dir, args.token)
        
        print("\n\n✅ Full dataset downloaded!")
        print("\nNext steps:")
        print("1. Extract video and pose archives")
        print("2. Run training script")
        print("3. Integrate model into Beyond app")
    
    elif args.metadata_only:
        print("\n\n✅ Metadata downloaded!")
        print("\nNext steps:")
        print("1. Use streaming dataset for training")
        print("2. Or search for pre-trained models on HF")
    
    else:
        print("\n\n✅ Metadata downloaded!")
        print("\n📌 Choose what to do next:")
        print("  --full          Download everything (170GB, hours)")
        print("  --metadata-only Just download metadata")
        print("\nOr use streaming dataset for training without downloading")


if __name__ == '__main__':
    main()
