---
title: Email Triage
emoji: 📧
colorFrom: blue
colorTo: indigo
sdk: docker
pinned: false
tags:
  - openenv
---

# Email Triage OpenEnv Environment

## Environment Description & Motivation
A real-world environment where an agent acts as a customer support assistant. The task is to read incoming customer inquiry emails, intelligently route them to the correct department (e.g., Billing, Technical Support, Sales, Refund, Legal, HR, or Spam), and accurately flag urgent messages to prevent churn. Businesses use this exact workflow heavily, making it an excellent non-toy setting to measure LLM reasoning and classification consistency.

## Action Space
The `EmailTriageAction` expects a JSON containing:
- `email_id` (str): Identifier of the mapped email.
- `category` (str): Department to route the email to.
- `urgency` (bool): True if the email should be flagged as urgent.

## Observation Space
The `EmailTriageObservation` returns:
- `remaining_emails` (int): Number of emails left in the task.
- `current_email_id` (str): Auto-focused next email to read.
- `current_email_subject` (str): The subject line of the email.
- `current_email_body` (str): The email body.
- `message` (str): Feedback on whether the last route action was valid.

## Task Descriptions & Difficulty
- **Easy**: 3 straightforward emails with obvious categorization and urgency signals (e.g., password reset, simple billing questions).
- **Medium**: 5 emails including nuanced categorization, minor bug reports, feature requests, and varying urgency.
- **Hard**: 8 emails creating edge cases like legal notices, sophisticated spam, HR requests, and furious consumers demanding multiple escalation routes.

## Setup & Usage
1. Provide OpenAI keys and install requirements:
   ```bash
   pip install -r requirements.txt
   export OPENAI_API_KEY="sk-..."
   ```
2. Validate locally:
   ```bash
   openenv validate
   ```
3. Run the baseline evaluation:
   ```bash
   python inference.py
   ```
4. Run locally with Docker for production:
   ```bash
   docker build -t openenv-email .
   docker run -p 7860:7860 openenv-email
   ```
