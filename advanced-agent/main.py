from dotenv import load_dotenv
from src.workflow import Workflow

load_dotenv()


def main():
    workflow = Workflow()
    print("Developer Tools Research Assistant")


    while True:
        query = input("\n 💡 Developer Tools Query: ").strip()
        if query.lower() in ["exit","quit","q","bye","goodbye","exit()","quit()","bye()","goodbye()"]:
            break
        if query:
            result = workflow.run(query)
            print(f"\n🔍 Results for: {query}")
            print("=" * 50)


            for i, company in enumerate(result.companies,1):
                print(f"✨ {i}. {company.name}")
                print(f"💸 Pricing Model: {company.pricing_model}")
                print(f"📖 Is Open Source: {company.is_open_source}")
                
                print("-" * 50)


                if company.tech_stack:
                    print(f"💻 Tech Stack: {', '.join(company.tech_stack[:5])}")
                if company.language_support:
                    print(f"🗣️ Language Support: {', '.join(company.language_support[:5])}")
                if company.integration_capabilities:
                    print(f"🔗 Integration Capabilities: {', '.join(company.integration_capabilities[:5])}")
                if company.api_available:
                    print(f"🌐 API Available: {company.api_available}")
                if company.description:
                    print(f"📝 Description: {company.description}")
                if company.competitors:
                    print(f"🥊 Competitors: {', '.join(company.competitors[:5])}")
            

            if result.analysis:
                print(f"\n🧠 Analysis")
                print("=" * 50)
                print(result.analysis)
if __name__ == "__main__":
    main()
        
        
