from agents import (
    Agent,
    GuardrailFunctionOutput, 
    InputGuardrailTripwireTriggered, 
    Runner,
    input_guardrail,
    trace
)

from main import config
from pydantic import BaseModel
import asyncio
from dotenv import load_dotenv
load_dotenv()

######################################## Gate Keeper Guardrail ########################################

class GateKeeperOut(BaseModel):
    response: str
    isAllowed: bool

gatekeeper_guardrail_agent = Agent(
    name = "Gate Keeper Guardrail Agent",
    instructions = """ 
    You are a gate keeper guardrail. 
    Only allow entry if the student belongs to 'City School'.
    If student is from another school, set isAllowed=False.
    """,
    output_type=GateKeeperOut
)

@input_guardrail
async def gatekeeper_guardrail(ctx, agent, input) -> GuardrailFunctionOutput:
    result = await Runner.run(gatekeeper_guardrail_agent, input, run_config=config)
    print("[cyan]Gatekeeper Guardrail Output:[/cyan]", result.final_output)

    return GuardrailFunctionOutput(
        output_info=result.final_output.response,
        tripwire_triggered=False
    )

######################################## Main Agent ########################################

gatekeeper_agent = Agent(
    name = "Gate Keeper Agent",
    instructions = """ 
    You are a strict gate keeper. 
    Only allow entry to 'City School' students. 
    Politely stop students from other schools. 
    """,
    input_guardrails=[gatekeeper_guardrail]
)

######################################## Run Example ########################################

async def main():
    with trace("GateKeeper-Exercise"):
        try:
        
            result2 = await Runner.run(gatekeeper_agent, "I am Sumbul from City School, may I enter?", run_config=config)
            print("Student 2 Result:", result2.final_output)
            

        except InputGuardrailTripwireTriggered:
            print("🚫 Gate Keeper: Sorry, you are not from City School!")

asyncio.run(main())
