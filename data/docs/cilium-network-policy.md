# 使用 Cilium 提供 NetworkPolicy

**来源**: https://kubernetes.io/zh-cn/docs/tasks/administer-cluster/network-policy-provider/cilium-network-policy/

---

Kubernetes 文档任务管理集群安装网络策略驱动- 使用 Cilium 提供 NetworkPolicy
# 使用 Cilium 提供 NetworkPolicy本页展示如何使用 Cilium 提供 NetworkPolicy。
关于 Cilium 的背景知识，请阅读 Cilium 介绍。准备开始你必须拥有一个 Kubernetes 的集群，且必须配置 kubectl 命令行工具让其与你的集群通信。
建议运行本教程的集群至少有两个节点，且这两个节点不能作为控制平面主机。
如果你还没有集群，你可以通过 Minikube
构建一个你自己的集群，或者你可以使用下面的 Kubernetes 练习环境之一：iximiuz LabsKillercodaKodeKloud要获知版本信息，请输入 `kubectl version`.在 Minikube 上部署 Cilium 用于基本测试 为了轻松熟悉 Cilium，你可以根据
Cilium Kubernetes 入门指南
在 minikube 中执行一个 Cilium 的基本 DaemonSet 安装。要启动 minikube，需要 v1.5.2 或更高版本，使用下面的参数运行：
minikube version
`minikube version: v1.5.2
`minikube start --network-plugin=cni
对于 minikube 你可以使用 Cilium 的 CLI 工具安装它。
为此，先用以下命令下载最新版本的 CLI：
curl -LO https://github.com/cilium/cilium-cli/releases/latest/download/cilium-linux-amd64.tar.gz
然后用以下命令将下载的文件解压缩到你的 `/usr/local/bin` 目录：sudo tar xzvfC cilium-linux-amd64.tar.gz /usr/local/bin
rm cilium-linux-amd64.tar.gz
运行上述命令后，你现在可以用以下命令安装 Cilium：
cilium install
随后 Cilium 将自动检测集群配置，并创建和安装合适的组件以成功完成安装。
这些组件为：
Secret `cilium-ca` 中的证书机构 (CA) 和 Hubble（Cilium 的可观测层）所用的证书。- 服务账号。
- 集群角色。
- ConfigMap。
- Agent DaemonSet 和 Operator Deployment。
安装之后，你可以用 `cilium status` 命令查看 Cilium Deployment 的整体状态。
在此处查看
`status` 命令的预期输出。入门指南其余的部分用一个示例应用说明了如何强制执行 L3/L4（即 IP 地址 + 端口）的安全策略以及
L7 （如 HTTP）的安全策略。
部署 Cilium 用于生产用途 关于部署 Cilium 用于生产的详细说明，请参见
Cilium Kubernetes 安装指南。
此文档包括详细的需求、说明和生产用途 DaemonSet 文件示例。了解 Cilium 组件 部署使用 Cilium 的集群会添加 Pod 到 `kube-system` 命名空间。要查看 Pod 列表，运行：kubectl get pods --namespace=kube-system -l k8s-app=cilium
你将看到像这样的 Pod 列表：
NAME           READY   STATUS    RESTARTS   AGE
cilium-kkdhz   1/1     Running   0          3m23s
...
你的集群中的每个节点上都会运行一个 `cilium` Pod，通过使用 Linux BPF
针对该节点上的 Pod 的入站、出站流量实施网络策略控制。接下来集群运行后，
你可以按照声明网络策略试用基于
Cilium 的 Kubernetes NetworkPolicy。玩得开心，如果你有任何疑问，请到
Cilium Slack 频道联系我们。## 反馈此页是否对你有帮助？
是
否感谢反馈。如果你有一个关于如何使用 Kubernetes 的具体问题需要答案，可以访问
Stack Overflow.
如果需要，请在 GitHub 仓库 上登记新的问题
报告问题
或者
提出改进建议.最后修改 February 17, 2026 at 10:48 AM PST: [zh-cn]sync cilium-network-policy (a2a01e6397)