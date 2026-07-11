import os
import re
import subprocess
from xmlrpc.client import Boolean
import requests
from tqdm import tqdm

build_id_file = "./build_id.txt"
archive = "https://files.ksa-archive.net"
archive_version_list = "https://raw.githubusercontent.com/H4ckerxx44/ksa-archive-net/refs/heads/main/src/main.ts"
build_directory = "./builds"
ksa_executable = "C:/Program Files/Kitten Space Agency/KSA.exe"


def download_build(build: int, file_name: str):
    print(f"Downloading build {build}...")

    os.makedirs(build_directory, exist_ok=True)  # ensure builds directory exists
    url = f"{archive}/builds/{build}/{file_name}"
    file = f"./builds/{file_name}"

    response = requests.get(url, stream=True)

    total_size = int(response.headers.get("content-length", 0))
    block_size = 1024

    with tqdm(total=total_size, unit="B", unit_scale=True) as progress_bar:
        with open(file, "wb") as file:
            for data in response.iter_content(block_size):
                progress_bar.update(len(data))
                file.write(data)

    if total_size != 0 and progress_bar.n != total_size:
        raise RuntimeError("Could not download file")

    print("Build successfully downloaded")


def install_build(file_name: str):
    print(f"Installing {file_name} (you will get an administrator promt in a second)")

    # Run the command and wait for it to complete
    result = subprocess.run(
        [f"{build_directory}/{file_name}", "/SILENT", "/SUPPRESSMSGBOXES", "NORESTART"]
    )

    # Inno Setup (and most Windows executables) returns 0 if successful
    if result.returncode == 0:
        print("Installation completed successfully!")
    else:
        # A non-zero return code means something went wrong
        raise RuntimeError(f"Installation failed. Exit code: {result.returncode}")


def fetch_latest_version():
    print("Checking for new version...")
    res = requests.get(archive_version_list)

    versions_regex = r"\[(\d*), ?\"(\d\d\d\d-\d\d-\d\d)\", +\"(.*)\",.*,.*,.*,.*\]"

    matches = re.findall(versions_regex, res.text)

    versions = []

    for match in matches:
        build = int(match[0])
        date = match[1]
        file_name = match[2]

        version = {"build": build, "date": date, "file_name": file_name}

        versions.append(version)

    versions.sort(key=lambda x: x["build"], reverse=True)

    print(f"Found {len(versions)} versions")

    return versions[0]


def ksa_auto_updater(run: Boolean):
    latest = fetch_latest_version()

    try:
        with open(build_id_file, "r") as file:
            current = int(file.read())
    except FileNotFoundError:
        current = "None"

    if current != latest["build"]:
        print(
            f"New version is available (currently installed: {current}, latest {latest['build']})"
        )

        download_build(latest["build"], latest["file_name"])
        install_build(latest["file_name"])

        with open(build_id_file, "w+") as file:
            file.write(f"{latest['build']}")

        print("Installed build id updated")

    else:
        print(f"Latest version already installed ({latest['build']})")

    if run:
        print(f"Launching game ({ksa_executable})")
        os.startfile(ksa_executable)
