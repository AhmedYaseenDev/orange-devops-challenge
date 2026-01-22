# Server Node Installation

# you need to be root
# 1. Run the installer script on the server node:
curl -sfL https://get.rke2.io | sh -

# 2. Enable the rke2-server service to start on boot:
sudo systemctl enable rke2-server.service

# 3. Start the rke2-server service:
sudo systemctl start rke2-server.service

# 4. Verify the installation by checking the status of the rke2-server service:
sudo systemctl status rke2-server.service
