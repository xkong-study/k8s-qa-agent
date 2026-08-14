# 使用 Weave Net 提供 NetworkPolicy

**来源**: https://kubernetes.io/zh-cn/docs/tasks/administer-cluster/network-policy-provider/weave-network-policy/

---

Kubernetes 文档任务管理集群安装网络策略驱动- 使用 Weave Net 提供 NetworkPolicy
# 使用 Weave Net 提供 NetworkPolicy本页展示如何使用 Weave Net 提供 NetworkPolicy。
准备开始你需要拥有一个 Kubernetes 集群。按照
kubeadm 入门指南
来启动一个。安装 Weave Net 插件按照通过插件集成 Kubernetes
指南执行安装。Kubernetes 的 Weave Net 插件带有
网络策略控制器，
可自动监控 Kubernetes 所有名字空间的 NetworkPolicy 注释，
配置 `iptables` 规则以允许或阻止策略指示的流量。测试安装验证 weave 是否有效。
输入以下命令：
kubectl get pods -n kube-system -o wide
输出类似这样：
`NAME                                    READY     STATUS    RESTARTS   AGE       IP              NODE
weave-net-1t1qg                         2/2       Running   0          9d        192.168.2.10    worknode3
weave-net-231d7                         2/2       Running   1          7d        10.2.0.17       worknodegpu
weave-net-7nmwt                         2/2       Running   3          9d        192.168.2.131   masternode
weave-net-pmw8w                         2/2       Running   0          9d        192.168.2.216   worknode2
`每个 Node 都有一个 weave Pod，所有 Pod 都是 `Running` 和 `2/2 READY`。
（`2/2` 表示每个 Pod 都有 `weave` 和 `weave-npc`。）接下来安装 Weave Net 插件后，你可以参考
声明网络策略
来试用 Kubernetes NetworkPolicy。
如果你有任何疑问，请通过
Slack 上的 #weave-community 频道或者 Weave 用户组
联系我们。## 反馈此页是否对你有帮助？
是
否感谢反馈。如果你有一个关于如何使用 Kubernetes 的具体问题需要答案，可以访问
Stack Overflow.
如果需要，请在 GitHub 仓库 上登记新的问题
报告问题
或者
提出改进建议.最后修改 February 23, 2024 at 12:11 AM PST: [zh] Fix broken link (cd42eed88b)