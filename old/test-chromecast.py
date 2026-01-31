import pychromecast
import time

# Discover Chromecast / Google Home devices
chromecasts, browser = pychromecast.get_chromecasts()
print(chromecasts)
cast = next(cc for cc in chromecasts if "Google Home" in cc.device.friendly_name)

cast.wait()

# URL to your MP3
mp3_url = "http://192.168.1.50:8000/alert.mp3"

mc = cast.media_controller
mc.play_media(mp3_url, "audio/mpeg")
mc.block_until_active()

print("Playing MP3 on Google Home 🎶")

time.sleep(10)  # keep script alive while playing