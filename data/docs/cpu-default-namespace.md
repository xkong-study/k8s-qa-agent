# 为命名空间配置默认的 CPU 请求和限制

**来源**: https://kubernetes.io/zh-cn/docs/tasks/administer-cluster/manage-resources/cpu-default-namespace/

---

Kubernetes 文档任务管理集群管理内存、CPU 和 API 资源- 为命名空间配置默认的 CPU 请求和限制
# 为命名空间配置默认的 CPU 请求和限制为命名空间定义默认的 CPU 资源限制，在该命名空间中每个新建的 Pod 都会被配置上 CPU 资源限制。本章介绍如何为命名空间配置默认的 CPU 请求和限制。一个 Kubernetes 集群可被划分为多个命名空间。
如果你在具有默认 CPU 限制
的命名空间内创建一个 Pod，并且这个 Pod 中任何容器都没有声明自己的 CPU 限制，
那么控制面会为容器设定默认的 CPU 限制。Kubernetes 在一些特定情况还可以设置默认的 CPU 请求，本文后续章节将会对其进行解释。
准备开始你必须拥有一个 Kubernetes 的集群，且必须配置 kubectl 命令行工具让其与你的集群通信。
建议运行本教程的集群至少有两个节点，且这两个节点不能作为控制平面主机。
如果你还没有集群，你可以通过 Minikube
构建一个你自己的集群，或者你可以使用下面的 Kubernetes 练习环境之一：iximiuz LabsKillercodaKodeKloud在你的集群里你必须要有创建命名空间的权限。
如果你还不熟悉 Kubernetes 中 1.0 CPU 的含义，
请阅读 CPU 的含义。创建命名空间创建一个命名空间，以便本练习中创建的资源和集群的其余部分相隔离。
kubectl create namespace default-cpu-example
创建 LimitRange 和 Pod以下为 LimitRange 的示例清单。
清单中声明了默认 CPU 请求和默认 CPU 限制。`admin/resource/cpu-defaults.yaml`
apiVersion: v1
kind: LimitRange
metadata:
  name: cpu-limit-range
spec:
  limits:
  - default:
      cpu: 1
    defaultRequest:
      cpu: 0.5
    type: Container
在命名空间 default-cpu-example 中创建 LimitRange 对象：
kubectl apply -f https://k8s.io/examples/admin/resource/cpu-defaults.yaml --namespace=default-cpu-example
现在如果你在 default-cpu-example 命名空间中创建一个 Pod，
并且该 Pod 中所有容器都没有声明自己的 CPU 请求和 CPU 限制，
控制面会将 CPU 的默认请求值 0.5 和默认限制值 1 应用到 Pod 上。
以下为只包含一个容器的 Pod 的清单。该容器没有声明 CPU 请求和限制。
`admin/resource/cpu-defaults-pod.yaml`
apiVersion: v1
kind: Pod
metadata:
  name: default-cpu-demo
spec:
  containers:
  - name: default-cpu-demo-ctr
    image: nginx
创建 Pod。
kubectl apply -f https://k8s.io/examples/admin/resource/cpu-defaults-pod.yaml --namespace=default-cpu-example
查看该 Pod 的声明：
kubectl get pod default-cpu-demo --output=yaml --namespace=default-cpu-example
输出显示该 Pod 的唯一的容器有 500m `cpu` 的 CPU 请求和 1 `cpu` 的 CPU 限制。
这些是 LimitRange 声明的默认值。containers:
- image: nginx
  imagePullPolicy: Always
  name: default-cpu-demo-ctr
  resources:
    limits:
      cpu: &#34;1&#34;
    requests:
      cpu: 500m
你只声明容器的限制，而不声明请求会怎么样？以下为只包含一个容器的 Pod 的清单。该容器声明了 CPU 限制，而没有声明 CPU 请求。
`admin/resource/cpu-defaults-pod-2.yaml`
apiVersion: v1
kind: Pod
metadata:
  name: default-cpu-demo-2
spec:
  containers:
  - name: default-cpu-demo-2-ctr
    image: nginx
    resources:
      limits:
        cpu: &#34;1&#34;
创建 Pod：
kubectl apply -f https://k8s.io/examples/admin/resource/cpu-defaults-pod-2.yaml --namespace=default-cpu-example
查看你所创建的 Pod 的规约：`kubectl get pod default-cpu-demo-2 --output=yaml --namespace=default-cpu-example
`输出显示该容器的 CPU 请求和 CPU 限制设置相同。注意该容器没有被指定默认的 CPU 请求值 0.5 `cpu`：`resources:
  limits:
    cpu: &#34;1&#34;
  requests:
    cpu: &#34;1&#34;
`你只声明容器的请求，而不声明它的限制会怎么样？这里给出了包含一个容器的 Pod 的示例清单。该容器声明了 CPU 请求，而没有声明 CPU 限制。
`admin/resource/cpu-defaults-pod-3.yaml`
apiVersion: v1
kind: Pod
metadata:
  name: default-cpu-demo-3
spec:
  containers:
  - name: default-cpu-demo-3-ctr
    image: nginx
    resources:
      requests:
        cpu: &#34;0.75&#34;
创建 Pod：
kubectl apply -f https://k8s.io/examples/admin/resource/cpu-defaults-pod-3.yaml --namespace=default-cpu-example
查看你所创建的 Pod 的规约：
`kubectl get pod default-cpu-demo-3 --output=yaml --namespace=default-cpu-example
`输出显示你所创建的 Pod 中，容器的 CPU 请求为 Pod 清单中声明的值。
然而同一容器的 CPU 限制被设置为 1 `cpu`，此值是该命名空间的默认 CPU 限制值。`resources:
  limits:
    cpu: &#34;1&#34;
  requests:
    cpu: 750m
`默认 CPU 限制和请求的动机如果你的命名空间设置了 CPU 资源配额，
为 CPU 限制设置一个默认值会很有帮助。
以下是 CPU 资源配额对命名空间的施加的两条限制：- 命名空间中运行的每个 Pod 中的容器都必须有 CPU 限制。

- CPU 限制用来在 Pod 被调度到的节点上执行资源预留。

预留给命名空间中所有 Pod 使用的 CPU 总量不能超过规定的限制。
当你添加 LimitRange 时：
如果该命名空间中的任何 Pod 的容器未指定 CPU 限制，
控制面将默认 CPU 限制应用于该容器，
这样 Pod 可以在受到 CPU ResourceQuota 限制的命名空间中运行。
清理删除你的命名空间：
kubectl delete namespace default-cpu-example
接下来集群管理员参考为命名空间配置默认内存请求和限制为命名空间配置内存限制的最小值和最大值为命名空间配置 CPU 限制的最小值和最大值为命名空间配置内存和 CPU 配额为命名空间配置 Pod 配额为 API 对象配置配额应用开发者参考为容器和 Pod 分配内存资源为容器和 Pod 分配 CPU 资源分配 Pod 级 CPU 和内存资源为 Pod 配置服务质量## 反馈此页是否对你有帮助？
是
否感谢反馈。如果你有一个关于如何使用 Kubernetes 的具体问题需要答案，可以访问
Stack Overflow.
如果需要，请在 GitHub 仓库 上登记新的问题
报告问题
或者
提出改进建议.最后修改 December 17, 2024 at 10:59 PM PST: [zh-cn] sync cpu-default-namespace.md (10c46dd315)