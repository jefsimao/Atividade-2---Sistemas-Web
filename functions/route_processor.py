import sys
from pathlib import Path

# Ensure project runs even when clicking "Run" in editor
PROJECT_ROOT = Path(__file__).resolve().parents[1]
if str(PROJECT_ROOT) not in sys.path:
	sys.path.insert(0, str(PROJECT_ROOT))
import os
os.chdir(PROJECT_ROOT)

from scripts.lib.json_db import read_json, write_json, push_json_array
from scripts.lib.distance import find_best_warehouse
from datetime import datetime
import json


def handler(event=None, context=None):
	queue = read_json("data/queues/received_orders_queue.json", []) or []
	order = None
	if event and isinstance(event, dict) and event.get("orderId"):
		# If event has orderId, search for complete order in queue
		order_id_event = event.get("orderId")
		for o in queue:
			if o.get("orderId") == order_id_event:
				order = o
				queue.remove(o)
				break
		# If not found in queue, use event as basic order
		if not order:
			order = event
	elif queue:
		order = queue.pop(0)
	else:
		return { "ok": False, "reason": "No orders in queue" }

	# Get client data for coordinates
	clients = read_json("data/db/client_db.json", []) or []
	client = next((c for c in clients if c.get("clientId") == order.get("clientId")), None)
	
	# Get available warehouses
	warehouses = read_json("data/db/warehouse_db.json", []) or []
	
	# Determine closest warehouse based on distance
	best_warehouse = None
	route = (event or {}).get("suggestedRoute")
	
	if client and warehouses and order.get("clientId"):
		client_lat = client.get("latitude")
		client_lon = client.get("longitude")
		
		if client_lat is not None and client_lon is not None:
			best_warehouse = find_best_warehouse(client_lat, client_lon, warehouses)
			if best_warehouse:
				# If value > 150, use premium route, else use economic
				total_value = order.get("totalValue", 0)
				route_type = "R-PREMIUM" if (total_value > 150) else "R-ECONOMIC"
				route = f"{route_type}-{best_warehouse.get('warehouseId')}"
	
	# Fallback to default route if no warehouse found or no coordinates
	if not route:
		route = ("R-PREMIUM" if (order.get("totalValue", 0) > 150) else "R-ECONOMIC")

	db = read_json("data/db/logistics_db.json", []) or []
	existing = next((x for x in db if x.get("orderId") == order["orderId"]), { "orderId": order["orderId"] })
	existing["status"] = "PROCESSED"
	existing["route"] = route
	if best_warehouse:
		existing["warehouseId"] = best_warehouse.get("warehouseId")
		existing["warehouseName"] = best_warehouse.get("name")
	write_json("data/db/logistics_db.json", [x for x in db if x.get("orderId") != order["orderId"]] + [existing])

	write_json("data/queues/received_orders_queue.json", queue)
	push_json_array("data/queues/processed_orders_queue.json", { "orderId": order["orderId"], "route": route })
	push_json_array("data/notifications/notification_queue.json", { "type": "ORDER_PROCESSED", "orderId": order["orderId"], "route": route, "when": datetime.utcnow().isoformat() })
	push_json_array("data/logs/log_table.json", { "source": "routeProcessor", "orderId": order["orderId"], "route": route, "date": datetime.utcnow().isoformat() })

	return { "ok": True, "orderId": order["orderId"], "route": route }


if __name__ == "__main__":
	with open('events/order_processed.json', 'r', encoding='utf-8') as f:
		print(handler(json.load(f)))