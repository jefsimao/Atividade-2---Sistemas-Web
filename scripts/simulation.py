import json
import sys
import os
from pathlib import Path

# Ensure project runs even when clicking "Run" in editor
PROJECT_ROOT = Path(__file__).resolve().parents[1]
if str(PROJECT_ROOT) not in sys.path:
	sys.path.insert(0, str(PROJECT_ROOT))
os.chdir(PROJECT_ROOT)

from scripts.lib.json_db import write_json
from functions.order_receiver import handler as receive
from functions.route_processor import handler as routes
from functions.order_status_updater import handler as status


def reset():
	write_json("data/queues/received_orders_queue.json", [])
	write_json("data/queues/processed_orders_queue.json", [])
	write_json("data/notifications/notification_queue.json", [])
	write_json("data/logs/log_table.json", [])


def run_flow():
	with open('events/order_received.json', 'r', encoding='utf-8') as f:
		evt = json.load(f)
	r1 = receive(evt)
	r2 = routes({ "orderId": evt["orderId"] })
	r3 = status({ "orderId": evt["orderId"], "newStatus": "IN_TRANSIT" })
	return { "r1": r1, "r2": r2, "r3": r3 }


if __name__ == "__main__":
	cmd = sys.argv[1] if len(sys.argv) > 1 else "flow"
	if cmd == "reset":
		reset()
		print("OK reset")
	elif cmd == "receive":
		with open('events/order_received.json', 'r', encoding='utf-8') as f:
			print(receive(json.load(f)))
	elif cmd == "routes":
		with open('events/order_processed.json', 'r', encoding='utf-8') as f:
			print(routes(json.load(f)))
	elif cmd == "status":
		with open('events/order_status.json', 'r', encoding='utf-8') as f:
			print(status(json.load(f)))
	else:
		print(run_flow())