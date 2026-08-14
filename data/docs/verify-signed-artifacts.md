# 验证已签名容器镜像

**来源**: https://kubernetes.io/zh-cn/docs/tasks/administer-cluster/verify-signed-artifacts/

---

Kubernetes 文档任务管理集群- 验证已签名容器镜像
# 验证已签名容器镜像特性状态：
`Kubernetes v1.24 [alpha]`准备开始你需要安装以下工具：
`cosign`（安装指南)`curl`（通常由你的操作系统提供）`jq`（下载 jq）验证二进制签名Kubernetes 发布过程使用 cosign 的无密钥签名对所有二进制工件（压缩包、
SPDX 文件、 独立的二进制文件）签名。要验证一个特定的二进制文件，
获取组件时要包含其签名和证书：
URL=https://dl.k8s.io/release/v1.36.0/bin/linux/amd64
BINARY=kubectl

FILES=(
    &#34;$BINARY&#34;
    &#34;$BINARY.sig&#34;
    &#34;$BINARY.cert&#34;
)

for FILE in &#34;${FILES[@]}&#34;; do
    curl -sSfL --retry 3 --retry-delay 3 &#34;$URL/$FILE&#34; -o &#34;$FILE&#34;
done
然后使用 `cosign verify-blob` 验证二进制文件：cosign verify-blob &#34;$BINARY&#34; \
  --signature &#34;$BINARY&#34;.sig \
  --certificate &#34;$BINARY&#34;.cert \
  --certificate-identity krel-staging@k8s-releng-prod.iam.gserviceaccount.com \
  --certificate-oidc-issuer https://accounts.google.com
#### 说明：Cosign 2.0 需要指定 `--certificate-identity` 和 `--certificate-oidc-issuer` 选项。想要进一步了解无密钥签名，请参考
Keyless Signatures。Cosign 的早期版本还需要设置 `COSIGN_EXPERIMENTAL=1`。如需更多信息，请参考
sigstore Blog验证镜像签名完整的镜像签名列表请参见发行版本。从这个列表中选择一个镜像，并使用 `cosign verify` 命令来验证它的签名：cosign verify registry.k8s.io/kube-apiserver-amd64:v1.36.0 \
  --certificate-identity krel-trust@k8s-releng-prod.iam.gserviceaccount.com \
  --certificate-oidc-issuer https://accounts.google.com \
  | jq .
验证所有控制平面组件镜像 验证最新稳定版（v1.36.0）所有已签名的控制平面组件镜像，
请运行以下命令：
curl -Ls &#34;https://sbom.k8s.io/$(curl -Ls https://dl.k8s.io/release/stable.txt)/release&#34; \
  | grep &#34;SPDXID: SPDXRef-Package-registry.k8s.io&#34; \
  | grep -v sha256 | cut -d- -f3- | sed &#39;s/-/\//&#39; | sed &#39;s/-v1/:v1/&#39; \
  | sort &gt; images.txt
input=images.txt
while IFS= read -r image
do
  cosign verify &#34;$image&#34; \
    --certificate-identity krel-trust@k8s-releng-prod.iam.gserviceaccount.com \
    --certificate-oidc-issuer https://accounts.google.com \
    | jq .
done &lt; &#34;$input&#34;
当你完成某个镜像的验证时，可以在你的 Pod 清单通过摘要值来指定该镜像，例如：
registry-url/image-name@sha256:45b23dee08af5e43a7fea6c4cf9c25ccf269ee113168c19722f87876677c5cb2
要了解更多信息，请参考镜像拉取策略章节。使用准入控制器验证镜像签名 有一些非控制平面镜像
（例如 conformance 镜像），
也可以在部署时使用
sigstore policy-controller
控制器验证其签名。以下是一些有助于你开始使用 `policy-controller` 的资源：安装配置选项验证软件物料清单 你可以使用 sigstore 证书和签名或相应的 SHA 文件来验证 Kubernetes 软件物料清单（SBOM）：
# 检索最新可用的 Kubernetes 发行版本
VERSION=$(curl -Ls https://dl.k8s.io/release/stable.txt)

# 验证 SHA512 sum
curl -Ls &#34;https://sbom.k8s.io/$VERSION/release&#34; -o &#34;$VERSION.spdx&#34;
echo &#34;$(curl -Ls &#34;https://sbom.k8s.io/$VERSION/release.sha512&#34;) $VERSION.spdx&#34; | sha512sum --check

# 验证 SHA256 sum
echo &#34;$(curl -Ls &#34;https://sbom.k8s.io/$VERSION/release.sha256&#34;) $VERSION.spdx&#34; | sha256sum --check

# 检索 sigstore 签名和证书
curl -Ls &#34;https://sbom.k8s.io/$VERSION/release.sig&#34; -o &#34;$VERSION.spdx.sig&#34;
curl -Ls &#34;https://sbom.k8s.io/$VERSION/release.cert&#34; -o &#34;$VERSION.spdx.cert&#34;

# 验证 sigstore 签名
cosign verify-blob \
    --certificate &#34;$VERSION.spdx.cert&#34; \
    --signature &#34;$VERSION.spdx.sig&#34; \
    --certificate-identity krel-staging@k8s-releng-prod.iam.gserviceaccount.com \
    --certificate-oidc-issuer https://accounts.google.com \
    &#34;$VERSION.spdx&#34;
## 反馈此页是否对你有帮助？
是
否感谢反馈。如果你有一个关于如何使用 Kubernetes 的具体问题需要答案，可以访问
Stack Overflow.
如果需要，请在 GitHub 仓库 上登记新的问题
报告问题
或者
提出改进建议.最后修改 September 20, 2024 at 9:04 AM PST: sync install-kubeadm verify-signed-artifacts custom-resource-definitions (e3dd942a79)