from flask import Flask, render_template, request, jsonify
from datetime import datetime
from copy import deepcopy

app = Flask(__name__)

products = [
    {"id": 1, "name": "Classic T-Shirt", "category": "Clothing", "price": 599, "stock": 24},
    {"id": 2, "name": "Blue Jeans", "category": "Clothing", "price": 1299, "stock": 15},
    {"id": 3, "name": "Casual Sneakers", "category": "Footwear", "price": 1899, "stock": 10},
    {"id": 4, "name": "Everyday Backpack", "category": "Accessories", "price": 999, "stock": 8},
    {"id": 5, "name": "Checked Shirt", "category": "Clothing", "price": 899, "stock": 18},
]
orders = []
events = []
lamport_clock = 0
vector_clocks = {"P1": [0, 0, 0], "P2": [0, 0, 0], "P3": [0, 0, 0]}
next_id = 6
mutex_log = []

def tick(process, action, details, received=None):
    global lamport_clock
    if received is None:
        lamport_clock += 1
    else:
        lamport_clock = max(lamport_clock, received) + 1
    events.insert(0, {"time": datetime.now().strftime("%H:%M:%S"), "process": process,
                      "clock": lamport_clock, "action": action, "details": details})
    return lamport_clock

def vector_event(process):
    idx = {"P1": 0, "P2": 1, "P3": 2}[process]
    vector_clocks[process][idx] += 1
    return vector_clocks[process][:]

def snapshot():
    return {"products": products, "orders": orders, "events": events[:30],
            "lamport": lamport_clock, "vectors": vector_clocks, "mutex_log": mutex_log[-12:]}

@app.route("/")
def home():
    return render_template("index.html")

@app.get("/api/state")
def state():
    return jsonify(snapshot())

@app.post("/api/products")
def add_product():
    global next_id
    d = request.json
    p = {"id": next_id, "name": d["name"], "category": d["category"],
         "price": float(d["price"]), "stock": int(d["stock"])}
    next_id += 1
    products.append(p)
    tick("P1", "Product added", p["name"])
    vector_event("P1")
    return jsonify(snapshot())

@app.post("/api/order")
def place_order():
    d = request.json
    p = next((x for x in products if x["id"] == int(d["product_id"])), None)
    qty = int(d["quantity"])
    if not p or qty < 1:
        return jsonify({"error": "Choose a valid product and quantity."}), 400
    if p["stock"] < qty:
        return jsonify({"error": "Not enough stock available."}), 400
    # Ricart–Agrawala educational simulation: three peers request the critical section.
    request_clock = tick("P2", "Critical-section request", f"Order for {p['name']}")
    mutex_log.append(f"P2 requests access with timestamp {request_clock}.")
    mutex_log.append("P1 and P3 reply OK; no earlier competing request is pending.")
    p["stock"] -= qty
    order = {"id": len(orders)+1, "product": p["name"], "quantity": qty,
             "total": round(p["price"] * qty, 2), "status": "Confirmed"}
    orders.insert(0, order)
    tick("P3", "Stock updated", f"{p['name']} −{qty}", received=request_clock)
    vector_event("P2")
    vector_clocks["P3"] = [max(a,b) for a,b in zip(vector_clocks["P3"], vector_clocks["P2"])]
    vector_event("P3")
    mutex_log.append(f"P2 enters critical section, updates stock, then releases it for order #{order['id']}.")
    return jsonify(snapshot())

@app.post("/api/vector/send")
def vector_send():
    d = request.json
    sender, receiver = d.get("sender", "P1"), d.get("receiver", "P2")
    if sender not in vector_clocks or receiver not in vector_clocks:
        return jsonify({"error": "Invalid process."}), 400
    sent = vector_event(sender)
    ri = {"P1":0, "P2":1, "P3":2}[receiver]
    vector_clocks[receiver] = [max(a,b) for a,b in zip(vector_clocks[receiver], sent)]
    vector_clocks[receiver][ri] += 1
    tick(receiver, "Message received", f"{sender} → {receiver}; vector {sent}")
    return jsonify(snapshot())

@app.post("/api/reset")
def reset():
    global products, orders, events, lamport_clock, vector_clocks, next_id, mutex_log
    products = [
        {"id": 1, "name": "Classic T-Shirt", "category": "Clothing", "price": 599, "stock": 24},
        {"id": 2, "name": "Blue Jeans", "category": "Clothing", "price": 1299, "stock": 15},
        {"id": 3, "name": "Casual Sneakers", "category": "Footwear", "price": 1899, "stock": 10},
        {"id": 4, "name": "Everyday Backpack", "category": "Accessories", "price": 999, "stock": 8},
        {"id": 5, "name": "Checked Shirt", "category": "Clothing", "price": 899, "stock": 18},
    ]
    orders, events, mutex_log = [], [], []
    lamport_clock, next_id = 0, 6
    vector_clocks = {"P1": [0,0,0], "P2": [0,0,0], "P3": [0,0,0]}
    return jsonify(snapshot())

if __name__ == "__main__":
    app.run(debug=True)
