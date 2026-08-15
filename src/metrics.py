"""agent 自身的 Prometheus 指标"""

from prometheus_client import Counter, Histogram, start_http_server
from prometheus_client.process_collector import ProcessCollector

INPUT_PRICE_PER_M = 0.27
OUTPUT_PRICE_PER_M = 1.10


class AgentMetrics:
    """K8s QA Agent 自身运行指标，/metrics 暴露"""

    def __init__(self, port: int = 8000):
        self.queries_total = Counter(
            "k8s_agent_queries_total",
            "问答请求总数",
            ["outcome"],
        )
        self.query_duration = Histogram(
            "k8s_agent_query_duration_seconds",
            "单次问答总耗时",
            buckets=(0.1, 0.5, 1, 2, 5, 10, 30, 60),
        )
        self.retrieval_duration = Histogram(
            "k8s_agent_retrieval_duration_seconds",
            "本地向量检索耗时",
            buckets=(0.001, 0.005, 0.01, 0.05, 0.1, 0.5, 1),
        )
        self.llm_duration = Histogram(
            "k8s_agent_llm_duration_seconds",
            "DeepSeek API 调用耗时",
            buckets=(0.5, 1, 2, 5, 10, 30, 60),
        )
        self.input_tokens_total = Counter("k8s_agent_input_tokens_total", "累计输入 token")
        self.output_tokens_total = Counter("k8s_agent_output_tokens_total", "累计输出 token")
        self.tokens_per_query = Histogram(
            "k8s_agent_tokens_per_query",
            "每次查询的 token 数",
            ["type"],
            buckets=(100, 300, 500, 800, 1200, 2000, 4000),
        )
        self.cost_usd_total = Counter("k8s_agent_cost_usd_total", "累计估算成本（美元）")
        self.retrieved_docs = Histogram("k8s_agent_retrieved_docs", "每次检索返回的文档数")
        self.process = ProcessCollector(namespace="k8s_agent")
        self.process.collect()
        start_http_server(port)

    def record_query(self, elapsed: float, input_tokens: int, output_tokens: int, outcome: str):
        cost = input_tokens / 1e6 * INPUT_PRICE_PER_M + output_tokens / 1e6 * OUTPUT_PRICE_PER_M
        self.query_duration.observe(elapsed)
        self.input_tokens_total.inc(input_tokens)
        self.output_tokens_total.inc(output_tokens)
        self.tokens_per_query.labels(type="input").observe(input_tokens)
        self.tokens_per_query.labels(type="output").observe(output_tokens)
        self.cost_usd_total.inc(cost)
        self.queries_total.labels(outcome=outcome).inc()
