# from http.server import HTTPServer, SimpleHTTPRequestHandler
# from threading import Thread
# import os

# MP3_FOLDER = r"goalhorns"
# SERVER_PORT = 8000

# # --- Start server in a background thread ---
# os.chdir(MP3_FOLDER)  # make sure this is the folder with MP3s

# def start_server():
#     handler = SimpleHTTPRequestHandler
#     httpd = HTTPServer(("0.0.0.0", SERVER_PORT), handler)
#     print(f"Serving MP3s at http://0.0.0.0:{SERVER_PORT}")
#     httpd.serve_forever()

# server_thread = Thread(target=start_server, daemon=True)
# server_thread.start()

# print("HTTP server running in background")