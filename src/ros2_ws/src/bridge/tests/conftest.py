"""Test configuration for bridge package."""
import sys
import os

# Add bridge source directory to path
_bridge_src = os.path.join(os.path.dirname(__file__), '..', 'src')
sys.path.insert(0, os.path.abspath(_bridge_src))

# Add common package parent directory for aqua_common imports
_common_parent = os.path.join(os.path.dirname(__file__), '..', '..', 'common', 'aqua_common')
sys.path.insert(0, os.path.abspath(_common_parent))
