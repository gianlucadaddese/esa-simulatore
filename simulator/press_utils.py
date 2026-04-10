import numpy as np
from math import sin, cos, radians, tan

def generate_punch(*args, **kwargs):
	# Define the vertices of the polygon for the cat's body
	theta_cur = 41
	d = 180
	polar = np.array([(6, 101), (6, -142), (12, -135),
	                  (5, 135), (70, -135), (10, 135),
	                  (18, 90), (14, -90), (30, 90),
	                  (13, 90), (86, 135), (17, -135),
	                  (42, 157.5), (9.66, 0)], dtype=np.float32)
	coords = [(0, 0)]

	for r, theta in polar:
		x, y = coords[-1]
		d = (d - 180) + theta_cur
		theta_rad = radians(d)
		theta_cur = theta
		dx, dy = r * sin(theta_rad), r * cos(theta_rad)
		#print(f"{dx:.2f},{dy:.2f}")
		x1, y1 = x + dx, y + dy
		coords.append([x1, y1])

	polygon = np.array(coords)

	polygon[:, 1] *= -1
	return polygon + [0, -0.1]

def generate_die(*args, **kwargs):
	# Define the vertices of the polygon for the cat's body
	vtheta = 82
	theta_cur = 90

	l = 10
	x1 = l / 2
	y1 = l / 2 * tan(radians(vtheta / 2))
	d = 180

	polar = np.array([(2, -90), (130, -90), (14, -90), (130, 90), (-2, 0)], dtype=np.float32)

	coords = [(0, 0), (x1, y1)]

	for r, theta in polar:
		x, y = coords[-1]
		d = (d - 180) + theta_cur
		theta_rad = radians(d)
		theta_cur = theta
		dx, dy = r * sin(theta_rad), r * cos(theta_rad)
		#print(f"{dx:.2f},{dy:.2f}")
		x1, y1 = x + dx, y + dy
		coords.append([x1, y1])

	polygon = np.array(coords)

	polygon[:, 1] *= -1
	return polygon + [0, +5]


def generate_die_deprecated(width, height, angle):
	# Calculate the coordinates of the rectangle vertices
	x1 = -width / 2
	x2 = width / 2
	y1 = 0
	y2 = height

	# Convert the angle to radians
	angle_rad = np.radians(angle)

	# Calculate the coordinates of the point
	x3 = 0
	y3 = height / np.tan(90-angle_rad)

	# Create a list to store the polygon vertices
	polygon = []

	# Add the rectangle vertices
	polygon.append((x1, y1))
	polygon.append((x3, y3))
	polygon.append((x2, y1))
	polygon.append((x2, y2))
	polygon.append((x1, y2))

	polygon = np.array(polygon)
	polygon -= np.array([x3, y1])

	return polygon + [0, 5]

def generate_punch_deprecated(width, height, angle):
	# Calculate the coordinates of the rectangle vertices
	x1 = -width / 2
	x2 = width / 2
	y1 = 0
	y2 = height

	# Convert the angle to radians
	angle_rad = np.radians(angle)

	# Calculate the coordinates of the point
	x3 = 0
	y3 = height / np.tan(angle_rad)

	# Create a list to store the polygon vertices
	polygon = []

	# Add the rectangle vertices
	polygon.append((x1, y1))
	polygon.append((x2, y1))
	polygon.append((x2, y2))
	polygon.append((x3, y3))
	polygon.append((x1, y2))

	polygon = np.array(polygon)
	polygon -= np.array([x3, y3])

	return polygon - [0, 5]
