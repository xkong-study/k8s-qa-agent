# 将节点上的容器运行时从 Docker Engine 改为 containerd

**来源**: https://kubernetes.io/zh-cn/docs/tasks/administer-cluster/migrating-from-dockershim/change-runtime-containerd/

---

Kubernetes 文档任务管理集群从 Dockershim 迁移- 将节点上的容器运行时从 Docker Engine 改为 containerd
# 将节点上的容器运行时从 Docker Engine 改为 containerd本任务给出将容器运行时从 Docker 改为 containerd 所需的步骤。
此任务适用于运行 1.23 或更早版本 Kubernetes 的集群操作人员。
同时，此任务也涉及从 dockershim 迁移到 containerd 的示例场景。
有关其他备选的容器运行时，可查阅
此页面进行拣选。准备开始说明：&#8200;本部分链接到提供 Kubernetes 所需功能的第三方项目。Kubernetes 项目作者不负责这些项目。此页面遵循CNCF 网站指南，按字母顺序列出项目。要将项目添加到此列表中，请在提交更改之前阅读内容指南。安装 containerd。进一步的信息可参见
containerd 的安装文档。
关于一些特定的环境准备工作，请遵循 containerd 指南。腾空节点 kubectl drain &lt;node-to-drain&gt; --ignore-daemonsets
将 `&lt;node-to-drain>` 替换为你所要腾空的节点的名称。停止 Docker 守护进程 systemctl stop kubelet
systemctl disable docker.service --now
安装 Containerd 遵循此指南
了解安装 containerd 的详细步骤。
Linux
Windows (PowerShell)从官方的 Docker 仓库安装 `containerd.io` 包。关于为你所使用的 Linux 发行版来设置
Docker 仓库，以及安装 `containerd.io` 包的详细说明，
可参见开始使用 containerd。配置 containerd：
sudo mkdir -p /etc/containerd
containerd config default | sudo tee /etc/containerd/config.toml
重启 containerd：
sudo systemctl restart containerd
启动一个 Powershell 会话，将 `$Version` 设置为期望的版本（例如：`$Version="1.4.3"`），
之后运行下面的命令：下载 containerd：
curl.exe -L https://github.com/containerd/containerd/releases/download/v$Version/containerd-$Version-windows-amd64.tar.gz -o containerd-windows-amd64.tar.gz
tar.exe xvf .\containerd-windows-amd64.tar.gz
解压缩并执行配置：
Copy-Item -Path &#34;.\bin\&#34; -Destination &#34;$Env:ProgramFiles\containerd&#34; -Recurse -Force
cd $Env:ProgramFiles\containerd\
.\containerd.exe config default | Out-File config.toml -Encoding ascii

# 请审查配置信息。取决于你的安装环境，你可能需要调整：
# - sandbox_image （Kubernetes pause 镜像）
# - CNI 的 bin_dir 和 conf_dir 的位置
Get-Content config.toml

# （可选步骤，但强烈建议执行）将 containerd 排除在 Windows Defender 扫描之外
Add-MpPreference -ExclusionProcess &#34;$Env:ProgramFiles\containerd\containerd.exe&#34;
启动 containerd：
.\containerd.exe --register-service
Start-Service containerd
配置 kubelet 使用 containerd 作为其容器运行时编辑文件 `/var/lib/kubelet/kubeadm-flags.env`，将 containerd 运行时添加到标志中；
`--container-runtime-endpoint=unix:///run/containerd/containerd.sock`。使用 kubeadm 的用户应注意，kubeadm 工具在每个节点的
`/var/lib/kubelet/instance-config.yaml` 文件中存储主机的
CRI 套接字。你可以在节点上创建这个 `/var/lib/kubelet/instance-config.yaml` 文件。`/var/lib/kubelet/instance-config.yaml` 文件允许设置
`containerRuntimeEndpoint` 参数。你可以将此参数的值设置为你所选择的 CRI
套接字的路径（例如 `unix:///run/containerd/containerd.sock`）。重启 kubelet systemctl start kubelet
验证节点处于健康状态 运行 `kubectl get nodes -o wide`，containerd 会显示为我们所更改的节点上的运行时。移除 Docker Engine 说明：&#8200;本部分链接到提供 Kubernetes 所需功能的第三方项目。Kubernetes 项目作者不负责这些项目。此页面遵循CNCF 网站指南，按字母顺序列出项目。要将项目添加到此列表中，请在提交更改之前阅读内容指南。如果节点显示正常，删除 Docker。

CentOS
Debian
Fedora
Ubuntusudo yum remove docker-ce docker-ce-cli
sudo apt-get purge docker-ce docker-ce-cli
sudo dnf remove docker-ce docker-ce-cli
sudo apt-get purge docker-ce docker-ce-cli
上面的命令不会移除你的主机上的镜像、容器、卷或者定制的配置文件。
要删除这些内容，参阅 Docker 的指令来卸载 Docker Engine。#### 注意：Docker 所提供的卸载 Docker Engine 命令指导中，存在删除 containerd 的风险。
在执行命令时要谨慎。
uncordon 节点kubectl uncordon &lt;node-to-uncordon&gt;
将 `&lt;node-to-uncordon>` 替换为你之前腾空的节点的名称。## 反馈此页是否对你有帮助？
是
否感谢反馈。如果你有一个关于如何使用 Kubernetes 的具体问题需要答案，可以访问
Stack Overflow.
如果需要，请在 GitHub 仓库 上登记新的问题
报告问题
或者
提出改进建议.最后修改 August 29, 2025 at 1:42 PM PST: [zh-cn]sync assign-pod-level-resources allocate-devices-dra (698106ace4)本页面中的条目引用了第三方产品或项目，这些产品（项目）提供了 Kubernetes 所需的功能。Kubernetes 项目的开发人员不对这些第三方产品（项目）负责。请参阅CNCF 网站指南了解更多细节。在提交更改建议，向本页添加新的第三方链接之前，你应该先阅读内容指南。