# 配置命名空间下 Pod 配额

**来源**: https://kubernetes.io/zh-cn/docs/tasks/administer-cluster/manage-resources/quota-pod-namespace/

---

Kubernetes 文档任务管理集群管理内存、CPU 和 API 资源- 配置命名空间下 Pod 配额
# 配置命名空间下 Pod 配额限制在命名空间中创建的 Pod 数量。本文主要介绍如何在命名空间中设置可运行 Pod 总数的配额。
你可以通过使用
ResourceQuota
对象来配置配额。准备开始你必须拥有一个 Kubernetes 的集群，且必须配置 kubectl 命令行工具让其与你的集群通信。
建议运行本教程的集群至少有两个节点，且这两个节点不能作为控制平面主机。
如果你还没有集群，你可以通过 Minikube
构建一个你自己的集群，或者你可以使用下面的 Kubernetes 练习环境之一：iximiuz LabsKillercodaKodeKloud在你的集群里你必须要有创建命名空间的权限。
创建一个命名空间 首先创建一个命名空间，这样可以将本次操作中创建的资源与集群其他资源隔离开来。
kubectl create namespace quota-pod-example
创建 ResourceQuota下面是 ResourceQuota 的示例清单：
`admin/resource/quota-pod.yaml`
apiVersion: v1
kind: ResourceQuota
metadata:
  name: pod-demo
spec:
  hard:
    pods: &#34;2&#34;
创建 ResourceQuota：
kubectl apply -f https://k8s.io/examples/admin/resource/quota-pod.yaml --namespace=quota-pod-example
查看资源配额的详细信息：
kubectl get resourcequota pod-demo --namespace=quota-pod-example --output=yaml
从输出的信息我们可以看到，该命名空间下 Pod 的配额是 2 个，目前创建的 Pod 数为 0，
配额使用率为 0。
spec:
  hard:
    pods: &#34;2&#34;
status:
  hard:
    pods: &#34;2&#34;
  used:
    pods: &#34;0&#34;
下面是一个 Deployment 的示例清单：`admin/resource/quota-pod-deployment.yaml`
apiVersion: apps/v1
kind: Deployment
metadata:
  name: pod-quota-demo
spec:
  selector:
    matchLabels:
      purpose: quota-demo
  replicas: 3
  template:
    metadata:
      labels:
        purpose: quota-demo
    spec:
      containers:
      - name: pod-quota-demo
        image: nginx
在清单中，`replicas: 3` 告诉 Kubernetes 尝试创建三个新的 Pod，
且运行相同的应用。创建这个 Deployment：
kubectl apply -f https://k8s.io/examples/admin/resource/quota-pod-deployment.yaml --namespace=quota-pod-example
查看 Deployment 的详细信息：
kubectl get deployment pod-quota-demo --namespace=quota-pod-example --output=yaml
从输出的信息显示，即使 Deployment 指定了三个副本，
也只有两个 Pod 被创建，原因是之前已经定义了配额：
spec:
  ...
  replicas: 3
...
status:
  availableReplicas: 2
...
lastUpdateTime: 2021-04-02T20:57:05Z
    message: &#39;unable to create pods: pods &#34;pod-quota-demo-1650323038-&#34; is forbidden:
      exceeded quota: pod-demo, requested: pods=1, used: pods=2, limited: pods=2&#39;
资源的选择 在此任务中，你定义了一个限制 Pod 总数的 ResourceQuota，
你也可以限制其他类型对象的总数。
例如，你可以限制在一个命名空间中可以创建的 CronJob 的数量。清理删除你的命名空间：
kubectl delete namespace quota-pod-example
接下来集群管理人员参考为命名空间配置默认的内存请求和限制为命名空间配置默认的 CPU 请求和限制为命名空间配置内存的最小值和最大值约束为命名空间配置 CPU 的最小值和最大值约束为命名空间配置内存和 CPU 配额为 API 对象的设置配额应用开发人员参考为容器和 Pod 分配内存资源给容器和 Pod 分配 CPU 资源分配 Pod 级别的 CPU 和内存资源配置 Pod 的服务质量## 反馈此页是否对你有帮助？
是
否感谢反馈。如果你有一个关于如何使用 Kubernetes 的具体问题需要答案，可以访问
Stack Overflow.
如果需要，请在 GitHub 仓库 上登记新的问题
报告问题
或者
提出改进建议.最后修改 December 23, 2024 at 8:49 PM PST: sync cpu-constraint-namespace memory-default-namespace quota-memory-cpu-namespace quota-pod-namespace (8d84f4daf0)