# TikTok API Connector Deployment

Quick reference for deploying the TikTok API connector to production.

## Prerequisites

- Ubuntu EC2 instance with SSH access
- Domain or IP address for the server
- SSH key configured for the ubuntu user

## Quick Deployment

### 1. Server Setup (one-time)
```bash
./deploy/server-setup.sh <server-ip>
```

### 2. Configure Environment
SSH into the server and create the `.env` file:
```bash
ssh ubuntu@<server-ip>
nano /home/ubuntu/tiktok-api/.env
```

Add:
```
MESH_BEARER_SECRET=your_actual_secret_here
LOG_LEVEL=INFO
```

Set permissions:
```bash
chmod 600 /home/ubuntu/tiktok-api/.env
```

### 3. Deploy Application
```bash
./deploy/deploy.sh production <server-ip>
```

## Service Management

### Check Status
```bash
ssh ubuntu@<server-ip> 'sudo systemctl status tiktok-api'
```

### View Logs
```bash
ssh ubuntu@<server-ip> 'sudo journalctl -u tiktok-api -f'
```

### Restart Service
```bash
ssh ubuntu@<server-ip> 'sudo systemctl restart tiktok-api'
```

## API Endpoints

- Health check: `GET http://<server-ip>:8000/health`
- Advertisers: `POST http://<server-ip>:8000/advertisers`
- Campaigns: `POST http://<server-ip>:8000/campaigns`
- Ad Groups: `POST http://<server-ip>:8000/ad-groups`
- Ads: `POST http://<server-ip>:8000/ads`
- Creatives: `POST http://<server-ip>:8000/creatives`
- Reports: `POST http://<server-ip>:8000/reports`

## Authentication

All endpoints require Bearer token authentication using the `MESH_BEARER_SECRET`.

## Request Format

All POST endpoints accept user credentials in the request body:

```json
{
  "credentials": {
    "access_token": "user_tiktok_access_token",
    "advertiser_id": "optional_default_advertiser_id"
  },
  "advertiser_id": "specific_advertiser_id",
  // ... other endpoint-specific parameters
}
```