from typing import Dict, Any

TASKS = {
    "easy": {
        "e1": {"subject": "Need help with my invoice", "body": "Hi, I was billed twice for my subscription this month. Can you please fix this?", "expected_category": "Billing", "expected_urgency": False},
        "e2": {"subject": "Site is down!!", "body": "I can't access my dashboard, I am losing money every minute the site is down!", "expected_category": "Technical Support", "expected_urgency": True},
        "e3": {"subject": "Pricing question", "body": "How much does the enterprise tier cost?", "expected_category": "Sales", "expected_urgency": False},
    },
    "medium": {
        "e1": {"subject": "Refund requested", "body": "The product does not work for me. I want my money back.", "expected_category": "Refund", "expected_urgency": False},
        "e2": {"subject": "Database connection failing", "body": "Our production DB is refusing connections from the app.", "expected_category": "Technical Support", "expected_urgency": True},
        "e3": {"subject": "Upgrade account", "body": "I'd like to talk to someone about upgrading to the 100-user plan.", "expected_category": "Sales", "expected_urgency": False},
        "e4": {"subject": "Where is my receipt?", "body": "I never received a receipt for yesterday's purchase.", "expected_category": "Billing", "expected_urgency": False},
        "e5": {"subject": "Feature request", "body": "It would be great if you could add a dark mode.", "expected_category": "Technical Support", "expected_urgency": False},
    },
    "hard": {
        "e1": {"subject": "Buy cheap watches", "body": "Click here to buy the cheapest luxury watches now!", "expected_category": "Spam", "expected_urgency": False},
        "e2": {"subject": "URGENT: Legal notice", "body": "Please forward this to your legal department immediately regarding copyright infringement.", "expected_category": "Legal", "expected_urgency": True},
        "e3": {"subject": "API rate limits", "body": "We are hitting the API rate limit constantly, can we purchase an increase?", "expected_category": "Sales", "expected_urgency": False},
        "e4": {"subject": "Double charged again", "body": "This is the third time I've been double charged. This is unacceptable.", "expected_category": "Billing", "expected_urgency": True},
        "e5": {"subject": "Partnership opportunity", "body": "We'd like to integrate our services with yours.", "expected_category": "Sales", "expected_urgency": False},
        "e6": {"subject": "Forgot password", "body": "The password reset link is broken.", "expected_category": "Technical Support", "expected_urgency": True},
        "e7": {"subject": "You have inherited 1 million dollars", "body": "Please send your bank details to claim.", "expected_category": "Spam", "expected_urgency": False},
        "e8": {"subject": "Looking for a job", "body": "Do you have any open software engineer positions?", "expected_category": "HR", "expected_urgency": False},
    }
}

def get_task_emails(difficulty: str) -> Dict[str, Dict]:
    """Returns a copy of the emails for the specified difficulty."""
    return {k: dict(v) for k, v in TASKS.get(difficulty, TASKS["easy"]).items()}

def grade_task(difficulty: str, processed: Dict[str, Dict]) -> float:
    """
    Grades the agent's performance on a given task.
    Returns a score between 0.0 and 1.0.
    """
    emails = TASKS.get(difficulty, TASKS["easy"])
    if not emails:
        return 0.0
        
    correct = 0
    total = len(emails)
    
    for email_id, correct_data in emails.items():
        if email_id in processed:
            agent_decision = processed[email_id]
            # 0.5 points for correct category, 0.5 points for correct urgency
            if agent_decision.get("category", "").lower() == correct_data["expected_category"].lower():
                correct += 0.5
            if agent_decision.get("urgency") == correct_data["expected_urgency"]:
                correct += 0.5
                
    return correct / total
