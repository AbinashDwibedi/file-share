import json
import os
import socket


BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
STATE_FILE = os.path.join(BASE_DIR,"env.json")

def get_state():
    if not os.path.exists(STATE_FILE):
        return None
    
    try:
        with open(STATE_FILE,"r") as file:
            data = json.load(file)
            if data.get("host") and data.get("port"):
                if "device_name" not in data:
                    data["device_name"] = "Unknown Device"
                return data
    except (json.JSONDecodeError, OSError) as err:
        print(f"State file error (resetting): {err}")
        return None
    except Exception as err:
        print(f"Unexpected error: {err}")
        return None
    return None

def save_state(host,port,device_name="Unknown Device"):
    data = {
        "host":host,
        "port":port,
        "device_name":device_name
    }
    with open(STATE_FILE,"w")as file:
        json.dump(data,file)

def delete_state():
    if os.path.exists(STATE_FILE):
        os.remove(STATE_FILE)

def check_online(host,port,timeout = 1):
    try:
        socket.create_connection((host,port),timeout=timeout)
        return True
    except:
        return False