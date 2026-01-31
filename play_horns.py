from http.server import HTTPServer, SimpleHTTPRequestHandler
from threading import Thread
from functools import partial
import pychromecast
import os
import random
import time
import socket


def get_local_ip():
    s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    try:
        s.connect(("8.8.8.8", 80))
        ip = s.getsockname()[0]
    except Exception:
        ip = "127.0.0.1"
    finally:
        s.close()
    return ip


def play_mp3_from_folder(
    mp3_folder,
    cast_name,
    play_time,
    make_stop,
    volume=0.7,
    server_port=8000,
):
    if not os.path.exists(mp3_folder):
        raise Exception(f"Folder does not exist: {mp3_folder}")

    mp3_files = [f for f in os.listdir(mp3_folder) if f.lower().endswith(".mp3")]
    if not mp3_files:
        raise Exception(f"No MP3 files found in folder: {mp3_folder}")

    selected_mp3 = random.choice(mp3_files)
    print(f"Selected MP3: {selected_mp3}")

    handler = partial(SimpleHTTPRequestHandler, directory=mp3_folder)
    httpd = HTTPServer(("0.0.0.0", server_port), handler)
    server_thread = Thread(target=httpd.serve_forever, daemon=True)
    server_thread.start()

    browser = None
    try:
        local_ip = get_local_ip()
        mp3_url = f"http://{local_ip}:{server_port}/{selected_mp3}"

        chromecasts, browser = pychromecast.get_chromecasts()
        cast = next(
            cc for cc in chromecasts
            if cc.cast_info.friendly_name == cast_name
        )

        cast.wait()
        cast.quit_app()
        cast.set_volume(volume)

        mc = cast.media_controller
        mc.play_media(mp3_url, "audio/mpeg")
        mc.block_until_active()

        print(f"Playing {selected_mp3} on {cast.cast_info.friendly_name}")

        start_time = time.time()
        while time.time() - start_time < play_time:
            time.sleep(0.2)

        if make_stop and mc.status.player_state == "PLAYING":
            mc.stop()
            time.sleep(0.5)

    finally:
        if browser:
            pychromecast.discovery.stop_discovery(browser)
        httpd.shutdown()


# ===============================
# 🔹 ASYNC / NON-BLOCKING WRAPPER
# ===============================

def play_mp3_from_folder_async(*args, **kwargs):
    Thread(
        target=play_mp3_from_folder,
        args=args,
        kwargs=kwargs,
        daemon=True,   # fire-and-forget
    ).start()


# ===============================
# 🔹 Convenience wrappers
# ===============================

def play_random_mp3(mp3_folder, cast_name, play_time, make_stop):
    play_mp3_from_folder_async(
        mp3_folder,
        cast_name,
        play_time,
        make_stop,
        volume=0.7,
    )


def play_sad_mp3(mp3_folder, cast_name, play_time, make_stop):
    play_mp3_from_folder_async(
        mp3_folder,
        cast_name,
        play_time,
        make_stop,
        volume=0.8,
    )


def play_game_start_mp3(mp3_folder, cast_name, play_time, make_stop):
    play_mp3_from_folder_async(
        mp3_folder,
        cast_name,
        play_time,
        make_stop,
        volume=0.7,
    )
