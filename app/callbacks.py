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

from google.adk.agents.callback_context import CallbackContext
from google.genai import types

async def guard_terminated_session(callback_context: CallbackContext) -> types.Content | None:
    """Callback that runs before the agent is executed.
    If the session is marked terminated, it intercepts the flow and returns a polite closed notice.
    """
    status = callback_context.state.get('session_status')
    if status == 'terminated':
        reason = callback_context.state.get('termination_reason', 'Resolved')
        
        # Return an explicit content block back to the caller and abort LLM run
        return types.Content(
            role="model",
            parts=[
                types.Part.from_text(
                    text=f"[SESSION TERMINATED] This conversation has reached its natural conclusion.\n"
                         f"Status: Completed ({reason})\n"
                         f"Please start a new session for any new inquiries."
                )
            ]
        )
    return None
