# 使用 Kubernetes API 访问集群

**来源**: https://kubernetes.io/zh-cn/docs/tasks/administer-cluster/access-cluster-api/

---

Kubernetes 文档任务管理集群- 使用 Kubernetes API 访问集群
# 使用 Kubernetes API 访问集群本页展示了如何使用 Kubernetes API 访问集群。
准备开始你必须拥有一个 Kubernetes 的集群，且必须配置 kubectl 命令行工具让其与你的集群通信。
建议运行本教程的集群至少有两个节点，且这两个节点不能作为控制平面主机。
如果你还没有集群，你可以通过 Minikube
构建一个你自己的集群，或者你可以使用下面的 Kubernetes 练习环境之一：iximiuz LabsKillercodaKodeKloud要获知版本信息，请输入 `kubectl version`.访问 Kubernetes API 使用 kubectl 进行首次访问首次访问 Kubernetes API 时，请使用 Kubernetes 命令行工具 `kubectl`。要访问集群，你需要知道集群位置并拥有访问它的凭证。
通常，当你完成入门指南时，这会自动设置完成，或者由其他人设置好集群并将凭证和位置提供给你。使用此命令检查 kubectl 已知的位置和凭证：
kubectl config view
许多样例
提供了使用 kubectl 的介绍。完整文档请见 kubectl 手册。直接访问 REST APIkubectl 处理对 API 服务器的定位和身份验证。如果你想通过 http 客户端（如 `curl`、`wget`
或浏览器）直接访问 REST API，你可以通过多种方式对 API 服务器进行定位和身份验证：- 以代理模式运行 kubectl（推荐）。
推荐使用此方法，因为它用存储的 apiserver 位置并使用自签名证书验证 API 服务器的标识。
使用这种方法无法进行中间人（MITM）攻击。
- 另外，你可以直接为 HTTP 客户端提供位置和身份认证。
这适用于被代理混淆的客户端代码。
为防止中间人攻击，你需要将根证书导入浏览器。
使用 Go 或 Python 客户端库可以在代理模式下访问 kubectl。
使用 kubectl 代理下列命令使 kubectl 运行在反向代理模式下。它处理 API 服务器的定位和身份认证。
像这样运行它：
kubectl proxy --port=8080 &amp;
参见 kubectl 代理 获取更多细节。然后你可以通过 curl，wget，或浏览器浏览 API，像这样：
curl http://localhost:8080/api/
输出类似如下：
{
  &#34;versions&#34;: [
    &#34;v1&#34;
  ],
  &#34;serverAddressByClientCIDRs&#34;: [
    {
      &#34;clientCIDR&#34;: &#34;0.0.0.0/0&#34;,
      &#34;serverAddress&#34;: &#34;10.0.1.149:443&#34;
    }
  ]
}
不使用 kubectl 代理通过将身份认证令牌直接传给 API 服务器，可以避免使用 kubectl 代理，像这样：
使用 `grep/cut` 方式：# 查看所有的集群，因为你的 .kubeconfig 文件中可能包含多个上下文
kubectl config view -o jsonpath=&#39;{&#34;Cluster name\tServer\n&#34;}{range .clusters[*]}{.name}{&#34;\t&#34;}{.cluster.server}{&#34;\n&#34;}{end}&#39;

# 从上述命令输出中选择你要与之交互的集群的名称
export CLUSTER_NAME=&#34;some_server_name&#34;

# 指向引用该集群名称的 API 服务器
APISERVER=$(kubectl config view -o jsonpath=&#34;{.clusters[?(@.name==\&#34;$CLUSTER_NAME\&#34;)].cluster.server}&#34;)

# 创建一个 secret 来保存默认服务账户的令牌
kubectl apply -f - &lt;&lt;EOF
apiVersion: v1
kind: Secret
metadata:
  name: default-token
  annotations:
    kubernetes.io/service-account.name: default
type: kubernetes.io/service-account-token
EOF

# 等待令牌控制器使用令牌填充 secret:
while ! kubectl describe secret default-token | grep -E &#39;^token&#39; &gt;/dev/null; do
  echo &#34;waiting for token...&#34; &gt;&amp;2
  sleep 1
done

# 获取令牌
TOKEN=$(kubectl get secret default-token -o jsonpath=&#39;{.data.token}&#39; | base64 --decode)

# 使用令牌玩转 API
curl -X GET $APISERVER/api --header &#34;Authorization: Bearer $TOKEN&#34; --insecure
输出类似如下：
{
  &#34;kind&#34;: &#34;APIVersions&#34;,
  &#34;versions&#34;: [
    &#34;v1&#34;
  ],
  &#34;serverAddressByClientCIDRs&#34;: [
    {
      &#34;clientCIDR&#34;: &#34;0.0.0.0/0&#34;,
      &#34;serverAddress&#34;: &#34;10.0.1.149:443&#34;
    }
  ]
}
上面例子使用了 `--insecure` 标志位。这使它易受到 MITM 攻击。
当 kubectl 访问集群时，它使用存储的根证书和客户端证书访问服务器。
（已安装在 `~/.kube` 目录下）。
由于集群认证通常是自签名的，因此可能需要特殊设置才能让你的 http 客户端使用根证书。在一些集群中，API 服务器不需要身份认证；它运行在本地，或由防火墙保护着。
对此并没有一个标准。
配置对 API 的访问
讲解了作为集群管理员可如何对此进行配置。编程方式访问 APIKubernetes 官方支持 Go、Python、Java、
dotnet、JavaScript 和 Haskell
语言的客户端库。还有一些其他客户端库由对应作者而非 Kubernetes 团队提供并维护。
参考客户端库了解如何使用其他语言来访问 API
以及如何执行身份认证。Go 客户端 要获取库，运行下列命令：`go get k8s.io/client-go/kubernetes-&lt;kubernetes 版本号>`，
参见 https://github.com/kubernetes/client-go/releases
查看受支持的版本。- 基于 client-go 客户端编写应用程序。
#### 说明：client-go 定义了自己的 API 对象，因此如果需要，从 client-go 而不是主仓库导入
API 定义，例如 `import "k8s.io/client-go/kubernetes"` 是正确做法。Go 客户端可以使用与 kubectl 命令行工具相同的
kubeconfig 文件
定位和验证 API 服务器。参见这个
例子：package main

import (
  &#34;context&#34;
  &#34;fmt&#34;
  &#34;k8s.io/apimachinery/pkg/apis/meta/v1&#34;
  &#34;k8s.io/client-go/kubernetes&#34;
  &#34;k8s.io/client-go/tools/clientcmd&#34;
)

func main() {
  // 在 kubeconfig 中使用当前上下文
  // path-to-kubeconfig -- 例如 /root/.kube/config
  config, _ := clientcmd.BuildConfigFromFlags(&#34;&#34;, &#34;&lt;path-to-kubeconfig&gt;&#34;)
  // 创建 clientset
  clientset, _ := kubernetes.NewForConfig(config)
  // 访问 API 以列出 Pod
  pods, _ := clientset.CoreV1().Pods(&#34;&#34;).List(context.TODO(), v1.ListOptions{})
  fmt.Printf(&#34;There are %d pods in the cluster\n&#34;, len(pods.Items))
}
如果该应用程序部署为集群中的一个
Pod，请参阅从 Pod 内访问 API。Python 客户端要使用 Python 客户端，运行下列命令：
`pip install kubernetes`。
参见 Python 客户端库主页了解更多安装选项。Python 客户端可以使用与 kubectl 命令行工具相同的
kubeconfig 文件
定位和验证 API 服务器。参见这个
例子：from kubernetes import client, config

config.load_kube_config()

v1=client.CoreV1Api()
print(&#34;Listing pods with their IPs:&#34;)
ret = v1.list_pod_for_all_namespaces(watch=False)
for i in ret.items:
    print(&#34;%s\t%s\t%s&#34; % (i.status.pod_ip, i.metadata.namespace, i.metadata.name))
Java 客户端 要安装 Java 客户端，运行：# 克隆 Java 库
git clone --recursive https://github.com/kubernetes-client/java

# 安装项目文件、POM 等
cd java
mvn install
参阅 https://github.com/kubernetes-client/java/releases
了解当前支持的版本。Java 客户端可以使用 kubectl 命令行所使用的
kubeconfig 文件
以定位 API 服务器并向其认证身份。
参看此示例：package io.kubernetes.client.examples;

import io.kubernetes.client.ApiClient;
import io.kubernetes.client.ApiException;
import io.kubernetes.client.Configuration;
import io.kubernetes.client.apis.CoreV1Api;
import io.kubernetes.client.models.V1Pod;
import io.kubernetes.client.models.V1PodList;
import io.kubernetes.client.util.ClientBuilder;
import io.kubernetes.client.util.KubeConfig;
import java.io.FileReader;
import java.io.IOException;

/**
 * A simple example of how to use the Java API from an application outside a kubernetes cluster
 *
 * &lt;p&gt;Easiest way to run this: mvn exec:java
 * -Dexec.mainClass=&#34;io.kubernetes.client.examples.KubeConfigFileClientExample&#34;
 *
 */
public class KubeConfigFileClientExample {
  public static void main(String[] args) throws IOException, ApiException {

    // file path to your KubeConfig
    String kubeConfigPath = &#34;~/.kube/config&#34;;

    // loading the out-of-cluster config, a kubeconfig from file-system
    ApiClient client =
        ClientBuilder.kubeconfig(KubeConfig.loadKubeConfig(new FileReader(kubeConfigPath))).build();

    // set the global default api-client to the in-cluster one from above
    Configuration.setDefaultApiClient(client);

    // the CoreV1Api loads default api-client from global configuration.
    CoreV1Api api = new CoreV1Api();

    // invokes the CoreV1Api client
    V1PodList list = api.listPodForAllNamespaces(null, null, null, null, null, null, null, null, null);
    System.out.println(&#34;Listing all pods: &#34;);
    for (V1Pod item : list.getItems()) {
      System.out.println(item.getMetadata().getName());
    }
  }
}
.Net 客户端 要使用 .Net 客户端，运行下面的命令：
`dotnet add package KubernetesClient --version 1.6.1`。
参见 .Net 客户端库页面了解更多安装选项。
关于可支持的版本，参见https://github.com/kubernetes-client/csharp/releases。.Net 客户端可以使用与 kubectl CLI 相同的
kubeconfig 文件来定位并验证
API 服务器。
参见样例：using System;
using k8s;

namespace simple
{
    internal class PodList
    {
        private static void Main(string[] args)
        {
            var config = KubernetesClientConfiguration.BuildDefaultConfig();
            IKubernetes client = new Kubernetes(config);
            Console.WriteLine(&#34;Starting Request!&#34;);

            var list = client.ListNamespacedPod(&#34;default&#34;);
            foreach (var item in list.Items)
            {
                Console.WriteLine(item.Metadata.Name);
            }
            if (list.Items.Count == 0)
            {
                Console.WriteLine(&#34;Empty!&#34;);
            }
        }
    }
}
JavaScript 客户端 要安装 JavaScript 客户端，运行下面的命令：
`npm install @kubernetes/client-node`。
参考https://github.com/kubernetes-client/javascript/releases了解可支持的版本。JavaScript 客户端可以使用 kubectl 命令行所使用的
kubeconfig 文件
以定位 API 服务器并向其认证身份。
参见此例：const k8s = require(&#39;@kubernetes/client-node&#39;);

const kc = new k8s.KubeConfig();
kc.loadFromDefault();

const k8sApi = kc.makeApiClient(k8s.CoreV1Api);

k8sApi.listNamespacedPod({ namespace: &#39;default&#39; }).then((res) =&gt; {
    console.log(res);
});
Haskell 客户端 参考 https://github.com/kubernetes-client/haskell/releases
了解支持的版本。Haskell 客户端
可以使用 kubectl 命令行所使用的
kubeconfig 文件
以定位 API 服务器并向其认证身份。
参见此例：exampleWithKubeConfig :: IO ()
exampleWithKubeConfig = do
    oidcCache &lt;- atomically $ newTVar $ Map.fromList []
    (mgr, kcfg) &lt;- mkKubeClientConfig oidcCache $ KubeConfigFile &#34;/path/to/kubeconfig&#34;
    dispatchMime
            mgr
            kcfg
            (CoreV1.listPodForAllNamespaces (Accept MimeJSON))
        &gt;&gt;= print
接下来从 Pod 中访问 Kubernetes API## 反馈此页是否对你有帮助？
是
否感谢反馈。如果你有一个关于如何使用 Kubernetes 的具体问题需要答案，可以访问
Stack Overflow.
如果需要，请在 GitHub 仓库 上登记新的问题
报告问题
或者
提出改进建议.最后修改 May 15, 2025 at 6:59 PM PST: [zh-cn]sync access-cluster-api.md (d2ff6a8799)