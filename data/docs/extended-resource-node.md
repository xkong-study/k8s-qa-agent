# 为节点发布扩展资源

**来源**: https://kubernetes.io/zh-cn/docs/tasks/administer-cluster/extended-resource-node/

---

Kubernetes 文档任务管理集群- 为节点发布扩展资源
# 为节点发布扩展资源本文展示了如何为节点指定扩展资源（Extended Resource）。
扩展资源允许集群管理员发布节点级别的资源，这些资源在不进行发布的情况下无法被 Kubernetes 感知。
准备开始你必须拥有一个 Kubernetes 的集群，且必须配置 kubectl 命令行工具让其与你的集群通信。
建议运行本教程的集群至少有两个节点，且这两个节点不能作为控制平面主机。
如果你还没有集群，你可以通过 Minikube
构建一个你自己的集群，或者你可以使用下面的 Kubernetes 练习环境之一：iximiuz LabsKillercodaKodeKloud要获知版本信息，请输入 `kubectl version`.获取你的节点名称kubectl get nodes
选择一个节点用于此练习。
在你的一个节点上发布一种新的扩展资源为在一个节点上发布一种新的扩展资源，需要发送一个 HTTP PATCH 请求到 Kubernetes API server。
例如：假设你的一个节点上带有四个 dongle 资源。
下面是一个 PATCH 请求的示例，该请求为你的节点发布四个 dongle 资源。
`PATCH /api/v1/nodes/&lt;your-node-name&gt;/status HTTP/1.1
Accept: application/json
Content-Type: application/json-patch+json
Host: k8s-master:8080

[
  {
    &#34;op&#34;: &#34;add&#34;,
    &#34;path&#34;: &#34;/status/capacity/example.com~1dongle&#34;,
    &#34;value&#34;: &#34;4&#34;
  }
]
`注意：Kubernetes 不需要了解 dongle 资源的含义和用途。
前面的 PATCH 请求告诉 Kubernetes 你的节点拥有四个你称之为 dongle 的东西。
启动一个代理（proxy），以便你可以很容易地向 Kubernetes API server 发送请求：
kubectl proxy
在另一个命令窗口中，发送 HTTP PATCH 请求。 用你的节点名称替换 `&lt;your-node-name>`：curl --header &#34;Content-Type: application/json-patch+json&#34; \
  --request PATCH \
  --data &#39;[{&#34;op&#34;: &#34;add&#34;, &#34;path&#34;: &#34;/status/capacity/example.com~1dongle&#34;, &#34;value&#34;: &#34;4&#34;}]&#39; \
  http://localhost:8001/api/v1/nodes/&lt;your-node-name&gt;/status
#### 说明：在前面的请求中，`~1` 为 patch 路径中 “/” 符号的编码。
JSON-Patch 中的操作路径值被解析为 JSON 指针。
更多细节，请查看 IETF RFC 6901 的第 3 节。输出显示该节点的 dongle 资源容量（capacity）为 4：
`&#34;capacity&#34;: {
  &#34;cpu&#34;: &#34;2&#34;,
  &#34;memory&#34;: &#34;2049008Ki&#34;,
  &#34;example.com/dongle&#34;: &#34;4&#34;,
`描述你的节点：
`kubectl describe node &lt;your-node-name&gt;
`输出再次展示了 dongle 资源：
Capacity:
  cpu: 2
  memory: 2049008Ki
  example.com/dongle: 4
现在，应用开发者可以创建请求一定数量 dongle 资源的 Pod 了。
参见将扩展资源分配给容器。讨论扩展资源类似于内存和 CPU 资源。例如，正如一个节点拥有一定数量的内存和 CPU 资源，
它们被节点上运行的所有组件共享，该节点也可以拥有一定数量的 dongle 资源，
这些资源同样被节点上运行的所有组件共享。
此外，正如应用开发者可以创建请求一定数量的内存和 CPU 资源的 Pod，
他们也可以创建请求一定数量 dongle 资源的 Pod。
扩展资源对 Kubernetes 是不透明的。Kubernetes 不知道扩展资源含义相关的任何信息。
Kubernetes 只了解一个节点拥有一定数量的扩展资源。
扩展资源必须以整形数量进行发布。
例如，一个节点可以发布 4 个 dongle 资源，但是不能发布 4.5 个。
存储示例假设一个节点拥有一种特殊类型的磁盘存储，其容量为 800 GiB。
你可以为该特殊存储创建一个名称，如 `example.com/special-storage`。
然后你就可以按照一定规格的块（如 100 GiB）对其进行发布。
在这种情况下，你的节点将会通知它拥有八个 `example.com/special-storage` 类型的资源。Capacity:
 ...
 example.com/special-storage: 8
如果你想要允许针对特殊存储任意（数量）的请求，你可以按照 1 字节大小的块来发布特殊存储。
在这种情况下，你将会发布 800Gi 数量的 example.com/special-storage 类型的资源。
Capacity:
 ...
 example.com/special-storage:  800Gi
然后，容器就能够请求任意数量（多达 800Gi）字节的特殊存储。
Capacity:
 ...
 example.com/special-storage:  800Gi
清理这里是一个从节点移除 dongle 资源发布的 PATCH 请求。
`PATCH /api/v1/nodes/&lt;your-node-name&gt;/status HTTP/1.1
Accept: application/json
Content-Type: application/json-patch+json
Host: k8s-master:8080

[
  {
    &#34;op&#34;: &#34;remove&#34;,
    &#34;path&#34;: &#34;/status/capacity/example.com~1dongle&#34;,
  }
]
`启动一个代理，以便你可以很容易地向 Kubernetes API 服务器发送请求：
kubectl proxy
在另一个命令窗口中，发送 HTTP PATCH 请求。用你的节点名称替换 `&lt;your-node-name>`：curl --header &#34;Content-Type: application/json-patch+json&#34; \
  --request PATCH \
  --data &#39;[{&#34;op&#34;: &#34;remove&#34;, &#34;path&#34;: &#34;/status/capacity/example.com~1dongle&#34;}]&#39; \
  http://localhost:8001/api/v1/nodes/&lt;your-node-name&gt;/status
验证 dongle 资源的发布已经被移除：
`kubectl describe node &lt;your-node-name&gt; | grep dongle
`(你应该看不到任何输出)
接下来针对应用开发人员将扩展资源分配给容器通过 DRA 为节点分配扩展资源针对集群管理员为名字空间配置最小和最大内存约束为名字空间配置最小和最大 CPU 约束通过 DRA 为节点分配扩展资源## 反馈此页是否对你有帮助？
是
否感谢反馈。如果你有一个关于如何使用 Kubernetes 的具体问题需要答案，可以访问
Stack Overflow.
如果需要，请在 GitHub 仓库 上登记新的问题
报告问题
或者
提出改进建议.最后修改 August 29, 2025 at 1:52 PM PST: [zh-cn]sync extended-resource-node.md (70adb7d688)