import os
from typing import Any, Optional
from openenv.core.env_server.interfaces import Environment
from openenv.core.env_server.types import EnvironmentMetadata
from models import EmailTriageAction, EmailTriageObservation, EmailTriageState
from tasks import get_task_emails, grade_task

class EmailTriageEnv(Environment[EmailTriageAction, EmailTriageObservation, EmailTriageState]):
    def __init__(self, task_difficulty: str = os.getenv("TASK_DIFFICULTY", "easy")):
        super().__init__()
        self.task_difficulty = task_difficulty
        self._state = EmailTriageState(step_count=0)
    
    def reset(self, seed: Optional[int] = None, episode_id: Optional[str] = None, **kwargs: Any) -> EmailTriageObservation:
        emails = get_task_emails(self.task_difficulty)
        self._state = EmailTriageState(
            episode_id=episode_id or "default",
            step_count=0,
            emails=emails,
            processed_emails={}
        )
        return self._get_observation("Environment reset. Ready to triage emails.")
        
    def step(self, action: EmailTriageAction, timeout_s: Optional[float] = None, **kwargs: Any) -> EmailTriageObservation:
        self._state.step_count += 1
        message = ""
        reward = 0.0
        
        email_id = action.email_id
        if email_id not in self._state.emails:
            message = f"Invalid email_id: {email_id} not found."
            reward = -0.1
        elif email_id in self._state.processed_emails:
            message = f"Email {email_id} already processed."
            reward = -0.1
        else:
            self._state.processed_emails[email_id] = {
                "category": action.category,
                "urgency": action.urgency
            }
            reward = 0.1 # Small reward for partial progress
            message = f"Successfully routed email {email_id} to {action.category}."
            
        remaining = len(self._state.emails) - len(self._state.processed_emails)
        done = remaining == 0
        
        obs = self._get_observation(message)
        obs.done = done
        
        # When episode finishes, assign the final rubric score as reward
        if done:
            final_score = grade_task(self.task_difficulty, self._state.processed_emails)
            obs.reward = final_score
        else:
            obs.reward = reward
            
        return obs
        
    @property
    def state(self) -> EmailTriageState:
        return self._state
        
    def _get_observation(self, message: str) -> EmailTriageObservation:
        unprocessed_ids = [k for k in self._state.emails.keys() if k not in self._state.processed_emails]
        if not unprocessed_ids:
            return EmailTriageObservation(
                remaining_emails=0,
                current_email_id=None,
                current_email_subject=None,
                current_email_body=None,
                message=message,
                done=True
            )
            
        current_id = unprocessed_ids[0]
        email_data = self._state.emails[current_id]
        
        return EmailTriageObservation(
            remaining_emails=len(unprocessed_ids),
            current_email_id=current_id,
            current_email_subject=email_data["subject"],
            current_email_body=email_data["body"],
            message=message,
            done=False
        )

    def get_metadata(self) -> EnvironmentMetadata:
        return EnvironmentMetadata(
            name="EmailTriageEnv",
            description="A real-world task environment where an agent acts as a customer support assistant, routing incoming emails to the correct department (e.g., Billing, Sales, Technical Support) and flagging urgent messages.",
            version="1.0.0"
        )
