# 使用 kube-router 提供 NetworkPolicy

**来源**: https://kubernetes.io/zh-cn/docs/tasks/administer-cluster/network-policy-provider/kube-router-network-policy/

---

Kubernetes 文档任务管理集群安装网络策略驱动- 使用 kube-router 提供 NetworkPolicy
# 使用 kube-router 提供 NetworkPolicy本页展示如何使用 Kube-router 提供 NetworkPolicy。准备开始你需要拥有一个运行中的 Kubernetes 集群。如果你还没有集群，可以使用任意的集群
安装程序如 Kops、Bootkube、Kubeadm 等创建一个。
安装 kube-router 插件 kube-router 插件自带一个网络策略控制器，监视来自于 Kubernetes API 服务器的
NetworkPolicy 和 Pod 的变化，根据策略指示配置 iptables 规则和 ipsets 来允许或阻止流量。
请根据 通过集群安装程序尝试 kube-router 指南安装 kube-router 插件。接下来在你安装了 kube-router 插件后，可以参考
声明网络策略
去尝试使用 Kubernetes NetworkPolicy。## 反馈此页是否对你有帮助？
是
否感谢反馈。如果你有一个关于如何使用 Kubernetes 的具体问题需要答案，可以访问
Stack Overflow.
如果需要，请在 GitHub 仓库 上登记新的问题
报告问题
或者
提出改进建议.最后修改 March 20, 2023 at 10:43 AM PST: [zh-cn] sync task files of task-10 (#40084) (506d2e786c)