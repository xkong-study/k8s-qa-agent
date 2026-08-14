# 改变默认 StorageClass

**来源**: https://kubernetes.io/zh-cn/docs/tasks/administer-cluster/change-default-storage-class/

---

Kubernetes 文档任务管理集群- 改变默认 StorageClass
# 改变默认 StorageClass本文展示了如何改变默认的 Storage Class，它用于为没有特殊需求的 PersistentVolumeClaims 配置 volumes。
准备开始你必须拥有一个 Kubernetes 的集群，且必须配置 kubectl 命令行工具让其与你的集群通信。
建议运行本教程的集群至少有两个节点，且这两个节点不能作为控制平面主机。
如果你还没有集群，你可以通过 Minikube
构建一个你自己的集群，或者你可以使用下面的 Kubernetes 练习环境之一：iximiuz LabsKillercodaKodeKloud要获知版本信息，请输入 `kubectl version`.为什么要改变默认存储类？取决于安装模式，你的 Kubernetes 集群可能和一个被标记为默认的已有 StorageClass 一起部署。
这个默认的 StorageClass 以后将被用于动态的为没有特定存储类需求的 PersistentVolumeClaims
配置存储。更多细节请查看
PersistentVolumeClaim 文档。预先安装的默认 StorageClass 可能不能很好的适应你期望的工作负载；例如，它配置的存储可能太过昂贵。
如果是这样的话，你可以改变默认 StorageClass，或者完全禁用它以防止动态配置存储。
删除默认 StorageClass 可能行不通，因为它可能会被你集群中的扩展管理器自动重建。
请查阅你的安装文档中关于扩展管理器的细节，以及如何禁用单个扩展。
改变默认 StorageClass列出你的集群中的 StorageClass：
kubectl get storageclass
输出类似这样：
NAME                 PROVISIONER               AGE
standard (default)   kubernetes.io/gce-pd      1d
gold                 kubernetes.io/gce-pd      1d
默认 StorageClass 以 `(default)` 标记。标记默认 StorageClass 非默认：
默认 StorageClass 的注解 `storageclass.kubernetes.io/is-default-class` 设置为 `true`。
注解的其它任意值或者缺省值将被解释为 `false`。要标记一个 StorageClass 为非默认的，你需要改变它的值为 `false`：kubectl patch storageclass standard -p &#39;{&#34;metadata&#34;: {&#34;annotations&#34;:{&#34;storageclass.kubernetes.io/is-default-class&#34;:&#34;false&#34;}}}&#39;
这里的 `standard` 是你选择的 StorageClass 的名字。标记一个 StorageClass 为默认的：
和前面的步骤类似，你需要添加/设置注解 `storageclass.kubernetes.io/is-default-class=true`。kubectl patch storageclass &lt;your-class-name&gt; -p &#39;{&#34;metadata&#34;: {&#34;annotations&#34;:{&#34;storageclass.kubernetes.io/is-default-class&#34;:&#34;true&#34;}}}&#39;
请注意，你可以将多个 `StorageClass` 标记为默认值。
如果存在多个被标记为默认的 `StorageClass`，对于未明确指定 `storageClassName`
的 `PersistentVolumeClaim`，将使用最近创建的默认 `StorageClass` 进行创建。
当带有指定 `volumeName` 的 `PersistentVolumeClaim` 被创建时，如果静态卷的
`storageClassName` 与 `PersistentVolumeClaim` 上的 `StorageClass` 不匹配，
则该 `PersistentVolumeClaim` 将保持在待处理状态。验证你选用的 StorageClass 为默认的：
kubectl get storageclass
输出类似这样：
`NAME             PROVISIONER               AGE
standard         kubernetes.io/gce-pd      1d
gold (default)   kubernetes.io/gce-pd      1d
`接下来进一步了解 PersistentVolume。## 反馈此页是否对你有帮助？
是
否感谢反馈。如果你有一个关于如何使用 Kubernetes 的具体问题需要答案，可以访问
Stack Overflow.
如果需要，请在 GitHub 仓库 上登记新的问题
报告问题
或者
提出改进建议.最后修改 February 15, 2025 at 3:42 PM PST: [zh-cn]sync change-default-storage-class (65f333a388)