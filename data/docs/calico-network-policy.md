# 使用 Calico 提供 NetworkPolicy

**来源**: https://kubernetes.io/zh-cn/docs/tasks/administer-cluster/network-policy-provider/calico-network-policy/

---

Kubernetes 文档任务管理集群安装网络策略驱动- 使用 Calico 提供 NetworkPolicy
# 使用 Calico 提供 NetworkPolicy本页展示了几种在 Kubernetes 上快速创建 Calico 集群的方法。
准备开始确定你想部署一个云版本还是本地版本的集群。在 Google Kubernetes Engine (GKE) 上创建一个 Calico 集群先决条件：gcloud启动一个带有 Calico 的 GKE 集群，需要加上参数 `--enable-network-policy`。语法gcloud container clusters create [CLUSTER_NAME] --enable-network-policy
示例gcloud container clusters create my-calico-cluster --enable-network-policy
使用如下命令验证部署是否正确。
kubectl get pods --namespace=kube-system
Calico 的 Pod 名以 `calico` 打头，检查确认每个 Pod 状态为 `Running`。使用 kubeadm 创建一个本地 Calico 集群 使用 kubeadm 在 15 分钟内得到一个本地单主机 Calico 集群，请参考
Calico 快速入门。接下来集群运行后，
你可以按照声明网络策略去尝试使用
Kubernetes NetworkPolicy。## 反馈此页是否对你有帮助？
是
否感谢反馈。如果你有一个关于如何使用 Kubernetes 的具体问题需要答案，可以访问
Stack Overflow.
如果需要，请在 GitHub 仓库 上登记新的问题
报告问题
或者
提出改进建议.最后修改 March 20, 2023 at 10:43 AM PST: [zh-cn] sync task files of task-10 (#40084) (506d2e786c)