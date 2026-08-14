# 为命名空间配置内存和 CPU 配额

**来源**: https://kubernetes.io/zh-cn/docs/tasks/administer-cluster/manage-resources/quota-memory-cpu-namespace/

---

Kubernetes 文档任务管理集群管理内存、CPU 和 API 资源- 为命名空间配置内存和 CPU 配额
# 为命名空间配置内存和 CPU 配额为命名空间定义总的 CPU 和内存资源限制。本文介绍如何为命名空间下运行的所有
Pod 设置总的内存和 CPU 配额。你可以通过使用 ResourceQuota
对象设置配额.准备开始你必须拥有一个 Kubernetes 的集群，且必须配置 kubectl 命令行工具让其与你的集群通信。
建议运行本教程的集群至少有两个节点，且这两个节点不能作为控制平面主机。
如果你还没有集群，你可以通过 Minikube
构建一个你自己的集群，或者你可以使用下面的 Kubernetes 练习环境之一：iximiuz LabsKillercodaKodeKloud在你的集群里你必须要有创建命名空间的权限。
集群中每个节点至少有 1 GiB 的内存。
创建命名空间创建一个命名空间，以便本练习中创建的资源和集群的其余部分相隔离。
kubectl create namespace quota-mem-cpu-example
创建 ResourceQuota下面是 ResourceQuota 的示例清单：
`admin/resource/quota-mem-cpu.yaml`
apiVersion: v1
kind: ResourceQuota
metadata:
  name: mem-cpu-demo
spec:
  hard:
    requests.cpu: &#34;1&#34;
    requests.memory: 1Gi
    limits.cpu: &#34;2&#34;
    limits.memory: 2Gi
创建 ResourceQuota：
kubectl apply -f https://k8s.io/examples/admin/resource/quota-mem-cpu.yaml --namespace=quota-mem-cpu-example
查看 ResourceQuota 详情：
kubectl get resourcequota mem-cpu-demo --namespace=quota-mem-cpu-example --output=yaml
ResourceQuota 在 quota-mem-cpu-example 命名空间中设置了如下要求：
- 在该命名空间中的每个 Pod 的所有容器都必须要有内存请求和限制，以及 CPU 请求和限制。
- 在该命名空间中所有 Pod 的内存请求总和不能超过 1 GiB。
- 在该命名空间中所有 Pod 的内存限制总和不能超过 2 GiB。
- 在该命名空间中所有 Pod 的 CPU 请求总和不能超过 1 cpu。
- 在该命名空间中所有 Pod 的 CPU 限制总和不能超过 2 cpu。
请阅读 CPU 的含义
理解 "1 CPU" 在 Kubernetes 中的含义。创建 Pod以下是 Pod 的示例清单：
`admin/resource/quota-mem-cpu-pod.yaml`
apiVersion: v1
kind: Pod
metadata:
  name: quota-mem-cpu-demo
spec:
  containers:
  - name: quota-mem-cpu-demo-ctr
    image: nginx
    resources:
      limits:
        memory: &#34;800Mi&#34;
        cpu: &#34;800m&#34;
      requests:
        memory: &#34;600Mi&#34;
        cpu: &#34;400m&#34;
创建 Pod：
kubectl apply -f https://k8s.io/examples/admin/resource/quota-mem-cpu-pod.yaml --namespace=quota-mem-cpu-example
确认 Pod 正在运行，并且其容器处于健康状态：
kubectl get pod quota-mem-cpu-demo --namespace=quota-mem-cpu-example
再查看 ResourceQuota 的详情：
kubectl get resourcequota mem-cpu-demo --namespace=quota-mem-cpu-example --output=yaml
输出结果显示了配额以及有多少配额已经被使用。你可以看到 Pod 的内存和 CPU 请求值及限制值没有超过配额。
`status:
  hard:
    limits.cpu: &#34;2&#34;
    limits.memory: 2Gi
    requests.cpu: &#34;1&#34;
    requests.memory: 1Gi
  used:
    limits.cpu: 800m
    limits.memory: 800Mi
    requests.cpu: 400m
    requests.memory: 600Mi
`如果有 `jq` 工具的话，你可以通过（使用 JSONPath）
直接查询 `used` 字段的值，并且输出整齐的 JSON 格式。kubectl get resourcequota mem-cpu-demo --namespace=quota-mem-cpu-example -o jsonpath=&#39;{ .status.used }&#39; | jq .
尝试创建第二个 Pod以下为第二个 Pod 的清单：
`admin/resource/quota-mem-cpu-pod-2.yaml`
apiVersion: v1
kind: Pod
metadata:
  name: quota-mem-cpu-demo-2
spec:
  containers:
  - name: quota-mem-cpu-demo-2-ctr
    image: redis
    resources:
      limits:
        memory: &#34;1Gi&#34;
        cpu: &#34;800m&#34;
      requests:
        memory: &#34;700Mi&#34;
        cpu: &#34;400m&#34;
在清单中，你可以看到 Pod 的内存请求为 700 MiB。
请注意新的内存请求与已经使用的内存请求之和超过了内存请求的配额：
600 MiB + 700 MiB > 1 GiB。
尝试创建 Pod：
kubectl apply -f https://k8s.io/examples/admin/resource/quota-mem-cpu-pod-2.yaml --namespace=quota-mem-cpu-example
第二个 Pod 不能被创建成功。输出结果显示创建第二个 Pod 会导致内存请求总量超过内存请求配额。
`Error from server (Forbidden): error when creating &#34;examples/admin/resource/quota-mem-cpu-pod-2.yaml&#34;:
pods &#34;quota-mem-cpu-demo-2&#34; is forbidden: exceeded quota: mem-cpu-demo,
requested: requests.memory=700Mi,used: requests.memory=600Mi, limited: requests.memory=1Gi
`讨论如你在本练习中所见，你可以用 ResourceQuota 限制命名空间中所有 Pod 的内存请求总量。
同样你也可以限制内存限制总量、CPU 请求总量、CPU 限制总量。
除了可以管理命名空间资源使用的总和，如果你想限制单个 Pod，或者限制这些 Pod 中的容器资源，
可以使用 LimitRange
实现这类的功能。#### 说明：使用就地调整 Pod 大小时，
资源配额限制将应用于调整后的值。
如果调整大小会导致命名空间超出其配额限制，则调整操作将被拒绝，Pod 的资源将保持不变。清理删除你的命名空间：
kubectl delete namespace quota-mem-cpu-example
接下来集群管理员参考为命名空间配置默认内存请求和限制为命名空间配置默认 CPU 请求和限制为命名空间配置内存限制的最小值和最大值为命名空间配置 CPU 限制的最小值和最大值为命名空间配置 Pod 配额为 API 对象配置配额应用开发者参考为容器和 Pod 分配内存资源分配 Pod 级别的 CPU 和内存资源为容器和 Pod 分配 CPU 资源为 Pod 配置服务质量## 反馈此页是否对你有帮助？
是
否感谢反馈。如果你有一个关于如何使用 Kubernetes 的具体问题需要答案，可以访问
Stack Overflow.
如果需要，请在 GitHub 仓库 上登记新的问题
报告问题
或者
提出改进建议.最后修改 February 24, 2026 at 6:29 PM PST: [zh-cn]sync quota-memory-cpu-namespace (8a4167346f)