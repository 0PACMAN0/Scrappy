import logging
from pydantic import create_model

def configure_gemini_logging():
    """Suppress warnings from Google Gemini libraries."""
    logging.getLogger("langchain_google_genai").setLevel(logging.ERROR)
    logging.getLogger("google.generativeai").setLevel(logging.ERROR)

def clean_schema(schema):
    """Recursively remove fields not supported by Gemini from the schema."""
    if isinstance(schema, dict):
        if "$schema" in schema:
            del schema["$schema"]
        if "additionalProperties" in schema:
            del schema["additionalProperties"]
        
        # Recursive cleaning
        for key, value in schema.items():
            if isinstance(value, (dict, list)):
                clean_schema(value)
    elif isinstance(schema, list):
        for item in schema:
            clean_schema(item)

def clean_tool_schemas(tools):
    """Apply patches and cleaning to tool schemas."""
    for tool in tools:
        # Patch firecrawl_crawl: remove 'webhook'
        if tool.name == "firecrawl_crawl":
            if isinstance(tool.args_schema, dict):
                if "properties" in tool.args_schema and "webhook" in tool.args_schema["properties"]:
                    del tool.args_schema["properties"]["webhook"]
            else:
                # Pydantic model
                old_schema = tool.args_schema
                fields = {}
                for name, field_info in old_schema.model_fields.items():
                    if name == 'webhook':
                        continue
                    fields[name] = (field_info.annotation, field_info)
                tool.args_schema = create_model(old_schema.__name__, **fields)

        # Patch firecrawl_search: remove 'sources' if present (to avoid validation errors)
        if tool.name == "firecrawl_search":
            if isinstance(tool.args_schema, dict):
                if "properties" in tool.args_schema and "sources" in tool.args_schema["properties"]:
                    del tool.args_schema["properties"]["sources"]
            else:
                 # Pydantic model
                old_schema = tool.args_schema
                fields = {}
                for name, field_info in old_schema.model_fields.items():
                    if name == 'sources':
                        continue
                    fields[name] = (field_info.annotation, field_info)
                tool.args_schema = create_model(old_schema.__name__, **fields)

        # General cleaning
        if isinstance(tool.args_schema, dict):
            clean_schema(tool.args_schema)
        # Note: If it's a Pydantic model, we can't easily clean the generated JSON schema in place 
        # without converting it to a dict first, but LangChain expects a Pydantic model or dict.
        # If it's Pydantic, the conversion happens later. We rely on logging suppression for those warnings.
