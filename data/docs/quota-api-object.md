# 配置 API 对象配额

**来源**: https://kubernetes.io/zh-cn/docs/tasks/administer-cluster/quota-api-object/

---

Kubernetes 文档任务管理集群- 配置 API 对象配额
# 配置 API 对象配额本文讨论如何为 API 对象配置配额，包括 PersistentVolumeClaim 和 Service。
配额限制了可以在命名空间中创建的特定类型对象的数量。
你可以在 ResourceQuota
对象中指定配额。准备开始你必须拥有一个 Kubernetes 的集群，且必须配置 kubectl 命令行工具让其与你的集群通信。
建议运行本教程的集群至少有两个节点，且这两个节点不能作为控制平面主机。
如果你还没有集群，你可以通过 Minikube
构建一个你自己的集群，或者你可以使用下面的 Kubernetes 练习环境之一：iximiuz LabsKillercodaKodeKloud要获知版本信息，请输入 `kubectl version`.创建命名空间 创建一个命名空间以便本例中创建的资源和集群中的其余部分相隔离。
kubectl create namespace quota-object-example
创建 ResourceQuota 下面是一个 ResourceQuota 对象的配置文件：
`admin/resource/quota-objects.yaml`
apiVersion: v1
kind: ResourceQuota
metadata:
  name: object-quota-demo
spec:
  hard:
    persistentvolumeclaims: &#34;1&#34;
    services.loadbalancers: &#34;2&#34;
    services.nodeports: &#34;0&#34;
创建 ResourceQuota：
kubectl apply -f https://k8s.io/examples/admin/resource/quota-objects.yaml --namespace=quota-object-example
查看 ResourceQuota 的详细信息：
kubectl get resourcequota object-quota-demo --namespace=quota-object-example --output=yaml
输出结果表明在 quota-object-example 命名空间中，至多只能有一个 PersistentVolumeClaim，
最多两个 LoadBalancer 类型的服务，不能有 NodePort 类型的服务。
status:
  hard:
    persistentvolumeclaims: &#34;1&#34;
    services.loadbalancers: &#34;2&#34;
    services.nodeports: &#34;0&#34;
  used:
    persistentvolumeclaims: &#34;0&#34;
    services.loadbalancers: &#34;0&#34;
    services.nodeports: &#34;0&#34;
创建 PersistentVolumeClaim 下面是一个 PersistentVolumeClaim 对象的配置文件：
`admin/resource/quota-objects-pvc.yaml`
apiVersion: v1
kind: PersistentVolumeClaim
metadata:
  name: pvc-quota-demo
spec:
  storageClassName: manual
  accessModes:
    - ReadWriteOnce
  resources:
    requests:
      storage: 3Gi
创建 PersistentVolumeClaim：
kubectl apply -f https://k8s.io/examples/admin/resource/quota-objects-pvc.yaml --namespace=quota-object-example
确认已创建完 PersistentVolumeClaim：
kubectl get persistentvolumeclaims --namespace=quota-object-example
输出信息表明 PersistentVolumeClaim 存在并且处于 Pending 状态：
`NAME             STATUS
pvc-quota-demo   Pending
`尝试创建第二个 PersistentVolumeClaim 下面是第二个 PersistentVolumeClaim 的配置文件：
`admin/resource/quota-objects-pvc-2.yaml`
apiVersion: v1
kind: PersistentVolumeClaim
metadata:
  name: pvc-quota-demo-2
spec:
  storageClassName: manual
  accessModes:
    - ReadWriteOnce
  resources:
    requests:
      storage: 4Gi
尝试创建第二个 PersistentVolumeClaim：
kubectl apply -f https://k8s.io/examples/admin/resource/quota-objects-pvc-2.yaml --namespace=quota-object-example
输出信息表明第二个 PersistentVolumeClaim 没有创建成功，因为这会超出命名空间的配额。
`persistentvolumeclaims &#34;pvc-quota-demo-2&#34; is forbidden:
exceeded quota: object-quota-demo, requested: persistentvolumeclaims=1,
used: persistentvolumeclaims=1, limited: persistentvolumeclaims=1
`说明 下面这些字符串可被用来标识那些能被配额限制的 API 资源：
字符串API 对象"pods"Pod"services"Service"replicationcontrollers"ReplicationController"resourcequotas"ResourceQuota"secrets"Secret"configmaps"ConfigMap"persistentvolumeclaims"PersistentVolumeClaim"services.nodeports"NodePort 类型的 Service"services.loadbalancers"LoadBalancer 类型的 Service清理 删除你的命名空间：
kubectl delete namespace quota-object-example
接下来集群管理员参考 为命名空间配置默认的内存请求和限制为命名空间配置默认的 CPU 请求和限制为命名空间配置内存的最小和最大限制为命名空间配置 CPU 的最小和最大限制为命名空间配置 CPU 和内存配额为命名空间配置 Pod 配额应用开发者参考 为容器和 Pod 分配内存资源为容器和 Pod 分配 CPU 资源分配 Pod 级别的 CPU 和内存资源为 Pod 配置服务质量## 反馈此页是否对你有帮助？
是
否感谢反馈。如果你有一个关于如何使用 Kubernetes 的具体问题需要答案，可以访问
Stack Overflow.
如果需要，请在 GitHub 仓库 上登记新的问题
报告问题
或者
提出改进建议.最后修改 December 24, 2024 at 8:45 PM PST: [zh-cn]sync manage-resources-containers quota-api-object (b280c0d40e)