SHOPSTOCK - MULTI-ALGORITHM DISTRIBUTED STOCK MANAGEMENT

Algorithms demonstrated
1. Lamport Logical Clock: scalar timestamps order distributed events.
2. Vector Clock: process vectors track causal relationships and message delivery.
3. Ricart-Agrawala Mutual Exclusion: the order workflow demonstrates requesting permission, entering a critical section, updating shared stock, and releasing it.

Important academic note:
This is a single Flask application that simulates three logical processes (P1, P2, P3). It is an educational simulation, not a deployment across separate computers. The Ricart-Agrawala flow is simplified: the demo assumes P1 and P3 grant permission and does not implement real asynchronous peer-to-peer networking or simultaneous competing requests.

Run on Windows / VS Code:
1. Extract the ZIP.
2. Open the extracted folder in VS Code.
3. Open Terminal in that folder.
4. Create an environment (optional): py -m venv venv
5. Activate: venv\Scripts\activate
6. Install: pip install -r requirements.txt
7. Run: python app.py
8. Open http://127.0.0.1:5000

The app starts with sample casual shopping products and prices in Indian rupees. Data is stored in memory and resets when the server restarts or Reset demo is clicked.
