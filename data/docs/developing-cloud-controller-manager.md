# 开发云控制器管理器

**来源**: https://kubernetes.io/zh-cn/docs/tasks/administer-cluster/developing-cloud-controller-manager/

---

Kubernetes 文档任务管理集群- 开发云控制器管理器
# 开发云控制器管理器特性状态：
`Kubernetes v1.11 [beta]`一个 Kubernetes 控制平面组件，
嵌入了特定于云平台的控制逻辑。
云控制器管理器（Cloud Controller Manager）允许将你的集群连接到云提供商的 API 之上，
并将与该云平台交互的组件同与你的集群交互的组件分离开来。通过分离 Kubernetes 和底层云基础设置之间的互操作性逻辑，
`cloud-controller-manager` 组件使云提供商能够以不同于 Kubernetes 主项目的步调发布新特征。背景 由于云驱动的开发和发布与 Kubernetes 项目本身步调不同，将特定于云环境的代码抽象到
`cloud-controller-manager` 二进制组件有助于云厂商独立于 Kubernetes
核心代码推进其驱动开发。Kubernetes 项目提供 cloud-controller-manager 的框架代码，其中包含 Go 语言的接口，
便于你（或者你的云驱动提供者）接驳你自己的实现。这意味着每个云驱动可以通过从
Kubernetes 核心代码导入软件包来实现一个 cloud-controller-manager；
每个云驱动会通过调用 `cloudprovider.RegisterCloudProvider` 接口来注册其自身实现代码，
从而更新一个用来记录可用云驱动的全局变量。开发 树外（Out of Tree）要为你的云环境构建一个树外（Out-of-Tree）云控制器管理器：
使用满足 `cloudprovider.Interface`
接口的实现来创建一个 Go 语言包。使用来自 Kubernetes 核心代码库的
cloud-controller-manager 中的 `main.go`
作为 `main.go` 的模板。如上所述，唯一的区别应该是将导入的云包不同。在 `main.go` 中导入你的云包，确保你的包有一个 `init` 块来运行
`cloudprovider.RegisterCloudProvider`。很多云驱动都将其控制器管理器代码以开源代码的形式公开。
如果你在开发一个新的 cloud-controller-manager，你可以选择某个树外（Out-of-Tree）
云控制器管理器作为出发点。
树内（In Tree）对于树内（In-Tree）驱动，你可以将树内云控制器管理器作为集群中的
DaemonSet 来运行。
有关详细信息，请参阅云控制器管理器管理。## 反馈此页是否对你有帮助？
是
否感谢反馈。如果你有一个关于如何使用 Kubernetes 的具体问题需要答案，可以访问
Stack Overflow.
如果需要，请在 GitHub 仓库 上登记新的问题
报告问题
或者
提出改进建议.最后修改 June 12, 2023 at 7:36 PM PST: [zh] sync ip-masq-agent.md (dfafd55c42)