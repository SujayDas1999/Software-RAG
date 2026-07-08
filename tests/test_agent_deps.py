from models.agent_deps import AgentDeps


def test_agent_deps_can_store_retrieved_context():
    deps = AgentDeps(prompt="What is CRM software?")
    deps.retrieved_context.append({"context": "CRM software helps teams manage customers."})

    assert deps.retrieved_context[0]["context"] == "CRM software helps teams manage customers."
