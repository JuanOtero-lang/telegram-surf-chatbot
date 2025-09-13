from google.adk.runners import Runner
from google.adk.agents import Agent

def get_runner(agent: Agent, app_name: str, session_service):
    return Runner(
        agent=agent,
        app_name=app_name,
        session_service=session_service
    )