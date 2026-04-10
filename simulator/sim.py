import pygame
from pygame.locals import *

from simulator.sheet import Sheet
from simulator.press import Press
from simulator.press_utils import *

class Simulator:

	def __init__(self, render=True):

		self.running = True
		self.rendering = render

		# Simulation object
		self.sheet = Sheet()
		self.press = Press()
		self.collides = False
		self.reset()

		# Initialize system
		if render:
			pygame.init()
			window_width = 800
			window_height = 600
			self.window_center = np.array([window_width // 2, window_height // 2])
			self.window = pygame.display.set_mode((window_width, window_height))
			self.font = pygame.font.Font('freesansbold.ttf', 25)

			pygame.display.set_caption("2D BEND SIMULATOR")

	def world2sim(self, p):
		return 2*p + self.window_center

	def run_sequence_manual(self, seq=(1,2,3,4,5)):

		# Game Loop
		while self.running:

			# User input
			for event in pygame.event.get():
				if event.type == QUIT:
					self.running = False

				if event.type == pygame.KEYDOWN:
					if event.key == pygame.K_b:
						if self.bend:
							self.sheet.bend(seq[self.ind])
							self.ind += 1
						else:
							self.sheet.set_piece(seq[self.ind])
							self.current_bend = seq[self.ind]
							com = self.sheet.center_of_mass(seq[self.ind])
							#print(f"COM: {com}")
						self.bend = not self.bend

					if event.key == pygame.K_i:
						self.sheet.invert()

					if event.key == pygame.K_r:
						self.sheet.reset()
						self.reset()

					# Test for collision
					self.collides = self.press.test_collision(self.sheet.sheet)


			# Clear the screen
			self.window.fill((0, 0, 0))

			# Drawing
			self.draw_all()

			# Update the display
			pygame.display.flip()

		pygame.quit()

	def check_bend(self, state=(0,0,0,0,0), action=0):

		# Sanity checks
		assert len(state) == len(self.sheet), "Invalid state size!"
		assert action <= len(self.sheet) and action >= 1, "Action must be between 1 and state size"
		assert not sum([not (s==1 or s==0) for s in state]), "State must contain only 0s and 1s"
		assert state[action-1] == 0, f"Bend {action} is already made!!"

		# Flatten
		self.sheet.reset()

		# Define fake sequence
		state_seq = [i+1 for i,v in enumerate(state) if bool(v)]

		# Generate starting sheed
		for step in state_seq:
			self.sheet.set_piece(step)
			self.sheet.bend(step)

		# Test feasibility of action
		self.sheet.set_piece(action)
		com = self.sheet.center_of_mass(action) # center of mass
		collide_flat = self.press.test_collision(self.sheet.sheet)

		self.sheet.bend(action)
		collide_bent = self.press.test_collision(self.sheet.sheet)

		return collide_flat, collide_bent, com

	def check_unbend(self, state=(1,0,0,0,0), action=0):

		assert state[action-1] == 1, f"Bend {action} is not made!!"

		state_undo = list(state)
		state_undo[action-1] = 0
		return self.check_bend(state_undo, action)

	def reset(self):
		self.ind = 0
		self.current_bend = 0
		self.bend = False
		self.invert = False

	def _draw_sheet(self):
		pp = self.world2sim(self.sheet.sheet)
		nextind = self.current_bend

		# Draw left side
		if len(pp[nextind:]) > 1:
			pygame.draw.lines(self.window, (0,255,0), False, pp[nextind:])

		# Draw right side
		if len(pp[:nextind + 1]) > 1:
			pygame.draw.lines(self.window, (255, 0, 0), False, pp[:nextind + 1])

		# Draw all
		for p in pp:
			pygame.draw.circle(self.window, (255,255,255), p, 2)

	def _draw_machine(self):

		# Draw punch
		punch = self.press.punch
		punch = self.world2sim(punch)
		pygame.draw.polygon(self.window, (255, 255, 0), punch)

		# Draw die
		die = self.press.die
		die = self.world2sim(die)
		pygame.draw.polygon(self.window, (255, 102, 204), die)

	def draw_all(self):
		self._draw_machine()
		self._draw_sheet()

		# Draw collision status
		if self.collides:
			text = self.font.render('COLLISION', True, (255,0,0), (255,255,0))
		else:
			text = self.font.render('GOOD', True, (0,255,0), (255,255,255))

		textRect = text.get_rect()
		textRect.center = (100, 50)
		self.window.blit(text, textRect)


if __name__ == '__main__':
	sim = Simulator()
	#sim.run_sequence_manual([1,2,3,4,5])
	sim.run_sequence_manual([14, 7, 17, 15, 16, 8, 3, 5, 6, 4, 9, 10, 12, 1, 2, 13, 11])
	# Con centro di massa in reward [14, 7, 17, 15, 16, 8, 3, 5, 6, 4, 9, 10, 12, 1, 2, 13, 11]
	# In realta la storia del centro di massa non ha molto senso se non possiamo girare il pezzo....
	# Senza [4, 17, 3, 6, 1, 8, 2, 5, 7, 10, 9, 14, 12, 15, 13, 16, 11]
	#sim.run_sequence_manual([1,2,3,4,5])

