# 在集群中使用级联删除

**来源**: https://kubernetes.io/zh-cn/docs/tasks/administer-cluster/use-cascading-deletion/

---

Kubernetes 文档任务管理集群- 在集群中使用级联删除
# 在集群中使用级联删除本页面向你展示如何设置在你的集群执行垃圾收集
时要使用的级联删除
类型。准备开始你必须拥有一个 Kubernetes 的集群，且必须配置 kubectl 命令行工具让其与你的集群通信。
建议运行本教程的集群至少有两个节点，且这两个节点不能作为控制平面主机。
如果你还没有集群，你可以通过 Minikube
构建一个你自己的集群，或者你可以使用下面的 Kubernetes 练习环境之一：iximiuz LabsKillercodaKodeKloud你还需要创建一个 Deployment 示例
以试验不同类型的级联删除。你需要为每种级联删除类型来重建 Deployment。检查 Pod 上的属主引用 检查确认你的 Pods 上存在 `ownerReferences` 字段：kubectl get pods -l app=nginx --output=yaml
输出中包含 `ownerReferences` 字段，类似这样：apiVersion: v1
    ...
    ownerReferences:
    - apiVersion: apps/v1
      blockOwnerDeletion: true
      controller: true
      kind: ReplicaSet
      name: nginx-deployment-6b474476c4
      uid: 4fdcd81c-bd5d-41f7-97af-3a3b759af9a7
    ...
使用前台级联删除 默认情况下，Kubernetes 使用后台级联删除
以删除依赖某对象的其他对象。取决于你的集群所运行的 Kubernetes 版本，
你可以使用 `kubectl` 或者 Kubernetes API 来切换到前台级联删除。要获知版本信息，请输入 `kubectl version`.你可以使用 `kubectl` 或者 Kubernetes API 来基于前台级联删除来删除对象。使用 kubectl运行下面的命令：
kubectl delete deployment nginx-deployment --cascade=foreground
使用 Kubernetes API启动一个本地代理会话：
kubectl proxy --port=8080
使用 `curl` 来触发删除操作：curl -X DELETE localhost:8080/apis/apps/v1/namespaces/default/deployments/nginx-deployment \
    -d &#39;{&#34;kind&#34;:&#34;DeleteOptions&#34;,&#34;apiVersion&#34;:&#34;v1&#34;,&#34;propagationPolicy&#34;:&#34;Foreground&#34;}&#39; \
    -H &#34;Content-Type: application/json&#34;
输出中包含 `foregroundDeletion` finalizer，
类似这样：`&#34;kind&#34;: &#34;Deployment&#34;,
&#34;apiVersion&#34;: &#34;apps/v1&#34;,
&#34;metadata&#34;: {
    &#34;name&#34;: &#34;nginx-deployment&#34;,
    &#34;namespace&#34;: &#34;default&#34;,
    &#34;uid&#34;: &#34;d1ce1b02-cae8-4288-8a53-30e84d8fa505&#34;,
    &#34;resourceVersion&#34;: &#34;1363097&#34;,
    &#34;creationTimestamp&#34;: &#34;2021-07-08T20:24:37Z&#34;,
    &#34;deletionTimestamp&#34;: &#34;2021-07-08T20:27:39Z&#34;,
    &#34;finalizers&#34;: [
      &#34;foregroundDeletion&#34;
    ]
    ...
`使用后台级联删除创建一个 Deployment 示例。基于你的集群所运行的 Kubernetes 版本，使用 `kubectl` 或者 Kubernetes API 来删除 Deployment。要获知版本信息，请输入 `kubectl version`.你可以使用 `kubectl` 或者 Kubernetes API 来执行后台级联删除方式的对象删除操作。Kubernetes 默认采用后台级联删除方式，如果你在运行下面的命令时不指定
`--cascade` 标志或者 `propagationPolicy` 参数时，用这种方式来删除对象。使用 kubectl运行下面的命令：
kubectl delete deployment nginx-deployment --cascade=background
使用 Kubernetes API启动一个本地代理会话：
kubectl proxy --port=8080
使用 `curl` 来触发删除操作：curl -X DELETE localhost:8080/apis/apps/v1/namespaces/default/deployments/nginx-deployment \
    -d &#39;{&#34;kind&#34;:&#34;DeleteOptions&#34;,&#34;apiVersion&#34;:&#34;v1&#34;,&#34;propagationPolicy&#34;:&#34;Background&#34;}&#39; \
    -H &#34;Content-Type: application/json&#34;
输出类似于：
`&#34;kind&#34;: &#34;Status&#34;,
&#34;apiVersion&#34;: &#34;v1&#34;,
...
&#34;status&#34;: &#34;Success&#34;,
&#34;details&#34;: {
    &#34;name&#34;: &#34;nginx-deployment&#34;,
    &#34;group&#34;: &#34;apps&#34;,
    &#34;kind&#34;: &#34;deployments&#34;,
    &#34;uid&#34;: &#34;cc9eefb9-2d49-4445-b1c1-d261c9396456&#34;
}
`删除属主对象和孤立的依赖对象 默认情况下，当你告诉 Kubernetes 删除某个对象时，
控制器 也会删除依赖该对象
的其他对象。
取决于你的集群所运行的 Kubernetes 版本，你也可以使用 `kubectl` 或者 Kubernetes
API 来让 Kubernetes 孤立 这些依赖对象。要获知版本信息，请输入 `kubectl version`.使用 kubectl运行下面的命令：
kubectl delete deployment nginx-deployment --cascade=orphan
使用 Kubernetes API启动一个本地代理会话：
kubectl proxy --port=8080
使用 `curl` 来触发删除操作：curl -X DELETE localhost:8080/apis/apps/v1/namespaces/default/deployments/nginx-deployment \
    -d &#39;{&#34;kind&#34;:&#34;DeleteOptions&#34;,&#34;apiVersion&#34;:&#34;v1&#34;,&#34;propagationPolicy&#34;:&#34;Orphan&#34;}&#39; \
    -H &#34;Content-Type: application/json&#34;
输出中在 `finalizers` 字段中包含 `orphan`，如下所示：`&#34;kind&#34;: &#34;Deployment&#34;,
&#34;apiVersion&#34;: &#34;apps/v1&#34;,
&#34;namespace&#34;: &#34;default&#34;,
&#34;uid&#34;: &#34;6f577034-42a0-479d-be21-78018c466f1f&#34;,
&#34;creationTimestamp&#34;: &#34;2021-07-09T16:46:37Z&#34;,
&#34;deletionTimestamp&#34;: &#34;2021-07-09T16:47:08Z&#34;,
&#34;deletionGracePeriodSeconds&#34;: 0,
&#34;finalizers&#34;: [
  &#34;orphan&#34;
],
...
`你可以检查 Deployment 所管理的 Pods 仍然处于运行状态：
kubectl get pods -l app=nginx
接下来了解 Kubernetes 中的属主与依赖了解 Kubernetes finalizers了解垃圾收集.## 反馈此页是否对你有帮助？
是
否感谢反馈。如果你有一个关于如何使用 Kubernetes 的具体问题需要答案，可以访问
Stack Overflow.
如果需要，请在 GitHub 仓库 上登记新的问题
报告问题
或者
提出改进建议.最后修改 February 12, 2023 at 11:25 AM PST: [zh-cn]sync some little for tasks (583cf7242f)