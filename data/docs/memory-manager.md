# 控制节点上的内存管理策略

**来源**: https://kubernetes.io/zh-cn/docs/tasks/administer-cluster/memory-manager/

---

Kubernetes 文档任务管理集群- 控制节点上的内存管理策略
# 控制节点上的内存管理策略特性状态：
`Kubernetes v1.32 [stable]`（默认启用）Kubernetes 内存管理器（Memory Manager）为 `Guaranteed`
QoS 类
的 Pods 提供可保证的内存（及大页面）分配能力。内存管理器使用提示生成协议来为 Pod 生成最合适的 NUMA 亲和性配置。
内存管理器将这类亲和性提示输入给中央管理器（即 Topology Manager）。
基于所给的提示和 Topology Manager（拓扑管理器）的策略设置，Pod
或者会被某节点接受，或者被该节点拒绝。
此外，内存管理器还确保 Pod 所请求的内存是从尽量少的 NUMA 节点分配而来。
有关 Pod 内存资源的背景信息，请参阅为容器和 Pod 分配内存资源。准备开始你必须拥有一个 Kubernetes 的集群，且必须配置 kubectl 命令行工具让其与你的集群通信。
建议运行本教程的集群至少有两个节点，且这两个节点不能作为控制平面主机。
如果你还没有集群，你可以通过 Minikube
构建一个你自己的集群，或者你可以使用下面的 Kubernetes 练习环境之一：iximiuz LabsKillercodaKodeKloud你的 Kubernetes 服务器版本必须不低于版本 v1.32.要获知版本信息，请输入 `kubectl version`.如果你运行的是旧版本的 Kubernetes，请查阅你所运行版本的 Kubernetes 文档。资源对齐的前提条件为了使得内存资源与 Pod 规约中所请求的其他资源对齐：
CPU 管理器应该被启用，并且在节点（Node）上要配置合适的 CPU 管理器策略，
参见控制 CPU 管理策略；拓扑管理器要被启用，并且要在节点上配置合适的拓扑管理器策略，
参见控制拓扑管理器策略。Windows 支持特性状态：
`Kubernetes v1.32 [alpha]`（默认禁用）可以通过 `WindowsCPUAndMemoryAffinity` 特性门控启用 Windows 支持，
但这需要容器运行时的支持。在 Windows 上，仅支持
None 和 BestEffort 策略。内存管理器如何运作？ 对于 Linux 节点，内存管理器为 Guaranteed QoS 类中的 Pod 提供可保证的内存（和大页面）分配能力。
若要立即将内存管理器启用，可参照内存管理器配置节中的指南，
之后按将 Pod 放入 Guaranteed QoS 类节中所展示的，
准备并部署一个 `Guaranteed` Pod。内存管理器是一个提示驱动组件（Hint Provider），负责为拓扑管理器提供拓扑提示，
后者根据这些拓扑提示对所请求的资源执行对齐操作。
在 Linux 上，内存管理器也会为 Pod 应用 `cgroups` 设置（具体来说，即 `cpuset.mems`）。
关于 Pod 准入与部署流程的完整流程图如下所示：在这个过程中，内存管理器会更新其内部存储于[节点映射和内存映射][2]中的计数器，
从而管理有保障的内存分配。
如果节点管理员为 kubelet 配置了 `reservedMemory`（参见预留内存配置部分），
则内存管理器会在 kubelet 启动期间激活。此时，kubelet 会更新其节点映射以反映此预留。如果配置了 `Static` 策略，则必须为节点配置预留内存（例如，在
kubelet 配置中使用 `reservedMemory` 配置字段）。在内存管理器运作的语境中，一个重要的话题是对 NUMA 分组的管理。
每当 Pod 的内存请求超出单个 NUMA 节点容量时，内存管理器会尝试创建一个包含多个
NUMA 节点的分组，从而扩展内存容量。
内存管理器配置 其他管理器应已完成配置（请参阅资源对齐前提条件）。
在 kubelet 配置中，将
`memoryManagerPolicy` 配置字段设置为你选择的策略名称。
作为可选操作，可以预留一定数量的内存给系统或者 kubelet 进程以增强节点的稳定性
（预留内存配置）。策略 Kubernetes 内存管理器支持三种策略。你可以通过 kubelet
配置中的 `memoryManagerPolicy` 字段来选择策略；
在 Kubernetes 1.36 版本中，可用的选项包括：`None`（默认）`Static`（仅 Linux）`BestEffort`（仅 Windows）None 策略 这是默认的策略，并且不会以任何方式影响内存分配。该策略的行为好像内存管理器不存在一样。
`None` 策略返回默认的拓扑提示信息。这种特殊的提示会表明拓扑驱动组件（Hint Provider）
（在这里是内存管理器）对任何资源都没有与 NUMA 亲和性关联的偏好。Static 策略 特性状态：
`Kubernetes v1.32 [stable]`（默认启用）此策略仅在 Linux 上受支持。对 `Guaranteed` Pod 而言，`Static` 内存管理器策略会返回拓扑提示信息，
该信息与内存分配有保障的 NUMA 节点集合有关，并且内存管理器还通过更新内部的[节点映射][2]
对象来完成内存预留。对 `BestEffort` 或 `Burstable` Pod 而言，因为不存在对有保障的内存资源的请求，
`Static` 内存管理器策略会返回默认的拓扑提示，并且不会通过内部的[节点映射][2]对象来预留内存。BestEffort 策略 特性状态：
`Kubernetes v1.32 [alpha]`（默认禁用）此策略仅 Windows 上支持。在 Windows 上，NUMA 节点分配方式与 Linux 上不同。
没有机制确保内存访问仅来自特定的 NUMA 节点。
相反，Windows 操作系统调度程序会根据 CPU 分配情况选择最优的 NUMA 节点。
如果 Windows 调度程序认为其他 NUMA 节点更优，它也可能会使用这些节点。
此策略通过内部的“节点映射表”（node map）来追踪可用内存量及请求的内存量。
在进行资源分配之前，内存管理器会尽力确保 NUMA 节点上有足够的可用内存。
这意味着在大多数情况下，内存分配应能按预期正常工作。
预留内存配置 作为管理员，你可以配置节点的预留内存总量。
该预先配置的值随后将用于计算可供 Pod
使用的实际节点可分配内存量。Kubernetes 调度器利用“可分配内存”信息来优化 Pod 调度。
“节点可分配资源”（node allocatable）机制常被节点管理员用于为 kubelet
或操作系统进程预留 Kubernetes 节点系统资源，以确保节点的稳定性。相关的 kubelet 设置包括 `kubeReserved`、`systemReserved` 和 `reservedMemory`。
通过 `reservedMemory` 设置，你可以将预留的总内存进行拆分，并分配到多个 NUMA 节点上。你可以针对每个 NUMA 节点，指定一个以逗号分隔的内存预留列表，其中包含不同类型的内存预留。
你也可以使用分号作为分隔符，指定跨越多个 NUMA 节点的内存预留。
内存管理器（Memory Manager）不会将这些预留内存用于运行容器工作负载。
例如，如果你有一个 NUMA 节点 "NUMA0" 可用内存为 10 GiB，并且你通过 `reservedMemory`
为 NUMA0 预留 `1 Gi` 内存，内存管理器（Memory Manager）将假设仅有 9 GiB 可供 Pod 使用。你可以省略此参数，但你应当注意：所有 NUMA 节点预留内存的总量应当等于节点可分配内存的总量。如果至少一个节点可分配参数不为零，你就需要为至少一个 NUMA 节点指定 `reservedMemory`。
事实上，`evictionHard` 阈值默认等于 `100Mi`，因此如果你使用 `Static` 策略，则必须指定 `reservedMemory`。内存管理器预留内存语法以下是为 kubelet 设置 `reservedMemory` 配置的一些示例。  # 示例 1
  reservedMemory:
  - numaNode: 0 # NUMA 节点索引
    limits:
      memory: &#34;1Gi&#34; # 字节数量
  - numaNode: 1
    limits:
      memory: &#34;2Gi&#34; # 字节数量
  # 示例 2
  reservedMemory:
  - numaNode: 0
    limits:
      &#34;memory&#34;: &#34;512Gi&#34;
  - numaNode: 1
    limits:
      &#34;memory&#34;: &#34;512Gi&#34;
      &#34;hugepages-1Gi&#34;: &#34;2Gi&#34; # 仅适用于 Linux
NUMA 内存预留的约束当你为 `reservedMemory` 指定值时，该值必须与当前生效的 `kubeReserved`
和 `systemReserved` 值兼容，同时也要与你在 `evictionHard` 中设置的 `memory.available` 兼容。$$\begin{equation*}
\sum_{ \textnormal{i} = 0}^{ \textnormal{node count}} { \textit{reservedMemory} [ \textnormal{i} ]} = \textit{kubeReserved} + \textit{systemReserved} + \textit{evictionHard} \, \boxed{\textnormal{memory.available}}
\end{equation*}\\\
\text{where i is an index of a NUMA node}$$如果你不遵守上面的公式，内存管理器会在启动时输出错误信息。
换言之，上述示例 1 表明，对于常规内存（`type=memory`），Kubernetes 总共预留了 `3Gi`，即：`sum(reserved-memory(i)) = reserved-memory(0) + reserved-memory(1) = 1Gi + 2Gi = 3Gi`$$\begin{equation*}
\sum_{ \textnormal{i} = 0}^{ \textnormal{node count}} \textit{reservedMemory}_{ [ \textnormal{i} ] } = \underbrace{\textit{reservedMemory} [ 0 ] + \textit{reservedMemory} [ 1 ] }_{\textnormal{type=memory}}
= 1 \textnormal{GiB} + 2 \textnormal{GiB}
= 3 \textnormal{GiB}
\end{equation*}\\\
\text{where i is an index of a NUMA node}$$以下是与节点可分配资源配置相关的 kubelet 配置设置示例：
  kubeReserved: { cpu: &#34;500m&#34;, memory: &#34;50Mi&#34; } # 半个 CPU，50MiB 内存
  systemReserved: { cpu: &#34;500m&#34;, memory: &#34;256Mi&#34; } # 半个 CPU，256MiB 内存
#### 说明：默认的硬性驱逐阈值是 100MiB，不是零。
请记得在使用 `reservedMemory` 设置要预留的内存量时，加上这个硬性驱逐阈值。
否则 kubelet 不会启动内存管理器，而会输出一个错误信息。以下是一个使用 `reservedMemory` 的正确配置示例：  # 此代码片段依赖于 evictionHard 的默认值。
  memoryManagerPolicy: Static
  kubeReserved: { cpu: &#34;4&#34;, memory: &#34;4Gi&#34; }
  systemReserved: { cpu: &#34;1&#34;, memory: &#34;1Gi&#34; }
  reservedMemory:
  - numaNode: 0
    limits:
      memory: &#34;3Gi&#34;
  - numaNode: 1
    limits:
      memory: &#34;2148Mi&#34; # 3GiB 减去 100MiB
应避免的配置请避免以下配置：
- 重复项：同一个 NUMA 节点或内存类型，但设置了不同的值；
- 为任何一种内存类型设置零值限制；
- 使用机器硬件中不存在的 NUMA 节点 ID；
内存类型名称不是 `memory` 或 `hugepages-&lt;size>`
（对应 `&lt;size>` 的巨页也必须存在）。将 Pod 放入 Guaranteed QoS 类 若所选择的策略不是 `None`，则内存管理器会辨识处于 `Guaranteed` QoS 类中的 Pod。
内存管理器为每个 `Guaranteed` Pod 向拓扑管理器提供拓扑提示信息。
对于不在 `Guaranteed` QoS 类中的其他 Pod，内存管理器向拓扑管理器提供默认的拓扑提示信息。下面的来自 Pod 清单的片段将 Pod 加入到 `Guaranteed` QoS 类中。当 Pod 的 CPU `requests` 等于 `limits` 且为整数值时，Pod 将运行在 `Guaranteed` QoS 类中。spec:
  containers:
  - name: nginx
    image: nginx
    resources:
      limits:
        memory: &#34;200Mi&#34;
        cpu: &#34;2&#34;
        example.com/device: &#34;1&#34;
      requests:
        memory: &#34;200Mi&#34;
        cpu: &#34;2&#34;
        example.com/device: &#34;1&#34;
此外，共享 CPU 的 Pods 在 `requests` 等于 `limits` 值时也运行在 `Guaranteed` QoS 类中。spec:
  containers:
  - name: nginx
    image: nginx
    resources:
      limits:
        memory: &#34;200Mi&#34;
        cpu: &#34;300m&#34;
        example.com/device: &#34;1&#34;
      requests:
        memory: &#34;200Mi&#34;
        cpu: &#34;300m&#34;
        example.com/device: &#34;1&#34;
要注意的是，只有 CPU 和内存请求都被设置时，Pod 才会进入 Guaranteed QoS 类。
接下来阅读拓扑管理器故障排除阅读内存管理器的 KEP（Kubernetes 增强提案）阅读 Pod 级资源管理器。## 反馈此页是否对你有帮助？
是
否感谢反馈。如果你有一个关于如何使用 Kubernetes 的具体问题需要答案，可以访问
Stack Overflow.
如果需要，请在 GitHub 仓库 上登记新的问题
报告问题
或者
提出改进建议.最后修改 July 30, 2026 at 4:42 PM PST: [zh-cn]sync memory-manager (1edf4e6ca1)