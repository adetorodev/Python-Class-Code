"""
Configuration settings for the Windows Remote Controller.

Adjust these values to match your network and password.
"""


# Host the remote agent binds to.
# Use 0.0.0.0 to accept connections from any machine.
SERVER_HOST = "0.0.0.0"

# Port the remote agent listens on.
SERVER_PORT = 5000

# Shared secret used to authenticate controllers.
AGENT_PASSWORD = "admin123"


# NOTE:
# The controller GUI (main.py) uses SERVER_HOST / SERVER_PORT to CONNECT.
# Set SERVER_HOST to the target PC's IP address on the controller machine,
# for example SERVER_HOST = "192.168.1.50"