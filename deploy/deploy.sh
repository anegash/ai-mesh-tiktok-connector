#!/bin/bash

set -e

if [ "$#" -ne 2 ]; then
    echo "Usage: $0 <environment> <server-ip>"
    echo "Example: $0 production 35.173.103.83"
    exit 1
fi

ENVIRONMENT=$1
SERVER_IP=$2
SERVICE_NAME="tiktok-api"
REMOTE_USER="ubuntu"
REMOTE_DIR="/home/${REMOTE_USER}/${SERVICE_NAME}"

echo "========================================="
echo "Deploying ${SERVICE_NAME} to ${ENVIRONMENT}"
echo "Server: ${SERVER_IP}"
echo "========================================="

echo "Creating remote directories..."
ssh ${REMOTE_USER}@${SERVER_IP} "mkdir -p ${REMOTE_DIR} /var/log/${SERVICE_NAME}"

if ssh ${REMOTE_USER}@${SERVER_IP} "[ -d ${REMOTE_DIR}/src ]"; then
    echo "Backing up existing deployment..."
    ssh ${REMOTE_USER}@${SERVER_IP} "cd ${REMOTE_DIR} && tar -czf backup-$(date +%Y%m%d-%H%M%S).tar.gz src pyproject.toml || true"
fi

echo "Copying project files..."
rsync -avz --exclude='.env' \
    --exclude='__pycache__' \
    --exclude='.pytest_cache' \
    --exclude='.mypy_cache' \
    --exclude='.ruff_cache' \
    --exclude='*.pyc' \
    --exclude='.git' \
    --exclude='tests' \
    --exclude='deploy' \
    src pyproject.toml \
    ${REMOTE_USER}@${SERVER_IP}:${REMOTE_DIR}/

echo "Copying service file..."
scp deploy/${SERVICE_NAME}.service ${REMOTE_USER}@${SERVER_IP}:/tmp/

echo "Installing dependencies on remote server..."
ssh ${REMOTE_USER}@${SERVER_IP} << 'ENDSSH'
    set -e
    
    # Install Python 3.11 if not present
    if ! python3.11 --version &> /dev/null; then
        echo "Installing Python 3.11..."
        sudo apt-get update
        sudo apt-get install -y software-properties-common
        sudo add-apt-repository -y ppa:deadsnakes/ppa
        sudo apt-get update
        sudo apt-get install -y python3.11 python3.11-venv python3.11-dev
    fi
    
    # Install Poetry if not present
    if ! ~/.local/bin/poetry --version &> /dev/null; then
        echo "Installing Poetry..."
        curl -sSL https://install.python-poetry.org | python3.11 -
    fi
    
    # Add Poetry to PATH
    export PATH="$HOME/.local/bin:$PATH"
    
    cd /home/ubuntu/tiktok-api
    
    # Configure Poetry
    poetry config virtualenvs.in-project true
    
    # Install dependencies
    echo "Installing project dependencies..."
    poetry install --without dev
    
    # Set up systemd service
    echo "Configuring systemd service..."
    sudo mv /tmp/tiktok-api.service /etc/systemd/system/
    sudo systemctl daemon-reload
    
    # Create log directory with proper permissions
    sudo mkdir -p /var/log/tiktok-api
    sudo chown ubuntu:ubuntu /var/log/tiktok-api
ENDSSH

echo "Checking for .env file..."
if ! ssh ${REMOTE_USER}@${SERVER_IP} "[ -f ${REMOTE_DIR}/.env ]"; then
    echo ""
    echo "⚠️  WARNING: .env file not found on server!"
    echo ""
    echo "Please create the .env file on the server:"
    echo "1. SSH into the server: ssh ${REMOTE_USER}@${SERVER_IP}"
    echo "2. Create the .env file: nano ${REMOTE_DIR}/.env"
    echo "3. Add the required environment variables (see deploy/.env.template)"
    echo "4. Set permissions: chmod 600 ${REMOTE_DIR}/.env"
    echo ""
else
    echo "✅ .env file found on server"
fi

echo "Starting service..."
ssh ${REMOTE_USER}@${SERVER_IP} "sudo systemctl enable ${SERVICE_NAME} && sudo systemctl restart ${SERVICE_NAME}"

echo "Waiting for service to start..."
sleep 5

echo "Checking service status..."
ssh ${REMOTE_USER}@${SERVER_IP} "sudo systemctl status ${SERVICE_NAME} --no-pager"

echo ""
echo "========================================="
echo "✅ Deployment complete!"
echo ""
echo "Service commands:"
echo "  Status:  ssh ${REMOTE_USER}@${SERVER_IP} 'sudo systemctl status ${SERVICE_NAME}'"
echo "  Logs:    ssh ${REMOTE_USER}@${SERVER_IP} 'sudo journalctl -u ${SERVICE_NAME} -f'"
echo "  Restart: ssh ${REMOTE_USER}@${SERVER_IP} 'sudo systemctl restart ${SERVICE_NAME}'"
echo ""
echo "API endpoint: http://${SERVER_IP}:8088"
echo "Health check: curl http://${SERVER_IP}:8088/health"
echo "========================================="