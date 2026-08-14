# 管理内存、CPU 和 API 资源

**来源**: https://kubernetes.io/zh-cn/docs/tasks/administer-cluster/manage-resources/

---

Kubernetes 文档任务管理集群- 管理内存、CPU 和 API 资源
# 管理内存、CPU 和 API 资源为命名空间配置默认的内存请求和限制为命名空间定义默认的内存资源限制，这样在该命名空间中每个新建的 Pod 都会被配置上内存资源限制。
为命名空间配置默认的 CPU 请求和限制为命名空间定义默认的 CPU 资源限制，在该命名空间中每个新建的 Pod 都会被配置上 CPU 资源限制。
配置命名空间的最小和最大内存约束为命名空间定义一个有效的内存资源限制范围，在该命名空间中每个新创建 Pod 的内存资源是在设置的范围内。
为命名空间配置 CPU 最小和最大约束为命名空间定义一个有效的 CPU 资源限制范围，使得在该命名空间中所有新建 Pod 的 CPU 资源是在你所设置的范围内。
为命名空间配置内存和 CPU 配额为命名空间定义总的 CPU 和内存资源限制。
配置命名空间下 Pod 配额限制在命名空间中创建的 Pod 数量。
## 反馈此页是否对你有帮助？
是
否感谢反馈。如果你有一个关于如何使用 Kubernetes 的具体问题需要答案，可以访问
Stack Overflow.
如果需要，请在 GitHub 仓库 上登记新的问题
报告问题
或者
提出改进建议.最后修改 March 17, 2023 at 4:38 PM PST: [zh-cn] sync task files of task-9 (82bc0cc187)