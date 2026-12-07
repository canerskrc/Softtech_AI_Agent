from time import perf_counter
from uuid import uuid4

from agents import supervisor


TESTS = [
    {
        "question": "Softtech'in Silikon Vadisi iştiraki hangisidir?",
        "agents": ["ask_knowledge_agent"],
        "expected": ["Maxitech"]
    },
    {
        "question": "Dependency Injection nedir?",
        "agents": ["ask_technical_agent"],
        "expected": ["bağımlılık"]
    },
    {
        "question": "Payment servisinin durumu nedir?",
        "agents": ["ask_operations_agent"],
        "expected": ["DEGRADED"]
    },
    {
        "question": "Mobile servisinin durumu nedir?",
        "agents": ["ask_operations_agent"],
        "expected": ["çalışıyor"]
    },
    {
        "question": (
            "Softtech'in Silikon Vadisi iştiraki hangisidir "
            "ve payment servisinin durumu nedir?"
        ),
        "agents": [
            "ask_knowledge_agent",
            "ask_operations_agent"
        ],
        "expected": ["Maxitech", "DEGRADED"]
    }
]


def evaluate(test):

    started = perf_counter()

    result = supervisor.invoke(
        {
            "messages": [
                ("user", test["question"])
            ]
        },
        config={
            "configurable": {
                "thread_id": str(uuid4())
            },
            "recursion_limit": 12
        }
    )

    called_agents = []

    for message in result["messages"]:
        for call in getattr(message, "tool_calls", []):
            called_agents.append(call["name"])

    answer = str(result["messages"][-1].content)

    routing_ok = (
        set(called_agents) == set(test["agents"])
    )

    answer_ok = all(
        word.casefold() in answer.casefold()
        for word in test["expected"]
    )

    reasoning_ok = (
        "<think>" not in answer
        and "</think>" not in answer
    )

    latency = perf_counter() - started

    return {
        "routing": routing_ok,
        "answer": answer_ok,
        "reasoning": reasoning_ok,
        "delegations": len(called_agents),
        "latency": round(latency, 2),
        "passed": routing_ok and answer_ok and reasoning_ok
    }


def main():

    results = []

    for test in TESTS:

        print(f"\nQUESTION: {test['question']}")

        try:
            result = evaluate(test)

        except Exception as error:

            print(f"ERROR: {error}")

            result = {
                "routing": False,
                "answer": False,
                "reasoning": False,
                "delegations": 0,
                "latency": None,
                "passed": False
            }

        results.append(result)

        print(result)

    print("\n===== EVALUATION REPORT =====")

    for metric in [
        "routing",
        "answer",
        "reasoning",
        "passed"
    ]:

        score = sum(
            result[metric] for result in results
        ) / len(results) * 100

        print(f"{metric.upper()}: {score:.2f}%")

    latencies = [
        result["latency"]
        for result in results
        if result["latency"] is not None
    ]

    if latencies:
        print(
            f"AVERAGE LATENCY: "
            f"{sum(latencies) / len(latencies):.2f}s"
        )

    print(
        f"TOTAL DELEGATIONS: "
        f"{sum(r['delegations'] for r in results)}"
    )


if __name__ == "__main__":
    main()