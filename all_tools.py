# all_tools.py
from Tools_search import search
from anothers_tools import python_repl_tool, wikipedia_tool

base_tools = [
    python_repl_tool,     
    wikipedia_tool,
    search      
]

from Tools_rag import create_rag_tool
 