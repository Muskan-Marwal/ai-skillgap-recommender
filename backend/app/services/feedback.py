from typing import List, Dict, Any, Optional
from app.models.schemas import FeedbackLog
from app.services.db import db_service

class FeedbackService:
    def record_feedback(
        self,
        profile_id: str,
        job_id: str,
        thumbs_up: Optional[bool] = None,
        applied: bool = False,
        notes: Optional[str] = None
    ) -> FeedbackLog:
        log = FeedbackLog(
            profile_id=profile_id,
            job_id=job_id,
            thumbs_up=thumbs_up,
            applied=applied,
            notes=notes
        )
        db_service.log_feedback(log)
        return log

    def get_all_feedback(self, limit: int = 100) -> List[Dict[str, Any]]:
        return db_service.get_feedback_logs(limit=limit)

feedback_service = FeedbackService()
