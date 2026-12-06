import base64
import time
from collections.abc import AsyncIterator, Iterator
from typing import Final
from urllib.request import Request, urlopen

import pytest
import pytest_asyncio
from elasticsearch import AsyncElasticsearch
from pydantic import AnyHttpUrl
from testcontainers.community.elasticsearch import ElasticSearchContainer
from testcontainers.core.wait_strategies import HttpWaitStrategy

ELASTICSEARCH_TEST_PASSWORD: Final[str] = "test-password"
ELASTIC_PASSWORD: Final[str] = "test-password"
READINESS_TIMEOUT_SECONDS: Final[float] = 60.0
READINESS_POLL_INTERVAL_SECONDS: Final[float] = 1.0


@pytest.fixture(scope="session")
def elasticsearch_container_url_fixture() -> Iterator[AnyHttpUrl]:
    image: str = "docker.elastic.co/elasticsearch/elasticsearch:9.5.7"
    container: ElasticSearchContainer = ElasticSearchContainer(image)
    container.with_env("xpack.security.enabled", "true")
    container.with_env("xpack.security.http.ssl.enabled", "false")
    container.with_env("ELASTIC_PASSWORD", ELASTICSEARCH_TEST_PASSWORD)
    container.waiting_for(
        HttpWaitStrategy(container.port).for_status_code(401)
    )  # TODO remove this once issue is fixed
    with container:
        host: str = container.get_container_host_ip()
        port: int = container.get_exposed_port(container.port)
        url: str = f"http://{host}:{port}"
        _wait_for_authenticated_cluster(url)
        yield AnyHttpUrl(url)


@pytest_asyncio.fixture
async def elasticsearch_client_fixture(
    elasticsearch_container_url_fixture: AnyHttpUrl,
) -> AsyncIterator[AsyncElasticsearch]:
    client: AsyncElasticsearch = AsyncElasticsearch(
        hosts=[str(elasticsearch_container_url_fixture)],
        basic_auth=("elastic", ELASTICSEARCH_TEST_PASSWORD),
    )
    try:
        yield client
    finally:
        await client.close()


def _wait_for_authenticated_cluster(url: str) -> None:
    credentials: str = base64.b64encode(
        f"elastic:{ELASTICSEARCH_TEST_PASSWORD}".encode()
    ).decode()
    request: Request = Request(
        f"{url}/_cluster/health", headers={"Authorization": f"Basic {credentials}"}
    )
    deadline: float = time.monotonic() + READINESS_TIMEOUT_SECONDS
    while True:
        try:
            with urlopen(request):
                return
        except OSError:
            if time.monotonic() >= deadline:
                raise
            time.sleep(READINESS_POLL_INTERVAL_SECONDS)
