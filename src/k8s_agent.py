"""K8s 运维知识库问答 Agent"""

import os
import time
from pathlib import Path
from typing import List, Dict
from openai import OpenAI
from vector_store import SimpleVectorStore
from metrics import AgentMetrics

REFUSED_MARKER = "文档中未找到相关信息"

DEEPSEEK_BASE_URL = "https://api.deepseek.com"


class K8sQAAgent:
    """K8s 运维问答 Agent - 使用 DeepSeek API"""

    def __init__(self, api_key: str = None, index_path: str = None, metrics: AgentMetrics = None):
        self.api_key = api_key or os.getenv("DEEPSEEK_API_KEY")
        self.client = OpenAI(api_key=self.api_key, base_url=DEEPSEEK_BASE_URL)
        self.vector_store = SimpleVectorStore(index_path)
        self.model = "deepseek-chat"
        self.metrics = metrics

    def initialize_index(self, doc_dir: str):
        """从目录初始化文档索引"""
        doc_path = Path(doc_dir)
        doc_files = list(doc_path.glob("*.md"))

        if not doc_files:
            print(f"⚠️  {doc_dir} 中未找到 .md 文件")
            return False

        self.vector_store.add_documents([str(f) for f in doc_files], reset=True)
        return True

    def _build_context(self, query: str, k: int = 3) -> str:
        """根据问题检索相关文档"""
        results = self.vector_store.search(query, k=k)

        if not results:
            return ""

        context = "## 相关文档\n\n"
        for i, result in enumerate(results, 1):
            context += f"### 文档 {i}: {result['title']}\n"
            context += f"来源: {result['source']}\n"
            context += f"相似度: {result['score']:.2%}\n\n"
            context += f"{result['content']}\n\n---\n\n"

        return context

    def query(self, question: str, verbose: bool = False) -> Dict:
        """查询问答"""
        start = time.perf_counter()

        # 检索相关文档
        retrieval_start = time.perf_counter()
        context = self._build_context(question, k=3)
        retrieval_cost = time.perf_counter() - retrieval_start

        if self.metrics:
            self.metrics.retrieval_duration.observe(retrieval_cost)

        if verbose:
            print(f"\n📚 检索到的相关文档:\n{context[:300]}...\n")

        # 构建 prompt
        system_prompt = """你是一个 Kubernetes 运维知识库专家。
你的职责是：
1. 根据提供的文档内容准确回答问题
2. 只使用文档中的信息回答，不编造内容
3. 如果文档中没有答案，清楚地说明
4. 对复杂问题提供分步骤的解决方案
5. 在回答末尾引用相关文档源

回答风格：
- 简洁、结构化
- 对于故障排查类问题，给出具体命令和步骤
- 对于概念类问题，解释原理并给出实例"""

        user_message = f"""请根据以下文档回答问题：

{context}

用户问题: {question}

如果文档中没有相关内容，请说"文档中未找到相关信息"。"""

        # 调用 DeepSeek API
        llm_start = time.perf_counter()
        try:
            response = self.client.chat.completions.create(
                model=self.model,
                max_tokens=2048,
                messages=[
                    {"role": "system", "content": system_prompt},
                    {"role": "user", "content": user_message},
                ],
            )
        except Exception:
            if self.metrics:
                self.metrics.queries_total.labels(outcome="error").inc()
            raise
        llm_cost = time.perf_counter() - llm_start

        answer = response.choices[0].message.content
        outcome = "refused" if REFUSED_MARKER in answer else "answered"
        retrieved = len(self.vector_store.search(question))

        if self.metrics:
            self.metrics.llm_duration.observe(llm_cost)
            self.metrics.retrieved_docs.observe(retrieved)
            self.metrics.record_query(
                elapsed=time.perf_counter() - start,
                input_tokens=response.usage.prompt_tokens,
                output_tokens=response.usage.completion_tokens,
                outcome=outcome,
            )

        return {
            "question": question,
            "answer": answer,
            "retrieved_docs": retrieved,
            "model": self.model,
            "outcome": outcome,
            "usage": {
                "input_tokens": response.usage.prompt_tokens,
                "output_tokens": response.usage.completion_tokens,
            },
        }

    def chat(self):
        """交互式聊天模式"""
        print("\n🚀 K8s 运维知识库问答 Agent")
        print("=" * 50)
        print("输入问题来提问（输入 'exit' 退出）\n")

        while True:
            try:
                question = input("你: ").strip()
                if question.lower() == "exit":
                    print("再见！")
                    break
                if not question:
                    continue

                result = self.query(question)
                print(f"\n🤖 Agent: {result['answer']}\n")
                print(f"📊 Usage: {result['usage']['input_tokens']} → {result['usage']['output_tokens']} tokens\n")

            except KeyboardInterrupt:
                print("\n再见！")
                break
            except Exception as e:
                print(f"❌ 错误: {e}")


def main():
    """主程序"""
    import sys

    metrics_port = os.getenv("K8S_AGENT_METRICS_PORT")
    metrics = None
    if metrics_port:
        metrics = AgentMetrics(int(metrics_port))
        print(f"📊 Prometheus /metrics 已启动: :{metrics_port}")

    # 初始化 Agent
    agent = K8sQAAgent(metrics=metrics)

    # 初始化文档索引
    doc_dir = Path(__file__).resolve().parent.parent / "data" / "docs"
    if not doc_dir.exists():
        print(f"❌ 文档目录不存在: {doc_dir}")
        sys.exit(1)

    print("📖 初始化文档索引...")
    if not agent.initialize_index(doc_dir):
        sys.exit(1)

    # 处理命令行参数
    if len(sys.argv) > 1:
        # 单个查询模式
        question = " ".join(sys.argv[1:])
        print(f"\n❓ 问题: {question}\n")
        result = agent.query(question, verbose=True)
        print(f"\n✅ 回答:\n{result['answer']}\n")
    else:
        # 交互式模式
        agent.chat()


if __name__ == "__main__":
    main()
