from starlette.testclient import TestClient

from agentic_experiments.facade.skill import ContextSkill


def test_facade_exposes_agent_card(client_fixture: TestClient) -> None:
    model_card: dict = client_fixture.get("/.well-known/agent-card.json").json()
    assert model_card is not None


def test_given_context_skill_when_reading_agent_card_then_expect_skill_listed(
    client_fixture: TestClient, context_skill_fixture: ContextSkill
) -> None:
    model_card: dict = client_fixture.get("/.well-known/agent-card.json").json()
    assert context_skill_fixture.id in [skill["id"] for skill in model_card["skills"]]
