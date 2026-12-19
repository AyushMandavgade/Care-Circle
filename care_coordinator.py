
import os
from dotenv import load_dotenv

load_dotenv()

def build_care_summary(context):
    key = os.getenv("GEMINI_API_KEY") or os.getenv("GOOGLE_API_KEY")

    if not key:
        return "Gemini key not configured. Add GEMINI_API_KEY to .env. Suggested workflow: review open alerts, confirm incomplete tasks, and check upcoming appointments."

    try:
        from crewai import Agent, Task, Crew, LLM

        llm = LLM(
            model="gemini/gemini-3.5-flash-lite",
            api_key=key,
            temperature=0.2
        )

        agent = Agent(
            role="Care Coordination Assistant",
            goal="Summarize care coordination into practical, non-diagnostic next steps.",
            backstory="You help guardians coordinate check-ins, tasks and appointments.",
            llm=llm,
            verbose=False,
            allow_delegation=False
        )

        task = Task(
            description="Summarize this context. Do not diagnose or prescribe. Prioritize open alerts and coordination actions.\n" + str(context),
            expected_output="Concise priority summary and coordination actions.",
            agent=agent
        )

        return str(Crew(agents=[agent], tasks=[task], verbose=False).kickoff())

    except Exception as e:
        return f"CrewAI error: {type(e).__name__}: {e}"


def olostep_research(question):
    if not os.getenv("OLOSTEP_API_KEY"):
        return "Olostep not enabled. Add OLOSTEP_API_KEY to .env when ready."

    try:
        from crewai import Agent, Task, Crew, LLM
        from crewai_olostep import olostep_answer_tool

        key = os.getenv("GEMINI_API_KEY") or os.getenv("GOOGLE_API_KEY")

        if not key:
            return "Add GEMINI_API_KEY to enable CrewAI research."

        llm = LLM(
            model="gemini/gemini-3.5-flash-lite",
            api_key=key,
            temperature=0.2
        )

        agent = Agent(
            role="Care Resource Researcher",
            goal="Research general care coordination resources.",
            backstory="Researcher of non-emergency care resources.",
            tools=[olostep_answer_tool],
            llm=llm,
            verbose=False
        )

        task = Task(
            description=question,
            expected_output="Short researched summary with source links.",
            agent=agent
        )

        return str(Crew(agents=[agent], tasks=[task], verbose=False).kickoff())

    except Exception as e:
        return f"Olostep integration error: {type(e).__name__}: {e}"
