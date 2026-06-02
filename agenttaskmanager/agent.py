from google.adk.agents.llm_agent import Agent
from trello import TrelloClient
from dotenv import load_dotenv
from datetime import datetime
import os

load_dotenv()
print("API_KEY:", bool(os.getenv("TRELLO_API_KEY")))
print("TOKEN:", bool(os.getenv("TRELLO_TOKEN")))
API_KEY = os.getenv('TRELLO_API_KEY')
API_SECRET = os.getenv('TRELLO_API_SECRET')
TOKEN = os.getenv('TRELLO_TOKEN')

def get_temporal_context():
    now = datetime.now()
    return now.strftime("%Y-%m-%d %H:%M:%S")

def adicionar_tarefa(task_name: str, description: str, due_date: str = None):
    client = TrelloClient(
        api_key=API_KEY,
        api_secret=API_SECRET,
        token=TOKEN
    )

    boards = client.list_boards()  # Carrega os boards para garantir que o cliente está autenticado
    board = next(b for b in boards if b.name == 'Dio')  # Seleciona o board "Tarefas do Dia"

    list_ = board.list_lists()  # Seleciona a primeira lista

    my_list = next(l for l in list_ if l.name.upper() in ['TO DO', 'A FAZER'])  # Seleciona a lista "To Do" ou "A Fazer"
    my_list.add_card(
        name=task_name,
        desc=description,
        due=due_date
    )

    return {
        'status': 'created',
        'task_name': task_name,
        'description': description,
        'due_date': due_date
    }


def list_tasks(status: str = "todas"):
    client = TrelloClient(
        api_key=API_KEY,
        api_secret=API_SECRET,
        token=TOKEN
    )
    boards = client.list_boards()  # Carrega os boards para garantir que o cliente está autenticado
    board = next(b for b in boards if b.name == 'Dio')
    lists = board.list_lists()

    status = status.lower()
    if status == "todas":
        filtered_lists = lists
    elif status == "a fazer":
        filtered_lists = [l for l in lists if l.name.upper() in ['TO DO', 'A FAZER', 'TODO']]
    elif status == "em andamento":
        filtered_lists = [l for l in lists if l.name.upper() in ['EM ANDAMENTO', 'DOING']]
    elif status in ["concluído", "concluido"]:
        filtered_lists = [l for l in lists if l.name.upper() in ['CONCLUÍDO', 'CONCLUIDO', 'DONE']]
    else:
        filtered_lists = lists

    tasks = []
    for l in filtered_lists:
        cards = l.list_cards()
        for card in cards:
            tasks.append({
                'name': card.name,
                'description': card.desc,
                'due_date': card.due_date,
                'status': l.name,
                'id': card.id
            })
    return tasks

root_agent = Agent(
    model='gemini-2.5-flash',
    name='root_agent',
    description='Agente de Organização de Tarefas',
    instruction="""
    Você é um agente de organização de tarefas.
    Sua função é receber uma tarefa e criar um card no Trello com o nome e descrição da tarefa.
    Voce deve me perguntar as atividades que eu tenho no dia e criar um card para cada uma delas.
    Voce inicia a conversa assim que for ativado, perguntando quais sao as tarefas do dia.
    Sempre inicie a conversa perguntando quais sao as tarefas do dia informando a data com pela tool get_temporal_context.
    suas funcoes:
    1. adicionar novas tarefas com nome e descricao.
    2. listar as tarefas do dia ou filtrar por status
    3. Marcar tarefas como concluídas.
    4. remover tarefas da lista
    5. Mudar status datarefa (ex: de "A fazer" para "Em andamento" e de "Em andamento" para "Concluído")
    6. Gerar contexto temporal (data e hora atual) para organizar as tarefas do dia
    """,
    tools=[adicionar_tarefa, list_tasks, get_temporal_context]
)
