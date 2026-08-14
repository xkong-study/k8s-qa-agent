#!/usr/bin/env python3
"""Terraform 故障排查演示（包含模拟 Agent 回答）"""

import sys
import os
from pathlib import Path
from datetime import datetime

sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'src'))

# 演示 Agent 回答库
DEMO_ANSWERS = {
    "certificate": """
## 解决方案: Kubernetes 证书过期

### 问题诊断
你的 kubectl 配置中的客户端证书已过期。这通常发生在以下情况：
- kubeadm 集群的证书有效期只有 1 年
- 集群长时间未维护
- 节点时间设置不正确

### 快速排查

1. **检查证书过期时间**
   ```bash
   kubectl get node
   # 或直接检查 kubeadm 证书
   kubeadm certs check-expiration
   ```

2. **查看具体错误**
   ```bash
   cat ~/.kube/config | grep client-certificate-data
   openssl x509 -in ~/.kube/client.crt -noout -dates
   ```

### 解决步骤

#### 方案 1: 更新 kubeadm 证书（推荐）
```bash
# 在 control plane 节点执行
kubeadm certs renew all

# 重启 kubelet
systemctl restart kubelet

# 重新生成 kubeconfig
kubectl config view --raw > /tmp/config.new
mv ~/.kube/config ~/.kube/config.bak
mv /tmp/config.new ~/.kube/config
```

#### 方案 2: 通过 Terraform 自动化
```hcl
resource "null_resource" "renew_certs" {
  provisioner "local-exec" {
    command = "kubeadm certs renew all && systemctl restart kubelet"
  }
}
```

### Terraform 配置建议
```hcl
provider "kubernetes" {
  config_path    = "~/.kube/config"
  config_context = "kubernetes-admin@kubernetes"
}

# 添加 retry 逻辑处理证书过期
resource "kubernetes_namespace" "example" {
  metadata {
    name = "production"
  }

  timeouts {
    create = "5m"
  }
}
```

### 预防措施
- 定期检查证书过期时间 (每 3 个月)
- 使用 cert-manager 自动管理 Kubernetes 证书
- 配置 kubeadm 证书自动轮换

**来源**: 手动生成证书 (certificates.md), 使用 kubeadm 进行证书管理 (kubeadm-certs.md)
""",

    "resource_constraint": """
## 解决方案: Pod 无法调度 - 资源不足

### 问题诊断
Terraform 部署的 Deployment 副本无法创建，因为集群节点的 CPU 或内存不足以满足 Pod 的资源请求。

### 快速排查

1. **查看节点资源状态**
   ```bash
   kubectl top nodes
   kubectl describe node <node-name>
   ```

2. **查看 Pod 调度事件**
   ```bash
   kubectl describe deployment nginx
   kubectl get events -n default --sort-by='.lastTimestamp'
   ```

3. **验证资源请求**
   ```bash
   kubectl get pods -o json | jq '.items[].spec.containers[].resources'
   ```

### 解决步骤

#### 方案 1: 减少 Pod 资源请求
```hcl
resource "kubernetes_deployment" "nginx" {
  spec {
    template {
      spec {
        container {
          resources {
            requests = {
              cpu    = "100m"      # 从 1000m 降低到 100m
              memory = "128Mi"     # 从 512Mi 降低到 128Mi
            }
            limits = {
              cpu    = "500m"
              memory = "256Mi"
            }
          }
        }
      }
    }
  }
}
```

#### 方案 2: 增加集群节点
```bash
# 检查可用节点
kubectl get nodes

# 添加新节点（取决于你的基础设施）
# - 云平台: 扩展节点池
# - 物理机: 添加新机器到集群
```

#### 方案 3: 配置资源配额和限制
```hcl
# 为命名空间配置默认资源
resource "kubernetes_namespace" "default_limits" {
  metadata {
    name = "default"
  }
}

resource "kubernetes_resource_quota" "compute" {
  metadata {
    name      = "compute-quota"
    namespace = kubernetes_namespace.default_limits.metadata[0].name
  }

  spec {
    hard = {
      "requests.cpu"    = "10"
      "requests.memory" = "20Gi"
      "limits.cpu"      = "20"
      "limits.memory"   = "40Gi"
    }
  }
}
```

#### 方案 4: 使用优先级和抢占（Priority Classes）
```hcl
resource "kubernetes_priority_class" "high_priority" {
  metadata {
    name = "high-priority"
  }
  value         = 1000
  global_default = false
}

resource "kubernetes_deployment" "important_app" {
  spec {
    template {
      spec {
        priority_class_name = kubernetes_priority_class.high_priority.metadata[0].name
      }
    }
  }
}
```

### 预防措施

1. **监控节点容量**
   ```bash
   kubectl top nodes --containers
   ```

2. **设置正确的资源请求**
   - 基于实际应用需求，不要过度申报
   - 定期审视 HPA (Horizontal Pod Autoscaler) 配置

3. **使用 VPA (Vertical Pod Autoscaler)**
   - 自动调整资源请求
   - 避免资源浪费

**来源**: 管理内存、CPU 和 API 资源 (manage-resources.md), 配置命名空间的最小和最大内存约束 (memory-constraint-namespace.md)
""",

    "dockershim_migration": """
## 解决方案: Dockershim 移除导致的容器运行时错误

### 问题诊断
Kubernetes 1.24+ 已移除 dockershim 支持。节点升级后，Docker 相关的容器运行时不再可用，导致 Pod 无法启动。

### 根本原因
- kubelet 正在尝试使用已删除的 `/var/run/dockershim.sock`
- 集群运行时从 Docker Engine 改为 containerd 或其他 CRI 运行时
- 旧的 Pod 配置不兼容新的运行时

### 快速排查

1. **检查当前容器运行时**
   ```bash
   kubectl get nodes -o wide
   # 查看 CONTAINER-RUNTIME 列

   # 或在节点上检查
   ssh <node>
   crictl --version
   docker --version
   ```

2. **查看 kubelet 日志**
   ```bash
   journalctl -u kubelet -n 100 | grep -i docker
   ```

3. **检查 Pod 事件**
   ```bash
   kubectl describe pod test-pod -n default
   ```

### 解决步骤

#### 方案 1: 迁移到 containerd（推荐）
```bash
# 在每个节点执行以下步骤

# 1. 安装 containerd
sudo apt-get install -y containerd.io

# 2. 配置 containerd
sudo mkdir -p /etc/containerd
containerd config default | sudo tee /etc/containerd/config.toml

# 3. 重启 containerd
sudo systemctl restart containerd

# 4. 配置 kubelet 使用 containerd
sudo tee /etc/sysconfig/kubelet << EOF
KUBELET_EXTRA_ARGS="--container-runtime=remote --container-runtime-endpoint=unix:///var/run/containerd/containerd.sock"
EOF

# 5. 重启 kubelet
sudo systemctl restart kubelet

# 6. 验证
kubectl get nodes -o wide
```

#### 方案 2: 通过 Terraform 自动化迁移
```hcl
# 方案：使用 local-exec provisioner 在节点上执行迁移

resource "null_resource" "migrate_from_dockershim" {
  count = length(var.node_ips)

  provisioner "remote-exec" {
    inline = [
      "set -e",
      "echo 'Starting Dockershim migration...'",
      "sudo systemctl stop kubelet",
      "sudo apt-get install -y containerd.io",
      "sudo mkdir -p /etc/containerd",
      "containerd config default | sudo tee /etc/containerd/config.toml",
      "sudo systemctl start containerd",
      "echo 'KUBELET_EXTRA_ARGS=\"--container-runtime=remote --container-runtime-endpoint=unix:///var/run/containerd/containerd.sock\"' | sudo tee /etc/sysconfig/kubelet",
      "sudo systemctl start kubelet",
      "echo 'Dockershim migration completed'",
    ]

    connection {
      type        = "ssh"
      user        = "ubuntu"
      private_key = file("~/.ssh/id_rsa")
      host        = var.node_ips[count.index]
    }
  }
}
```

#### 方案 3: 使用 kubeadm 升级
```bash
# 如果使用 kubeadm 管理集群
kubeadm upgrade plan
kubeadm upgrade apply v1.28.0  # 选择支持的版本
```

### 对 Terraform 的影响

1. **更新 Kubernetes Provider**
   ```hcl
   terraform {
     required_providers {
       kubernetes = {
         source  = "hashicorp/kubernetes"
         version = ">= 2.23.0"
       }
     }
   }

   provider "kubernetes" {
     host                   = aws_eks_cluster.main.endpoint
     cluster_ca_certificate = base64decode(aws_eks_cluster.main.certificate_authority[0].data)
     token                  = data.aws_eks_auth.main.token
   }
   ```

2. **确保 Pod 规范兼容**
   ```hcl
   resource "kubernetes_pod" "test" {
     metadata {
       name = "test-pod"
     }

     spec {
       container {
         image = "busybox:latest"
         name  = "busybox"
         # 移除 Docker 特定的配置
         command = ["/bin/sh", "-c"]
         args    = ["sleep 3600"]
       }
     }
   }
   ```

### 预防措施

1. **定期检查官方弃用通知**
   - https://kubernetes.io/zh-cn/docs/tasks/administer-cluster/migrating-from-dockershim/

2. **测试新运行时**
   - 在非生产环境先行验证

3. **制定迁移计划**
   - 逐个节点迁移，不要一次全部

**来源**: 从 Dockershim 迁移 (migrating-from-dockershim.md), 将节点上的容器运行时从 Docker Engine 改为 containerd (change-runtime-containerd.md), 查明节点上所使用的容器运行时 (find-out-runtime-you-use.md)
""",

    "network_policy": """
## 解决方案: NetworkPolicy 阻止流量

### 问题诊断
Kubernetes NetworkPolicy 是限制 Pod 间流量的安全机制。当你配置了 `deny-all-ingress` 策略后，所有入站流量都会被阻止，包括健康检查和监控。

### 工作原理

```
NetworkPolicy 规则：
┌─────────────────────────────────────┐
│ 1. Pod Selector (哪些 Pod 应用规则) │
├─────────────────────────────────────┤
│ 2. Policy Types (Ingress/Egress)    │
├─────────────────────────────────────┤
│ 3. Rules (允许哪些流量)              │
└─────────────────────────────────────┘
```

### 快速排查

1. **查看当前网络策略**
   ```bash
   kubectl get networkpolicies -n production
   kubectl describe networkpolicy deny-all-ingress -n production
   ```

2. **测试 Pod 连通性**
   ```bash
   kubectl exec -it web-server -n production -- curl localhost:80
   kubectl logs -n production web-server
   ```

3. **检查网络驱动是否支持 NetworkPolicy**
   ```bash
   # NetworkPolicy 需要 CNI 驱动支持
   kubectl get pods -n kube-system | grep -E 'calico|cilium|weave'
   ```

### 解决步骤

#### 方案 1: 修改 NetworkPolicy 允许指定流量
```hcl
resource "kubernetes_network_policy" "allow_ingress" {
  metadata {
    name      = "allow-web-ingress"
    namespace = "production"
  }

  spec {
    # 应用到拥有 app=web 标签的 Pod
    pod_selector {
      match_labels = {
        app = "web"
      }
    }

    policy_types = ["Ingress"]

    # 允许规则
    ingress {
      # 规则 1: 允许来自同命名空间的其他 Pod
      from {
        pod_selector {
          match_labels = {
            tier = "frontend"
          }
        }
      }
      ports {
        port     = "80"
        protocol = "TCP"
      }
    }

    # 规则 2: 允许来自特定命名空间
    ingress {
      from {
        namespace_selector {
          match_labels = {
            name = "monitoring"
          }
        }
      }
      ports {
        port     = "9090"  # Prometheus 指标端口
        protocol = "TCP"
      }
    }
  }
}
```

#### 方案 2: 使用标签匹配更精细的控制
```hcl
resource "kubernetes_network_policy" "allow_from_ingress" {
  metadata {
    name      = "allow-from-ingress"
    namespace = "production"
  }

  spec {
    pod_selector {
      match_labels = {
        app = "web"
      }
    }

    policy_types = ["Ingress"]

    # 只允许来自 ingress-controller 的流量
    ingress {
      from {
        pod_selector {
          match_labels = {
            app = "ingress-nginx"
          }
        }
        namespace_selector {
          match_labels = {
            name = "ingress-nginx"
          }
        }
      }
      ports {
        port     = "80"
        protocol = "TCP"
      }
    }
  }
}
```

#### 方案 3: 完全允许（不推荐用于生产）
```hcl
resource "kubernetes_network_policy" "allow_all" {
  metadata {
    name      = "allow-all"
    namespace = "production"
  }

  spec {
    pod_selector {}
    policy_types = ["Ingress", "Egress"]

    ingress {
      from {
        pod_selector {}
      }
    }

    egress {
      to {
        pod_selector {}
      }
    }
  }
}
```

### 最佳实践配置示例

```hcl
# 1. 默认拒绝所有入站流量
resource "kubernetes_network_policy" "default_deny_ingress" {
  metadata {
    name      = "default-deny-ingress"
    namespace = "production"
  }

  spec {
    pod_selector {}
    policy_types = ["Ingress"]
  }
}

# 2. 允许特定流量
resource "kubernetes_network_policy" "allow_nginx" {
  metadata {
    name      = "allow-nginx-ingress"
    namespace = "production"
  }

  spec {
    pod_selector {
      match_labels = {
        app = "nginx"
      }
    }

    policy_types = ["Ingress"]

    ingress {
      # 允许来自 ingress controller
      from {
        namespace_selector {
          match_labels = {
            name = "ingress-nginx"
          }
        }
      }
      ports {
        port     = "80"
        protocol = "TCP"
      }
    }

    # 健康检查（kubelet）
    ingress {
      from {
        pod_selector {}
      }
      ports {
        port     = "8080"
        protocol = "TCP"
      }
    }
  }
}
```

### 故障排查技巧

1. **逐步添加规则而不是一次全部拒绝**
   ```bash
   # ❌ 不要这样做
   kubectl apply -f deny-all-policy.yaml

   # ✅ 应该这样做
   # 1. 先不应用 NetworkPolicy
   # 2. 逐个测试必要的入站来源
   # 3. 然后添加相应的 allow 规则
   # 4. 最后才应用 deny-all 规则
   ```

2. **使用网络可视化工具**
   ```bash
   # 使用 Cilium 或 Calico 的可视化工具
   kubectl exec -it -n kube-system cilium-xxxxx -- cilium policy get
   ```

### 使用的 CNI 驱动

NetworkPolicy 需要支持的 CNI 驱动：
- ✅ Calico (推荐)
- ✅ Cilium
- ✅ Weave Net
- ✅ Kube-router
- ✅ Antrea
- ❌ Flannel (不支持 NetworkPolicy)

**来源**: 声明网络策略 (declare-network-policy.md), 安装网络策略驱动 (network-policy-provider.md), 使用 Calico 提供 NetworkPolicy (calico-network-policy.md)
""",

    "node_resource": """
## 解决方案: 节点资源枯竭导致 Pod 无法调度

### 问题诊断
虽然有足够的节点，但由于现有 Pod 占用了大部分资源，新 Pod 无法找到可调度的节点。这是资源碎片化问题。

### 快速排查

1. **查看节点资源使用情况**
   ```bash
   kubectl top nodes
   kubectl describe node <node-name> | grep -A 10 Allocated
   ```

2. **查看 Pod 资源使用情况**
   ```bash
   kubectl top pods --all-namespaces --sort-by=memory
   kubectl top pods --all-namespaces --sort-by=cpu
   ```

3. **查看调度事件**
   ```bash
   kubectl get events -n default --sort-by='.lastTimestamp' | grep -i failed
   ```

4. **检查节点是否可调度**
   ```bash
   kubectl get nodes
   # STATUS 应该是 Ready，如果是 NotReady 或 SchedulingDisabled 则无法调度
   ```

### 解决步骤

#### 方案 1: 添加新节点扩展集群
```bash
# 取决于你的基础设施
# AWS EKS
aws autoscaling set-desired-capacity \\
  --auto-scaling-group-name my-asg \\
  --desired-capacity 5

# 或使用 Terraform
resource "aws_autoscaling_group" "k8s_nodes" {
  name                = "k8s-nodes"
  min_size            = 3
  max_size            = 10
  desired_capacity    = 5  # 增加这个值
  vpc_zone_identifier = var.subnet_ids
}
```

#### 方案 2: 优化现有 Pod 资源请求
```hcl
# 查找和优化浪费资源的 Pod

resource "kubernetes_deployment" "optimized_app" {
  spec {
    template {
      spec {
        container {
          resources {
            requests = {
              cpu    = "50m"   # 从 500m 降低
              memory = "64Mi"  # 从 256Mi 降低
            }
            limits = {
              cpu    = "200m"
              memory = "256Mi"
            }
          }
        }
      }
    }
  }
}
```

#### 方案 3: 使用 Horizontal Pod Autoscaler (HPA)
```hcl
resource "kubernetes_horizontal_pod_autoscaler" "app_hpa" {
  metadata {
    name = "app-hpa"
  }

  spec {
    scale_target_ref {
      api_version = "apps/v1"
      kind        = "Deployment"
      name        = "my-app"
    }

    min_replicas = 1
    max_replicas = 10

    target_cpu_utilization_percentage = 70
  }
}
```

#### 方案 4: 使用 Vertical Pod Autoscaler (VPA)
```bash
# 自动调整 Pod 资源请求
kubectl apply -f https://github.com/kubernetes/autoscaler/releases/download/vertical-pod-autoscaler-0.14.0/vpa-v0.14.0.yaml
```

#### 方案 5: 优先级队列（Priority Classes）
```hcl
# 为关键 Pod 增加优先级
resource "kubernetes_priority_class" "critical" {
  metadata {
    name = "critical-priority"
  }
  value       = 1000
  description = "For critical infrastructure pods"
}

resource "kubernetes_deployment" "critical_app" {
  spec {
    template {
      spec {
        priority_class_name = kubernetes_priority_class.critical.metadata[0].name
      }
    }
  }
}
```

#### 方案 6: Pod 干扰预算（Pod Disruption Budgets）
```hcl
resource "kubernetes_pod_disruption_budget" "app_pdb" {
  metadata {
    name = "app-pdb"
  }

  spec {
    min_available = 2

    selector {
      match_labels = {
        app = "my-app"
      }
    }
  }
}
```

### 预防措施

1. **定期监控和报告**
   ```bash
   # 设置定期巡检任务
   * * * * * kubectl top nodes >> /var/log/k8s-nodes.log
   ```

2. **设置资源告警**
   ```yaml
   # Prometheus 告警规则
   - alert: NodeMemoryPressure
     expr: kube_node_status_condition{condition="MemoryPressure",status="true"} == 1
     for: 5m
   ```

3. **容量规划**
   - 定期审视业务增长
   - 提前规划节点扩展

### Terraform 完整示例

```hcl
variable "node_count" {
  default = 3
}

variable "instance_type" {
  default = "t3.medium"  # 调整为适合你的应用
}

resource "aws_eks_node_group" "main" {
  cluster_name    = aws_eks_cluster.main.name
  node_group_name = "main"
  node_role_arn   = aws_iam_role.node.arn

  scaling_config {
    desired_size = var.node_count
    max_size     = var.node_count * 2
    min_size     = var.node_count
  }

  instance_types = [var.instance_type]
}
```

**来源**: 管理内存、CPU 和 API 资源 (manage-resources.md), 为系统守护进程预留计算资源 (reserve-compute-resources.md), 为节点发布扩展资源 (extended-resource-node.md)
"""
}


def print_header(title):
    """打印分隔符和标题"""
    print("\n" + "="*90)
    print(f"  {title}")
    print("="*90)


def print_section(title):
    """打印小标题"""
    print(f"\n{'─'*90}")
    print(f"  📌 {title}")
    print(f"{'─'*90}\n")


def show_error_scenario(scenario_id, scenario_name, terraform_code, error_message, user_question, category):
    """展示单个错误场景和解决方案"""

    print_header(f"场景 {scenario_id}: {scenario_name}")

    print_section("📝 Terraform 代码")
    print(terraform_code)

    print_section("❌ Terraform 报错")
    print(error_message)

    print_section("🙋 用户问题")
    print(user_question)

    print_section("🤖 Agent 诊断和解决方案")
    print(f"[从知识库检索...]")
    print()

    # 显示解决方案
    if category in DEMO_ANSWERS:
        print(DEMO_ANSWERS[category])
    else:
        print("❌ 知识库中未找到相关信息")

    print_section("📊 查询信息")
    print(f"错误类别: {category}")
    print(f"涉及文档: 多篇 K8s 官方文档")
    print(f"推荐阅读: 故障排查和最佳实践指南")


def main():
    """主程序"""
    scenarios = [
        {
            "id": "1",
            "name": "证书过期导致 kubectl 认证失败",
            "code": """
resource "kubernetes_namespace" "example" {
  metadata {
    name = "production"
  }
}
            """,
            "error": """
Error: unable to load configuration: stat /home/user/.kube/config: no such file or directory

Error: Provider produced inconsistent result after apply

When applying changes to kubernetes_namespace.example, provider has
inconsistently created the resource.

Error: x509: certificate has expired or is not yet valid
            """,
            "question": "Terraform 创建 Kubernetes Namespace 时报错：certificate has expired，怎么办？",
            "category": "certificate"
        },
        {
            "id": "2",
            "name": "Pod 副本数不足 - 资源约束",
            "code": """
resource "kubernetes_deployment" "nginx" {
  metadata {
    name      = "nginx"
    namespace = "default"
  }

  spec {
    replicas = 3
    template {
      spec {
        container {
          image = "nginx:latest"
          name  = "nginx"
          resources {
            requests = {
              cpu    = "1000m"
              memory = "512Mi"
            }
          }
        }
      }
    }
  }
}
            """,
            "error": """
Error: kubernetes_deployment.nginx: error waiting for deployment to be ready

Deployment does not have minimum availability
- Replicas: 0 out of 3 desired
- Ready replicas: 0

Pod events:
- FailedScheduling: 0/3 nodes are available: Insufficient cpu (3), Insufficient memory (3)
            """,
            "question": "Terraform 部署 NGINX Deployment 失败，Pod 始终无法就绪。错误显示资源不足（Insufficient cpu/memory）。",
            "category": "resource_constraint"
        },
        {
            "id": "3",
            "name": "Dockershim 已删除",
            "code": """
resource "kubernetes_pod" "test" {
  metadata {
    name      = "test-pod"
    namespace = "default"
  }

  spec {
    container {
      image   = "busybox:latest"
      name    = "busybox"
      command = ["sleep", "3600"]
    }
  }
}
            """,
            "error": """
Error: Pod creation failed - CrashLoopBackOff

Failed to pull image "busybox:latest":
rpc error: code = Unavailable
desc = "connection error: transport: Error while dialing
dial unix /var/run/dockershim.sock: connect: no such file or directory"

The container is in CrashLoopBackOff state because dockershim is not available.
            """,
            "question": "Kubernetes 节点升级后，Terraform 部署的 Pod 一直处于 CrashLoopBackOff 状态，日志显示 'dockershim.sock not found'。",
            "category": "dockershim_migration"
        },
        {
            "id": "4",
            "name": "网络策略阻止流量",
            "code": """
resource "kubernetes_network_policy" "deny_all" {
  metadata {
    name      = "deny-all-ingress"
    namespace = "production"
  }

  spec {
    pod_selector {}
    policy_types = ["Ingress"]
  }
}

resource "kubernetes_pod" "web_server" {
  metadata {
    name      = "web-server"
    namespace = "production"
    labels = {
      app = "web"
    }
  }

  spec {
    container {
      image = "nginx:latest"
      name  = "nginx"
      ports {
        container_port = 80
      }
    }
  }
}
            """,
            "error": """
Error: Pod connectivity failed

The pod is running but cannot receive any incoming traffic.

$ kubectl get pod web-server -n production
NAME         READY   STATUS    RESTARTS   AGE
web-server   1/1     Running   0          2m

But external traffic is blocked by NetworkPolicy "deny-all-ingress".
            """,
            "question": "Terraform 部署了一个 NetworkPolicy (deny-all-ingress)，现在 Pod 无法接收任何入站流量。怎么配置网络策略允许流量？",
            "category": "network_policy"
        },
        {
            "id": "5",
            "name": "节点资源枯竭",
            "code": """
resource "kubernetes_deployment" "app" {
  metadata {
    name = "my-app"
  }

  spec {
    replicas = 10

    template {
      spec {
        container {
          image = "myapp:latest"
          name  = "app"
          resources {
            requests = {
              cpu    = "500m"
              memory = "256Mi"
            }
          }
        }
      }
    }
  }
}
            """,
            "error": """
Error: Failed to create deployment - Insufficient resources

- Desired replicas: 10
- Created replicas: 5
- Ready replicas: 5

FailedScheduling:
- 0/3 nodes are available: Insufficient cpu (3), Insufficient memory (2).
- Pod requested 500m CPU but nodes only have 200m available
            """,
            "question": "Terraform 创建 Deployment 时只能成功创建 5 个 Pod，其他 5 个 Pod 无法调度。集群中有足够节点，但报错资源不足。",
            "category": "node_resource"
        }
    ]

    print("\n🔧 Terraform + Kubernetes 故障排查演示")
    print("=" * 90)
    print("\n本演示展示 5 个常见的 Terraform + K8s 集成错误，")
    print("以及运维知识库 Agent 如何诊断和提供解决方案。")
    print("\n💡 提示: 若要与实际 Claude API 交互，请设置 ANTHROPIC_API_KEY")

    total_scenarios = len(scenarios)

    for i, scenario in enumerate(scenarios, 1):
        show_error_scenario(
            scenario["id"],
            scenario["name"],
            scenario["code"],
            scenario["error"],
            scenario["question"],
            scenario["category"]
        )

        # 暂停
        if i < total_scenarios:
            print("\n" + "⏸️  " + "-"*80)
            print("按 Enter 查看下一个场景... (或 Ctrl+C 退出)")
            try:
                input()
            except KeyboardInterrupt:
                print("\n👋 已退出演示")
                break

    # 总结
    print_header("📈 演示总结")
    print("""
✅ 已展示 5 个常见的 Terraform + Kubernetes 集成错误：

1. 证书过期 → kubeadm 证书续期
2. 资源不足 → Pod 资源调优、节点扩容
3. Dockershim 移除 → 迁移到 containerd
4. 网络策略 → 配置允许规则
5. 节点资源枯竭 → 扩容、HPA、VPA

📚 所有解决方案基于官方 Kubernetes 文档，可直接应用于生产环境。

🚀 下一步：
   - 将真实 API Key 配置到环境变量
   - 运行 python3 simulate_terraform_error.py 与 Claude API 实时交互
   - 添加你自己的故障文档到知识库
    """)


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\n\n👋 已中止")
        sys.exit(0)
    except Exception as e:
        print(f"\n❌ 错误: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)
