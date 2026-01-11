from datetime import datetime
from typing import Any, Dict, Optional

import httpx
from sqlalchemy.ext.asyncio import AsyncSession

from config.settings import settings
import structlog

logger = structlog.get_logger()


class NotificationService:
    """Service for sending notifications and webhooks."""

    def __init__(self, session: AsyncSession):
        self.session = session
        self.webhook_url = settings.n8n_webhook_url
        self.api_key = settings.n8n_api_key

    async def send_webhook(
        self,
        event_type: str,
        category_id: Optional[int] = None,
        data: Optional[Dict[str, Any]] = None,
    ) -> bool:
        """
        Send webhook to n8n.

        Args:
            event_type: Type of event
            category_id: Optional category ID
            data: Optional additional data

        Returns:
            True if successful
        """
        if not self.webhook_url:
            logger.warning("Webhook URL not configured")
            return False

        payload = {
            "event_type": event_type,
            "timestamp": datetime.utcnow().isoformat(),
            "category_id": category_id,
            "data": data or {},
        }

        headers = {}
        if self.api_key:
            headers["Authorization"] = f"Bearer {self.api_key}"

        try:
            async with httpx.AsyncClient() as client:
                response = await client.post(
                    self.webhook_url,
                    json=payload,
                    headers=headers,
                    timeout=30.0,
                )
                response.raise_for_status()

            logger.info(
                "Webhook sent successfully",
                event_type=event_type,
                status_code=response.status_code,
            )
            return True

        except httpx.HTTPError as e:
            logger.error(
                "Webhook failed",
                event_type=event_type,
                error=str(e),
            )
            return False

    async def notify_viral_detected(
        self,
        video_id: str,
        title: str,
        score: float,
        category_id: Optional[int] = None,
        category_name: Optional[str] = None,
    ) -> bool:
        """
        Notify about a newly detected viral video.

        Args:
            video_id: YouTube video ID
            title: Video title
            score: Viral score
            category_id: Category ID
            category_name: Category name

        Returns:
            True if notification sent successfully
        """
        data = {
            "video": {
                "video_id": video_id,
                "title": title,
                "viral_score": score,
                "url": f"https://youtube.com/shorts/{video_id}",
            },
            "category_name": category_name,
            "suggested_action": "benchmark_and_create",
        }

        return await self.send_webhook(
            event_type="new_viral_detected",
            category_id=category_id,
            data=data,
        )

    async def notify_daily_report(
        self,
        category_id: int,
        category_name: str,
        summary: Optional[Dict[str, Any]] = None,
    ) -> bool:
        """
        Send daily report notification.

        Args:
            category_id: Category ID
            category_name: Category name
            summary: Report summary data

        Returns:
            True if notification sent successfully
        """
        data = {
            "category_name": category_name,
            "report_type": "daily",
            "summary": summary or {},
        }

        return await self.send_webhook(
            event_type="daily_report",
            category_id=category_id,
            data=data,
        )

    async def notify_ideas_generated(
        self,
        category_id: int,
        category_name: str,
        ideas_count: int,
    ) -> bool:
        """
        Notify about generated content ideas.

        Args:
            category_id: Category ID
            category_name: Category name
            ideas_count: Number of ideas generated

        Returns:
            True if notification sent successfully
        """
        data = {
            "category_name": category_name,
            "ideas_count": ideas_count,
        }

        return await self.send_webhook(
            event_type="ideas_generated",
            category_id=category_id,
            data=data,
        )
