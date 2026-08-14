# 通过配置文件设置 kubelet 参数

**来源**: https://kubernetes.io/zh-cn/docs/tasks/administer-cluster/kubelet-config-file/

---

Kubernetes 文档任务管理集群- 通过配置文件设置 kubelet 参数
# 通过配置文件设置 kubelet 参数准备开始此页面中的某些步骤使用 `jq` 工具。如果你没有 `jq`，你可以通过操作系统的软件源安装它，或者从
https://jqlang.github.io/jq/ 中获取它。某些步骤还涉及安装 `curl`，它可以通过操作系统的软件源安装。通过保存在硬盘的配置文件设置 kubelet 的部分配置参数，这可以作为命令行参数的替代。
建议通过配置文件的方式提供参数，因为这样可以简化节点部署和配置管理。
创建配置文件 `KubeletConfiguration`
结构体定义了可以通过文件配置的 kubelet 配置子集，配置文件必须是这个结构体中参数的 JSON 或 YAML 表现形式。
确保 kubelet 可以读取该文件。
下面是一个 kubelet 配置文件示例：
apiVersion: kubelet.config.k8s.io/v1beta1
kind: KubeletConfiguration
address: &#34;192.168.0.8&#34;
port: 20250
serializeImagePulls: false
evictionHard:
    memory.available:  &#34;100Mi&#34;
    nodefs.available:  &#34;10%&#34;
    nodefs.inodesFree: &#34;5%&#34;
    imagefs.available: &#34;15%&#34;
    imagefs.inodesFree: &#34;5%&#34;
在此示例中，kubelet 配置为以下设置：
`address`：kubelet 将在 `192.168.0.8` IP 地址上提供服务。`port`：kubelet 将在 `20250` 端口上提供服务。`serializeImagePulls`：并行拉取镜像。`evictionHard`：kubelet 将在以下情况之一驱逐 Pod：- 当节点的可用内存降至 100MiB 以下时。
- 当节点主文件系统的可用空间小于 10% 时。
- 当镜像文件系统的可用空间小于 15% 时。
- 当节点主文件系统的 inode 超过 95% 正在使用时。
#### 说明：在此示例中，只更改 evictionHard 的一个参数的默认值，
这样其他参数的默认值将不会被继承，其他参数会被设置为零。如果要提供自定义值，你应该分别设置所有阈值。
或者，你也可以在 kubelet 配置文件中将 `MergeDefaultEvictionSettings` 设置为 true，
这样如果修改了其中某个参数，其他参数将继承其默认值，而不是被设为 0。`imagefs` 是一个可选的文件系统，容器运行时使用它来存储容器镜像和容器可写层。启动通过配置文件配置的 kubelet 进程 #### 说明：如果你使用 kubeadm 初始化你的集群，在使用 `kubeadm init` 创建你的集群的时候请使用 kubelet-config。
更多细节请阅读使用 kubeadm 配置 kubelet。启动 kubelet 需要将 `--config` 参数设置为 kubelet 配置文件的路径。kubelet 将从此文件加载其配置。请注意，命令行参数与配置文件有相同的值时，就会覆盖配置文件中的该值。
这有助于确保命令行 API 的向后兼容性。
请注意，kubelet 配置文件中的相对文件路径是相对于 kubelet 配置文件的位置解析的，
而命令行参数中的相对路径是相对于 kubelet 的当前工作目录解析的。
请注意，命令行参数和 kubelet 配置文件的某些默认值不同。
如果设置了 `--config`，并且没有通过命令行指定值，则 `KubeletConfiguration`
版本的默认值生效。在上面的例子中，version 是 `kubelet.config.k8s.io/v1beta1`。kubelet 配置文件的插件目录 你可以为 kubelet 指定一个插件配置目录。默认情况下，kubelet
不会在任何地方查找插件配置文件 - 你必须指定路径。
例如：`--config-dir=/etc/kubernetes/kubelet.conf.d`对于 Kubernetes v1.28 到 v1.29，如果你还为 kubelet
进程设置了环境变量 `KUBELET_CONFIG_DROPIN_DIR_ALPHA`（该变量的值无关紧要），
则只能指定 `--config-dir`。#### 说明：合法的 kubelet 插件配置文件的后缀必须为 `.conf`。例如 `99-kubelet-address.conf`。kubelet 通过按字母数字顺序对整个文件名进行排序来处理其配置插件目录中的文件。
例如，首先处理 `00-kubelet.conf`，然后用名为 `01-kubelet.conf` 的文件覆盖。这些文件可能包含部分配置，但不应无效，并且必须包含类型元数据，特别是 `apiVersion` 和 `kind`。
仅对 kubelet 内部存储的、最终生成的配置结构执行验证。
这为管理和合并来自不同来源的 kubelet 配置提供了灵活性，同时防止了不需要的配置。
但是，请务必注意，产生的行为会根据配置字段的数据类型而有所不同。kubelet 配置结构中不同数据类型的合并方式不同。
有关详细信息，请参阅参考文档。kubelet 配置合并顺序 在启动时，kubelet 会合并来自以下几部分的配置：
- 在命令行中指定的特性门控（优先级最低）。
- kubelet 配置文件。
- 排序的插件配置文件。
- 不包括特性门控的命令行参数（优先级最高）。
#### 说明：kubelet 的配置插件目录机制类似，但与 `kubeadm` 工具允许 patch 配置的方式不同。
`kubeadm` 工具使用特定的补丁策略，
而 kubelet 配置插件文件的唯一补丁策略是 `replace`。kubelet 根据字母数字对后缀进行排序来确定合并顺序，
并替换更高优先级文件中存在的每个字段。查看 kubelet 配置 由于现在可以使用此特性将配置分布在多个文件中，因此如果有人想要检查最终启动的配置，
他们可以按照以下步骤检查 kubelet 配置：
在终端中使用 `kubectl proxy` 启动代理服务器。kubectl proxy
其输出如下：
`Starting to serve on 127.0.0.1:8001
`打开另一个终端窗口并使用 `curl` 来获取 kubelet 配置。
将 `&lt;node-name>` 替换为节点的实际名称：curl -X GET http://127.0.0.1:8001/api/v1/nodes/&lt;node-name&gt;/proxy/configz | jq .
{
  &#34;kubeletconfig&#34;: {
    &#34;enableServer&#34;: true,
    &#34;staticPodPath&#34;: &#34;/var/run/kubernetes/static-pods&#34;,
    &#34;syncFrequency&#34;: &#34;1m0s&#34;,
    &#34;fileCheckFrequency&#34;: &#34;20s&#34;,
    &#34;httpCheckFrequency&#34;: &#34;20s&#34;,
    &#34;address&#34;: &#34;192.168.1.16&#34;,
    &#34;port&#34;: 10250,
    &#34;readOnlyPort&#34;: 10255,
    &#34;tlsCertFile&#34;: &#34;/var/lib/kubelet/pki/kubelet.crt&#34;,
    &#34;tlsPrivateKeyFile&#34;: &#34;/var/lib/kubelet/pki/kubelet.key&#34;,
    &#34;rotateCertificates&#34;: true,
    &#34;authentication&#34;: {
      &#34;x509&#34;: {
        &#34;clientCAFile&#34;: &#34;/var/run/kubernetes/client-ca.crt&#34;
      },
      &#34;webhook&#34;: {
        &#34;enabled&#34;: true,
        &#34;cacheTTL&#34;: &#34;2m0s&#34;
      },
      &#34;anonymous&#34;: {
        &#34;enabled&#34;: true
      }
    },
    &#34;authorization&#34;: {
      &#34;mode&#34;: &#34;AlwaysAllow&#34;,
      &#34;webhook&#34;: {
        &#34;cacheAuthorizedTTL&#34;: &#34;5m0s&#34;,
        &#34;cacheUnauthorizedTTL&#34;: &#34;30s&#34;
      }
    },
    &#34;registryPullQPS&#34;: 5,
    &#34;registryBurst&#34;: 10,
    &#34;eventRecordQPS&#34;: 50,
    &#34;eventBurst&#34;: 100,
    &#34;enableDebuggingHandlers&#34;: true,
    &#34;healthzPort&#34;: 10248,
    &#34;healthzBindAddress&#34;: &#34;127.0.0.1&#34;,
    &#34;oomScoreAdj&#34;: -999,
    &#34;clusterDomain&#34;: &#34;cluster.local&#34;,
    &#34;clusterDNS&#34;: [
      &#34;10.0.0.10&#34;
    ],
    &#34;streamingConnectionIdleTimeout&#34;: &#34;4h0m0s&#34;,
    &#34;nodeStatusUpdateFrequency&#34;: &#34;10s&#34;,
    &#34;nodeStatusReportFrequency&#34;: &#34;5m0s&#34;,
    &#34;nodeLeaseDurationSeconds&#34;: 40,
    &#34;imageMinimumGCAge&#34;: &#34;2m0s&#34;,
    &#34;imageMaximumGCAge&#34;: &#34;0s&#34;,
    &#34;imageGCHighThresholdPercent&#34;: 85,
    &#34;imageGCLowThresholdPercent&#34;: 80,
    &#34;volumeStatsAggPeriod&#34;: &#34;1m0s&#34;,
    &#34;cgroupsPerQOS&#34;: true,
    &#34;cgroupDriver&#34;: &#34;systemd&#34;,
    &#34;cpuManagerPolicy&#34;: &#34;none&#34;,
    &#34;cpuManagerReconcilePeriod&#34;: &#34;10s&#34;,
    &#34;memoryManagerPolicy&#34;: &#34;None&#34;,
    &#34;topologyManagerPolicy&#34;: &#34;none&#34;,
    &#34;topologyManagerScope&#34;: &#34;container&#34;,
    &#34;runtimeRequestTimeout&#34;: &#34;2m0s&#34;,
    &#34;hairpinMode&#34;: &#34;promiscuous-bridge&#34;,
    &#34;maxPods&#34;: 110,
    &#34;podPidsLimit&#34;: -1,
    &#34;resolvConf&#34;: &#34;/run/systemd/resolve/resolv.conf&#34;,
    &#34;cpuCFSQuota&#34;: true,
    &#34;cpuCFSQuotaPeriod&#34;: &#34;100ms&#34;,
    &#34;nodeStatusMaxImages&#34;: 50,
    &#34;maxOpenFiles&#34;: 1000000,
    &#34;contentType&#34;: &#34;application/vnd.kubernetes.protobuf&#34;,
    &#34;kubeAPIQPS&#34;: 50,
    &#34;kubeAPIBurst&#34;: 100,
    &#34;serializeImagePulls&#34;: true,
    &#34;evictionHard&#34;: {
      &#34;imagefs.available&#34;: &#34;15%&#34;,
      &#34;memory.available&#34;: &#34;100Mi&#34;,
      &#34;nodefs.available&#34;: &#34;10%&#34;,
      &#34;nodefs.inodesFree&#34;: &#34;5%&#34;,
      &#34;imagefs.inodesFree&#34;: &#34;5%&#34;
    },
    &#34;evictionPressureTransitionPeriod&#34;: &#34;1m0s&#34;,
    &#34;mergeDefaultEvictionSettings&#34;: false,
    &#34;enableControllerAttachDetach&#34;: true,
    &#34;makeIPTablesUtilChains&#34;: true,
    &#34;iptablesMasqueradeBit&#34;: 14,
    &#34;iptablesDropBit&#34;: 15,
    &#34;featureGates&#34;: {
      &#34;AllAlpha&#34;: false
    },
    &#34;failSwapOn&#34;: false,
    &#34;memorySwap&#34;: {},
    &#34;containerLogMaxSize&#34;: &#34;10Mi&#34;,
    &#34;containerLogMaxFiles&#34;: 5,
    &#34;configMapAndSecretChangeDetectionStrategy&#34;: &#34;Watch&#34;,
    &#34;enforceNodeAllocatable&#34;: [
      &#34;pods&#34;
    ],
    &#34;volumePluginDir&#34;: &#34;/usr/libexec/kubernetes/kubelet-plugins/volume/exec/&#34;,
    &#34;logging&#34;: {
      &#34;format&#34;: &#34;text&#34;,
      &#34;flushFrequency&#34;: &#34;5s&#34;,
      &#34;verbosity&#34;: 3,
      &#34;options&#34;: {
        &#34;json&#34;: {
          &#34;infoBufferSize&#34;: &#34;0&#34;
        }
      }
    },
    &#34;enableSystemLogHandler&#34;: true,
    &#34;enableSystemLogQuery&#34;: false,
    &#34;shutdownGracePeriod&#34;: &#34;0s&#34;,
    &#34;shutdownGracePeriodCriticalPods&#34;: &#34;0s&#34;,
    &#34;enableProfilingHandler&#34;: true,
    &#34;enableDebugFlagsHandler&#34;: true,
    &#34;seccompDefault&#34;: false,
    &#34;memoryThrottlingFactor&#34;: 0.9,
    &#34;registerNode&#34;: true,
    &#34;localStorageCapacityIsolation&#34;: true,
    &#34;containerRuntimeEndpoint&#34;: &#34;unix:///var/run/crio/crio.sock&#34;
  }
}
接下来参阅 `KubeletConfiguration`
进一步学习 kubelet 的配置。在参考文档中了解有关
kubelet 配置合并的更多信息。## 反馈此页是否对你有帮助？
是
否感谢反馈。如果你有一个关于如何使用 Kubernetes 的具体问题需要答案，可以访问
Stack Overflow.
如果需要，请在 GitHub 仓库 上登记新的问题
报告问题
或者
提出改进建议.最后修改 December 22, 2025 at 1:42 PM PST: [zh-cn]sync kubelet-config-file (1e66f5ba46)