import requests
import json

# WLED device IP
wled_ip = "192.168.2.104"

# API endpoint
url = f"http://{wled_ip}/json/state"

# JSON payload
payload = {
    "on": False,
    "ps": 1
}

state = 'normal'

# Make the POST request
if state == 'normal':
    payload = {
        "on": True,
        "ps": 1
    }
elif state == 'gameOn':
    payload = {
        "on": True,
        "ps": 2
    }
elif state == 'goal':
    payload = {
        "on": True,
        "ps": 6
    }


try:
    response = requests.post(url, json=payload, timeout=5)
    response.raise_for_status()  # Raises an error for bad responses
    print("WLED updated successfully!")
    print("Response:", response.json())  # Optional: prints WLED state after update
except requests.exceptions.RequestException as e:
    print("Error communicating with WLED:", e)



