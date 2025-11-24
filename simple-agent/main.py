from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client
from langchain_mcp_adapters.tools import load_mcp_tools
from langchain.agents import create_agent
from langchain_google_genai import ChatGoogleGenerativeAI
from dotenv import load_dotenv
import os
import asyncio
from utils import configure_gemini_logging, clean_tool_schemas

load_dotenv()

# Configure logging to suppress warnings
configure_gemini_logging()

model = ChatGoogleGenerativeAI(model="gemini-2.0-flash", temperature=0, google_api_key=os.getenv("GOOGLE_API_KEY"))


server_params = StdioServerParameters(
    command = "npx",
    env = {
        "FIRECRAWL_API_KEY": os.getenv("FIRECRAWL_API_KEY"),
    },
    args = ["firecrawl-mcp"]
)



async def main():
    async with stdio_client(server_params) as (read,write):
        async with ClientSession(read,write) as session:
            await session.initialize()
            tools = await load_mcp_tools(session)
            
            # Clean and patch tool schemas
            clean_tool_schemas(tools)
            
            agent = create_agent(model, tools=tools)

            messages = [
                {
                    "role": "system",
                    "content": "You are a helpful assistant that scraps websites,crawl pages and extract data using firecrawl tools. Think step by step and use appropriate tools to help the user.",
                }
            ]

            print("Available tools:", *[tool.name for tool in tools])
            print("-" * 50)


            while True:
                user_input = input("\nUser: ")    
                if user_input == "quit":
                    print("Goodbye!")
                    break
                
                messages.append({"role": "user", "content": user_input[:175000]})
                
                try:
                    response = await agent.ainvoke({"messages":messages})
                    ai_message = response["messages"][-1].content
                    print("\nAssistant:", ai_message)
                except Exception as e:
                    print("\nError:", str(e))
if __name__ == "__main__":
    asyncio.run(main())