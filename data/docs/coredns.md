# 使用 CoreDNS 进行服务发现

**来源**: https://kubernetes.io/zh-cn/docs/tasks/administer-cluster/coredns/

---

Kubernetes 文档任务管理集群- 使用 CoreDNS 进行服务发现
# 使用 CoreDNS 进行服务发现此页面介绍了 CoreDNS 升级过程以及如何安装 CoreDNS 而不是 kube-dns。
准备开始你必须拥有一个 Kubernetes 的集群，且必须配置 kubectl 命令行工具让其与你的集群通信。
建议运行本教程的集群至少有两个节点，且这两个节点不能作为控制平面主机。
如果你还没有集群，你可以通过 Minikube
构建一个你自己的集群，或者你可以使用下面的 Kubernetes 练习环境之一：iximiuz LabsKillercodaKodeKloud你的 Kubernetes 服务器版本必须不低于版本 v1.9.要获知版本信息，请输入 `kubectl version`.关于 CoreDNSCoreDNS 是一个灵活可扩展的 DNS 服务器，可以作为 Kubernetes 集群 DNS。
与 Kubernetes 一样，CoreDNS 项目由 CNCF 托管。通过替换现有集群部署中的 kube-dns，或者使用 kubeadm 等工具来为你部署和升级集群，
可以在你的集群中使用 CoreDNS 而非 kube-dns。
安装 CoreDNS有关手动部署或替换 kube-dns，请参阅
CoreDNS 网站。迁移到 CoreDNS使用 kubeadm 升级现有集群在 Kubernetes 1.21 版本中，kubeadm 移除了对将 `kube-dns` 作为 DNS 应用的支持。
对于 `kubeadm` v1.36，所支持的唯一的集群 DNS 应用是 CoreDNS。当你使用 `kubeadm` 升级使用 `kube-dns` 的集群时，你还可以执行到 CoreDNS 的迁移。
在这种场景中，`kubeadm` 将基于 `kube-dns` ConfigMap 生成 CoreDNS 配置（"Corefile"），
保存存根域和上游名称服务器的配置。升级 CoreDNS你可以在
Kubernetes 中的 CoreDNS 版本
页面查看 kubeadm 为不同版本 Kubernetes 所安装的 CoreDNS 版本。如果你只想升级 CoreDNS 或使用自己的定制镜像，也可以手动升级 CoreDNS。
参看指南和演练
文档了解如何平滑升级。
在升级你的集群过程中，请确保现有 CoreDNS 的配置（"Corefile"）被保留下来。如果使用 `kubeadm` 工具来升级集群，则 `kubeadm` 可以自动处理保留现有 CoreDNS
配置这一事项。CoreDNS 调优当资源利用方面有问题时，优化 CoreDNS 的配置可能是有用的。
有关详细信息，请参阅有关扩缩 CoreDNS 的文档。接下来你可以通过修改 CoreDNS 的配置（"Corefile"）来配置 CoreDNS，
以支持比 kube-dns 更多的用例。
请参考 `kubernetes` CoreDNS 插件的文档
或者 CoreDNS 博客上的博文
Kubernetes 的自定义 DNS 条目，
以了解更多信息。## 反馈此页是否对你有帮助？
是
否感谢反馈。如果你有一个关于如何使用 Kubernetes 的具体问题需要答案，可以访问
Stack Overflow.
如果需要，请在 GitHub 仓库 上登记新的问题
报告问题
或者
提出改进建议.最后修改 January 20, 2024 at 11:16 PM PST: [zh-cn] sync coredns upgrading-linux-nodes (0d41714774)