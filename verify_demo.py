# Copyright 2026 Google LLC
#
# Licensed under the Apache License, Version 2.0 (the "License");
# you may not use this file except in compliance with the License.
# You may obtain a copy of the License at
#
#     https://www.apache.org/licenses/LICENSE-2.0
#
# Unless required by applicable law or agreed to in writing, software
# distributed under the License is distributed on an "AS IS" BASIS,
# WITHOUT WARRANTIES OR CONDITIONS OF ANY KIND, either express or implied.
# See the License for the specific language governing permissions and
# limitations under the License.

import asyncio
import sys

from google.adk.runners import Runner
from google.adk.sessions import InMemorySessionService
from google.genai import types
from app.agent import root_agent

async def run_demo():
    print("🚀 Starting Graceful A2A Session Termination Verification Simulation...")
    
    session_service = InMemorySessionService()
    await session_service.create_session(
        app_name="demo_app", 
        user_id="caller_agent", 
        session_id="session_123"
    )
    
    runner = Runner(
        agent=root_agent, 
        app_name="demo_app", 
        session_service=session_service
    )
    
    print("\n💬 Turn 1: Caller Agent asks a question...")
    print("Request: 'Can you tell me what the capital of France is?'")
    async for event in runner.run_async(
        user_id="caller_agent", session_id="session_123",
        new_message=types.Content(role="user", parts=[types.Part.from_text(text="Can you tell me what the capital of France is?")]),
    ):
        if event.content and event.author == "helpful_assistant":
            print(f"➡️ Assistant Response: {event.content.parts[0].text}")

    print("\n💬 Turn 2: Caller Agent signals they are finished...")
    print("Request: 'No, nothing else today. Thanks!'")
    async for event in runner.run_async(
        user_id="caller_agent", session_id="session_123",
        new_message=types.Content(role="user", parts=[types.Part.from_text(text="No, nothing else today. Thanks!")]),
    ):
        if event.content and event.author == "helpful_assistant":
            print(f"➡️ Assistant Response: {event.content.parts[0].text}")

    print("\n🔍 Checking session state in local memory service...")
    session = await session_service.get_session(app_name="demo_app", user_id="caller_agent", session_id="session_123")
    print(f"Session State Dictionary: {session.state}")

    print("\n💬 Turn 3: Caller Agent attempts to send another late message post-termination...")
    print("Request: 'Wait, actually, what about Germany?'")
    async for event in runner.run_async(
        user_id="caller_agent", session_id="session_123",
        new_message=types.Content(role="user", parts=[types.Part.from_text(text="Wait, actually, what about Germany?")]),
    ):
        if event.content and event.author == "helpful_assistant":
            print(f"➡️ Assistant Response: {event.content.parts[0].text}")

    print("\n🎉 Simulation successfully completed!")

if __name__ == "__main__":
    asyncio.run(run_demo())
