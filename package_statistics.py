#!/usr/bin/env python3

import argparse
import urllib.request
import urllib.error
import gzip
import sys
from collections import defaultdict

def download_file(arch):
    """Download Debian contents file for a given architecture """
    url = f"https://ftp.debian.org/debian/dists/stable/main/Contents-{arch}.gz"
    filename = f"Contents-{arch}.gz"

    try:
        with urllib.request.urlopen(url) as response:
            with open(filename,"wb") as f:
                while chunk :=  response.read(8192):# Stream download in chunks to avoid loading full file into memory
                    f.write(chunk)

    except urllib.error.HTTPError as e :
        print(f"Download failed:{e.code} {e.reason}", file=sys.stderr)
        sys.exit(1)
    except urllib.error.URLError as e:
        print(f"Network error: {e.reason}", file=sys.stderr)
        sys.exit(1)
    return filename

def parse_file(file_path):
    """Parse gzip file and count number of files per package."""
    package_count = defaultdict(int)

    with gzip.open(file_path,"rt",encoding="utf-8", errors="ignore") as f: # Open compressed file directly
        for line in f:
            parts = line.strip().rsplit(None,1)
            if len(parts) < 2:  # skip header lines and empty lines
                continue
            packages = parts[-1].split(",")  # Last column contains package names, comma-separated
            for pkg in packages:
                pkg_name = pkg.split("/")[-1]  # Normalize package name (remove category prefix like 'libs/')
                package_count[pkg_name] += 1
    return  package_count

def get_top_package(package_count):
    """Return top 10 packages based on file count"""
    # Using sorted() for simplicity — heapq.nlargest() would be
    # marginally faster O(n log k) vs O(n log n) but negligible for ~70k packages
    return sorted(package_count.items(),key=lambda x:x[1],reverse=True)[:10]

def main():
    parser = argparse.ArgumentParser(description="Show top 10 Debian packages by number of associated files.")
    # Accept architecture input
    parser.add_argument("architecture", help="Enter architecture (amd64, arm64, etc.)")
    args = parser.parse_args()
    arch = args.architecture.strip()

    file_path = download_file(arch)     #Download file
    package_count = parse_file(file_path) #Parse file
    top_packages = get_top_package(package_count) # Top 10 packages

    for i,(pkg , count)in enumerate(top_packages,start=1):
        print(f"{i}. {pkg:<30} {count}")  # print the output


if __name__ == "__main__":
    main()

