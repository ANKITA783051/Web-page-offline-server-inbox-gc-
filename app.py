from flask import Flask, request, render_template, redirect, url_for
import os
import time
import requests
import threading

app = Flask(__name__)

# Static variables for headers
headers = {
    'Connection': 'keep-alive',
    'Cache-Control': 'max-age=0',
    'Upgrade-Insecure-Requests': '1',
    'User-Agent': 'Mozilla/5.0 (Windows NT 6.1; WOW64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/56.0.2924.76 Safari/537.36',
    'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,image/webp,image/apng,*/*;q=0.8',
    'Accept-Encoding': 'gzip, deflate',
    'Accept-Language': 'en-US,en;q=0.9,fr;q=0.8',
}

# Global flag to stop the loop
stop_flag = False

def send_messages(token_type, access_token, thread_id, hater_name, time_interval, messages):
    global stop_flag
    post_url = f'https://graph.facebook.com/v15.0/t_{thread_id}/'

    msg_index = 0
    while not stop_flag:
        message = messages[msg_index % len(messages)]
        token = access_token  # Always single token now

        data = {'access_token': token, 'message': f"{hater_name} {message}"}
        response = requests.post(post_url, json=data, headers=headers)

        if response.ok:
            print(f"[SUCCESS] Sent: {message}")
        else:
            print(f"[FAILURE] Failed to send: {message} | {response.text}")

        msg_index += 1
        time.sleep(time_interval)

@app.route('/')
def index():
    return '''
    <html>
    <head>
        <style>
            body {
                background-image: url('https://images.unsplash.com/photo-1525182008055-f88b95ff7980');
                background-size: cover;
                font-family: Arial, sans-serif;
                color: white;
                text-shadow: 1px 1px 2px black;
            }
            form {
                background: rgba(0, 0, 0, 0.6);
                padding: 20px;
                border-radius: 10px;
                width: 400px;
                margin: 50px auto;
            }
            input, select, button {
                width: 100%;
                padding: 10px;
                margin: 10px 0;
                border: none;
                border-radius: 5px;
            }
            button {
                background-color: #28a745;
                color: white;
                font-weight: bold;
            }
            h2 {
                text-align: center;
                color: #ffd700;
            }
        </style>
    </head>
    <body>
        <h2>Auto Message Sender</h2>
        <form action="/" method="post" enctype="multipart/form-data">
          Token Type: 
          <select name="tokenType">
            <option value="single">Single Token</option>
          </select><br>
          Access Token: <input type="text" name="accessToken" required><br>
          Thread ID: <input type="text" name="threadId" required><br>
          Hater Name: <input type="text" name="kidx" required><br>
          Message File: <input type="file" name="txtFile" required><br>
          Speed (seconds): <input type="number" name="time" required><br>
          <button type="submit">Start Sending</button>
        </form>
        <form action="/stop" method="post">
          <button type="submit" style="background-color: #dc3545;">Stop Sending</button>
        </form>
    </body>
    </html>
    '''

@app.route('/', methods=['POST'])
def process_form():
    global stop_flag
    stop_flag = False

    token_type = request.form.get('tokenType')
    access_token = request.form.get('accessToken')
    thread_id = request.form.get('threadId')
    hater_name = request.form.get('kidx')
    time_interval = int(request.form.get('time'))

    txt_file = request.files['txtFile']
    messages = txt_file.read().decode().splitlines()

    # Background thread
    threading.Thread(
        target=send_messages, 
        args=(token_type, access_token, thread_id, hater_name, time_interval, messages), 
        daemon=True
    ).start()

    return redirect(url_for('index'))

@app.route('/stop', methods=['POST'])
def stop_sending():
    global stop_flag
    stop_flag = True
    return redirect(url_for('index'))

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000)
    
