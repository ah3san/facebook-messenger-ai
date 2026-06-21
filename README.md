# Facebook Messenger AI Bot

A clean, serverless Facebook Messenger bot built in Python (Flask), powered by OpenRouter (for state-of-the-art AI models), and hosted on Vercel. Responsive, easy to deploy, and fully customizable using custom instructions.

---

## Features
- **OpenRouter Powered**: Easy integration with any AI model on OpenRouter (including free models like Llama 3 8B, or others like GPT-4o Mini, Gemini 2.0, etc.).
- **Custom System Instructions**: Set the bot's tone, knowledge, and behavior using a single environment variable.
- **Serverless and Fast**: Runs as a Vercel Python Serverless Function with zero server maintenance and scale-to-zero pricing.
- **Rich Experience**: Implements Messenger-native "typing..." and "seen" indicators for a premium chat experience.
- **Visual Status Dashboard**: Clean dashboard visible at the deployment's root URL for verifying configuration variables.

---

## 🛠️ Step-by-Step Configuration Guide

To get your bot up and running, follow these steps:

### 1. OpenRouter Configuration
1. Create an account on [OpenRouter](https://openrouter.ai/).
2. Navigate to **Keys** and create a new API key.
3. Keep this key handy as `OPENROUTER_API_KEY`.
4. Decide which model to use. For free, high-performance conversational responses, you can use:
   - `meta-llama/llama-3-8b-instruct:free`
   - `google/gemini-2.0-flash` (or search OpenRouter for other options).

### 2. Facebook Meta App Setup
To connect your bot to Facebook Messenger, you need a Facebook Page and a Meta Developer App.
1. **Facebook Page**: Ensure you have a Facebook Page. If not, create one.
2. **Meta Developer App**:
   - Go to the [Meta Developers Portal](https://developers.facebook.com/) and register.
   - Click **Create App**, select **Other** -> **Business** (or consumer) and give it a name.
3. **Add Messenger Product**:
   - In your App dashboard, find and click **Set Up** on the **Messenger** card.
4. **Generate Page Access Token**:
   - Inside Messenger Settings in your developer console, navigate to **App Settings** -> **Access Tokens**.
   - Click **Add/remove Pages** and authorize your Facebook Page.
   - Click **Generate Token** for your page and copy it. This is your `FB_PAGE_ACCESS_TOKEN`.
5. **App Secret (Optional)**:
   - You can find the App Secret in **Basic Settings** under **App Settings** if you need verification security.

### 3. Deploying to Vercel
Deploying the project to Vercel is extremely straightforward:

#### Option A: Vercel CLI (Recommended)
1. Install Vercel CLI: `npm install -g vercel`
2. Open your terminal in this directory and run:
   ```bash
   vercel
   ```
3. Link the project and deploy it.
4. Once deployed, run `vercel --prod` to deploy to production.
5. In your Vercel Dashboard, go to **Settings** -> **Environment Variables** and add:
   - `FB_VERIFY_TOKEN`: A secret string of your choice (e.g., `MySuperSecureToken123!`).
   - `FB_PAGE_ACCESS_TOKEN`: The token generated in step 2.
   - `OPENROUTER_API_KEY`: Your OpenRouter API key from step 1.
   - `OPENROUTER_MODEL`: E.g., `meta-llama/llama-3-8b-instruct:free`
   - `CUSTOM_INSTRUCTIONS`: The system prompt instructing the bot (e.g., "You are an assistant for a bakery. Be polite and list cookies.").
6. Redeploy or promote your deployment to update the environment.

#### Option B: GitHub Integration
1. Push this directory to a GitHub repository.
2. Import the repository in [Vercel](https://vercel.com).
3. Configure the environment variables (listed above) during the project import.
4. Deploy.

---

## 🔗 Hooking up the Webhook
Once your Vercel URL is live (e.g., `https://my-messenger-bot.vercel.app`), configure Facebook to send messages there:

1. Return to your **Meta App Dashboard** -> **Messenger** -> **Settings**.
2. Scroll to the **Webhooks** section and click **Configure** or **Edit Subscription**.
3. **Callback URL**: Enter `https://your-vercel-domain.vercel.app/webhook` (replace with your actual Vercel URL).
4. **Verify Token**: Enter the exact string you configured as `FB_VERIFY_TOKEN`.
5. Click **Verify and Save**. Meta will make a test request to your site. You should see a success message.
6. **Important: Subscribe to Events**:
   - In the Webhooks setup panel, under your page name, click **Manage**.
   - Check the box next to `messages` and `messaging_postbacks`.
   - Click **Save**.

Your bot is now live! Send a message to your Facebook Page, and the bot will reply using OpenRouter's model configured with your Custom Instructions.

---

## 💻 Local Testing & Development
To test the Flask application locally:
1. Create a `.env` file by copying the template:
   ```bash
   cp .env.example .env
   ```
2. Populate the `.env` variables with your real tokens.
3. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```
4. Run the Flask application:
   ```bash
   python -m flask --app api/index run --port 5000
   ```
5. You can use a tool like **ngrok** to tunnel your local port to the internet and configure it in the Meta Developer Console for testing:
   ```bash
   ngrok http 5000
   ```
   Use the ngrok forwarding URL (with `/webhook` path) in Meta's Webhook Callback URL field.
