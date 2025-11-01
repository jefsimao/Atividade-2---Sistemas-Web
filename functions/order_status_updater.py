from scripts.lib.json_db import read_json, write_json, push_json_array
from datetime import datetime
import json


def handler(event=None, context=None):
	order_id = None
	new_status = None
	if event and isinstance(event, dict) and event.get("orderId"):
		order_id = event["orderId"]
		new_status = event.get("newStatus", "DELIVERED")
	else:
		queue = read_json("data/queues/processed_orders_queue.json", []) or []
		if not queue:
			return { "ok": False, "reason": "No processed orders" }
		msg = queue.pop(0)
		order_id = msg["orderId"]
		new_status = "IN_TRANSIT"
		write_json("data/queues/processed_orders_queue.json", queue)

	db = read_json("data/db/logistics_db.json", []) or []
	existing = next((x for x in db if x.get("orderId") == order_id), None)
	if not existing:
		return { "ok": False, "reason": "Order not found" }

	existing["status"] = new_status
	write_json("data/db/logistics_db.json", [x for x in db if x.get("orderId") != order_id] + [existing])

	push_json_array("data/logs/log_table.json", { "source": "orderStatusUpdater", "orderId": order_id, "status": new_status, "date": datetime.utcnow().isoformat() })
	push_json_array("data/notifications/notification_queue.json", { "type": "STATUS_UPDATED", "orderId": order_id, "status": new_status, "when": datetime.utcnow().isoformat() })

	return { "ok": True, "orderId": order_id, "status": new_status }


if __name__ == "__main__":
	with open('events/order_status.json', 'r', encoding='utf-8') as f:
		print(handler(json.load(f)))