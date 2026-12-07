""" Bu dosya Multi-Agent mimarimizin Yetenek Katmani olarak gorev yapiyor.

Agent'in karar verme mekanizmasi ile gerceklestirebilecegi islemleri birbirinden ayiriyoruz.

LRU = Least Recently Used"""

from functools import lru_cache
from langchain_core.tools import tool
from rag import SofttechRAG

@lru_cache(maxsize=1)
def get_rag():
    return SofttechRAG()

@tool
def corporate_knowledge(question:str)->str:
    """Softtech hakkkindaki kurumsal bilgileri dokumanlardan sorgular."""

    return get_rag().ask(question)

@tool
def service_status(service:str)->dict:
    """Simule edilmis servis durumunu getirir.
    Servisler : mobile,payment, authentication, api."""
    services={
        'mobile':"OPERATIONAL",
        'payment':"DEGRADDED",
        'authentication':"OPERATIONAL",
        'api':"MAINTENANCE",
    }

    service = service.strip().lower()

    return {
        'service':service,
        'status':services.get(service, 'UNKNOWN'),
        'simulation':True
    }

if __name__ == "__main__":
    print(service_status.invoke({
        'service':'payment'
    }))
    print(corporate_knowledge.invoke({
        'question':"Softtech'in Silikon Vadisi istiraki hangisidir?"
    }))

