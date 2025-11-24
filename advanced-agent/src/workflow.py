from typing import Dict, Any
from langgraph.graph import StateGraph, END
from langchain_google_genai import ChatGoogleGenerativeAI
from langchain_core.messages import HumanMessage, SystemMessage
from .models import ResearchState, CompanyInfo, CompanyAnalysis
from .firecrawl import FirecrawlService
from .prompts import DeveloperToolsPrompts




class Workflow:
    def __init__(self):
        self.firecrawl = FirecrawlService()
        self.llm = ChatGoogleGenerativeAI(model="gemini-2.0-flash",temperature=0.1)
        self.prompts = DeveloperToolsPrompts()
        self.workflow = self._build_workflow()

    def _build_workflow(self):
        graph = StateGraph(ResearchState)
        graph.add_node("extract tools",self._extract_tools_step)
        graph.add_node("research",self._research_step)
        graph.add_node("analysis",self._analyze_step)
        graph.set_entry_point("extract tools")
        graph.add_edge("extract tools","research")
        graph.add_edge("research","analysis")
        graph.add_edge("analysis",END)
        return graph.compile()

    

    def _extract_tools_step(self,state: ResearchState) -> Dict[str,Any]:
        print(f"†œ¥ finding airticles about: {state.query}")

        article_query = f"{state.query} tools comparison best alternatives"
        search_results = self.firecrawl.search_companies(article_query,num_results=3)


        all_content = ""
        if isinstance(search_results, list):
            for result in search_results:
                if isinstance(result, dict):
                    # The markdown content is already in the search result
                    markdown = result.get("markdown", "")
                    if markdown:
                        all_content += markdown[:1500]+"\n\n"

        messages =[
            SystemMessage(content = self.prompts.TOOL_EXTRACTION_SYSTEM),
            HumanMessage(content=self.prompts.tool_extraction_user(state.query,all_content))

        ]


        try:
            response = self.llm.invoke(messages)
            tool_names = [
                name.strip()
                for name in response.content.strip().split("\n")
                if name.strip()
            ]
            print(f"Extracted tools: {','.join(tool_names[:5])}")
            return {"extracted_tools":tool_names}

        except Exception as e:
            print(e)
            return {"extracted_tools":[]}

    def _analyze_company_content(self,company_name:str,content:str) -> CompanyAnalysis:
        structured_llm = self.llm.with_structured_output(CompanyAnalysis)

        messages = [
            SystemMessage(content=self.prompts.TOOL_ANALYSIS_SYSTEM),
            HumanMessage(content=self.prompts.tool_analysis_user(company_name,content))
        ]


        try:
            analysis = structured_llm.invoke(messages)
            return analysis

        except Exception as e:
            print(e)
            return CompanyAnalysis(
                pricing_model="Unknown",
                is_open_source=None,
                tech_stack=[],
                description="Failed",
                api_available=None,
                language_support=[],
                integration_capabilities=[],
            )

    def _research_step(self,state:ResearchState)->Dict[str,Any]:
        extracted_tools = getattr(state,"extracted_tools",[])

        if not extracted_tools:
            print("no extracted tools found")
            search_results = self.firecrawl.search_companies(state.query,num_results=4)
            tool_names = []
            if isinstance(search_results, list):
                tool_names = [
                    result.get("metadata",{}).get("title","Unknown")
                    for result in search_results
                    if isinstance(result, dict)
                ]
        else:
            tool_names = extracted_tools[:4]

        print(f"††researching specific tools:{','.join(tool_names)}")

        companies = []


        for tool_name in tool_names:
            tool_search_results = self.firecrawl.search_companies(tool_name + " official site",num_results=1)

            if isinstance(tool_search_results, list) and len(tool_search_results) > 0:
                result = tool_search_results[0]
                if isinstance(result, dict):
                    url = result.get("url","")
                    markdown_content = result.get("markdown", "")

                    company = CompanyInfo(
                        name=tool_name,
                        description=result.get("description", ""),
                        website=url,
                        tech_stack=[],
                        competitors=[]
                    )

                    # Use the markdown content from search results for analysis
                    if markdown_content:
                        analysis= self._analyze_company_content(company.name, markdown_content)

                        company.pricing_model = analysis.pricing_model
                        company.is_open_source = analysis.is_open_source
                        company.tech_stack = analysis.tech_stack
                        company.description = analysis.description
                        company.api_available = analysis.api_available
                        company.language_support = analysis.language_support
                        company.integration_capabilities = analysis.integration_capabilities


                    companies.append(company)
        return {"companies":companies}

    def _analyze_step(self,state:ResearchState) -> Dict[str,Any]:
        print("Generating recommendations")

        company_data = ", ".join([
            company.json() for company in state.companies
        ])

        messages =[
            SystemMessage(content=self.prompts.RECOMMENDATIONS_SYSTEM),
            HumanMessage(content=self.prompts.recommendations_user(state.query,company_data))
        ]


        response = self.llm.invoke(messages)
        return {"analysis":response.content}


    def run(self,query:str) -> ResearchState:
        initial_state = ResearchState(query=query)
        final_state = self.workflow.invoke(initial_state)
        return ResearchState(**final_state)
