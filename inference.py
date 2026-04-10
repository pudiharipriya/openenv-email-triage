import os
import asyncio
import json
import traceback
from openai import AsyncOpenAI
from env import EmailTriageEnv
from models import EmailTriageAction

# Ensure these map correctly from the environment variables requested in prompt
API_BASE_URL = os.getenv("API_BASE_URL", "https://api.openai.com/v1")
MODEL_NAME = os.getenv("MODEL_NAME", "gpt-4o-mini")
HF_TOKEN = os.getenv("HF_TOKEN")
OPENAI_API_KEY = os.getenv("OPENAI_API_KEY", HF_TOKEN)

def log_start(env_name, model_name):
    print(f"\n[START] {json.dumps({'env': env_name, 'model': model_name})}", flush=True)

def log_step(step, action, reward, done, error):
    print(f"\n[STEP] {json.dumps({'step': step, 'action': action, 'reward': reward, 'done': done, 'error': str(error) if error else None})}", flush=True)

def log_end(success, steps, score, rewards):
    print(f"\n[END] {json.dumps({'success': success, 'steps': steps, 'score': score, 'rewards': rewards})}", flush=True)

async def get_action(client: AsyncOpenAI, prompt_context: str) -> EmailTriageAction:
    sys_prompt = "You are a customer support triage assistant. You will be provided with an email ID, subject, and body. You must output a JSON with exactly three keys: 'email_id' (string), 'category' (string specifying the department to route the email to, out of: Billing, Technical Support, Sales, Refund, Legal, Spam, HR), and 'urgency' (boolean indicating if the email states it's an emergency, urgent, losing money, or severe). ONLY output valid JSON."
    
    response = await client.chat.completions.create(
        model=MODEL_NAME,
        messages=[
            {"role": "system", "content": sys_prompt},
            {"role": "user", "content": prompt_context}
        ],
        response_format={ "type": "json_object" },
        temperature=0.0
    )
    
    try:
        content = response.choices[0].message.content
        data = json.loads(content)
        return EmailTriageAction(**data)
    except Exception as e:
        print(f"[DEBUG] JSON Decode / Validation error: {e}")
        # fallback safe action
        return EmailTriageAction(email_id="fallback", category="Technical Support", urgency=False)

async def run_episode(client: AsyncOpenAI, difficulty: str) -> float:
    env = EmailTriageEnv(task_difficulty=difficulty)
    obs = await env.reset_async()
    
    steps_taken = 0
    rewards = []
    MAX_TOTAL_REWARD = 1.0 # The final score is between 0 and 1
    SUCCESS_SCORE_THRESHOLD = 0.5
    
    # We log logic
    print(f"--- Running episode with difficulty: {difficulty} ---")
    
    try:
        while not obs.done:
            steps_taken += 1
            
            prompt = f"Email ID: {obs.current_email_id}\nSubject: {obs.current_email_subject}\nBody: {obs.current_email_body}\nMessage from last step: {obs.message}\nRemaining emails: {obs.remaining_emails}"
            try:
                action = await get_action(client, prompt)
                
                obs = await env.step_async(action)
                
                reward = obs.reward or 0.0
                done = obs.done
                error = None
            except Exception as e:
                reward = 0.0
                done = True
                error = e
                action_dump = "error"
                print(f"[DEBUG] Agent failure: {e}")
            
            rewards.append(reward)
            
            # format action for logging
            if isinstance(action, EmailTriageAction):
                action_dump = action.model_dump()
            else:
                action_dump = action
                
            log_step(step=steps_taken, action=action_dump, reward=reward, done=done, error=error)
            
            if done:
                break
                
        # Final score is the last reward returned since our grade_task logic sets it on done=True
        score = rewards[-1] if rewards else 0.0
        score = min(max(score, 0.0), 1.0)
        success = score >= SUCCESS_SCORE_THRESHOLD
        
        log_end(success=success, steps=steps_taken, score=score, rewards=rewards)
        return score
    finally:
        try:
            env.close()
        except:
            pass

async def main():
    if not OPENAI_API_KEY:
        print("Warning: OPENAI_API_KEY or HF_TOKEN must be set. Exiting.")
        return
        
    client = AsyncOpenAI(api_key=OPENAI_API_KEY, base_url=API_BASE_URL)
    
    log_start("EmailTriageEnv", MODEL_NAME)
    
    # Run across all tasks
    avg_score = 0.0
    tasks = ["easy", "medium", "hard"]
    for difficulty in tasks:
        score = await run_episode(client, difficulty)
        avg_score += score
        
    avg_score /= len(tasks)
    print(f"\nFinal Baseline Average Score: {avg_score:.2f}")

if __name__ == "__main__":
    asyncio.run(main())
