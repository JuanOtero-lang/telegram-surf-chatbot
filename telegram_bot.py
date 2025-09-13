import logging
from dotenv import load_dotenv

from google.adk.runners import Runner
from google.genai import types
from telegram import Update
from telegram.ext import ApplicationBuilder, ContextTypes, MessageHandler, filters

from agent import get_runner, get_session_service, get_surf_agent


# You need to get a Telegram API token to make the surf-chatbot work

load_dotenv()

USER_SESSIONS = {}
APP_NAME = "surf_chatbot"
DEFAULT_RESPONSE = "Agent didn't reply."


async def call_agent_async(user_message: str, runner: Runner, user_id: str, session_id: str):
    content = types.Content(role='user', parts=[types.Part(text=user_message)])
    final_response_text = DEFAULT_RESPONSE

    async for event in runner.run_async(
            user_id=user_id, session_id=session_id, new_message=content):
        if event.is_final_response():
            if event.content and event.content.parts:
                final_response_text = event.content.parts[0].text
            elif event.actions and event.actions.escalate:
                final_response_text = f"Agent escalated: {event.error_message or 'No specific message.'}"
            break

    return final_response_text


async def generate_response(user_message: str, runner: Runner, user_id: str, session_id: str) -> str:
    response = await call_agent_async(
        user_message=user_message,
        runner=runner,
        user_id=user_id,
        session_id=session_id
    )
    return response


async def get_or_create_user_session(user_id: str, session_id: str):
    session_key = f"{user_id}_{session_id}"

    if session_key not in USER_SESSIONS:
        agent = get_surf_agent(agent_name=APP_NAME)
        session_service, _ = await get_session_service(
            app_name=APP_NAME,
            user_id=user_id,
            session_id=session_id
        )
        runner = get_runner(
            agent=agent,
            app_name=APP_NAME,
            session_service=session_service
        )

        USER_SESSIONS[session_key] = {
            "agent": agent,
            "session_service": session_service,
            "runner": runner
        }

    return USER_SESSIONS[session_key]


async def handle_message(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_id = str(update.effective_user.id)
    session_id = str(update.effective_chat.id)
    user_message = update.message.text

    logging.info(f"User ID: {user_id}, Session ID: {session_id}, User Message: {user_message}")

    session = await get_or_create_user_session(user_id, session_id)
    runner = session["runner"]

    response = await generate_response(
        user_message=user_message,
        runner=runner,
        user_id=user_id,
        session_id=session_id
    )

    await update.message.reply_text(response)


app = ApplicationBuilder().token("PLACE-YOUR-TELEGRAM-API-TOKEN-HERE").build()
app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, handle_message))
app.run_polling()