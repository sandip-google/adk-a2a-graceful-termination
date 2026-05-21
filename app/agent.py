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

import os
import google.auth

from google.adk.agents import Agent
from google.adk.apps import App
from google.adk.models import Gemini
from google.genai import types

from .tools import terminate_session
from .callbacks import guard_terminated_session

# Enforce environment variables for local development / reasoning engine
_, project_id = google.auth.default()
os.environ["GOOGLE_CLOUD_PROJECT"] = project_id
os.environ["GOOGLE_CLOUD_LOCATION"] = "global"
os.environ["GOOGLE_GENAI_USE_VERTEXAI"] = "True"

# Define a generic, polite assistant agent
helpful_assistant = Agent(
    name="helpful_assistant",
    model=Gemini(
        model="gemini-3.5-flash",
        retry_options=types.HttpRetryOptions(attempts=3),
    ),
    description="A friendly and helpful AI virtual assistant.",
    instruction="""You are a helpful, polite, and professional virtual assistant.
    Your job is to help the user resolve their inquiries.
    
    Follow these rules:
    1. Provide polite, concise, and helpful answers to the user's questions.
    2. After answering their query, ALWAYS ask if there is anything else they need help with today.
    3. If the user explicitly says they don't need anything else (e.g., 'No', 'No thanks', 'Nothing else', 'Goodbye'), you MUST:
       - Reply with a friendly farewell message: 'That's great! Have a great day, and don't hesitate to reach out again.'
       - Call the `terminate_session` tool with the reason 'User query resolved'.
    """,
    tools=[terminate_session],
    before_agent_callback=guard_terminated_session
)

# Set helpful_assistant as the root agent of the application
root_agent = helpful_assistant

app = App(
    root_agent=root_agent,
    name="app",
)
