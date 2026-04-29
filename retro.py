import os
import json
import boto3
from datetime import datetime
from dotenv import load_dotenv
import anthropic
import time

load_dotenv()

client = anthropic.Anthropic(api_key=os.getenv("ANTHROPIC_API_KEY"))
ses = boto3.client('ses', region_name=os.getenv('AWS_REGION'))

SAMPLE_FEEDBACK = [
    {"category": "went_well", "feedback": "Daily standups were focused and under 15 minutes"},
    {"category": "went_well", "feedback": "We shipped the API redesign on time"},
    {"category": "went_well", "feedback": "Code review quality improved this sprint"},
    {"category": "went_well", "feedback": "Team communication was excellent"},
    {"category": "improve", "feedback": "Too many context switches between tasks"},
    {"category": "improve", "feedback": "Staging environment was down for 2 days"},
    {"category": "improve", "feedback": "Requirements changed mid sprint twice"},
    {"category": "improve", "feedback": "Documentation is still lagging behind"},
    {"category": "improve", "feedback": "Too many unplanned tickets added to sprint"},
    {"category": "action", "feedback": "Set up automated staging environment checks"},
    {"category": "action", "feedback": "Create a change freeze policy mid sprint"},
    {"category": "action", "feedback": "Assign documentation owner each sprint"}
]

def facilitate_retro(feedback):
    print("Facilitating retrospective with Claude AI...")

    went_well = [f['feedback'] for f in feedback if f['category'] == 'went_well']
    improve = [f['feedback'] for f in feedback if f['category'] == 'improve']
    actions = [f['feedback'] for f in feedback if f['category'] == 'action']

    prompt = f"""
You are an experienced Agile coach facilitating a sprint retrospective.

Analyze this team feedback and provide:

1. SPRINT HEALTH SCORE out of 10
2. TOP 3 THEMES from what went well
3. TOP 3 THEMES from what needs improvement
4. PRIORITIZED ACTION ITEMS (top 5 with owner suggestions)
5. ONE KEY INSIGHT the team should discuss
6. RECOMMENDED FOCUS for next sprint

WENT WELL:
{json.dumps(went_well, indent=2)}

NEEDS IMPROVEMENT:
{json.dumps(improve, indent=2)}

SUGGESTED ACTIONS:
{json.dumps(actions, indent=2)}

Be constructive and actionable. Focus on patterns not individuals.
    """

    for attempt in range(3):
        try:
            message = client.messages.create(
                model="claude-opus-4-5",
                max_tokens=800,
                messages=[{"role": "user", "content": prompt}]
            )
            return message.content[0].text
        except Exception as e:
            print(f"Attempt {attempt + 1} failed: {e}")
            if attempt < 2:
                time.sleep(5)

    return "Facilitation unavailable"

def send_retro_report(feedback, analysis):
    message = f"""
RETRO FACILITATOR REPORT
========================
Date: {datetime.now().strftime('%Y-%m-%d')}
Total feedback items: {len(feedback)}

{analysis}

Retro Facilitator
    """

    try:
        ses.send_email(
            Source=os.getenv('YOUR_EMAIL'),
            Destination={'ToAddresses': [os.getenv('YOUR_EMAIL')]},
            Message={
                'Subject': {'Data': f"Sprint Retro Report — {datetime.now().strftime('%B %d %Y')}"},
                'Body': {'Text': {'Data': message}}
            }
        )
        print(f"\nRetro report sent to {os.getenv('YOUR_EMAIL')}")
    except Exception as e:
        print(f"\nEmail failed: {e}")

def run():
    print("Retro Facilitator")
    print("=================\n")

    print("Step 1: Loading sprint feedback...")
    print(f"Loaded {len(SAMPLE_FEEDBACK)} feedback items\n")

    print("Step 2: Facilitating with Claude AI...")
    analysis = facilitate_retro(SAMPLE_FEEDBACK)

    print("\n" + "="*50)
    print("RETRO ANALYSIS")
    print("="*50 + "\n")
    print(analysis)

    print("\nStep 3: Sending retro report...")
    send_retro_report(SAMPLE_FEEDBACK, analysis)

    report = {
        'timestamp': datetime.now().isoformat(),
        'feedback': SAMPLE_FEEDBACK,
        'analysis': analysis
    }

    with open('retro_report.json', 'w', encoding='utf-8') as f:
        json.dump(report, f, indent=2)

    print("Report saved to retro_report.json")
    print("\nRetro Facilitator complete!")

if __name__ == "__main__":
    run()