import urequests
import ujson
import machine
import os
import time
from config import *
BASE_URL = (
    "https://raw.githubusercontent.com/"
    f"{GITHUB_USER}/"
    f"{GITHUB_REPO}/"
    f"{GITHUB_BRANCH}/"
    )
VERSION_URL = BASE_URL + "version.json"
LOCAL_VERSION_FILE = "version.json"
def get_local_version():
    try:
        with open(LOCAL_VERSION_FILE, "r") as f:
            data = ujson.loads(f.read())
            return data["version"]
        except:
            return "0.0.0"

def get_remote_version():
    try:
        response = urequests.get(VERSION_URL)
        data = response.json()
        response.close()
        return data
    except Exception as e:
        print("Version fetch failed:", e)
        return None

def download_file(path):
    url = BASE_URL + path
    response = urequests.get(url)
        if response.status_code != 200:
            response.close()
            return False
    content = response.text
    response.close()
    
    try:
        os.rename(path, path + ".bak")
    except:
        pass
    dirs = path.split("/")[:-1]
    current = ""
    for d in dirs:
        current += "/" + d
        try:
            os.mkdir(current)
        except:
            pass
    with open(path, "w") as f:
        f.write(content)
    return True

def perform_update():
    remote = get_remote_version()
    if not remote:
        return False
    local_version = get_local_version()
    remote_version = remote["version"]
    if local_version == remote_version:
        return False
    success = True
    for file in remote["files"]:
        if not download_file(file):
            success = False
        break
    if success:
        with open(LOCAL_VERSION_FILE, "w") as f:
            f.write(ujson.dumps(remote))
        time.sleep(2)
        machine.reset()
    return success