"""Optional Gemini connection. OFF by default: only runs when you call `python cli.py ask ...`.

STATUS: UNTESTED. Needs `pip install google-genai`, a GEMINI_API_KEY environment variable, and
school + parent approval before real grades are sent to any AI service. SDK details change; check Google's docs.
"""
import os
from . import tools

# The model is told to ground answers in tool results and to admit gaps - this limits made-up claims.
SYSTEM = ("You are a study coach. Use ONLY tool results as facts about the student's records. "
          "Label opinions as interpretation. If data is missing, say so. You cannot change grades or submit work.")

def ask(db, question, model="gemini-2.5-flash"):
    from google import genai            # imported here so the rest of the app works without the SDK
    from google.genai import types
    client = genai.Client(api_key=os.environ["GEMINI_API_KEY"])   # key comes from the environment, never from code
    cfg = types.GenerateContentConfig(system_instruction=SYSTEM,
        tools=[types.Tool(function_declarations=tools.DECLARATIONS)])
    contents = [types.Content(role="user", parts=[types.Part(text=question)])]
    for _ in range(5):                  # cap tool rounds so it can never loop forever
        resp = client.models.generate_content(model=model, contents=contents, config=cfg)
        calls = resp.function_calls or []
        if not calls: return resp.text  # no more tool requests -> final answer
        contents.append(resp.candidates[0].content)
        # Run each requested tool locally (through the whitelist) and send results back.
        parts = [types.Part.from_function_response(name=c.name, response={"result": tools.dispatch(db, c.name, dict(c.args or {}))}) for c in calls]
        contents.append(types.Content(role="user", parts=parts))
    return "Stopped: too many tool rounds."
