# 手动生成证书

**来源**: https://kubernetes.io/zh-cn/docs/tasks/administer-cluster/certificates/

---

Kubernetes 文档任务管理集群- 手动生成证书
# 手动生成证书在使用客户端证书认证的场景下，你可以通过 `easyrsa`、
`openssl` 或 `cfssl`
等工具以手工方式生成证书。easyrsaeasyrsa 支持以手工方式为你的集群生成证书。下载、解压、初始化打过补丁的 `easyrsa3`。curl -LO https://dl.k8s.io/easy-rsa/easy-rsa.tar.gz
tar xzf easy-rsa.tar.gz
cd easy-rsa-master/easyrsa3
./easyrsa init-pki
生成新的证书颁发机构（CA）。参数 `--batch` 用于设置自动模式；
参数 `--req-cn` 用于设置新的根证书的通用名称（CN）。./easyrsa --batch &#34;--req-cn=${MASTER_IP}@`date +%s`&#34; build-ca nopass
生成服务器证书和秘钥。
参数 `--subject-alt-name` 设置 API 服务器的 IP 和 DNS 名称。
`MASTER_CLUSTER_IP` 用于 API 服务器和控制器管理器，通常取 CIDR 的第一个 IP，
由 `--service-cluster-ip-range` 的参数提供。
参数 `--days` 用于设置证书的过期时间。
下面的示例假定你的默认 DNS 域名为 `cluster.local`。./easyrsa --subject-alt-name=&#34;IP:${MASTER_IP},&#34;\
&#34;IP:${MASTER_CLUSTER_IP},&#34;\
&#34;DNS:kubernetes,&#34;\
&#34;DNS:kubernetes.default,&#34;\
&#34;DNS:kubernetes.default.svc,&#34;\
&#34;DNS:kubernetes.default.svc.cluster,&#34;\
&#34;DNS:kubernetes.default.svc.cluster.local&#34; \
--days=10000 \
build-server-full server nopass
拷贝文件 `pki/ca.crt`、`pki/issued/server.crt` 和 `pki/private/server.key` 到你的目录中。在 API 服务器的启动参数中添加以下参数：
--client-ca-file=/yourdirectory/ca.crt
--tls-cert-file=/yourdirectory/server.crt
--tls-private-key-file=/yourdirectory/server.key
opensslopenssl 支持以手工方式为你的集群生成证书。生成一个 2048 位的 ca.key 文件
openssl genrsa -out ca.key 2048
在 ca.key 文件的基础上，生成 ca.crt 文件（用参数 `-days` 设置证书有效期）openssl req -x509 -new -noenc -key ca.key -subj &#34;/CN=${MASTER_IP}&#34; -days 10000 -out ca.crt
生成一个 2048 位的 server.key 文件：
openssl genrsa -out server.key 2048
创建一个用于生成证书签名请求（CSR）的配置文件。
保存文件（例如：`csr.conf`）前，记得用真实值替换掉尖括号中的值（例如：`&lt;MASTER_IP>`）。
注意：`MASTER_CLUSTER_IP` 就像前一小节所述，它的值是 API 服务器的服务集群 IP。
下面的例子假定你的默认 DNS 域名为 `cluster.local`。[ req ]
default_bits = 2048
prompt = no
default_md = sha256
req_extensions = req_ext
distinguished_name = dn

[ dn ]
C = &lt;country&gt;
ST = &lt;state&gt;
L = &lt;city&gt;
O = &lt;organization&gt;
OU = &lt;organization unit&gt;
CN = &lt;MASTER_IP&gt;

[ req_ext ]
subjectAltName = @alt_names

[ alt_names ]
DNS.1 = kubernetes
DNS.2 = kubernetes.default
DNS.3 = kubernetes.default.svc
DNS.4 = kubernetes.default.svc.cluster
DNS.5 = kubernetes.default.svc.cluster.local
IP.1 = &lt;MASTER_IP&gt;
IP.2 = &lt;MASTER_CLUSTER_IP&gt;

[ v3_ext ]
authorityKeyIdentifier=keyid,issuer:always
basicConstraints=CA:FALSE
keyUsage=keyEncipherment,dataEncipherment
extendedKeyUsage=serverAuth,clientAuth
subjectAltName=@alt_names
基于上面的配置文件生成证书签名请求：
openssl req -new -key server.key -out server.csr -config csr.conf
基于 ca.key、ca.crt 和 server.csr 等三个文件生成服务端证书：
openssl x509 -req -in server.csr -CA ca.crt -CAkey ca.key \
    -CAcreateserial -out server.crt -days 10000 \
    -extensions v3_ext -extfile csr.conf -sha256
查看证书签名请求：
openssl req  -noout -text -in ./server.csr
查看证书：
openssl x509  -noout -text -in ./server.crt
在 API 服务器的启动参数中填写并添加以下参数：
--client-ca-file=/yourdirectory/ca.crt
--tls-cert-file=/yourdirectory/server.crt
--tls-private-key-file=/yourdirectory/server.key
cfsslcfssl 是另一个用于生成证书的工具。下载、解压并准备如下所示的命令行工具。
注意：你可能需要根据所用的硬件体系架构和 cfssl 版本调整示例命令。
curl -L https://github.com/cloudflare/cfssl/releases/download/v1.5.0/cfssl_1.5.0_linux_amd64 -o cfssl
chmod +x cfssl
curl -L https://github.com/cloudflare/cfssl/releases/download/v1.5.0/cfssljson_1.5.0_linux_amd64 -o cfssljson
chmod +x cfssljson
curl -L https://github.com/cloudflare/cfssl/releases/download/v1.5.0/cfssl-certinfo_1.5.0_linux_amd64 -o cfssl-certinfo
chmod +x cfssl-certinfo
创建一个目录，用它保存所生成的构件和初始化 cfssl：
mkdir cert
cd cert
../cfssl print-defaults config &gt; config.json
../cfssl print-defaults csr &gt; csr.json
创建一个 JSON 配置文件来生成 CA 文件，例如：`ca-config.json`：{
  &#34;signing&#34;: {
    &#34;default&#34;: {
      &#34;expiry&#34;: &#34;8760h&#34;
    },
    &#34;profiles&#34;: {
      &#34;kubernetes&#34;: {
        &#34;usages&#34;: [
          &#34;signing&#34;,
          &#34;key encipherment&#34;,
          &#34;server auth&#34;,
          &#34;client auth&#34;
        ],
        &#34;expiry&#34;: &#34;8760h&#34;
      }
    }
  }
}
创建一个 JSON 配置文件，用于 CA 证书签名请求（CSR），例如：`ca-csr.json`。
确认用你需要的值替换掉尖括号中的值。{
  &#34;CN&#34;: &#34;kubernetes&#34;,
  &#34;key&#34;: {
    &#34;algo&#34;: &#34;rsa&#34;,
    &#34;size&#34;: 2048
  },
  &#34;names&#34;:[{
    &#34;C&#34;: &#34;&lt;country&gt;&#34;,
    &#34;ST&#34;: &#34;&lt;state&gt;&#34;,
    &#34;L&#34;: &#34;&lt;city&gt;&#34;,
    &#34;O&#34;: &#34;&lt;organization&gt;&#34;,
    &#34;OU&#34;: &#34;&lt;organization unit&gt;&#34;
  }]
}
生成 CA 秘钥文件（`ca-key.pem`）和证书文件（`ca.pem`）：../cfssl gencert -initca ca-csr.json | ../cfssljson -bare ca
创建一个 JSON 配置文件，用来为 API 服务器生成秘钥和证书，例如：`server-csr.json`。
确认用你需要的值替换掉尖括号中的值。`MASTER_CLUSTER_IP` 是为 API 服务器 指定的服务集群 IP，就像前面小节描述的那样。
以下示例假定你的默认 DNS 域名为`cluster.local`。{
  &#34;CN&#34;: &#34;kubernetes&#34;,
  &#34;hosts&#34;: [
    &#34;127.0.0.1&#34;,
    &#34;&lt;MASTER_IP&gt;&#34;,
    &#34;&lt;MASTER_CLUSTER_IP&gt;&#34;,
    &#34;kubernetes&#34;,
    &#34;kubernetes.default&#34;,
    &#34;kubernetes.default.svc&#34;,
    &#34;kubernetes.default.svc.cluster&#34;,
    &#34;kubernetes.default.svc.cluster.local&#34;
  ],
  &#34;key&#34;: {
    &#34;algo&#34;: &#34;rsa&#34;,
    &#34;size&#34;: 2048
  },
  &#34;names&#34;: [{
    &#34;C&#34;: &#34;&lt;country&gt;&#34;,
    &#34;ST&#34;: &#34;&lt;state&gt;&#34;,
    &#34;L&#34;: &#34;&lt;city&gt;&#34;,
    &#34;O&#34;: &#34;&lt;organization&gt;&#34;,
    &#34;OU&#34;: &#34;&lt;organization unit&gt;&#34;
  }]
}
为 API 服务器生成秘钥和证书，默认会分别存储为`server-key.pem` 和 `server.pem` 两个文件。../cfssl gencert -ca=ca.pem -ca-key=ca-key.pem \
     --config=ca-config.json -profile=kubernetes \
     server-csr.json | ../cfssljson -bare server
分发自签名的 CA 证书 客户端节点可能不认可自签名 CA 证书的有效性。
对于非生产环境，或者运行在公司防火墙后的环境，你可以分发自签名的 CA 证书到所有客户节点，并刷新本地列表以使证书生效。
在每一个客户节点，执行以下操作：
sudo cp ca.crt /usr/local/share/ca-certificates/kubernetes.crt
sudo update-ca-certificates
`Updating certificates in /etc/ssl/certs...
1 added, 0 removed; done.
Running hooks in /etc/ca-certificates/update.d....
done.
`证书 API 你可以通过 `certificates.k8s.io` API 提供 x509 证书，用来做身份验证，
如管理集群中的 TLS 认证文档所述。## 反馈此页是否对你有帮助？
是
否感谢反馈。如果你有一个关于如何使用 Kubernetes 的具体问题需要答案，可以访问
Stack Overflow.
如果需要，请在 GitHub 仓库 上登记新的问题
报告问题
或者
提出改进建议.最后修改 June 22, 2026 at 9:33 AM PST: sync certificates debug-service define-environment-variable-via-file (6d9afead79)