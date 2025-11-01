from math import sqrt


def calculate_euclidean_distance(point1, point2):
	"""
	Calculates the Euclidean distance between two geographic points.
	
	Args:
		point1: tuple (latitude, longitude) of first point
		point2: tuple (latitude, longitude) of second point
		
	Returns:
		float: Euclidean distance between the points
	"""
	if not point1 or not point2:
		return float('inf')
	
	if len(point1) < 2 or len(point2) < 2:
		return float('inf')
	
	lat1, lon1 = point1
	lat2, lon2 = point2
	
	# Calculate Euclidean distance
	squared_distance = (lat1 - lat2)**2 + (lon1 - lon2)**2
	
	# Return square root (distance)
	return sqrt(squared_distance)


def find_best_warehouse(client_lat, client_lon, warehouses):
	"""
	Find the closest warehouse to the client based on Euclidean distance.
	
	Args:
		client_lat: client's latitude
		client_lon: client's longitude
		warehouses: list of dictionaries with warehouse data
		
	Returns:
		dict: closest warehouse or None if none found
	"""
	if not warehouses:
		return None
	
	best_warehouse = None
	min_distance = float('inf')
	
	client_point = (client_lat, client_lon)
	
	for warehouse in warehouses:
		lat = warehouse.get('latitude')
		lon = warehouse.get('longitude')
		
		if lat is None or lon is None:
			continue
		
		warehouse_point = (lat, lon)
		distance = calculate_euclidean_distance(client_point, warehouse_point)
		
		if distance < min_distance:
			min_distance = distance
			best_warehouse = warehouse
	
	return best_warehouse


if __name__ == "__main__":
	# Test function
	client = (2, 3)
	warehouse_1 = (2, 4)
	warehouse_2 = (3, 4)
	
	print(f"Distance client to warehouse 1: {calculate_euclidean_distance(client, warehouse_1)}")
	print(f"Distance client to warehouse 2: {calculate_euclidean_distance(client, warehouse_2)}")