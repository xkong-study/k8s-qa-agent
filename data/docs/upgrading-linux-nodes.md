# 升级 Linux 节点

**来源**: https://kubernetes.io/zh-cn/docs/tasks/administer-cluster/kubeadm/upgrading-linux-nodes/

---

Kubernetes 文档任务管理集群用 kubeadm 进行管理- 升级 Linux 节点
# 升级 Linux 节点本页讲述了如何升级用 kubeadm 创建的 Linux 工作节点。
准备开始你必须有 Shell 能访问所有节点，且必须配置 kubectl 命令行工具让其与你的集群通信。
建议运行本教程的集群至少有两个节点，且这两个节点不能作为控制平面主机。
要获知版本信息，请输入 `kubectl version`.你自己要熟悉升级剩余 kubeadm 集群的过程。
你需要先升级控制面节点，再升级 Linux 工作节点。更改软件包仓库 如果你正在使用社区自治的软件包仓库（`pkgs.k8s.io`），
你需要启用所需的 Kubernetes 小版本的软件包仓库。
这一点在更改 Kubernetes 软件包仓库文档中有详细说明。说明： 自 2023 年 9 月 13 日起，Kubernetes 已经弃用并冻结了旧版软件包仓库 (`apt.kubernetes.io` 和`yum.kubernetes.io`)。
强烈建议使用托管在 `pkgs.k8s.io` 上的新软件包仓库来安装 2023 年 9 月 13 日之后发布的 Kubernetes 版本。
旧版软件包仓库已被弃用，其内容可能在未来的任何时间被删除，恕不另行通知。新的软件包仓库提供了从 Kubernetes v1.24.0 版本开始的下载。升级工作节点 升级 kubeadm 升级 kubeadm：

Ubuntu、Debian 或 HypriotOS
CentOS、RHEL 或 Fedora# 将 1.36.x-* 中的 x 替换为最新的补丁版本
sudo apt-mark unhold kubeadm &amp;&amp; \
sudo apt-get update &amp;&amp; sudo apt-get install -y kubeadm=&#39;1.36.x-*&#39; &amp;&amp; \
sudo apt-mark hold kubeadm
对于使用 DNF 的系统：
# 将 1.36.x-* 中的 x 替换为最新的补丁版本
sudo yum install -y kubeadm-&#39;1.36.x-*&#39; --disableexcludes=kubernetes
对于使用 DNF5 的系统：
# 将 1.36.x-* 中的 x 替换为最新的补丁版本
sudo yum install -y kubeadm-&#39;1.36.x-*&#39; --setopt=disable_excludes=kubernetes
执行 "kubeadm upgrade" 对于工作节点，下面的命令会升级本地的 kubelet 配置：
sudo kubeadm upgrade node
腾空节点 将节点标记为不可调度并驱逐所有负载，准备节点的维护：
# 在控制平面节点上执行此命令
# 将 &lt;node-to-drain&gt; 替换为你正腾空的节点的名称
kubectl drain &lt;node-to-drain&gt; --ignore-daemonsets
升级 kubelet 和 kubectl 升级 kubelet 和 kubectl:

Ubuntu、Debian 或 HypriotOS
CentOS、RHEL 或 Fedora# 将 1.36.x-* 中的 x 替换为最新的补丁版本
sudo apt-mark unhold kubelet kubectl &amp;&amp; \
sudo apt-get update &amp;&amp; sudo apt-get install -y kubelet=&#39;1.36.x-*&#39; kubectl=&#39;1.36.x-*&#39; &amp;&amp; \
sudo apt-mark hold kubelet kubectl
对于使用 DNF 的系统：
# 将 1.36.x-* 中的 x 替换为最新的补丁版本
sudo yum install -y kubelet-&#39;1.36.x-*&#39; kubectl-&#39;1.36.x-*&#39; --disableexcludes=kubernetes
对于使用 DNF5 的系统：
# 将 1.36.x-* 中的 x 替换为最新的补丁版本
sudo yum install -y kubelet-&#39;1.36.x-*&#39; kubectl-&#39;1.36.x-*&#39; --setopt=disable_excludes=kubernetes
重启 kubelet：
sudo systemctl daemon-reload
sudo systemctl restart kubelet
取消对节点的保护 通过将节点标记为可调度，让节点重新上线：
# 在控制平面节点上执行此命令
# 将 &lt;node-to-uncordon&gt; 替换为你的节点名称
kubectl uncordon &lt;node-to-uncordon&gt;
接下来查阅如何升级 Windows 节点。## 反馈此页是否对你有帮助？
是
否感谢反馈。如果你有一个关于如何使用 Kubernetes 的具体问题需要答案，可以访问
Stack Overflow.
如果需要，请在 GitHub 仓库 上登记新的问题
报告问题
或者
提出改进建议.最后修改 September 22, 2025 at 3:32 PM PST: sync upgrading-linux-nodes configure-pdb horizontal-pod-autoscale-walkthrough (c24ef7c04a)