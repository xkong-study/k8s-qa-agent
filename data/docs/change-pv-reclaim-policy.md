# 更改 PersistentVolume 的回收策略

**来源**: https://kubernetes.io/zh-cn/docs/tasks/administer-cluster/change-pv-reclaim-policy/

---

Kubernetes 文档任务管理集群- 更改 PersistentVolume 的回收策略
# 更改 PersistentVolume 的回收策略本文展示了如何更改 Kubernetes PersistentVolume 的回收策略。
准备开始你必须拥有一个 Kubernetes 的集群，且必须配置 kubectl 命令行工具让其与你的集群通信。
建议运行本教程的集群至少有两个节点，且这两个节点不能作为控制平面主机。
如果你还没有集群，你可以通过 Minikube
构建一个你自己的集群，或者你可以使用下面的 Kubernetes 练习环境之一：iximiuz LabsKillercodaKodeKloud要获知版本信息，请输入 `kubectl version`.为什么要更改 PersistentVolume 的回收策略PersistentVolumes 可以有多种回收策略，包括 "Retain"、"Recycle" 和 "Delete"。
对于动态配置的 PersistentVolumes 来说，默认回收策略为 "Delete"。
这表示当用户删除对应的 PersistentVolumeClaim 时，动态配置的 volume 将被自动删除。
如果 volume 包含重要数据时，这种自动行为可能是不合适的。
那种情况下，更适合使用 "Retain" 策略。
使用 "Retain" 时，如果用户删除 PersistentVolumeClaim，对应的 PersistentVolume 不会被删除。
相反，它将变为 Released 状态，表示所有的数据可以被手动恢复。
更改 PersistentVolume 的回收策略列出你集群中的 PersistentVolumes
kubectl get pv
输出类似于这样：
`NAME                                       CAPACITY   ACCESSMODES   RECLAIMPOLICY   STATUS    CLAIM             STORAGECLASS     REASON    AGE
pvc-b6efd8da-b7b5-11e6-9d58-0ed433a7dd94   4Gi        RWO           Delete          Bound     default/claim1    manual                     10s
pvc-b95650f8-b7b5-11e6-9d58-0ed433a7dd94   4Gi        RWO           Delete          Bound     default/claim2    manual                     6s
pvc-bb3ca71d-b7b5-11e6-9d58-0ed433a7dd94   4Gi        RWO           Delete          Bound     default/claim3    manual                     3s
`这个列表同样包含了绑定到每个卷的 claims 名称，以便更容易的识别动态配置的卷。
选择你的 PersistentVolumes 中的一个并更改它的回收策略：
kubectl patch pv &lt;your-pv-name&gt; -p &#39;{&#34;spec&#34;:{&#34;persistentVolumeReclaimPolicy&#34;:&#34;Retain&#34;}}&#39;
这里的 `&lt;your-pv-name>` 是你选择的 PersistentVolume 的名字。#### 说明：在 Windows 系统上，你必须对包含空格的 JSONPath 模板加双引号（而不是像上面
一样为 Bash 环境使用的单引号）。这也意味着你必须使用单引号或者转义的双引号
来处理模板中的字面值。例如：
kubectl patch pv &lt;your-pv-name&gt; -p &#34;{\&#34;spec\&#34;:{\&#34;persistentVolumeReclaimPolicy\&#34;:\&#34;Retain\&#34;}}&#34;
验证你选择的 PersistentVolume 拥有正确的策略：
kubectl get pv
输出类似于这样：
`NAME                                       CAPACITY   ACCESSMODES   RECLAIMPOLICY   STATUS    CLAIM             STORAGECLASS     REASON    AGE
pvc-b6efd8da-b7b5-11e6-9d58-0ed433a7dd94   4Gi        RWO           Delete          Bound     default/claim1    manual                     40s
pvc-b95650f8-b7b5-11e6-9d58-0ed433a7dd94   4Gi        RWO           Delete          Bound     default/claim2    manual                     36s
pvc-bb3ca71d-b7b5-11e6-9d58-0ed433a7dd94   4Gi        RWO           Retain          Bound     default/claim3    manual                     33s
`在前面的输出中，你可以看到绑定到申领 `default/claim3` 的卷的回收策略为 `Retain`。
当用户删除申领 `default/claim3` 时，它不会被自动删除。接下来进一步了解 PersistentVolumes进一步了解 PersistentVolumeClaims参考PersistentVolume注意 PersistentVolume 的 `.spec.persistentVolumeReclaimPolicy`
字段。PersistentVolumeClaim## 反馈此页是否对你有帮助？
是
否感谢反馈。如果你有一个关于如何使用 Kubernetes 的具体问题需要答案，可以访问
Stack Overflow.
如果需要，请在 GitHub 仓库 上登记新的问题
报告问题
或者
提出改进建议.最后修改 June 08, 2026 at 6:28 PM PST: sync change-pv-reclaim-policy cpu-management-policies topology-manager (a532adf0bc)