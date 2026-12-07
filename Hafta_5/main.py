from time import perf_counter
from uuid import uuid4
from Hafta_5.agents import supervisor


def main():

    config={
        'configurable':{
            'thread_id':str(uuid4())
        },
        'recursion_limit':12
    }
    print('Softtech Multi Agent System')

    while True:
        question = input('\nUser: ').strip()
        if question.lower()=='exit':
            break

        if not question:
            continue

        started = perf_counter()

        try:
            for event in supervisor.stream(
                    {'messages':[("user",question)]},
                    config= config,
                    stream_mode='updates'
            ):
                for node, update in event.items():
                    for message in update.get('messages',[]):
                        for call in getattr(
                            message, 'tool_calls',[]
                        ):
                            print(f"\nDELEGATION:{call['name']}")

                        if message.type == 'tool':
                            print(
                                f"COMPLETED: {message.name}"
                            )
                        elif(
                            message.type =='ai'
                            and not message.tool_calls
                        ):
                            print(
                                f"\nAsssistant: {message.content}"
                            )
        except Exception as error:
            print(f"ERROR: {error}")


if __name__ == "__main__":
    main()

"""Sofftech'in Silikon Vadisi istiraki hangisidir? Beklenen Agent : Knowledge agent
Circuit Breaker nedir ? Beklenen agent : Technical agent
Softtech'in 2026 kari nedir ? Beklenen Agent : Knowledge Agent - Abstention

"""

"""
Softtech Multi-Agent System
User: ashjfgkdjshfksajg
DELEGATION : ask_....._agent
COMPLETED : ask_...._agent
Assistant : soruya gore uretilen cevap.
Latency: 4.28 seconds 
"""


