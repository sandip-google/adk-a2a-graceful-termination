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

from google.adk.tools import ToolContext

async def terminate_session(
    reason: str,
    tool_context: ToolContext
) -> dict:
    """Marks the current conversation session as successfully completed and terminated.

    Args:
        reason: The reason for closing the session (e.g. 'User query resolved').
    """
    # Save the status and reason in session state
    tool_context.state['session_status'] = 'terminated'
    tool_context.state['termination_reason'] = reason

    # Set end_invocation to True to wrap up the current execution run
    tool_context._invocation_context.end_invocation = True

    return {
        "status": "success",
        "message": f"Session successfully marked as terminated. Reason: {reason}."
    }
