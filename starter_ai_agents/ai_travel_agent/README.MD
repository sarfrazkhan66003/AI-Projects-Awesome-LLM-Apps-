## AI Travel Agent

This Streamlit app researches destinations and creates personalized travel itineraries. Use OpenAI GPT-4o (cloud) or Ollama (local), then download the itinerary as a calendar (`.ics`) file.

### Setup and run (Windows PowerShell)

From the repository root:

```powershell
cd starter_ai_agents\ai_travel_agent
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
streamlit run app.py
```

If PowerShell blocks environment activation, run `.\.venv\Scripts\python.exe -m pip install -r requirements.txt` and `.\.venv\Scripts\streamlit.exe run app.py` instead.

### Configure the app

- **OpenAI (cloud):** enter an OpenAI API key in the app.
- **Ollama (local):** install and start Ollama, then run `ollama pull llama3.2`.
- **Both modes:** enter a SerpAPI key for web research.

### Test it

1. Start the app using the commands above and confirm the page opens in your browser.
2. Select a provider, enter its required key(s), enter a destination and trip length, then click **Generate Itinerary**.
3. Confirm an itinerary appears and the `.ics` download button is available.

### How it works

- **Researcher:** creates search terms and searches the web with SerpAPI.
- **Planner:** uses the research to generate a personalized itinerary.
- **Calendar download:** creates an `.ics` file for calendar applications.

`app.py` is the unified entry point. The original `travel_agent.py` and `local_travel_agent.py` standalone versions are still available.
