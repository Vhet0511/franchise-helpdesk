# Franchise Helpdesk (demo)

## Run on your computer
1. Install Python 3.10 or newer.
2. Create a Gemini API key at https://aistudio.google.com
3. Copy `.env.example` to `.env` and put your key in it.
4. In this folder run:

       pip install -r requirements.txt
       python app.py

5. Open http://localhost:5000 in Chrome.

## Put it online (Render)
1. Upload these files to a GitHub repository. Do NOT upload `.env`.
2. On https://render.com choose New > Web Service and select the repository.
3. Build command: `pip install -r requirements.txt`
4. Start command: `gunicorn app:app`
5. Add the environment variable `GEMINI_API_KEY`.
6. Deploy. Render gives you a public https link.

## Notes
- To change the bot's facts or tone, edit `prompt.txt` and restart.
- If the model name is rejected, set `GEMINI_MODEL` to one listed in AI Studio.
- Voice input works in browsers that support speech recognition, such as Chrome.
- Public demo: anyone with the link uses your API quota.
