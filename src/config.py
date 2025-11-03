"""
Configuration constants for the SQRS system.
"""

# Channel types
CHANNELS = ['Voice', 'Chat', 'Email']

# Maximum scaling factor for capacity
MAXSCALE = 5

# Default weights for various scoring components
DEFAULT_WEIGHTS = {
    'pcs': 0.30,      # Predicted Customer Satisfaction
    'pht': 0.25,      # Predicted Handle Time (inverted)
    'skill': 0.20,    # Skill match score
    'idle': 0.10,     # Idle time score
    'priority': 0.10, # Interaction priority
    'capacity': 0.40  # Capacity penalty
}

# Skill names for agents
SKILL_NAMES = [
    'Billing', 'Technical_Support', 'Sales', 'Returns', 'Complaints',
    'Product_Info', 'Order_Management', 'Installation', 'Upgrades', 'General'
]

# State values for agents
AGENT_STATES = ['Available', 'Busy', 'Offline', 'Break', 'Training']