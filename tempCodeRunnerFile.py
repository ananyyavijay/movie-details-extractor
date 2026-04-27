from dotenv import load_dotenv

load_dotenv()

from langchain.chat_models import init_chat_model

model = init_chat_model("groq:llama-3.1-8b-instant")

response = model.invoke("Directed by Karan Johar, this 2001 blockbuster is a lavish family drama featuring an ensemble cast including Shah Rukh Khan, Kajol, Amitabh Bachchan, Jaya Bachchan, Hrithik Roshan, and Kareena Kapoor. The story revolves around a wealthy family torn apart when the adopted son marries a woman from a lower social class, leading to emotional conflict with his father. The film explores themes of love, family values, ego, and reconciliation. Known for its grand sets, memorable dialogues, and iconic songs like “Suraj Hua Maddham” and “Bole Chudiyan,” it became one of the highest-grossing films of its time and remains a cultural phenomenon, especially among Indian audiences worldwide. extract the summary and information of the movie")

print(response.content)