
import json
import io
import zipfile
import plistlib
import urllib.request
import os
from pathlib import Path

UPSTREAM = "Sami-Wali/ryP0"
SOURCE_URL = (
    "https://raw.githubusercontent.com/"
    "TeaholicAmy/ryP0/main/source.json"
)
ICON_URL = (
    "https://raw.githubusercontent.com/"
    "LiveContainer/LiveContainer/main/screenshots/AppIcon1024.png"
)
headers = {
    "User-Agent": "ryP0-SideStore-Updater",
    "Accept": "application/vnd.github+json"
}

token = os.getenv("GITHUB_TOKEN")
if token:
    headers["Authorization"] = f"Bearer {token}"

def fetch_json(url):
    request = urllib.request.Request(url, headers=headers)
    with urllib.request.urlopen(request, timeout=60) as response:
        return json.load(response)

release = fetch_json(
    f"https://api.github.com/repos/{UPSTREAM}/releases/latest"
)

asset = next(
    (
        item for item in release["assets"]
        if item["name"].lower().endswith(".ipa")
    ),
    None
)

if asset is None:
    raise RuntimeError("Original unsigned IPA not found")

download_url = asset["browser_download_url"]

request = urllib.request.Request(
    download_url,
    headers={"User-Agent": "ryP0-SideStore-Updater"}
)

with urllib.request.urlopen(request, timeout=180) as response:
    ipa_data = response.read()

with zipfile.ZipFile(io.BytesIO(ipa_data)) as ipa:
    plist_path = next(
        name for name in ipa.namelist()
        if name.startswith("Payload/")
        and name.endswith(".app/Info.plist")
        and len(name.split("/")) == 3
    )
    info = plistlib.loads(ipa.read(plist_path))

bundle_id = info["CFBundleIdentifier"]
version = info["CFBundleShortVersionString"]
build = info["CFBundleVersion"]

if bundle_id != "com.ry0.ryP0":
    raise RuntimeError("Unexpected bundle identifier")

date = release["published_at"][:10]

version_info = {
    "version": version,
    "buildVersion": str(build),
    "date": date,
    "downloadURL": download_url,
    "localizedDescription": release.get("body") or "Latest release",
    "size": asset["size"]
}

if info.get("MinimumOSVersion"):
    version_info["minOSVersion"] = info["MinimumOSVersion"]

source = {
    "name": "ryP0 Updates",
    "identifier": "com.teaholicamy.ryp0.source",
    "sourceURL": SOURCE_URL,
    "website": "https://github.com/TeaholicAmy/ryP0",
    "subtitle": "Unofficial ryP0 update source",
    "description": "Automatically tracks official ryP0 releases.",
    "iconURL": ICON_URL,
    "tintColor": "#6366F1",
    "apps": [
        {
            "name": "ryP0",
            "bundleIdentifier": bundle_id,
            "developerName": "Sami-Wali",
            "subtitle": "Discover independent iOS software.",
            "localizedDescription": (
                "Browse repositories and install apps "
                "through LiveContainer."
            ),
            "iconURL": ICON_URL,
            "tintColor": "#6366F1",
            "screenshots": {
                "iphone": [
                {
                        "width": 1206,
                        "height": 2613,
                        "imageURL": "https://raw.githubusercontent.com/TeaholicAmy/ryP0/main/screenshots/1.PNG"
                },
                {
                        "width": 1206,
                        "height": 2613,
                        "imageURL": "https://raw.githubusercontent.com/TeaholicAmy/ryP0/main/screenshots/2.PNG"
                },
                {
                        "width": 1206,
                        "height": 2613,
                        "imageURL": "https://raw.githubusercontent.com/TeaholicAmy/ryP0/main/screenshots/3.PNG"
        }
    ]
},
    "versions": [version_info]
        }
    ],
    "news": []
}

Path("source.json").write_text(
    json.dumps(source, indent=2, ensure_ascii=False) + "\n",
    encoding="utf-8"
)

print(f"Updated ryP0 source to {version} ({build})")
