import asyncio
from dotenv import load_dotenv

from google.adk.runners import Runner
from google.genai import types

from agent import get_runner, get_session_service, get_surf_agent

load_dotenv()

DEFAULT_RESPONSE = "Agent didn't reply"

async def call_agent_async(query: str, runner: Runner, user_id: str, session_id: str):
    content = types.Content(role='user', parts=[types.Part(text=query)])
    final_response_text = DEFAULT_RESPONSE

    async for event in runner.run_async(user_id=user_id, session_id=session_id, new_message=content):
        if event.is_final_response():
            if event.content and event.content.parts:
                final_response_text = event.content.parts[0].text
            elif event.actions and event.actions.escalate:
                final_response_text = f"Agent escalated: {event.error_message or 'No specific message.'}"
            break

    return final_response_text


async def generate_response(user_message: str, runner: Runner, user_id: str, session_id: str) -> str:
    response = await call_agent_async(user_message, runner=runner, user_id=user_id, session_id=session_id)
    return response

if __name__ == "__main__":
    APP_NAME = "surf_chatbot"
    USER_ID = "amateur_surfer"
    SESSION_ID = "1"
    USER_MESSAGE = "Hello, I'm planning to go to the beach of Razo, in Galicia'"


    agent = get_surf_agent(agent_name=APP_NAME)
    session_service, _ = asyncio.run(get_session_service(
        app_name=APP_NAME,
        user_id=USER_ID,
        session_id=SESSION_ID
    ))
    runner = get_runner(
        agent=agent,
        app_name=APP_NAME,
        session_service=session_service
    )
    response = asyncio.run(generate_response(
        user_message=USER_MESSAGE,
        runner=runner,
        user_id=USER_ID,
        session_id=SESSION_ID
    ))
    print(response)

