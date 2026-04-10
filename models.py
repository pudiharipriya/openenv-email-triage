from typing import Dict, Optional
from pydantic import BaseModel, Field
from openenv.core.env_server.types import Action, Observation, State

class EmailTriageAction(Action):
    """Action to route an email to a specific department."""
    email_id: str = Field(description="The ID of the email being routed.")
    category: str = Field(description="The department to route the email to (e.g., Billing, Technical Support, Sales, Refund, Spam).")
    urgency: bool = Field(description="Flag to indicate if the email is urgent and requires immediate attention.")

class EmailTriageObservation(Observation):
    """Observation detailing the current state of the inbox."""
    remaining_emails: int = Field(description="Number of emails remaining to be triaged in the inbox.")
    current_email_id: Optional[str] = Field(default=None, description="ID of the next email to process.")
    current_email_subject: Optional[str] = Field(default=None, description="Subject of the next email.")
    current_email_body: Optional[str] = Field(default=None, description="Body content of the next email.")
    message: str = Field(default="", description="Feedback from the environment about the last action taken.")

class EmailTriageState(State):
    """Internal state tracking the session."""
    emails: Dict[str, Dict] = Field(default_factory=dict, description="All emails to be processed in the current task.")
    processed_emails: Dict[str, Dict] = Field(default_factory=dict, description="Record of decisions made for emails.")
