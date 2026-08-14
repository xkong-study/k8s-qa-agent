# 从 Dockershim 迁移

**来源**: https://kubernetes.io/zh-cn/docs/tasks/administer-cluster/migrating-from-dockershim/

---

Kubernetes 文档任务管理集群- 从 Dockershim 迁移
# 从 Dockershim 迁移本节提供从 Dockershim 迁移到其他容器运行时的必备知识。
自从 Kubernetes 1.20
宣布弃用 Dockershim，
各类疑问随之而来：这对各类工作负载和 Kubernetes 部署会产生什么影响。
我们的弃用 Dockershim 常见问题可以帮助你更好地理解这个问题。Dockershim 在 Kubernetes v1.24 版本已经被移除。
如果你集群内是通过 Dockershim 使用 Docker Engine 作为容器运行时，并希望 Kubernetes 升级到 v1.24，
建议你迁移到其他容器运行时或使用其他方法以获得 Docker 引擎支持。
请参阅容器运行时
一节以了解可用的备选项。带 Dockershim 的 Kubernetes 版本 (1.23) 已不再支持，
v1.24 很快也将不再支持。当在迁移过程中遇到麻烦，请上报问题。
那么问题就可以及时修复，你的集群也可以进入移除 Dockershim 前的就绪状态。
在 v1.24 支持结束后，如果出现影响集群的严重问题，
你需要联系你的 Kubernetes 供应商以获得支持或一次升级多个版本。你的集群中可以有不止一种类型的节点，尽管这不是常见的情况。
下面这些任务可以帮助你完成迁移：
检查移除 Dockershim 是否影响到你从 Dockershim 迁移遥测和安全代理接下来查看容器运行时了解可选的容器运行时。如果你发现与 Dockershim 迁移相关的缺陷或其他技术问题，
可以在 Kubernetes 项目报告问题。## 反馈此页是否对你有帮助？
是
否感谢反馈。如果你有一个关于如何使用 Kubernetes 的具体问题需要答案，可以访问
Stack Overflow.
如果需要，请在 GitHub 仓库 上登记新的问题
报告问题
或者
提出改进建议.最后修改 March 03, 2025 at 5:01 PM PST: sync disruptions horizontal-pod-autoscale /tasks/administer-cluster/migrating-from-dockershim/_index (4f89bb6a37)