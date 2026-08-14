# 升级 Windows 节点

**来源**: https://kubernetes.io/zh-cn/docs/tasks/administer-cluster/kubeadm/upgrading-windows-nodes/

---

Kubernetes 文档任务管理集群用 kubeadm 进行管理- 升级 Windows 节点
# 升级 Windows 节点特性状态：
`Kubernetes v1.18 [beta]`本页解释如何升级用 kubeadm 创建的 Windows 节点。
准备开始你必须有 Shell 能访问所有节点，且必须配置 kubectl 命令行工具让其与你的集群通信。
建议运行本教程的集群至少有两个节点，且这两个节点不能作为控制平面主机。
你的 Kubernetes 服务器版本必须不低于版本 1.17.要获知版本信息，请输入 `kubectl version`.熟悉更新 kubeadm 集群中的其余组件。
在升级你的 Windows 节点之前你会想要升级控制面节点。升级工作节点 升级 kubeadm 在 Windows 节点上升级 kubeadm：
# 将 1.36.0 替换为你希望的版本
curl.exe -Lo &lt;kubeadm.exe 路径&gt;  &#34;https://dl.k8s.io/v1.36.0/bin/windows/amd64/kubeadm.exe&#34;
腾空节点 在一个能访问到 Kubernetes API 的机器上，将 Windows 节点标记为不可调度并
驱逐其上的所有负载，以便准备节点维护操作：
# 将 &lt;要腾空的节点&gt; 替换为你要腾空的节点的名称
kubectl drain &lt;要腾空的节点&gt; --ignore-daemonsets
你应该会看到类似下面的输出：
`node/ip-172-31-85-18 cordoned
node/ip-172-31-85-18 drained
`升级 kubelet 配置 在 Windows 节点上，执行下面的命令来同步新的 kubelet 配置：
kubeadm upgrade node
升级 kubelet 和 kube-proxy 在 Windows 节点上升级并重启 kubelet：
stop-service kubelet
curl.exe -Lo &lt;kubelet.exe 路径&gt; &#34;https://dl.k8s.io/v1.36.0/bin/windows/amd64/kubelet.exe&#34;
restart-service kubelet
在 Windows 节点上升级并重启 kube-proxy：
stop-service kube-proxy
curl.exe -Lo &lt;kube-proxy.exe 路径&gt; &#34;https://dl.k8s.io/v1.36.0/bin/windows/amd64/kube-proxy.exe&#34;
restart-service kube-proxy
#### 说明：如果你是在 Pod 内的 HostProcess 容器中运行 kube-proxy，而不是作为 Windows 服务，
你可以通过应用更新版本的 kube-proxy 清单文件来升级 kube-proxy。
对节点执行 uncordon 操作 从一台能够访问到 Kubernetes API 的机器上，通过将节点标记为可调度，使之
重新上线：
# 将 &lt;要腾空的节点&gt; 替换为你的节点名称
kubectl uncordon &lt;要腾空的节点&gt;
接下来查看如何升级 Linux 节点。## 反馈此页是否对你有帮助？
是
否感谢反馈。如果你有一个关于如何使用 Kubernetes 的具体问题需要答案，可以访问
Stack Overflow.
如果需要，请在 GitHub 仓库 上登记新的问题
报告问题
或者
提出改进建议.最后修改 October 17, 2024 at 10:57 AM PST: [zh-cn] Resync tasks/ (bafadd28b4)