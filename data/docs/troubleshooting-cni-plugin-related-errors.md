# 排查 CNI 插件相关的错误

**来源**: https://kubernetes.io/zh-cn/docs/tasks/administer-cluster/migrating-from-dockershim/troubleshooting-cni-plugin-related-errors/

---

Kubernetes 文档任务管理集群从 Dockershim 迁移- 排查 CNI 插件相关的错误
# 排查 CNI 插件相关的错误为了避免 CNI 插件相关的错误，需要验证你正在使用或升级到的容器运行时经过测试能够在你的
Kubernetes 版本上正常工作。
关于 "Incompatible CNI versions" 和 "Failed to destroy network for sandbox" 错误 在 containerd v1.6.0 到 v1.6.3 中，当配置或清除 Pod CNI 网络时，如果 CNI 插件没有升级和/或
CNI 配置文件中没有声明 CNI 配置版本，会出现服务问题。containerd 团队报告说：
“这些问题在 containerd v1.6.4 中得到了解决。”
在使用 containerd v1.6.0 到 v1.6.3 时，如果你不升级 CNI 插件和/或声明 CNI 配置版本，
你可能会遇到以下 "Incompatible CNI versions" 或 "Failed to destroy network for sandbox"
错误状况。
Incompatible CNI versions 错误 如果因为配置版本比插件版本新，导致你的 CNI 插件版本与配置中的插件版本无法正确匹配，
在启动 Pod 时，containerd 日志可能会显示类似的错误信息：
`incompatible CNI versions; config is \&#34;1.0.0\&#34;, plugin supports [\&#34;0.1.0\&#34; \&#34;0.2.0\&#34; \&#34;0.3.0\&#34; \&#34;0.3.1\&#34; \&#34;0.4.0\&#34;]&#34;
`为了解决这个问题，需要更新你的 CNI 插件和 CNI 配置文件。Failed to destroy network for sandbox 错误 如果 CNI 插件配置中未给出插件的版本，
Pod 可以运行。但是，停止 Pod 时会产生以下类似错误：
`ERROR[2022-04-26T00:43:24.518165483Z] StopPodSandbox for &#34;b&#34; failed
error=&#34;failed to destroy network for sandbox \&#34;bbc85f891eaf060c5a879e27bba9b6b06450210161dfdecfbb2732959fb6500a\&#34;: invalid version \&#34;\&#34;: the version is empty&#34;
`此错误使 Pod 处于未就绪状态，且仍然挂接到某网络名字空间上。
为修复这一问题，编辑 CNI 配置文件以添加缺失的版本信息。
下一次尝试停止 Pod 应该会成功。更新你的 CNI 插件和 CNI 配置文件 如果你使用 containerd v1.6.0 到 v1.6.3 并遇到 "Incompatible CNI versions" 或者
"Failed to destroy network for sandbox" 错误，考虑更新你的 CNI 插件并编辑 CNI 配置文件。
以下是针对各节点要执行的典型步骤的概述：
安全地腾空并隔离节点。停止容器运行时和 kubelet 服务后，执行以下升级操作：
- 如果你正在运行 CNI 插件，请将它们升级到最新版本。
- 如果你使用的是非 CNI 插件，请将它们替换为 CNI 插件，并使用最新版本的插件。
更新插件配置文件以指定或匹配 CNI 规范支持的插件版本，
如后文 "containerd 配置文件示例"章节所示。对于 `containerd`，请确保你已安装 CNI loopback 插件的最新版本（v1.0.0 或更高版本）。- 将节点组件（例如 kubelet）升级到 Kubernetes v1.24
- 升级到或安装最新版本的容器运行时。
通过重新启动容器运行时和 kubelet 将节点重新加入到集群。取消节点隔离（`kubectl uncordon &lt;nodename>`）。containerd 配置文件示例 以下示例显示了 `containerd` 运行时 v1.6.x 的配置，
它支持最新版本的 CNI 规范（v1.0.0）。
请参阅你的插件和网络提供商的文档，以获取有关你系统配置的进一步说明。在 Kubernetes 中，作为其默认行为，containerd 运行时为 Pod 添加一个本地回路接口：`lo`。
containerd 运行时通过 CNI 插件 `loopback` 配置本地回路接口。`loopback` 插件作为 `containerd` 发布包的一部分，扮演 `cni` 角色。
`containerd` v1.6.0 及更高版本包括与 CNI v1.0.0 兼容的 loopback 插件以及其他默认 CNI 插件。
loopback 插件的配置由 containerd 内部完成，并被设置为使用 CNI v1.0.0。
这也意味着当这个更新版本的 `containerd` 启动时，`loopback` 插件的版本必然是 v1.0.0 或更高版本。以下 Bash 命令生成一个 CNI 配置示例。这里，`cniVersion` 字段被设置为配置版本值 1.0.0，
以供 `containerd` 调用 CNI 桥接插件时使用。cat &lt;&lt; EOF | tee /etc/cni/net.d/10-containerd-net.conflist
{
 &#34;cniVersion&#34;: &#34;1.0.0&#34;,
 &#34;name&#34;: &#34;containerd-net&#34;,
 &#34;plugins&#34;: [
   {
     &#34;type&#34;: &#34;bridge&#34;,
     &#34;bridge&#34;: &#34;cni0&#34;,
     &#34;isGateway&#34;: true,
     &#34;ipMasq&#34;: true,
     &#34;promiscMode&#34;: true,
     &#34;ipam&#34;: {
       &#34;type&#34;: &#34;host-local&#34;,
       &#34;ranges&#34;: [
         [{
           &#34;subnet&#34;: &#34;10.88.0.0/16&#34;
         }],
         [{
           &#34;subnet&#34;: &#34;2001:db8:4860::/64&#34;
         }]
       ],
       &#34;routes&#34;: [
         { &#34;dst&#34;: &#34;0.0.0.0/0&#34; },
         { &#34;dst&#34;: &#34;::/0&#34; }
       ]
     }
   },
   {
     &#34;type&#34;: &#34;portmap&#34;,
     &#34;capabilities&#34;: {&#34;portMappings&#34;: true},
     &#34;externalSetMarkChain&#34;: &#34;KUBE-MARK-MASQ&#34;
   }
 ]
}
EOF
基于你的用例和网络地址规划，将前面示例中的 IP 地址范围更新为合适的值。
## 反馈此页是否对你有帮助？
是
否感谢反馈。如果你有一个关于如何使用 Kubernetes 的具体问题需要答案，可以访问
Stack Overflow.
如果需要，请在 GitHub 仓库 上登记新的问题
报告问题
或者
提出改进建议.最后修改 February 27, 2025 at 2:55 PM PST: [zh] Sync troubleshooting-cni-plugin-related-errors and security-agent (6c88d0e753)