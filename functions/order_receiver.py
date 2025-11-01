from scripts.lib.json_db import push_json_array, write_json, read_json
from datetime import datetime
import json


def handler(event, context=None):
	order = json.loads(event) if isinstance(event, str) else event
	enqueued_at = datetime.utcnow().isoformat()
	record = { **order, "enqueuedAt": enqueued_at }
	push_json_array("data/queues/received_orders_queue.json", record)
	push_json_array("data/notifications/notification_queue.json", { "type": "NEW_ORDER", "orderId": order["orderId"], "when": enqueued_at })
	push_json_array("data/logs/log_table.json", { "source": "orderReceiver", "orderId": order["orderId"], "date": enqueued_at })

	db = read_json("data/db/logistics_db.json", []) or []
	if not any(x.get("orderId") == order["orderId"] for x in db):
		db.append({ "orderId": order["orderId"], "status": "RECEIVED", "route": None })
		write_json("data/db/logistics_db.json", db)
	return { "ok": True, "orderId": order["orderId"] }


if __name__ == "__main__":
	with open('events/order_received.json', 'r', encoding='utf-8') as f:
		print(handler(json.load(f)))