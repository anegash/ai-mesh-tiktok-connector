#!/bin/bash

set -e

if [ "$#" -ne 1 ]; then
    echo "Usage: $0 <server-ip>"
    echo "Example: $0 35.173.103.83"
    exit 1
fi

SERVER_IP=$1
REMOTE_USER="ubuntu"
SERVICE_NAME="tiktok-api"

echo "========================================="
echo "Setting up server for TikTok API connector"
echo "Server: ${SERVER_IP}"
echo "========================================="

echo "Updating system packages..."
ssh ${REMOTE_USER}@${SERVER_IP} << 'ENDSSH'
    sudo apt-get update
    sudo apt-get upgrade -y
ENDSSH

echo "Installing system dependencies..."
ssh ${REMOTE_USER}@${SERVER_IP} << 'ENDSSH'
    sudo apt-get install -y \
        curl \
        wget \
        git \
        build-essential \
        software-properties-common \
        ca-certificates \
        gnupg \
        lsb-release
ENDSSH

echo "Installing Python 3.11..."
ssh ${REMOTE_USER}@${SERVER_IP} << 'ENDSSH'
    sudo add-apt-repository -y ppa:deadsnakes/ppa
    sudo apt-get update
    sudo apt-get install -y python3.11 python3.11-venv python3.11-dev python3-pip
ENDSSH

echo "Installing Poetry..."
ssh ${REMOTE_USER}@${SERVER_IP} << 'ENDSSH'
    curl -sSL https://install.python-poetry.org | python3.11 -
    echo 'export PATH="$HOME/.local/bin:$PATH"' >> ~/.bashrc
ENDSSH

echo "Creating application directory..."
ssh ${REMOTE_USER}@${SERVER_IP} "mkdir -p /home/${REMOTE_USER}/${SERVICE_NAME}"

echo "Creating log directory..."
ssh ${REMOTE_USER}@${SERVER_IP} "sudo mkdir -p /var/log/${SERVICE_NAME} && sudo chown ${REMOTE_USER}:${REMOTE_USER} /var/log/${SERVICE_NAME}"

echo ""
echo "========================================="
echo "✅ Server setup complete!"
echo ""
echo "Next steps:"
echo "1. Create .env file on the server:"
echo "   ssh ${REMOTE_USER}@${SERVER_IP}"
echo "   nano /home/${REMOTE_USER}/${SERVICE_NAME}/.env"
echo ""
echo "2. Add the following to .env:"
echo "   MESH_BEARER_SECRET=your_secret_here"
echo "   LOG_LEVEL=INFO"
echo ""
echo "3. Set permissions:"
echo "   chmod 600 /home/${REMOTE_USER}/${SERVICE_NAME}/.env"
echo ""
echo "4. Run deployment:"
echo "   ./deploy/deploy.sh production ${SERVER_IP}"
echo "========================================="