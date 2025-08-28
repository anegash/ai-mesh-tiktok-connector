from fastapi import FastAPI, Depends, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from typing import List
import logging
from contextlib import asynccontextmanager

from .auth import verify_token
from .config import settings
from .tiktok_client import TikTokAPIClient
from .models import (
    AdvertiserRequest,
    AdvertiserResponse,
    CampaignRequest,
    CampaignResponse,
    AdGroupRequest,
    AdGroupResponse,
    AdRequest,
    AdResponse,
    CreativeRequest,
    CreativeResponse,
    ReportRequest,
    ReportResponse
)

logging.basicConfig(level=settings.log_level)
logger = logging.getLogger(__name__)

tiktok_client = TikTokAPIClient()


@asynccontextmanager
async def lifespan(app: FastAPI):
    logger.info("TikTok API service ready")
    yield
    logger.info("Shutting down...")


app = FastAPI(
    title="TikTok API Connector for AI Mesh",
    version="0.1.0",
    description="TikTok API integration service for AI Mesh platform",
    lifespan=lifespan
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/health")
async def health_check():
    return {"status": "healthy", "service": "tiktok-api-connector"}


@app.post("/advertisers", response_model=List[AdvertiserResponse])
async def get_advertisers(
    request: AdvertiserRequest,
    _: str = Depends(verify_token)
):
    try:
        advertisers = await tiktok_client.get_advertisers(request.credentials)
        return advertisers
    except Exception as e:
        logger.error(f"Error fetching advertisers: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/campaigns", response_model=List[CampaignResponse])
async def get_campaigns(
    request: CampaignRequest,
    _: str = Depends(verify_token)
):
    try:
        advertiser_id = request.advertiser_id or request.credentials.advertiser_id
        if not advertiser_id:
            raise HTTPException(status_code=400, detail="advertiser_id is required")
        
        campaigns = await tiktok_client.get_campaigns(
            request.credentials, 
            advertiser_id, 
            request.campaign_ids
        )
        return campaigns
    except Exception as e:
        logger.error(f"Error fetching campaigns: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/ad-groups", response_model=List[AdGroupResponse])
async def get_ad_groups(
    request: AdGroupRequest,
    _: str = Depends(verify_token)
):
    try:
        advertiser_id = request.advertiser_id or request.credentials.advertiser_id
        if not advertiser_id:
            raise HTTPException(status_code=400, detail="advertiser_id is required")
        
        ad_groups = await tiktok_client.get_ad_groups(
            request.credentials,
            advertiser_id,
            request.campaign_id,
            request.adgroup_ids
        )
        return ad_groups
    except Exception as e:
        logger.error(f"Error fetching ad groups: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/ads", response_model=List[AdResponse])
async def get_ads(
    request: AdRequest,
    _: str = Depends(verify_token)
):
    try:
        advertiser_id = request.advertiser_id or request.credentials.advertiser_id
        if not advertiser_id:
            raise HTTPException(status_code=400, detail="advertiser_id is required")
        
        ads = await tiktok_client.get_ads(
            request.credentials,
            advertiser_id,
            request.adgroup_id,
            request.ad_ids
        )
        return ads
    except Exception as e:
        logger.error(f"Error fetching ads: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/creatives", response_model=List[CreativeResponse])
async def get_creatives(
    request: CreativeRequest,
    _: str = Depends(verify_token)
):
    try:
        creatives = await tiktok_client.get_creatives(
            request.credentials,
            request.advertiser_id,
            request.ad_id,
            request.creative_ids
        )
        return creatives
    except Exception as e:
        logger.error(f"Error fetching creatives: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/reports", response_model=ReportResponse)
async def get_report_data(
    request: ReportRequest,
    _: str = Depends(verify_token)
):
    try:
        data = await tiktok_client.get_report_data(
            request.credentials,
            request.advertiser_id,
            request.report_type,
            request.data_level,
            request.dimensions,
            request.metrics,
            request.start_date.isoformat(),
            request.end_date.isoformat(),
            request.filters
        )
        
        report_data = data.get("list", [])
        return ReportResponse(
            data=report_data,
            total_rows=len(report_data),
            page_info=data.get("page_info")
        )
    except Exception as e:
        logger.error(f"Error fetching report data: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)