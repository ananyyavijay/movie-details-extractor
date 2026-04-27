from dotenv import load_dotenv
from langchain_core.prompts import ChatPromptTemplate
from pydantic import BaseModel
from typing import List, Optional
from langchain_core.output_parsers import PydanticOutputParser

load_dotenv()

from langchain.chat_models import init_chat_model

model = init_chat_model("groq:llama-3.1-8b-instant")

class Movie(BaseModel): 
    title : str
    release_year : int
    genre : List[str]
    director : Optional[str]
    cast : List[str]
    rating : Optional[float]
    summary : str

parser = PydanticOutputParser(pydantic_object=Movie) #parser checks if the output is correct or not


prompt = ChatPromptTemplate.from_messages([
    ("system", 
     """You are an information extraction system.

Extract movie details from the given paragraph.

IMPORTANT:
- Follow the format instructions STRICTLY.
- Return ONLY valid JSON.
- Do NOT add explanations or extra text.
- If a field is missing, return null.

{format_instructions}
"""),
    
    ("human", "{parragraph}")
])

# prompt = ChatPromptTemplate.from_messages([# 🔹 SYSTEM ROLE
#     ("system", 
#      """You are an intelligent information extraction assistant.

# Your job is to extract the most useful and relevant information from any given text.

# Rules:
# - Only extract information that is explicitly present.
# - Do NOT assume or hallucinate.
# - Keep output clear, structured, and concise.
# - Use headings and bullet points.
# - If something is missing, skip it instead of guessing.
# """),

#     # 🔹 FEW-SHOT EXAMPLE (AI + HUMAN) → optional but powerful
#     ("human", 
#      """Input Text:
# The movie Inception, directed by Christopher Nolan, was released in 2010 and stars Leonardo DiCaprio. It is a sci-fi thriller about dreams within dreams.
# """),

#     ("ai", 
#      """Title: Inception

# Summary:
# A sci-fi thriller about navigating dreams within dreams.

# Key Information:
# - Director: Christopher Nolan
# - Release Year: 2010
# - Genre: Sci-fi, Thriller

# Important Entities:
# - Christopher Nolan
# - Leonardo DiCaprio

# Keywords:
# - dreams, subconscious, thriller

# Category:
# Movie

# Sentiment:
# Positive
# """),

#     # 🔹 ACTUAL USER INPUT
#     ("human", 
#      """Input Text:
# {parragraph}
# """)])


para = input("Give your Parragraph: ")

final_prompt = prompt.invoke(
    {"parragraph" : para,
     "format_instructions" : parser.get_format_instructions()
     }
)

response = model.invoke(final_prompt)
print(response.content)