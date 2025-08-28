import httpx
import logging
from typing import List, Dict, Any, Optional
from datetime import datetime

from .models import (
    TikTokCredentials,
    CampaignResponse,
    AdGroupResponse,
    AdResponse,
    AdvertiserResponse,
    CreativeResponse
)

logger = logging.getLogger(__name__)


class TikTokAPIClient:
    def __init__(self):
        self.base_url = "https://business-api.tiktok.com/open_api/v1.3"
        self.timeout = 30.0

    def _get_headers(self, credentials: TikTokCredentials) -> Dict[str, str]:
        return {
            "Access-Token": credentials.access_token,
            "Content-Type": "application/json"
        }

    async def _make_request(
        self, 
        method: str, 
        endpoint: str, 
        credentials: TikTokCredentials,
        params: Optional[Dict[str, Any]] = None,
        json_data: Optional[Dict[str, Any]] = None
    ) -> Dict[str, Any]:
        url = f"{self.base_url}/{endpoint}"
        headers = self._get_headers(credentials)
        
        async with httpx.AsyncClient(timeout=self.timeout) as client:
            response = await client.request(
                method=method,
                url=url,
                headers=headers,
                params=params,
                json=json_data
            )
            
            if response.status_code != 200:
                logger.error(f"TikTok API error {response.status_code}: {response.text}")
                raise Exception(f"TikTok API error: {response.status_code} - {response.text}")
            
            data = response.json()
            
            if data.get("code") != 0:
                logger.error(f"TikTok API business error: {data}")
                raise Exception(f"TikTok API business error: {data.get('message', 'Unknown error')}")
            
            return data.get("data", {})

    async def get_advertisers(self, credentials: TikTokCredentials) -> List[AdvertiserResponse]:
        try:
            params = {
                "app_id": "your_app_id",  # This would come from environment/config
                "secret": "your_app_secret"  # This would come from environment/config
            }
            
            data = await self._make_request("GET", "oauth2/advertiser/get/", credentials, params=params)
            
            advertisers = []
            for advertiser_data in data.get("list", []):
                advertisers.append(AdvertiserResponse(
                    advertiser_id=advertiser_data["advertiser_id"],
                    advertiser_name=advertiser_data["advertiser_name"],
                    status=advertiser_data["status"],
                    role=advertiser_data["role"],
                    currency=advertiser_data["currency"],
                    timezone=advertiser_data["timezone"],
                    create_time=advertiser_data["create_time"]
                ))
            
            return advertisers
        except Exception as e:
            logger.error(f"Error fetching advertisers: {str(e)}")
            raise

    async def get_campaigns(
        self, 
        credentials: TikTokCredentials, 
        advertiser_id: str,
        campaign_ids: Optional[List[str]] = None
    ) -> List[CampaignResponse]:
        try:
            params = {"advertiser_id": advertiser_id}
            if campaign_ids:
                params["campaign_ids"] = campaign_ids
            
            data = await self._make_request("GET", "campaign/get/", credentials, params=params)
            
            campaigns = []
            for campaign_data in data.get("list", []):
                campaigns.append(CampaignResponse(
                    campaign_id=campaign_data["campaign_id"],
                    campaign_name=campaign_data["campaign_name"],
                    advertiser_id=campaign_data["advertiser_id"],
                    objective_type=campaign_data["objective_type"],
                    status=campaign_data["status"],
                    budget=campaign_data.get("budget"),
                    budget_mode=campaign_data.get("budget_mode"),
                    create_time=campaign_data["create_time"],
                    modify_time=campaign_data["modify_time"]
                ))
            
            return campaigns
        except Exception as e:
            logger.error(f"Error fetching campaigns: {str(e)}")
            raise

    async def get_ad_groups(
        self,
        credentials: TikTokCredentials,
        advertiser_id: str,
        campaign_id: Optional[str] = None,
        adgroup_ids: Optional[List[str]] = None
    ) -> List[AdGroupResponse]:
        try:
            params = {"advertiser_id": advertiser_id}
            if campaign_id:
                params["campaign_id"] = campaign_id
            if adgroup_ids:
                params["adgroup_ids"] = adgroup_ids
            
            data = await self._make_request("GET", "adgroup/get/", credentials, params=params)
            
            ad_groups = []
            for adgroup_data in data.get("list", []):
                ad_groups.append(AdGroupResponse(
                    adgroup_id=adgroup_data["adgroup_id"],
                    adgroup_name=adgroup_data["adgroup_name"],
                    campaign_id=adgroup_data["campaign_id"],
                    campaign_name=adgroup_data["campaign_name"],
                    status=adgroup_data["status"],
                    budget=adgroup_data.get("budget"),
                    bid=adgroup_data.get("bid"),
                    create_time=adgroup_data["create_time"],
                    modify_time=adgroup_data["modify_time"]
                ))
            
            return ad_groups
        except Exception as e:
            logger.error(f"Error fetching ad groups: {str(e)}")
            raise

    async def get_ads(
        self,
        credentials: TikTokCredentials,
        advertiser_id: str,
        adgroup_id: Optional[str] = None,
        ad_ids: Optional[List[str]] = None
    ) -> List[AdResponse]:
        try:
            params = {"advertiser_id": advertiser_id}
            if adgroup_id:
                params["adgroup_id"] = adgroup_id
            if ad_ids:
                params["ad_ids"] = ad_ids
            
            data = await self._make_request("GET", "ad/get/", credentials, params=params)
            
            ads = []
            for ad_data in data.get("list", []):
                ads.append(AdResponse(
                    ad_id=ad_data["ad_id"],
                    ad_name=ad_data["ad_name"],
                    adgroup_id=ad_data["adgroup_id"],
                    adgroup_name=ad_data["adgroup_name"],
                    status=ad_data["status"],
                    ad_format=ad_data["ad_format"],
                    create_time=ad_data["create_time"],
                    modify_time=ad_data["modify_time"]
                ))
            
            return ads
        except Exception as e:
            logger.error(f"Error fetching ads: {str(e)}")
            raise

    async def get_creatives(
        self,
        credentials: TikTokCredentials,
        advertiser_id: str,
        ad_id: Optional[str] = None,
        creative_ids: Optional[List[str]] = None
    ) -> List[CreativeResponse]:
        try:
            params = {"advertiser_id": advertiser_id}
            if ad_id:
                params["ad_id"] = ad_id
            if creative_ids:
                params["creative_ids"] = creative_ids
            
            data = await self._make_request("GET", "creative/get/", credentials, params=params)
            
            creatives = []
            for creative_data in data.get("list", []):
                creatives.append(CreativeResponse(
                    creative_id=creative_data["creative_id"],
                    creative_name=creative_data["creative_name"],
                    ad_id=creative_data["ad_id"],
                    creative_type=creative_data["creative_type"],
                    status=creative_data["status"],
                    image_url=creative_data.get("image_url"),
                    video_url=creative_data.get("video_url"),
                    create_time=creative_data["create_time"]
                ))
            
            return creatives
        except Exception as e:
            logger.error(f"Error fetching creatives: {str(e)}")
            raise

    async def get_report_data(
        self,
        credentials: TikTokCredentials,
        advertiser_id: str,
        report_type: str,
        data_level: str,
        dimensions: List[str],
        metrics: List[str],
        start_date: str,
        end_date: str,
        filters: Optional[Dict[str, Any]] = None
    ) -> Dict[str, Any]:
        try:
            json_data = {
                "advertiser_id": advertiser_id,
                "report_type": report_type,
                "data_level": data_level,
                "dimensions": dimensions,
                "metrics": metrics,
                "start_date": start_date,
                "end_date": end_date
            }
            
            if filters:
                json_data["filters"] = filters
            
            data = await self._make_request("POST", "report/integrated/get/", credentials, json_data=json_data)
            
            return data
        except Exception as e:
            logger.error(f"Error fetching report data: {str(e)}")
            raise