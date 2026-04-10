from shapely.geometry import Polygon, LineString

from .press_utils import *

class Press:

	def __init__(self):
		#self.die = generate_die_deprecated(25, 85, 35)
		self.die = generate_die(25, 85, 35)
		self.die_poly = Polygon(self.die)

		#self.punch = generate_punch_deprecated(25, 85, 35)
		self.punch = generate_punch(25, 85, 35)
		self.punch_poly = Polygon(self.punch)

	def test_collision(self, sheet):
		sheet_ls = LineString(sheet)
		p_collision = self.punch_poly.intersects(sheet_ls)
		d_collision = self.die_poly.intersects(sheet_ls)
		return p_collision or d_collision
