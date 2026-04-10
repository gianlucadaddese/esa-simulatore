import numpy as np
from shapely.geometry import LineString

from .press_utils import *

class Sheet:

	def __init__(self):

		# Current Sheet model
		self.inverted = False
		# self.segments = np.array([8, 40,40,12,12,12,40,12,12,22,18,85,10,41,15,30,70,10], dtype=np.float32) (originale)
		self.segments = np.array([8, 40,40,12,18,12,40,12,12,22,18,85,10,41,15,30,70,10], dtype=np.float32)
		self.angles = np.array([90,90,90,-90,-90,90,90,-90,90,-90,90,90,-90,-90,90,90,90], dtype=np.float32)
		#self.segments = np.array([50, 30, 20, 20, 30, 50], dtype=np.float32)
		#self.angles = np.array([90, -90, 90, -90, 90], dtype=np.float32)

		# Precompute rotarion matrices
		self.R_all = {}

		self.reset()

	@property
	def sheet(self):
		if self.inverted:
			return self._lines * [-1, 1]
		return self._lines

	def __len__(self):
		return self.angles.size

	def bend(self, index):
		#print(f"bend {index}")
		if self.origin_vert != index:
			print("set piece before!")

		# Apply bend
		theta = self.angles[index-1]
		theta = 180-theta # Angolo interno -> Angolo esterno

		self._lines[:index] = self._rotate(self._lines[:index], theta/2)
		self._lines[index+1:] = self._rotate(self._lines[index+1:], -theta/2)

	def set_piece(self, index):
		#print(f"set {index}")

		# Set index as the origin....
		assert 1<=index<=len(self.angles)
		self.origin_vert = index
		self._lines -= self._lines[index]

		# Rotate in the correct position
		theta = self.angles[index-1]
		self._lines[:, 1] *= np.sign(theta)
		self.angles *= np.sign(theta)

		# Lay flat
		self._lay_flat(index)

	def center_of_mass(self, index):
		# Compute center of mass if required
		sheet_ls = LineString(self.sheet)
		forward_ls = LineString(self.sheet[:index+1])
		com =  forward_ls.length / sheet_ls.length
		return com


	def invert(self):
		self.inverted = not self.inverted

	def R(self, theta):
		r = self.R_all.get(theta, None)
		if r is None:
			# Define the rotation matrix
			theta_rad = np.radians(theta)
			r = np.array([[np.cos(theta_rad), -np.sin(theta_rad)],
										[np.sin(theta_rad), np.cos(theta_rad)]])
			self.R_all[theta] = r

		return r

	def _rotate(self, pts, theta=None, R=None):

		# Define the rotation matrix
		rotation_matrix = self.R(theta)

		# Apply rotation
		pts_t = pts.T
		pts_rotated = np.dot(rotation_matrix, pts_t)
		pts_rotated = pts_rotated.T

		return pts_rotated

	def _lay_flat(self, index):
		prev_pt = self._lines[index-1]
		next_pt = self._lines[index+1]
		delta = prev_pt-next_pt
		theta_flat = np.arctan2(delta[1], delta[0])
		theta_flat = 180 - np.degrees(theta_flat)
		self._lines = self._rotate(self._lines, theta_flat)

	def reset(self):

		# Polyline
		x = np.cumsum(self.segments)
		y = np.zeros_like(self.segments)
		lines = np.column_stack((x, y))
		self._lines = np.concatenate([np.array([0, 0])[None, :], lines])
		self.flat = True

		self.origin_vert = 0

	@property
	def poly(self):
		return -1
