from datetime import datetime, timedelta
import re
from textwrap import dedent
from typing import Optional

import streamlit as st
from agno.agent import Agent
from agno.models.ollama import Ollama
from agno.models.openai import OpenAIChat
from agno.run.agent import RunOutput
from agno.tools.serpapi import SerpApiTools
from icalendar import Calendar, Event


def generate_ics_content(
    plan_text: str, start_date: Optional[datetime] = None
) -> bytes:
    """Create an .ics calendar file from a generated travel itinerary."""
    calendar = Calendar()
    calendar.add("prodid", "-//AI Travel Planner//github.com//")
    calendar.add("version", "2.0")

    if start_date is None:
        start_date = datetime.today()

    day_pattern = re.compile(r"Day (\d+)[:\s]+(.*?)(?=Day \d+|$)", re.DOTALL)
    days = day_pattern.findall(plan_text)

    if not days:
        event = Event()
        event.add("summary", "Travel Itinerary")
        event.add("description", plan_text)
        event.add("dtstart", start_date.date())
        event.add("dtend", start_date.date())
        event.add("dtstamp", datetime.now())
        calendar.add_component(event)
    else:
        for day_number, day_content in days:
            current_date = start_date + timedelta(days=int(day_number) - 1)
            event = Event()
            event.add("summary", f"Day {day_number} Itinerary")
            event.add("description", day_content.strip())
            event.add("dtstart", current_date.date())
            event.add("dtend", current_date.date())
            event.add("dtstamp", datetime.now())
            calendar.add_component(event)

    return calendar.to_ical()


st.title("AI Travel Planner")
st.caption(
    "Research a destination and create a personalized itinerary with OpenAI or Ollama."
)

provider = st.radio("Choose AI provider", ("OpenAI (cloud)", "Ollama (local)"))
serp_api_key = st.text_input("SerpAPI key (required for web research)", type="password")
openai_api_key = ""

if provider == "OpenAI (cloud)":
    openai_api_key = st.text_input("OpenAI API key", type="password")
else:
    st.caption("Ollama must be running locally with the `llama3.2` model installed.")

destination = st.text_input("Where do you want to go?")
num_days = st.number_input(
    "How many days do you want to travel for?", min_value=1, max_value=30, value=7
)

if "itinerary" not in st.session_state:
    st.session_state.itinerary = None

if st.button("Generate Itinerary"):
    if not destination.strip():
        st.error("Enter a destination before generating an itinerary.")
    elif not serp_api_key:
        st.error("Enter a SerpAPI key to research your destination.")
    elif provider == "OpenAI (cloud)" and not openai_api_key:
        st.error("Enter an OpenAI API key to use the cloud provider.")
    else:
        if provider == "OpenAI (cloud)":
            model = OpenAIChat(id="gpt-4o", api_key=openai_api_key)
        else:
            model = Ollama(id="llama3.2")

        researcher = Agent(
            name="Researcher",
            role=(
                "Searches for travel destinations, activities, and accommodations "
                "based on user preferences"
            ),
            model=model,
            description=dedent(
                """\
                You are a world-class travel researcher. Generate search terms for
                the destination and trip length, search the web, and return the
                most relevant results.
                """
            ),
            instructions=[
                "Generate 3 search terms based on the destination and trip length.",
                "Search for each term and analyze the results.",
                "Return the 10 most relevant results.",
                "Prioritize accurate, useful information.",
            ],
            tools=[SerpApiTools(api_key=serp_api_key)],
            add_datetime_to_context=True,
        )
        planner = Agent(
            name="Planner",
            role="Creates a draft itinerary from research and user preferences",
            model=model,
            description=dedent(
                """\
                You are a senior travel planner. Create a useful itinerary from
                the destination, trip length, and research provided.
                """
            ),
            instructions=[
                "Create a detailed itinerary with activities and accommodations.",
                "Keep it clear, coherent, and tailored to the user's trip.",
                "Do not invent facts; attribute information where possible.",
            ],
            add_datetime_to_context=True,
        )

        with st.spinner("Researching your destination..."):
            research_results: RunOutput = researcher.run(
                f"Research {destination.strip()} for a {num_days} day trip",
                stream=False,
            )

        with st.spinner("Creating your personalized itinerary..."):
            prompt = f"""
            Destination: {destination.strip()}
            Duration: {num_days} days
            Research Results: {research_results.content}

            Create a detailed itinerary based on this research.
            """
            response: RunOutput = planner.run(prompt, stream=False)
            st.session_state.itinerary = response.content

if st.session_state.itinerary:
    st.write(st.session_state.itinerary)
    st.download_button(
        label="Download Itinerary as Calendar (.ics)",
        data=generate_ics_content(st.session_state.itinerary),
        file_name="travel_itinerary.ics",
        mime="text/calendar",
    )
