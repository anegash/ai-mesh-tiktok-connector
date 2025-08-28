from pydantic import BaseModel
from typing import List, Optional, Dict, Any
from datetime import date


class TikTokCredentials(BaseModel):
    access_token: str
    advertiser_id: Optional[str] = None


class CampaignRequest(BaseModel):
    credentials: TikTokCredentials
    advertiser_id: Optional[str] = None
    campaign_ids: Optional[List[str]] = None


class CampaignResponse(BaseModel):
    campaign_id: str
    campaign_name: str
    advertiser_id: str
    objective_type: str
    status: str
    budget: Optional[float] = None
    budget_mode: Optional[str] = None
    create_time: str
    modify_time: str


class AdGroupRequest(BaseModel):
    credentials: TikTokCredentials
    advertiser_id: Optional[str] = None
    campaign_id: Optional[str] = None
    adgroup_ids: Optional[List[str]] = None


class AdGroupResponse(BaseModel):
    adgroup_id: str
    adgroup_name: str
    campaign_id: str
    campaign_name: str
    status: str
    budget: Optional[float] = None
    bid: Optional[float] = None
    create_time: str
    modify_time: str


class AdRequest(BaseModel):
    credentials: TikTokCredentials
    advertiser_id: Optional[str] = None
    adgroup_id: Optional[str] = None
    ad_ids: Optional[List[str]] = None


class AdResponse(BaseModel):
    ad_id: str
    ad_name: str
    adgroup_id: str
    adgroup_name: str
    status: str
    ad_format: str
    create_time: str
    modify_time: str


class ReportRequest(BaseModel):
    credentials: TikTokCredentials
    advertiser_id: str
    report_type: str
    data_level: str
    dimensions: List[str]
    metrics: List[str]
    start_date: date
    end_date: date
    filters: Optional[Dict[str, Any]] = None


class ReportResponse(BaseModel):
    data: List[Dict[str, Any]]
    total_rows: int
    page_info: Optional[Dict[str, Any]] = None


class AdvertiserRequest(BaseModel):
    credentials: TikTokCredentials


class AdvertiserResponse(BaseModel):
    advertiser_id: str
    advertiser_name: str
    status: str
    role: str
    currency: str
    timezone: str
    create_time: str


class CreativeRequest(BaseModel):
    credentials: TikTokCredentials
    advertiser_id: str
    ad_id: Optional[str] = None
    creative_ids: Optional[List[str]] = None


class CreativeResponse(BaseModel):
    creative_id: str
    creative_name: str
    ad_id: str
    creative_type: str
    status: str
    image_url: Optional[str] = None
    video_url: Optional[str] = None
    create_time: str