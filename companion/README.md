# Chaabi family viewer (optional companion container)

Chaabi saves the Family Map and the emergency card as Markdown files on the NAS. This small container shows them as a clean, phone-friendly page on the home network. When someone is in hospital, a family member can open the emergency card on their phone in two taps. The headline line appears as tiles, and every label appears as a coloured chip.

It is optional. The Chaabi Skill works fully without it.

## What it does, and what it never does

- It reads only Chaabi's own files (`Family-Map…`, `Emergency-Card…`, `Readiness-Report…`, `Continuity-Plan…`) from one folder, mounted **read-only**.
- It shows nothing until the password is entered, and refuses to start without one of at least 12 characters. After 20 wrong passwords in a minute it locks everyone out for that minute, so guessing gains nothing.
- It cannot change, upload or delete anything: every request except viewing is refused.
- It runs as an unprivileged user in a read-only container with no extra capabilities, limited memory and processes, and it is published on the NAS's LAN address only.
- It runs on the stock `python:3.13-alpine` image, using only the Python standard library. Nothing is installed or downloaded at runtime, and the page loads no outside scripts, fonts or images.
- Its log records only the request method and status, never file names.

## Set it up in the UGREEN Docker app

1. Copy the `companion` folder (`viewer.py` and `docker-compose.yml`) to a folder on the NAS, for example `docker/chaabi-viewer`.
2. In the Docker app, create a new project (Compose) from that folder.
3. Set these environment variables for the project:
   - `CHAABI_VIEWER_PASSWORD`: a password of at least 12 characters, used nowhere else, to share with the family.
   - `CHAABI_MAP_FOLDER`: the full NAS path of the folder where Chaabi saves the map and the card, such as the path of `Family/Chaabi` shown in the file manager's folder properties.
   - `CHAABI_BIND_IP`: the NAS's address on the home network, for example `192.168.1.20`.
   - Optional `CHAABI_UID` and `CHAABI_GID`: a NAS user and group that can read the map folder. If the viewer shows no files, the default unprivileged user cannot read them; set these to the IDs of a NAS user who can.
4. Start the project. On a phone on the same Wi-Fi, open `http://<NAS address>:8088`, enter any user name and the password. The browser remembers it until it is closed.

## Keep it private

- The page uses plain HTTP, so anyone on the same Wi-Fi could read the password and the pages. Use it only on a home network whose devices you trust, not a guest network. If the NAS offers a reverse proxy with HTTPS, put the viewer behind it.
- Never forward port 8088 to the internet. Check from a phone on mobile data that `http://<public address>:8088` does not open.
- Share the password only with the family members who may already open the map folder. Anyone with admin access to the NAS Docker app can also see it.
- Stop the project whenever it is not needed.

## Run it on a computer (for testing)

```
CHAABI_VIEWER_PASSWORD='a long password' CHAABI_MAP_DIR=path/to/maps python companion/viewer.py
```
