# 更改 Kubernetes 软件包仓库

**来源**: https://kubernetes.io/zh-cn/docs/tasks/administer-cluster/kubeadm/change-package-repository/

---

Kubernetes 文档任务管理集群用 kubeadm 进行管理- 更改 Kubernetes 软件包仓库
# 更改 Kubernetes 软件包仓库本页介绍了如何在升级集群时启用包含 Kubernetes 次要版本的软件包仓库。
这仅适用于使用托管在 `pkgs.k8s.io` 上社区自治软件包仓库的用户。
启用新的 Kubernetes 小版本的软件包仓库。与传统的软件包仓库不同，
社区自治的软件包仓库所采用的结构为每个 Kubernetes 小版本都有一个专门的软件包仓库。#### 说明：本指南仅介绍 Kubernetes 升级过程的一部分。
有关升级 Kubernetes 集群的更多信息，
请参阅升级指南。#### 说明：仅在将集群升级到另一个次要版本时才需要执行此步骤。
如果你要升级到同一次要版本中的另一个补丁版本（例如：v1.36.5 到
v1.36.7）则不需要遵循本指南。
但是，如果你仍在使用旧的软件包仓库，则需要在升级之前迁移到社区自治的新软件包仓库
（有关如何执行此操作的更多详细信息，请参阅下一节）。准备开始本文假设你已经在使用社区自治的软件包仓库（`pkgs.k8s.io`）。如果不是这种情况，
强烈建议按照官方公告中所述，
迁移到社区自治的软件包仓库。说明： 自 2023 年 9 月 13 日起，Kubernetes 已经弃用并冻结了旧版软件包仓库 (`apt.kubernetes.io` 和`yum.kubernetes.io`)。
强烈建议使用托管在 `pkgs.k8s.io` 上的新软件包仓库来安装 2023 年 9 月 13 日之后发布的 Kubernetes 版本。
旧版软件包仓库已被弃用，其内容可能在未来的任何时间被删除，恕不另行通知。新的软件包仓库提供了从 Kubernetes v1.24.0 版本开始的下载。验证是否正在使用 Kubernetes 软件包仓库如果你不确定自己是在使用社区自治的软件包仓库还是在使用老旧的软件包仓库，
可以执行以下步骤进行验证：

Ubuntu、Debian 或 HypriotOS
CentOS、RHEL 或 Fedora
openSUSE 或 SLES打印定义 Kubernetes `apt` 仓库的文件的内容：# 在你的系统上，此配置文件可能具有不同的名称
pager /etc/apt/sources.list.d/kubernetes.list
如果你看到类似以下的一行：
`deb [signed-by=/etc/apt/keyrings/kubernetes-apt-keyring.gpg] https://pkgs.k8s.io/core:/stable:/v1.35/deb/ /
`你正在使用 Kubernetes 软件包仓库，本指南适用于你。
否则，强烈建议按照官方公告中所述，
迁移到 Kubernetes 软件包仓库。打印定义 Kubernetes `yum` 仓库的文件的内容：# 在你的系统上，此配置文件可能具有不同的名称
cat /etc/yum.repos.d/kubernetes.repo
如果你看到的 `baseurl` 类似以下输出中的 `baseurl`：`[kubernetes]
name=Kubernetes
baseurl=https://pkgs.k8s.io/core:/stable:/v1.35/rpm/
enabled=1
gpgcheck=1
gpgkey=https://pkgs.k8s.io/core:/stable:/v1.35/rpm/repodata/repomd.xml.key
exclude=kubelet kubeadm kubectl
`你正在使用 Kubernetes 软件包仓库，本指南适用于你。
否则，强烈建议按照官方公告中所述，
迁移到 Kubernetes 软件包仓库。打印定义 Kubernetes `zypper` 仓库的文件的内容：# 在你的系统上，此配置文件可能具有不同的名称
cat /etc/zypp/repos.d/kubernetes.repo
如果你看到的 `baseurl` 类似以下输出中的 `baseurl`：`[kubernetes]
name=Kubernetes
baseurl=https://pkgs.k8s.io/core:/stable:/v1.35/rpm/
enabled=1
gpgcheck=1
gpgkey=https://pkgs.k8s.io/core:/stable:/v1.35/rpm/repodata/repomd.xml.key
exclude=kubelet kubeadm kubectl
`你正在使用 Kubernetes 软件包仓库，本指南适用于你。
否则，强烈建议按照官方公告中所述，
迁移到 Kubernetes 软件包仓库。#### 说明：Kubernetes 软件包仓库所用的 URL 不仅限于 `pkgs.k8s.io`，还可以是以下之一：`pkgs.k8s.io``pkgs.kubernetes.io``packages.kubernetes.io`切换到其他 Kubernetes 软件包仓库 在从一个 Kubernetes 小版本升级到另一个版本时，应执行此步骤以获取所需 Kubernetes 小版本的软件包访问权限。

Ubuntu、Debian 或 HypriotOS
CentOS、RHEL 或 Fedora使用你所选择的文本编辑器打开定义 Kubernetes `apt` 仓库的文件：nano /etc/apt/sources.list.d/kubernetes.list
你应该看到一行包含当前 Kubernetes 小版本的 URL。
例如，如果你正在使用 v1.35，你应该看到类似以下的输出：
`deb [signed-by=/etc/apt/keyrings/kubernetes-apt-keyring.gpg] https://pkgs.k8s.io/core:/stable:/v1.35/deb/ /
`将 URL 中的版本更改为下一个可用的小版本，例如：`deb [signed-by=/etc/apt/keyrings/kubernetes-apt-keyring.gpg] https://pkgs.k8s.io/core:/stable:/v1.36/deb/ /
`- 保存文件并退出文本编辑器。继续按照相关的升级说明进行操作。
使用你所选择的文本编辑器打开定义 Kubernetes `yum` 仓库的文件：nano /etc/yum.repos.d/kubernetes.repo
你应该看到一个文件包含当前 Kubernetes 小版本的两个 URL。
例如，如果你正在使用 v1.35，你应该看到类似以下的输出：
`[kubernetes]
name=Kubernetes
baseurl=https://pkgs.k8s.io/core:/stable:/v1.35/rpm/
enabled=1
gpgcheck=1
gpgkey=https://pkgs.k8s.io/core:/stable:/v1.35/rpm/repodata/repomd.xml.key
exclude=kubelet kubeadm kubectl cri-tools kubernetes-cni
`将这些 URL 中的版本更改为下一个可用的小版本，例如：`[kubernetes]
name=Kubernetes
baseurl=https://pkgs.k8s.io/core:/stable:/v1.36/rpm/
enabled=1
gpgcheck=1
gpgkey=https://pkgs.k8s.io/core:/stable:/v1.36/rpm/repodata/repomd.xml.key
exclude=kubelet kubeadm kubectl cri-tools kubernetes-cni
`- 保存文件并退出文本编辑器。继续按照相关的升级说明进行操作。
接下来参见如何升级 Linux 节点的说明。参见如何升级 Windows 节点的说明。## 反馈此页是否对你有帮助？
是
否感谢反馈。如果你有一个关于如何使用 Kubernetes 的具体问题需要答案，可以访问
Stack Overflow.
如果需要，请在 GitHub 仓库 上登记新的问题
报告问题
或者
提出改进建议.最后修改 October 17, 2024 at 10:57 AM PST: [zh-cn] Resync tasks/ (bafadd28b4)