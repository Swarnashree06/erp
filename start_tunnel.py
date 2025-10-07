from pyngrok import ngrok
import time

print('Creating ngrok tunnel to http://127.0.0.1:5000 ...')
t = ngrok.connect(5000)
print('Public URL:', t.public_url)
print('Tunnel created. Press Ctrl+C to stop.')
try:
    while True:
        time.sleep(3600)
except KeyboardInterrupt:
    print('Shutting down tunnel...')
    ngrok.disconnect(t.public_url)
    print('Tunnel closed')
