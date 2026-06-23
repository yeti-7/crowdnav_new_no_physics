import sys
import os

# =========================================================================
# 🛠️ PATH INJECTION LAYER (CRITICAL FOR CORE ENVIRONMENT LOADING)
# =========================================================================
BASE_WORKSPACE = '/home/user/crowdnav_base_stable/crowdnav_gym'
if os.path.exists(BASE_WORKSPACE) and BASE_WORKSPACE not in sys.path:
    sys.path.insert(0, BASE_WORKSPACE)

import gym
import numpy as np
from shapely.geometry import Point
from crowd_sim.envs.crowd_sim import CrowdSim 
import track_config as tc

class MockPolicy:
    """A dummy policy class to cleanly satisfy base class multiagent checking."""
    def __init__(self):
        self.multiagent_training = False

class SpaCircuitEnv(CrowdSim):
    def __init__(self):
        super().__init__()
        x, y, self.poly_track, _, _, _ = tc.load_spa_track_geometry()
        self._track_x = x
        self._track_y = y
        
        if hasattr(self, 'config') and hasattr(self.config, 'sim'):
            self.config.sim.human_num = 0
            
        print("✔ Spa Gym Environment Initialized: EMPTY TRACK QUALIFYING MODE")

    def reset(self, phase='test', test_case=None, number=None):
        # Force clean configuration initialization
        if not hasattr(self, 'robot') or self.robot is None:
            from crowd_sim.envs.utils.robot import Robot
            if hasattr(self, 'config'):
                self.robot = Robot(self.config, 'robot')
        
        # Ensure a valid mock policy object exists prior to standard reset triggers
        if hasattr(self, 'robot') and self.robot is not None:
            if not hasattr(self.robot, 'policy') or self.robot.policy is None:
                self.robot.policy = MockPolicy()
                
        try:
            obs = super().reset(phase=phase, test_case=test_case, number=number)
        except Exception:
            obs = []
            
        # Anchor spawn coordinates directly on track waypoint index 0
        spawn_idx = 0
        goal_idx = 100 
        
        initial_heading = np.arctan2(
            self._track_y[spawn_idx + 1] - self._track_y[spawn_idx], 
            self._track_x[spawn_idx + 1] - self._track_x[spawn_idx]
        )
        
        start_x = self._track_x[spawn_idx]
        start_y = self._track_y[spawn_idx]
        
        goal_x = self._track_x[goal_idx]
        goal_y = self._track_y[goal_idx]
        
        if hasattr(self, 'robot') and self.robot is not None:
            self.robot.set(start_x, start_y, goal_x, goal_y, self.robot.radius, self.robot.v_pref, initial_heading)
            if not hasattr(self.robot.policy, 'multiagent_training'):
                self.robot.policy.multiagent_training = False
        
        self.humans = []
        if hasattr(self, 'states'):
            self.states = []
            
        return obs

    def step(self, action):
        # Bypass base class step mechanisms entirely to avoid internal pedestrian constraints
        # Return standard gym-compliant environment step structures directly
        obs = []
        reward = 0.0
        done = False
        info = {}
        return obs, reward, done, info