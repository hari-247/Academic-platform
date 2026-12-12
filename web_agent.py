import yaml
import asyncio
from strands.agent import Agent # Import from .agent as per SDK structure [cite: 93]
from strands.models.ollama import OllamaModel
from exa_mcp import ExaMCP

def load_prompts():
    """Load the agent prompts from YAML."""
    with open("prompts.yaml", "r") as f:
        return yaml.safe_load(f)

def load_subject_details():
    """Load course module details from text file."""
    with open("subject_details.txt", "r") as f:
        return f.read()

async def agent_logic(*, prompts, subject_details, feedback: str):
    """Internal async logic that handles the tool life-cycle."""
    # 2. Initialize Ollama Model [cite: 52, 53]
    # host and model_id are required parameters [cite: 53]
    model = OllamaModel(
        host="http://localhost:11434",
        model_id="llama3.2:3b"
    )

    # 3. Initialize Exa MCP Client [cite: 42, 75]
    exa_mcp_wrapper = ExaMCP()
    exa_client = exa_mcp_wrapper.create_exa_mcp_client()

    try:
        # 4. Initialize the MCP connection to retrieve live tools
        # We manually enter the context as per the BaseSpecialistAgent pattern
        exa_client.__enter__()
        exa_tools = exa_client.list_tools_sync()

        # 5. Initialize the Agent [cite: 95]
        # Using 'system_prompt' and 'tools' for configuration [cite: 95]
        agent = Agent(
            name="EducationalAdvisor",
            model=model,
            tools=exa_tools, 
            system_prompt=prompts["system_prompt"]
        )

        print("--- Strands Educational Agent ---")
        
        # 6. Prepare the analysis prompt with context [cite: 96]
        full_prompt = prompts["analysis_prompt"].replace(
            "{{student_feedback}}", feedback
        ).replace(
            "{{subject_details}}", subject_details
        )

        print("\nAnalyzing gaps and searching for YouTube resources via Exa...\n")
        
        # 7. Execute the agent loop
        # The agent(prompt) call in recent Strands versions can be sync or async depending on the model/tools.
        response = agent(full_prompt)
        if asyncio.iscoroutine(response):
            response = await response
        
        print("\n--- Recommendation for Student ---")
        
        # Extract content safely. We want the string representation for the UI.
        if hasattr(response, 'content'):
            result_text = str(response.content)
        else:
            result_text = str(response)
            
        print(result_text)
        return result_text
            
    except Exception as e:
        error_msg = f"Execution Error: {e}"
        print(f"\n{error_msg}")
        return error_msg
    finally:
        # 8. Cleanup tool connections 
        # This prevents the "Cannot close a running event loop" error
        if 'exa_client' in locals():
            exa_client.__exit__(None, None, None)
        if 'agent' in locals() and hasattr(agent, 'tool_registry'):
            agent.tool_registry.cleanup()

def main():
    """The synchronous entry point."""
    try:
        # Collect user input before starting the event loop.
        # Blocking `input()` inside an `async` function can starve the loop and
        # break long-lived tool transports (like MCP).
        prompts = load_prompts()
        subject_details = load_subject_details()

        print("--- Strands Educational Agent ---")
        feedback = input("Enter student feedback: ")

        # This is how you run an async function in a sync environment
        asyncio.run(agent_logic(prompts=prompts, subject_details=subject_details, feedback=feedback))
    except KeyboardInterrupt:
        print("\nOperation cancelled by user.")

if __name__ == "__main__":
    main()