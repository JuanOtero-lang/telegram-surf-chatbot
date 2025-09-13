from google.adk.sessions import InMemorySessionService

async def get_session_service(app_name: str, user_id: str, session_id: str):
    session_service = InMemorySessionService()
    session = await session_service.create_session(
        app_name=app_name,
        user_id=user_id,
        session_id=session_id
    )
    return session_service, session