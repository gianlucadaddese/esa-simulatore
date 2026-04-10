import numpy as np
from tqdm import tqdm
import random

from  simulator.sim import Simulator

def state_to_vector(state, num_actions):
	b = bin(state)[2:].zfill(num_actions)
	return [int(i) for i in b][::-1]

def vector_to_state(state_vector):
	sv = state_vector[::-1]
	return int("".join(str(i) for i in sv), 2)

def possible_actions(state, num_actions):
	b = state_to_vector(state, num_actions)
	s = [i for i, v in enumerate(b) if v != 1]
	
	return s

def masked_argmax(v, mask):
	s = np.argsort(v)[::-1]
	mask = np.isin(s, mask)
	s = s[mask]

	return s[0]

class SimulatorEnv:
	def __init__(self, num_bends=17):

		# Simulator and options
		self.sim = Simulator(render=False)
		self.allow_undo = False
		self.block_collision = False

		# State-Action space
		self.nS = 2**num_bends
		self.nA_max = num_bends

		self.reset()

	def reset(self):
		self._s = 0
		self._actions = []

	def action_space(self, s):
		if s == self.nS-1:
			return [i for i in range(self.nA_max)]
		a = possible_actions(s, self.nA_max)
		if self.allow_undo and len(self._actions) > 0:
			a.append(self._actions[-1])

		return a

	@property
	def state(self):
		return self._s

	def action(self, action):

		s = state_to_vector(self._s, self.nA_max)

		# Undo last bend
		if s[action] == 1:
			assert self.allow_undo
			assert action == self._actions.pop()
			s[action] = 0
			self._s = vector_to_state(s)
			return 1.0, self._s, -1.0, False, True

		# Do new bend
		else:
			a = action+1 # Il simulatore conta da 1
			collide_f, collide_b, com = self.sim.check_bend(s, a)
			collide =collide_f or collide_b

			if not collide:
				s[action] = 1
				self._s = vector_to_state(s)
				self._actions.append(action)
				done = (self._s == self.nS - 1)
				return 1.0, self._s, 1.0 + com, done, collide
			else:
				if not self.block_collision:
					s[action] = 1
					self._s = vector_to_state(s)
					self._actions.append(action)
					done = (self._s == self.nS - 1)
				else:
					done = False

				r = -1000 if done else -10
				return 1.0, self._s, r, done, collide

class DP_solver:

	def __init__(self, num_bends=17):
		self.env = SimulatorEnv(num_bends)

	def select_eps_greedy_action(self, Q_s, s, eps):

		apha = random.uniform(0,1)

		if apha > eps:
			return masked_argmax(Q_s, self.env.action_space(s))
		else:
			return random.choice(self.env.action_space(s))

	def greedy_policy(self, Q):

		s = 0
		self.env.reset()
		policy = []
		ok_all = True
		r_all = 0

		for b in range(self.env.nA_max):
			action = masked_argmax(Q[s], self.env.action_space(s))
			policy.append(action+1)
			_, s, r, done, coll = self.env.action(action)
			if coll:
				ok_all = False
			r_all += r

		return policy, ok_all, r_all

	def Q_learning(self, gamma=1.0, alpha=0.8, epsilon=0.1):
		Q = np.ones((self.env.nS + 1, self.env.nA_max))

		# For each episode
		for episode in range(50000):

			#track
			ep_reward = 0

			# Set initial state
			s = 0
			self.env.reset()

			# Repeat for each step of episode
			while True:

				# Chose a from s using eps-greedy policy derived from Q
				a = self.select_eps_greedy_action(Q[s], s, epsilon)

				#  Take action a, observe reward r and next state s'
				p, s_next, r, done, _= self.env.action(a)
				ep_reward += r

				# chose a' from s' using policy derived from Q
				a_next_best = masked_argmax(Q[s_next], self.env.action_space(s_next))
				td_target = r + gamma * Q[s_next][a_next_best]
				td_delta = td_target - Q[s][a]
				Q[s][a] += alpha * td_delta
				s = s_next

				if done:
					break

			if episode%100 == 0:
				s, ok, r_all = self.greedy_policy(Q)
				if ok:
					print("---- SOLUTION FOUND ----")
					print(s)
				print(ep_reward, r_all)

		# Greedy decode
		optim = self.greedy_policy(Q)
		print(optim)

if __name__ == '__main__':
	s = DP_solver()
	v = s.Q_learning()
	print(v)
