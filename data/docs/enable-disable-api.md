# 启用/禁用 Kubernetes API

**来源**: https://kubernetes.io/zh-cn/docs/tasks/administer-cluster/enable-disable-api/

---

Kubernetes 文档任务管理集群- 启用/禁用 Kubernetes API
# 启用/禁用 Kubernetes API本页展示怎么用集群的
控制平面.
启用/禁用 API 版本。通过 API 服务器的命令行参数 `--runtime-config=api/&lt;version>` ，
可以开启/关闭某个指定的 API 版本。
此参数的值是一个逗号分隔的 API 版本列表。
此列表中，后面的值可以覆盖前面的值。命令行参数 `runtime-config` 支持两个特殊的值（keys）：`api/all`：指所有已知的 API`api/legacy`：指过时的 API。过时的 API 就是明确地
弃用
的 API。例如：为了停用除去 v1 版本之外的全部其他 API 版本，
就用参数 `--runtime-config=api/all=false,api/v1=true` 启动 `kube-apiserver`。接下来阅读完整的文档,
以了解 `kube-apiserver` 组件。## 反馈此页是否对你有帮助？
是
否感谢反馈。如果你有一个关于如何使用 Kubernetes 的具体问题需要答案，可以访问
Stack Overflow.
如果需要，请在 GitHub 仓库 上登记新的问题
报告问题
或者
提出改进建议.最后修改 January 22, 2023 at 7:28 PM PST: [zh-cn] Sync 3 files in /tasks/administer-cluster/ (6deff03f3e)