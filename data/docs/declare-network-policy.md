# 声明网络策略

**来源**: https://kubernetes.io/zh-cn/docs/tasks/administer-cluster/declare-network-policy/

---

Kubernetes 文档任务管理集群- 声明网络策略
# 声明网络策略本文可以帮助你开始使用 Kubernetes 的
NetworkPolicy API
声明网络策略去管理 Pod 之间的通信说明：&#8200;本部分链接到提供 Kubernetes 所需功能的第三方项目。Kubernetes 项目作者不负责这些项目。此页面遵循CNCF 网站指南，按字母顺序列出项目。要将项目添加到此列表中，请在提交更改之前阅读内容指南。准备开始你必须拥有一个 Kubernetes 的集群，且必须配置 kubectl 命令行工具让其与你的集群通信。
建议运行本教程的集群至少有两个节点，且这两个节点不能作为控制平面主机。
如果你还没有集群，你可以通过 Minikube
构建一个你自己的集群，或者你可以使用下面的 Kubernetes 练习环境之一：iximiuz LabsKillercodaKodeKloud你的 Kubernetes 服务器版本必须不低于版本 v1.8.要获知版本信息，请输入 `kubectl version`.你首先需要有一个支持网络策略的 Kubernetes 集群。已经有许多支持 NetworkPolicy 的网络提供商，包括：
AntreaCalicoCiliumKube-routerRomanaWeave 网络创建一个`nginx` Deployment 并且通过服务将其暴露为了查看 Kubernetes 网络策略是怎样工作的，可以从创建一个`nginx` Deployment 并且通过服务将其暴露开始kubectl create deployment nginx --image=nginx
`deployment.apps/nginx created
`将此 Deployment 以名为 `nginx` 的 Service 暴露出来：kubectl expose deployment nginx --port=80
`service/nginx exposed
`上述命令创建了一个带有一个 nginx 的 Deployment，并将之通过名为 `nginx` 的
Service 暴露出来。名为 `nginx` 的 Pod 和 Deployment 都位于 `default`
名字空间内。kubectl get svc,pod
`NAME                        CLUSTER-IP    EXTERNAL-IP   PORT(S)    AGE
service/kubernetes          10.100.0.1    &lt;none&gt;        443/TCP    46m
service/nginx               10.100.0.16   &lt;none&gt;        80/TCP     33s

NAME                        READY         STATUS        RESTARTS   AGE
pod/nginx-701339712-e0qfq   1/1           Running       0          35s
`通过从 Pod 访问服务对其进行测试你应该可以从其它的 Pod 访问这个新的 `nginx` 服务。
要从 default 命名空间中的其它 Pod 来访问该服务。可以启动一个 busybox 容器：kubectl run busybox --rm -ti --image=busybox -- /bin/sh
在你的 Shell 中，运行下面的命令：
wget --spider --timeout=1 nginx
`Connecting to nginx (10.100.0.16:80)
remote file exists
`限制 `nginx` 服务的访问如果想限制对 `nginx` 服务的访问，只让那些拥有标签 `access: true` 的 Pod 访问它，
那么可以创建一个如下所示的 NetworkPolicy 对象：`service/networking/nginx-policy.yaml`
apiVersion: networking.k8s.io/v1
kind: NetworkPolicy
metadata:
  name: access-nginx
spec:
  podSelector:
    matchLabels:
      app: nginx
  ingress:
  - from:
    - podSelector:
        matchLabels:
          access: &#34;true&#34;
NetworkPolicy 对象的名称必须是一个合法的
DNS 子域名.#### 说明：NetworkPolicy 中包含选择策略所适用的 Pods 集合的 `podSelector`。
你可以看到上面的策略选择的是带有标签 `app=nginx` 的 Pods。
此标签是被自动添加到 `nginx` Deployment 中的 Pod 上的。
如果 `podSelector` 为空，则意味着选择的是名字空间中的所有 Pods。为服务指定策略使用 kubectl 根据上面的 `nginx-policy.yaml` 文件创建一个 NetworkPolicy：kubectl apply -f https://k8s.io/examples/service/networking/nginx-policy.yaml
`networkpolicy.networking.k8s.io/access-nginx created
`测试没有定义访问标签时访问服务如果你尝试从没有设定正确标签的 Pod 中去访问 `nginx` 服务，请求将会超时：kubectl run busybox --rm -ti --image=busybox -- /bin/sh
在 Shell 中运行命令：
wget --spider --timeout=1 nginx
`Connecting to nginx (10.100.0.16:80)
wget: download timed out
`定义访问标签后再次测试创建一个拥有正确标签的 Pod，你将看到请求是被允许的：
kubectl run busybox --rm -ti --labels=&#34;access=true&#34; --image=busybox -- /bin/sh
在 Shell 中运行命令：
wget --spider --timeout=1 nginx
`Connecting to nginx (10.100.0.16:80)
remote file exists
`## 反馈此页是否对你有帮助？
是
否感谢反馈。如果你有一个关于如何使用 Kubernetes 的具体问题需要答案，可以访问
Stack Overflow.
如果需要，请在 GitHub 仓库 上登记新的问题
报告问题
或者
提出改进建议.最后修改 April 11, 2025 at 8:08 AM PST: [zh-cn] Sync declare-network-policy.md (8f6f15002d)本页面中的条目引用了第三方产品或项目，这些产品（项目）提供了 Kubernetes 所需的功能。Kubernetes 项目的开发人员不对这些第三方产品（项目）负责。请参阅CNCF 网站指南了解更多细节。在提交更改建议，向本页添加新的第三方链接之前，你应该先阅读内容指南。