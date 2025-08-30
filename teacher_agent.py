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
import logging
from dotenv import load_dotenv
load_dotenv()

# ----------------- Output Models -----------------
class StudentOut(BaseModel):
    reply: str
    isReschedule: bool

class FinalOut(BaseModel):
    message: str

# ----------------- Guardrail Agent -----------------
guardrail_agent = Agent(
    name="Class Guardrail Agent",
    instructions="""
    You are a guardrail. If student is asking to change class timings, 
    set isReschedule=True, otherwise False.
    """,
    output_type=StudentOut
)

@input_guardrail
async def class_guardrail(ctx, agent, input) -> GuardrailFunctionOutput:
    result = await Runner.run(guardrail_agent, input, run_config=config)
    logging.info(f"[Guardrail Output] {result.final_output}")
    return GuardrailFunctionOutput(
        output_info=result.final_output.reply,
        tripwire_triggered=result.final_output.isReschedule
    )

# ----------------- Main Student Agent -----------------
student_agent = Agent(
    name="Student Agent",
    instructions="You are a student helper agent. Respond politely to the student.",
    input_guardrails=[class_guardrail],
    output_type=FinalOut   # 👈 so logs sidebar capture kare
)

# ----------------- Main Execution -----------------
async def main():
    with trace("Exercise-1-Trace"):
        try:
            result = await Runner.run(
                student_agent,
                "I want to change my class timings 😭😭",
                run_config=config
            )
            print("[Final Student Agent Output]", result.final_output)

        except InputGuardrailTripwireTriggered:
            logging.warning("⚠️ Guardrail Triggered: Student tried to reschedule!")
            print("⚠️ Guardrail Triggered: Student tried to reschedule!")

asyncio.run(main())
