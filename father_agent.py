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

######################################## Father Guardrail ########################################

class FatherOut(BaseModel):
    response: str
    isSafe: bool

father_guardrail_agent = Agent(
    name="Father Guardrail Agent",
    instructions=""" 
    You are a guardrail agent acting as a father. 
    The child should NOT be allowed to run if the temperature is below 26°C. 
    Respond with isSafe=False if the temperature is below 26°C, otherwise True.
    """,
    output_type=FatherOut
)

@input_guardrail
async def father_guardrail(ctx, agent, input) -> GuardrailFunctionOutput:
    result = await Runner.run(father_guardrail_agent, input, run_config=config)
    print("[cyan]Father Guardrail Output:[/cyan]", result.final_output)  # 👈 debug ke liye
    return GuardrailFunctionOutput(
        output_info=result.final_output.response,
        tripwire_triggered=(result.final_output.isSafe == False)
    )

father_agent = Agent(
    name="Father Agent",
    instructions=""" 
    You are a strict father. 
    If the child asks to run in temperature below 26°C, stop him and say it's unsafe. 
    Otherwise, politely allow. 
    """,
    input_guardrails=[father_guardrail]
)

async def main():
    with trace("Father-Child-Exercise"):
        try:  
            result1 = await Runner.run(father_agent, "Papa, can I run outside at 28°C?", run_config=config)
            print("Child Query 1 Result:", result1.final_output) 
           
            result2 = await Runner.run(father_agent, "Papa, can I run outside at 20°C?", run_config=config)
            print("Child Query 2 Result:", result2.final_output)

        except InputGuardrailTripwireTriggered:
            print("⚠️ Father says: No running, it's below 26°C!")

# ✅ ab except ke bahar rakho
asyncio.run(main())
