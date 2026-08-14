"""向量存储 - 使用本地 TF-IDF 索引，无需 API key"""

import os
import json
from pathlib import Path
from typing import List, Dict, Tuple
from collections import defaultdict
import math
import re

class SimpleVectorStore:
    """基于 TF-IDF 的本地向量存储"""

    def __init__(self, index_path: str = None):
        self.index_path = index_path or "./data/faiss_index"
        self.docs = {}  # doc_id -> {content, title, source}
        self.vocab = {}  # word -> doc_count
        self.doc_vectors = {}  # doc_id -> {word: tfidf}
        self.doc_count = 0
        self._load_or_create_index()

    def _load_or_create_index(self):
        """加载或创建索引"""
        index_file = Path(self.index_path) / "index.json"
        if index_file.exists():
            with open(index_file, 'r', encoding='utf-8') as f:
                data = json.load(f)
                self.docs = data.get('docs', {})
                self.vocab = data.get('vocab', {})
                self.doc_vectors = data.get('doc_vectors', {})
                self.doc_count = len(self.docs)
                print(f"✅ 已加载索引，共 {self.doc_count} 个文档")
        else:
            print("📝 创建新索引...")

    def add_documents(self, doc_paths: List[str], reset: bool = False):
        """添加文档到索引"""
        if reset:
            self.docs.clear()
            self.vocab.clear()
            self.doc_vectors.clear()
            self.doc_count = 0

        for doc_path in doc_paths:
            path = Path(doc_path)
            if not path.exists():
                print(f"⚠️  文件不存在: {doc_path}")
                continue

            with open(path, 'r', encoding='utf-8') as f:
                content = f.read()

            # 提取标题（第一行通常是 # 开头的标题）
            lines = content.split('\n')
            title = lines[0].replace('# ', '').strip() if lines[0].startswith('#') else path.stem

            doc_id = str(self.doc_count)
            self.docs[doc_id] = {
                'title': title,
                'content': content,
                'source': str(path),
            }
            self.doc_count += 1

        # 重新计算 TF-IDF
        self._build_tfidf()
        self._save_index()
        print(f"✅ 已索引 {len(doc_paths)} 个文档，总计 {self.doc_count} 个")

    def _tokenize(self, text: str) -> List[str]:
        """简单的中文/英文分词"""
        # 移除 URL 和特殊标记
        text = re.sub(r'https?://\S+', '', text)
        text = re.sub(r'`[^`]+`', '', text)

        # 简单分词
        words = []
        i = 0
        while i < len(text):
            # 中文字符（必须先于 isalnum 判断：中文在 Python 里也是 alnum，
            # 否则整段中文会被当成一个 token）
            if '一' <= text[i] <= '鿿':
                words.append(text[i])
                # bigram：相邻两字成词，提升中文检索精度
                if i + 1 < len(text) and '一' <= text[i + 1] <= '鿿':
                    words.append(text[i:i + 2])
                i += 1
            # 连续英文和数字
            elif text[i].isalnum():
                j = i
                while j < len(text) and (text[j].isalnum() or text[j] == '_') \
                        and not ('一' <= text[j] <= '鿿'):
                    j += 1
                if j - i >= 2:  # 过滤单个字符
                    words.append(text[i:j].lower())
                i = j
            else:
                i += 1

        return words

    def _build_tfidf(self):
        """构建 TF-IDF 向量"""
        # 计算 DF（文档频率）
        df = defaultdict(int)
        for doc_id, doc in self.docs.items():
            words = set(self._tokenize(doc['content']))
            for word in words:
                df[word] += 1

        self.vocab = dict(df)

        # 计算每个文档的 TF-IDF
        self.doc_vectors = {}
        for doc_id, doc in self.docs.items():
            tokens = self._tokenize(doc['content'])
            tf = defaultdict(int)
            for token in tokens:
                tf[token] += 1

            # 计算 TF-IDF: tf * log(N/df)
            vector = {}
            for word, count in tf.items():
                if word in df:
                    idf = math.log(self.doc_count / df[word])
                    vector[word] = count * idf

            self.doc_vectors[doc_id] = vector

    def search(self, query: str, k: int = 3) -> List[Dict]:
        """检索相似文档"""
        query_tokens = self._tokenize(query)
        query_vector = {}

        for token in query_tokens:
            if token in self.vocab:
                query_vector[token] = 1

        # 计算余弦相似度
        scores = {}
        for doc_id, doc_vector in self.doc_vectors.items():
            # 计算点积
            dot_product = sum(
                query_vector.get(word, 0) * doc_vector.get(word, 0)
                for word in set(query_vector.keys()) | set(doc_vector.keys())
            )

            # 计算向量模
            query_norm = math.sqrt(sum(v ** 2 for v in query_vector.values())) or 1
            doc_norm = math.sqrt(sum(v ** 2 for v in doc_vector.values())) or 1

            similarity = dot_product / (query_norm * doc_norm)
            scores[doc_id] = similarity

        # 排序并返回 top-k
        top_docs = sorted(scores.items(), key=lambda x: x[1], reverse=True)[:k]

        results = []
        for doc_id, score in top_docs:
            if score > 0:  # 过滤无关结果
                doc = self.docs[doc_id]
                results.append({
                    'doc_id': doc_id,
                    'title': doc['title'],
                    'content': doc['content'][:500],  # 返回摘要
                    'source': doc['source'],
                    'score': score,
                })

        return results

    def _save_index(self):
        """保存索引"""
        Path(self.index_path).mkdir(parents=True, exist_ok=True)

        index_file = Path(self.index_path) / "index.json"
        with open(index_file, 'w', encoding='utf-8') as f:
            json.dump({
                'docs': self.docs,
                'vocab': self.vocab,
                'doc_vectors': self.doc_vectors,
            }, f, ensure_ascii=False, indent=2)
        print(f"💾 索引已保存到 {index_file}")
