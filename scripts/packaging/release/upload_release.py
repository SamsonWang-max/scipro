"""
发布上传脚本
Release Upload Script
"""

import argparse
import os
import subprocess
from pathlib import Path

try:
    import requests
except ImportError:
    print("Error: requests library required. Install with: pip install requests")
    exit(1)

PROJECT_ROOT = Path(__file__).parent.parent.parent.parent
DIST_DIR = PROJECT_ROOT / "dist"


def upload_to_github_release(version, token, files):
    """上传到 GitHub Release"""
    tag = f"v{version}"
    repo = os.environ.get("GITHUB_REPOSITORY", "scivispro/scivis-pro")
    
    # 获取 release ID
    url = f"https://api.github.com/repos/{repo}/releases/tags/{tag}"
    headers = {
        "Authorization": f"token {token}",
        "Accept": "application/vnd.github.v3+json"
    }
    
    response = requests.get(url, headers=headers)
    if response.status_code != 200:
        print(f"Error: Release {tag} not found")
        return False
    
    release_id = response.json()["id"]
    upload_url = f"https://uploads.github.com/repos/{repo}/releases/{release_id}/assets"
    
    # 上传文件
    for file_path in files:
        if not Path(file_path).exists():
            print(f"Warning: File not found: {file_path}")
            continue
        
        file_name = Path(file_path).name
        print(f"Uploading {file_name}...")
        
        with open(file_path, 'rb') as f:
            headers_upload = headers.copy()
            headers_upload["Content-Type"] = "application/octet-stream"
            
            upload_response = requests.post(
                f"{upload_url}?name={file_name}",
                headers=headers_upload,
                data=f
            )
            
            if upload_response.status_code == 201:
                print(f"  ✓ {file_name} uploaded successfully")
            else:
                print(f"  ✗ Failed to upload {file_name}: {upload_response.status_code}")
                print(f"    {upload_response.text}")
    
    return True


def upload_to_pypi(version, username, password):
    """上传到 PyPI"""
    print("Building source distribution...")
    subprocess.run(["python", "setup.py", "sdist", "bdist_wheel"], check=True)
    
    print("Uploading to PyPI...")
    subprocess.run(
        ["twine", "upload", "dist/*"],
        env={
            **os.environ,
            "TWINE_USERNAME": username,
            "TWINE_PASSWORD": password
        },
        check=True
    )
    
    print("Upload to PyPI complete.")


def main():
    parser = argparse.ArgumentParser(description="Upload release")
    parser.add_argument("--version", required=True, help="Release version")
    parser.add_argument("--platform", choices=["windows", "macos", "linux", "all"], 
                       default="all", help="Platform to upload")
    parser.add_argument("--github-token", help="GitHub token")
    parser.add_argument("--pypi", action="store_true", help="Upload to PyPI")
    parser.add_argument("--pypi-username", help="PyPI username")
    parser.add_argument("--pypi-password", help="PyPI password")
    
    args = parser.parse_args()
    
    version = args.version
    
    # 收集文件
    files = []
    
    if args.platform in ["windows", "all"]:
        files.extend(list(DIST_DIR.glob("*.exe")))
    
    if args.platform in ["macos", "all"]:
        files.extend(list(DIST_DIR.glob("*.dmg")))
        files.extend(list(DIST_DIR.glob("*.app")))
    
    if args.platform in ["linux", "all"]:
        files.extend(list(DIST_DIR.glob("*.AppImage")))
        files.extend(list(DIST_DIR.glob("*.deb")))
        files.extend(list(DIST_DIR.glob("*.rpm")))
    
    files = [str(f) for f in files if f.exists()]
    
    if not files:
        print("No files found to upload")
        return
    
    print(f"Files to upload: {len(files)}")
    for f in files:
        print(f"  - {Path(f).name}")
    
    # 上传到 GitHub
    if args.github_token:
        print("\nUploading to GitHub Release...")
        upload_to_github_release(version, args.github_token, files)
    
    # 上传到 PyPI
    if args.pypi:
        if not args.pypi_username or not args.pypi_password:
            print("Error: PyPI username and password required")
            return
        upload_to_pypi(version, args.pypi_username, args.pypi_password)
    
    print("\nUpload complete!")


if __name__ == "__main__":
    main()

