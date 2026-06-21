import os
import sys
import logging
import requests
from flask import Flask, request, jsonify, render_template_string, Response
from dotenv import load_dotenv

# Load local .env file if it exists
load_dotenv()

# Initialize Flask app
app = Flask(__name__)

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.StreamHandler(sys.stdout)
    ]
)
logger = logging.getLogger("messenger_bot")

def load_instructions():
    """Load custom instructions from a file or environment variable."""
    possible_paths = [
        os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "custom_instructions.txt"),
        os.path.join(os.getcwd(), "custom_instructions.txt"),
        "custom_instructions.txt"
    ]
    for path in possible_paths:
        try:
            if os.path.exists(path):
                with open(path, "r", encoding="utf-8") as f:
                    content = f.read().strip()
                    if content:
                        return content, f"File ({os.path.basename(path)})"
        except Exception as e:
            pass
            
    env_instructions = os.getenv("CUSTOM_INSTRUCTIONS")
    if env_instructions and env_instructions.strip():
        return env_instructions.strip(), "Environment Variable"
        
    return "You are a helpful Facebook Messenger assistant. Be concise and friendly.", "Default Settings"

# Load config from environment variables
FB_VERIFY_TOKEN = os.getenv("FB_VERIFY_TOKEN")
FB_PAGE_ACCESS_TOKEN = os.getenv("FB_PAGE_ACCESS_TOKEN")
OPENROUTER_API_KEY = os.getenv("OPENROUTER_API_KEY")
OPENROUTER_MODEL = os.getenv("OPENROUTER_MODEL", "meta-llama/llama-3-8b-instruct:free")

# Root route - beautiful developer status dashboard
@app.route("/")
def home():
    status_fb_verify = FB_VERIFY_TOKEN is not None and len(FB_VERIFY_TOKEN.strip()) > 0
    status_fb_page = FB_PAGE_ACCESS_TOKEN is not None and len(FB_PAGE_ACCESS_TOKEN.strip()) > 0
    status_openrouter = OPENROUTER_API_KEY is not None and len(OPENROUTER_API_KEY.strip()) > 0
    
    # Load instructions details dynamically for dashboard display
    instructions_content, instructions_source = load_instructions()
    instructions_len = len(instructions_content)
    
    html_template = """
    <!DOCTYPE html>
    <html lang="en">
    <head>
        <meta charset="UTF-8">
        <meta name="viewport" content="width=device-width, initial-scale=1.0">
        <title>AI Messenger Bot | Status Dashboard</title>
        <link href="https://fonts.googleapis.com/css2?family=Plus+Jakarta+Sans:wght@300;400;500;600;700&display=swap" rel="stylesheet">
        <style>
            :root {
                --bg-gradient: linear-gradient(135deg, #0b0f19 0%, #111827 50%, #1e1b4b 100%);
                --card-bg: rgba(17, 24, 39, 0.7);
                --card-border: rgba(255, 255, 255, 0.08);
                --text-primary: #f9fafb;
                --text-secondary: #9ca3af;
                --accent-blue: #3b82f6;
                --accent-purple: #8b5cf6;
                --success: #10b981;
                --danger: #ef4444;
            }
            * {
                box-sizing: border-box;
                margin: 0;
                padding: 0;
                font-family: 'Plus Jakarta Sans', -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif;
            }
            body {
                background: var(--bg-gradient);
                color: var(--text-primary);
                min-height: 100vh;
                display: flex;
                flex-direction: column;
                justify-content: center;
                align-items: center;
                padding: 24px;
                overflow-x: hidden;
            }
            .container {
                max-width: 650px;
                width: 100%;
                background: var(--card-bg);
                backdrop-filter: blur(20px);
                -webkit-backdrop-filter: blur(20px);
                border: 1px solid var(--card-border);
                border-radius: 28px;
                padding: 40px;
                box-shadow: 0 25px 50px -12px rgba(0, 0, 0, 0.5);
                animation: fadeIn 0.8s cubic-bezier(0.16, 1, 0.3, 1);
            }
            @keyframes fadeIn {
                from { opacity: 0; transform: translateY(20px); }
                to { opacity: 1; transform: translateY(0); }
            }
            .header {
                text-align: center;
                margin-bottom: 35px;
            }
            .logo-container {
                display: flex;
                justify-content: center;
                margin-bottom: 16px;
            }
            .logo {
                width: 64px;
                height: 64px;
                background: linear-gradient(135deg, var(--accent-blue) 0%, var(--accent-purple) 100%);
                border-radius: 18px;
                display: flex;
                justify-content: center;
                align-items: center;
                box-shadow: 0 10px 20px rgba(59, 130, 246, 0.3);
            }
            .logo svg {
                width: 32px;
                height: 32px;
                fill: white;
            }
            .header h1 {
                font-size: 2.2rem;
                font-weight: 700;
                background: linear-gradient(to right, #60a5fa, #c084fc);
                -webkit-background-clip: text;
                -webkit-text-fill-color: transparent;
                margin-bottom: 8px;
                letter-spacing: -0.02em;
            }
            .header p {
                color: var(--text-secondary);
                font-size: 1rem;
            }
            .info-box {
                background: rgba(59, 130, 246, 0.04);
                border: 1px solid rgba(59, 130, 246, 0.15);
                border-radius: 20px;
                padding: 24px;
                margin-bottom: 30px;
            }
            .info-box h3 {
                color: #60a5fa;
                font-size: 1rem;
                font-weight: 600;
                margin-bottom: 8px;
                display: flex;
                align-items: center;
                gap: 8px;
            }
            .info-box p {
                font-size: 0.9rem;
                color: var(--text-secondary);
                line-height: 1.5;
            }
            .code-block-wrapper {
                position: relative;
                margin-top: 12px;
            }
            .code-block {
                background: rgba(10, 15, 25, 0.8);
                padding: 14px 18px;
                border-radius: 12px;
                font-family: 'Courier New', Courier, monospace;
                font-size: 0.85rem;
                color: #e2e8f0;
                word-break: break-all;
                border: 1px solid rgba(255, 255, 255, 0.05);
            }
            .status-section {
                margin-bottom: 30px;
            }
            .status-title {
                font-size: 1.1rem;
                font-weight: 600;
                margin-bottom: 16px;
                border-bottom: 1px solid var(--card-border);
                padding-bottom: 10px;
                color: #f3f4f6;
            }
            .status-grid {
                display: flex;
                flex-direction: column;
                gap: 12px;
            }
            .status-item {
                display: flex;
                justify-content: space-between;
                align-items: center;
                background: rgba(10, 15, 25, 0.4);
                padding: 16px 20px;
                border-radius: 16px;
                border: 1px solid var(--card-border);
                transition: transform 0.2s ease, border-color 0.2s ease;
            }
            .status-item:hover {
                transform: translateY(-2px);
                border-color: rgba(255, 255, 255, 0.12);
            }
            .status-name {
                font-weight: 500;
                font-size: 0.95rem;
                color: #e5e7eb;
            }
            .badge {
                padding: 6px 12px;
                border-radius: 20px;
                font-size: 0.75rem;
                font-weight: 600;
                text-transform: uppercase;
                letter-spacing: 0.05em;
            }
            .badge.success {
                background: rgba(16, 185, 129, 0.12);
                color: var(--success);
                border: 1px solid rgba(16, 185, 129, 0.25);
            }
            .badge.danger {
                background: rgba(239, 68, 68, 0.12);
                color: var(--danger);
                border: 1px solid rgba(239, 68, 68, 0.25);
            }
            .badge.info {
                background: rgba(139, 92, 246, 0.12);
                color: #c084fc;
                border: 1px solid rgba(139, 92, 246, 0.25);
                text-transform: none;
            }
            .footer {
                text-align: center;
                font-size: 0.85rem;
                color: var(--text-secondary);
                margin-top: 10px;
            }
        </style>
    </head>
    <body>
        <div class="container">
            <div class="logo-container">
                <div class="logo">
                    <svg viewBox="0 0 24 24">
                        <path d="M12 2C6.477 2 2 6.145 2 11.258c0 2.914 1.448 5.517 3.7 7.234V22l3.327-1.822c.937.26 1.937.404 2.973.404 5.523 0 10-4.145 10-9.258C22 6.145 17.523 2 12 2zm1.096 12.398l-2.585-2.753-5.047 2.753 5.539-5.882 2.656 2.753 4.976-2.753-5.539 5.883z"/>
                    </svg>
                </div>
            </div>
            
            <div class="header">
                <h1>AI Messenger Bot</h1>
                <p>Python Flask Server running on Vercel</p>
            </div>
            
            <div class="info-box">
                <h3>Webhook Setup URL</h3>
                <p>Enter the URL below in the Meta Developer Portal under Messenger > Settings > Webhooks:</p>
                <div class="code-block-wrapper">
                    <div class="code-block" id="webhook-url">https://[your-vercel-domain].vercel.app/webhook</div>
                </div>
            </div>

            <div class="status-section">
                <div class="status-title">Environment Settings</div>
                <div class="status-grid">
                    <div class="status-item">
                        <span class="status-name">FB_VERIFY_TOKEN</span>
                        <span class="badge {{ 'success' if status_fb_verify else 'danger' }}">
                            {{ 'Configured' if status_fb_verify else 'Missing' }}
                        </span>
                    </div>
                    <div class="status-item">
                        <span class="status-name">FB_PAGE_ACCESS_TOKEN</span>
                        <span class="badge {{ 'success' if status_fb_page else 'danger' }}">
                            {{ 'Configured' if status_fb_page else 'Missing' }}
                        </span>
                    </div>
                    <div class="status-item">
                        <span class="status-name">OPENROUTER_API_KEY</span>
                        <span class="badge {{ 'success' if status_openrouter else 'danger' }}">
                            {{ 'Configured' if status_openrouter else 'Missing' }}
                        </span>
                    </div>
                    <div class="status-item">
                        <span class="status-name">OPENROUTER_MODEL</span>
                        <span class="badge info">
                            {{ openrouter_model }}
                        </span>
                    </div>
                    <div class="status-item">
                        <span class="status-name">CUSTOM_INSTRUCTIONS</span>
                        <span class="badge info">
                            {{ instructions_source }} ({{ instructions_len }} chars)
                        </span>
                    </div>
                </div>
            </div>
            
            <div class="footer">
                Powering automated conversations with OpenRouter AI.
            </div>
        </div>
        <script>
            // Set dynamic webhook URL based on browser address
            const currentUrl = window.location.origin + '/webhook';
            document.getElementById('webhook-url').innerText = currentUrl;
        </script>
    </body>
    </html>
    """
    return render_template_string(
        html_template, 
        status_fb_verify=status_fb_verify, 
        status_fb_page=status_fb_page, 
        status_openrouter=status_openrouter,
        openrouter_model=OPENROUTER_MODEL,
        instructions_source=instructions_source,
        instructions_len=instructions_len
    )

# Verification endpoint for Meta App Dashboard
@app.route("/webhook", methods=["GET"])
def verify_webhook():
    mode = request.args.get("hub.mode")
    token = request.args.get("hub.verify_token")
    challenge = request.args.get("hub.challenge")
    
    if mode and token:
        if mode == "subscribe" and token == FB_VERIFY_TOKEN:
            logger.info("Webhook successfully verified by Meta API.")
            return Response(challenge, mimetype="text/plain"), 200
        else:
            logger.warning("Webhook verification failed: token mismatch.")
            return "Forbidden", 403
            
    return "Verification token and mode required", 400

# Webhook endpoint for receiving Messenger events
@app.route("/webhook", methods=["POST"])
def webhook_post():
    data = request.get_json()
    logger.debug(f"Received webhook POST: {data}")
    
    if data and data.get("object") == "page":
        for entry in data.get("entry", []):
            for messaging_event in entry.get("messaging", []):
                # We only process standard incoming messages
                if "message" in messaging_event:
                    sender_id = messaging_event["sender"]["id"]
                    message = messaging_event["message"]
                    
                    # Skip messages sent by our own page to avoid infinite loops
                    # Also skip quick replies or attachments if they don't contain standard text
                    if "text" in message and not message.get("is_echo", False):
                        user_text = message["text"]
                        logger.info(f"Received text message: '{user_text}' from PSID: {sender_id}")
                        
                        try:
                            # 1. Show 'seen' and 'typing' indicator to improve UX
                            send_sender_action(sender_id, "mark_seen")
                            send_sender_action(sender_id, "typing_on")
                            
                            # 2. Query AI Model via OpenRouter
                            ai_reply = get_ai_response(user_text)
                            
                            # 3. Send message back to user (typing automatically turns off on send)
                            send_messenger_message(sender_id, ai_reply)
                        except Exception as e:
                            logger.error(f"Error processing webhook event: {e}")
                            
        # Meta requires a rapid 200 OK response to prevent retry cycles
        return "EVENT_RECEIVED", 200
        
    return "Not Found", 404

def get_ai_response(user_message):
    """Call OpenRouter API with custom instructions and user query."""
    if not OPENROUTER_API_KEY:
        logger.error("OPENROUTER_API_KEY is not configured.")
        return "System configuration error: OpenRouter key not set."

    # Load custom instructions dynamically
    instructions, _ = load_instructions()

    headers = {
        "Authorization": f"Bearer {OPENROUTER_API_KEY}",
        "Content-Type": "application/json",
        "HTTP-Referer": "https://vercel.com",
        "X-Title": "Facebook Messenger Assistant"
    }
    
    payload = {
        "model": OPENROUTER_MODEL,
        "messages": [
            {"role": "system", "content": instructions},
            {"role": "user", "content": user_message}
        ]
    }
    
    url = "https://openrouter.ai/api/v1/chat/completions"
    
    try:
        logger.info(f"Requesting completion from OpenRouter ({OPENROUTER_MODEL})...")
        response = requests.post(url, headers=headers, json=payload, timeout=12)
        response.raise_for_status()
        
        response_data = response.json()
        choices = response_data.get("choices", [])
        if choices:
            ai_reply = choices[0].get("message", {}).get("content", "").strip()
            if ai_reply:
                return ai_reply
                
        logger.warning(f"Unexpected API response format: {response_data}")
        return "I'm sorry, I couldn't generate a proper response."
        
    except requests.exceptions.RequestException as e:
        logger.error(f"OpenRouter API request failed: {e}")
        return "I'm sorry, I encountered a communication error with my intelligence engine."

def send_sender_action(recipient_id, action):
    """Send sender actions like typing_on, typing_off, and mark_seen."""
    if not FB_PAGE_ACCESS_TOKEN:
        return
        
    url = f"https://graph.facebook.com/v20.0/me/messages?access_token={FB_PAGE_ACCESS_TOKEN}"
    headers = {"Content-Type": "application/json"}
    
    payload = {
        "recipient": {"id": recipient_id},
        "sender_action": action
    }
    
    try:
        response = requests.post(url, headers=headers, json=payload, timeout=5)
        response.raise_for_status()
    except Exception as e:
        logger.error(f"Failed to send sender action {action}: {e}")

def send_messenger_message(recipient_id, message_text):
    """Send text message responses back to the Facebook user, chunked to respect limits."""
    if not FB_PAGE_ACCESS_TOKEN:
        logger.error("FB_PAGE_ACCESS_TOKEN is missing. Cannot send message response.")
        return
        
    url = f"https://graph.facebook.com/v20.0/me/messages?access_token={FB_PAGE_ACCESS_TOKEN}"
    headers = {"Content-Type": "application/json"}
    
    # Facebook Messenger limits single messages to 2000 characters
    limit = 2000
    chunks = [message_text[i:i+limit] for i in range(0, len(message_text), limit)]
    
    for chunk in chunks:
        payload = {
            "recipient": {"id": recipient_id},
            "message": {"text": chunk}
        }
        
        try:
            logger.info(f"Sending message chunk ({len(chunk)} chars) to sender PSID {recipient_id}...")
            response = requests.post(url, headers=headers, json=payload, timeout=10)
            response.raise_for_status()
            logger.info("Message sent successfully.")
        except requests.exceptions.RequestException as e:
            logger.error(f"Graph API request failed: {e}")
            if 'response' in locals() and response is not None:
                logger.error(f"Error response payload: {response.text}")
