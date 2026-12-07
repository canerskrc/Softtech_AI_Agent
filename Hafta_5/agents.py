""" Decision & Orchestration Katmani

Hangi Islem Yapilmali ?  """

from langchain.agents import create_agent
from langchain_core.tools import tool
from langchain_ollama import ChatOllama
from langgraph.checkpoint.memory import InMemorySaver

from tools import corporate_knowledge, service_status

# Models

agent_model = ChatOllama(
    model='qwen3:4B',
    temperature=0,
    reasoning=False
)

technical_model = ChatOllama(
    model='gemma3:4B',
    temperature=0,
    reasoning=False,
    num_predict=512
)

#Agent Ozellestirme

knowledge_agent = create_agent(
    model=agent_model,
    tools=[corporate_knowledge],
    system_prompt = (
        'Sen Softtech kurumsal bilgi uzmanısın.'
        'Her kurumsal soru için corporate_knowledge aracını kullan'
        'Araçtan gelen bilgiyi değiştirme'
        'Bilgi uydurma. Türkçe cevapla'
    )
)

technical_agent = create_agent(
    model=technical_model,
    tools=[],
    system_prompt = (
        'Sen bir yazılım muhendisliği uzmanısın'
        'Sorulan kavrami yazilim muhendisligi baglaminda acikla'
        'Türkçe, anlaşılır ve doğrudan cevap ver.'
    )
)

operations_agent = create_agent(
    model=agent_model,
    tools=[service_status],
    system_prompt = (
        'Sen servis operasyonları uzmanısın'
        'Servis durumunu öğrenmek için service_status aracını kullan'
        'Sonucun simulasyon olduğunu belirt. Türkçe cevapla'
    )
)

#Agents as Tools

def invoke_agent(agent,question):
    result = agent.invoke(
        {'messages':[('user',question)]},
        config={'recursion_limit':8}
    )
    return result['messages'][-1].content

@tool
def ask_knowledge_agent(question:str)->str:
    """Softtech'e ozgu kurumsal bilgi sorularini uzman agent'a iletir"""

    return invoke_agent(knowledge_agent,question)

@tool
def ask_technical_agent(question:str)->str:
    """Yazilim, algoritma, mimari ve tasarim deseni sorularini uzman Agent'a iletir."""
    return invoke_agent(technical_agent,question)

@tool
def ask_operations_agent(question:str)->str:
    """Servis durumu ve operasyon sorularını uzman Agent'a iletir."""
    return invoke_agent(operations_agent,question)


#SUPERVISOR AGENT

supervisor = create_agent(
    model=agent_model,
    tools=[
        ask_knowledge_agent,
        ask_technical_agent,
        ask_operations_agent
    ],
    system_prompt = (
        "Sen bir Supervisor Agent'sın"
        "Kullanici sorularini ilgili uzmanlara yonlendir."
        "Kurumsal bilgiler icin knowledge agent," 
        "genel yazilim sorulari icin technical agent,"
        "servis durumlari icin operations agent kullan"
        "Birden fazla konu varsa ilgili uzmanlari cagir"
        "Uzmanlara eksiksiz ve acik sorular gonder"
        "Uzmanlarin cevaplarini birlestir"
        "Bilgi uydurma. Turkce cevapla"
        "Yalnizca nihai Turkce cevabi ver"
        "Düşünme sürecini yazma"
        "Tool mesajları uzmanların cevaplarıdır, kullanıcı mesajı değildir."
    ),
    checkpointer = InMemorySaver()
)

# INDEPENDENT TEST

if __name__ == "__main__":

    print(invoke_agent(technical_agent,'Yazılım mimarisinde Circuit Breaker nedir?'

    ))
