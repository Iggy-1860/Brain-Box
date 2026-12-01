# Creating the Skill in the Alexa Developer Console

Step-by-step guide to create and deploy this skill as an **Alexa-hosted (Python)** skill.
No AWS account is needed; Amazon hosts the code for free.

## Prerequisites

- An Amazon Developer account: https://developer.amazon.com (sign in with the same
  Amazon account your Echo device uses, so you can test on it).
- An OpenAI API key: https://platform.openai.com/api-keys (the account needs billing enabled).

## 1. Create the skill

1. Open https://developer.amazon.com/alexa/console/ask and click **Create Skill**.
2. **Name, Locale**
   - Skill name: `Brain Box` (any name you like; this is the display name).
   - Primary locale: **English (US)**.
   - Click **Next**.
3. **Experience, Model, Hosting service**
   - Experience: **Other**.
   - Model: **Custom**.
   - Hosting service: **Alexa-hosted (Python)**.
   - Hosting region: the region closest to you (e.g. `US East (N. Virginia)`).
   - Click **Next**.
4. **Templates**: choose **Start from Scratch**, then **Next**.
5. **Review**: click **Create Skill**. Wait about a minute until the skill is set up.

## 2. Load the interaction model

1. In the **Build** tab, open **Interaction Model > JSON Editor** in the left menu.
2. Delete the existing content and paste the full content of
   `skill-package/interactionModels/custom/en-US.json` from this project.
3. Click **Save**, then **Build skill**. Wait for "Build Successful".

This sets the invocation name to `brain box`. To change it, edit `invocationName`
in the JSON (lowercase, at least two words) and build again.

## 3. Upload the code

1. Open the **Code** tab.
2. In the `lambda` folder of the editor:
   - Replace the content of `lambda_function.py` with this project's `lambda/lambda_function.py`.
   - Replace the content of `requirements.txt` with this project's `lambda/requirements.txt`.
   - Create a new file `llm.py` (**New File** icon, path `lambda/llm.py`) and paste this
     project's `lambda/llm.py`.
   - Create a new file `.env` (path `lambda/.env`) with:
     ```
     OPENAI_API_KEY=sk-your-real-key
     OPENAI_MODEL=gpt-5.4-mini
     ```
3. You can delete the template's `utils.py`; it is not used.
4. Click **Save**, then **Deploy**. Wait for "Deployment successful".

The skill's code is private to your developer account, but anyone with access to it can
see the key in `.env`. Use a dedicated OpenAI key with a spending limit.

## 4. Test

1. Open the **Test** tab and set **Skill testing is enabled in** to **Development**.
2. Type or say:
   - `open brain box` -> "Hi, what is your question?"
   - `question why is the sky blue` -> the OpenAI answer is spoken.
   - `stop` -> "Goodbye."
3. One-shot form: `ask brain box question who wrote hamlet`.

The skill is now also available on every Echo device registered to your Amazon account.

## How to phrase questions

Alexa needs a carrier phrase before a free-form question. Start with one of:
`question ...`, `ask ...`, `tell me ...`, `explain ...`, `i want to know ...`,
`can you tell me ...`. Example: "Alexa, ask brain box, tell me how far the moon is".

## Troubleshooting

- **"Sorry, I could not get an answer right now"**: open **Code > CloudWatch Logs**
  (top of the Code tab) and read the logged error. Common causes: wrong or missing
  `OPENAI_API_KEY`, no OpenAI billing, or an unknown `OPENAI_MODEL`.
- **"There was a problem with the requested skill's response"**: either `lambda/.env`
  is missing (the code cannot start without `OPENAI_API_KEY`), or the answer took longer
  than about 8 seconds. Check the CloudWatch log; for slowness use a faster model.
- **"I'm not quite sure how to help you with that" and an empty JSON Input panel**:
  Alexa did not reach the skill. Click **Build skill** in the Build tab, and check that
  testing is set to **Development** in the Test tab.
- **Deploy fails**: Alexa-hosted skills run Python 3.8, so every package in
  `requirements.txt` must support 3.8. Do not upgrade the pinned versions without
  checking (see README).
- **Question not recognized**: start it with one of the carrier phrases above.
