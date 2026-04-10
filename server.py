import random
from flask import Flask, request, jsonify, render_template_string

esp32_instruction_set ={"led": 0,"room":1}
esp32_data = {"ldr": 0}  

server = Flask(__name__)


#server - esp32 
@server.route('/data', methods=['POST']) #esp32 data  to server
def receive_data():
    data = request.json
    if data is None:
        return 'Bad Request', 400
    esp32_data.update(data)
    print("Received:", data)
    print("\n Latest data:", esp32_data,"\n")
    return 'OK', 200

@server.route('/instruction', methods=['GET'])           #server recieve , polling request from esp32
def send_instruction():
    return jsonify(esp32_instruction_set), 200



#server - webpage 
@server.route('/data', methods=['GET'])           #data received by server pass to browser
def send_data():
    return jsonify(esp32_data), 200             


@server.route('/instruction', methods=['POST'])              #led toggle instuction sent by the webpage 
def receive_instruction():
    data = request.json
    if data is None:
        return 'Bad Request', 400
    esp32_instruction_set.update(data)
    print("Instruction received:", esp32_instruction_set)
    return 'OK', 200


#for webpage dashboard 
@server.route('/')        #showing the webpage/  html page 
def dashboard():
    return render_template_string(HTML)

HTML = '''
<!DOCTYPE html>
<html>
<head>
    <title>Home Automation</title>
    <style>
        body { font-family: Arial; padding: 20px; }
        .sensor {
            background: #f0f0f0;
            padding: 15px;
            margin: 10px 0;
            border-radius: 8px;
        }
        .value {
            font-size: 24px;
            font-weight: bold;
            color: #333;
        }
    </style>
</head>
<body>
    <h2>Home Automation Dashboard</h2>

    <div class="sensor">
        <p>Sensor</p>
        <p class="value"><span id="ldr">--</span></p>
    </div>

    <div class="sensor">
        <p>Value </p>
        <p class="value"><span id="distance">--</span></p>
    </div>

    <h2>LED Control</h2>
    <input type="checkbox" id="ledToggle" onchange="toggleLed()">
    <label>LED On/Off</label>

    <script>
        function fetchData()
        {
            fetch('/data')
            .then(response => response.json())
            .then(data => {
                document.getElementById('ldr').innerText = "ldr";
                document.getElementById('distance').innerText = data.value ?? '--';
            })
            .catch(err => {
                console.log('Fetch error:', err);
            });
        }

       function toggleLed()
        {
            let state = document.getElementById('ledToggle').checked ? 1 : 0;
            fetch('/instruction', {
                method: 'POST',
                headers: {'Content-Type': 'application/json'},
                body: JSON.stringify({led: state})
            });
        }

        setInterval(fetchData, 3000);
        fetchData();
    </script>
</body>
</html>
'''

server.run(host='0.0.0.0', port=5000, debug=True)