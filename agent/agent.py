from google.adk.agents import Agent
from agent.tools import get_latitude_longitude, get_surf_conditions
from agent.instructions import DESCRIPTION, INSTRUCTION


def get_surf_agent(agent_name: str, model: str = "gemini-2.0-flash"):
    return Agent(
        name=agent_name,
        model=model,
        description=DESCRIPTION,
        instruction=INSTRUCTION,
        tools=[get_latitude_longitude, get_surf_conditions]
    )