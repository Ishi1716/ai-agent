
import os
import json

from dotenv import load_dotenv
from google import genai

from tools import calculator, get_current_time


# =============================
# NOVA CONFIGURATION
# =============================

load_dotenv()

API_KEY = os.getenv("GEMINI_API_KEY")

if not API_KEY:
    raise ValueError(
        "GEMINI_API_KEY not found. Check your .env file."
    )

client = genai.Client(
    api_key=API_KEY,
    http_options={"timeout": 15000}
)

MODEL = "gemini-3.5-flash-lite"
MAX_TOOL_ROUNDS = 3


# =============================
# TOOL DEFINITIONS
# =============================

calculator_tool = {
    "type": "function",
    "name": "calculator",
    "description": "Calculate a mathematical expression.",
    "parameters": {
        "type": "object",
        "properties": {
            "expression": {
                "type": "string",
                "description": "The mathematical expression."
            }
        },
        "required": ["expression"]
    }
}

time_tool = {
    "type": "function",
    "name": "get_current_time",
    "description": "Get the current local time.",
    "parameters": {
        "type": "object",
        "properties": {}
    }
}

TOOLS = [calculator_tool, time_tool]


# =============================
# TOOL EXECUTION
# =============================

def execute_tool(name, arguments):
    try:
        if name == "calculator":
            return calculator(**arguments)

        if name == "get_current_time":
            return get_current_time()

        return f"Unknown tool: {name}"

    except Exception as error:
        return f"Tool execution failed: {error}"


# =============================
# NOVA AGENT
# =============================

def run_agent(user_input):
    try:
        print("NOVA: Sending request to Gemini...", flush=True)

        interaction = client.interactions.create(
            model=MODEL,
            input=user_input,
            tools=TOOLS
        )

        print("NOVA: Gemini responded.", flush=True)

        for round_number in range(MAX_TOOL_ROUNDS):

            function_calls = [
                step for step in interaction.steps
                if step.type == "function_call"
            ]

            if not function_calls:
                return interaction.output_text or (
                    "Gemini returned no text response."
                )

            function_results = []

            for step in function_calls:
                print(
                    f"NOVA: Executing {step.name} "
                    f"(round {round_number + 1})...",
                    flush=True
                )

                result = execute_tool(
                    step.name,
                    step.arguments
                )

                print(
                    f"NOVA: Tool result: {result}",
                    flush=True
                )

                function_results.append({
                    "type": "function_result",
                    "name": step.name,
                    "call_id": step.id,
                    "result": [
                        {
                            "type": "text",
                            "text": json.dumps(str(result))
                        }
                    ]
                })

            print(
                "NOVA: Sending tool results to Gemini...",
                flush=True
            )

            interaction = client.interactions.create(
                model=MODEL,
                previous_interaction_id=interaction.id,
                input=function_results
            )

        return (
            "NOVA reached its tool-execution limit. "
            "Please try a simpler request."
        )

    except Exception as error:
        return (
            f"NOVA encountered an error: "
            f"{type(error).__name__}: {error}"
        )


# =============================
# RUN NOVA
# =============================

if __name__ == "__main__":

    print("\nNOVA — Autonomous Intelligence Workspace")
    print("Type 'exit' to stop.\n")

    while True:
        user_input = input("You: ").strip()

        if user_input.lower() == "exit":
            print("NOVA: Goodbye!")
            break

        if not user_input:
            continue

        response = run_agent(user_input)
        print(f"\nNOVA: {response}\n")
