# Terraform + Kubernetes 故障排查演示

## 📊 演示概况

本演示展示了运维知识库 Agent 如何诊断和解决 **5 个常见的 Terraform + K8s 集成错误**。

| 场景 | 错误类型 | 表现 | 解决方案 |
|-----|---------|------|---------|
| 1 | **证书过期** | `x509: certificate has expired` | kubeadm 证书续期 |
| 2 | **资源不足** | `Insufficient cpu/memory` | Pod 调优、节点扩容 |
| 3 | **Dockershim 移除** | `dockershim.sock: no such file` | 迁移到 containerd |
| 4 | **网络策略阻止** | Pod 无法接收入站流量 | 配置 allow 规则 |
| 5 | **节点资源枯竭** | Pod 无法调度 | HPA、VPA、扩容 |

---

## 🚀 运行演示

### 快速演示（已预装示例答案）
```bash
cd /Users/kongxiangrui/k8s-qa-agent
bash demo_all_scenarios.sh
```

### 实时演示（需要 API Key）
```bash
export ANTHROPIC_API_KEY="sk-ant-..."
python3 simulate_terraform_error.py
```

---

## 📝 每个场景的完整诊断

### 场景 1️⃣: 证书过期导致 kubectl 认证失败

**Terraform 代码**
```hcl
resource "kubernetes_namespace" "example" {
  metadata {
    name = "production"
  }
}
```

**❌ 报错**
```
Error: x509: certificate has expired or is not yet valid
```

**🔍 根本原因**
- kubeadm 集群的证书有效期只有 1 年
- 集群长时间未维护
- 客户端证书过期

**✅ 解决方案**
```bash
# 1. 检查证书过期时间
kubeadm certs check-expiration

# 2. 续期所有证书
kubeadm certs renew all

# 3. 重启 kubelet
systemctl restart kubelet
```

**📚 涉及文档**
- `certificates.md` - 手动生成证书
- `kubeadm-certs.md` - 使用 kubeadm 进行证书管理

---

### 场景 2️⃣: Pod 副本数不足 - 资源约束

**Terraform 代码**
```hcl
resource "kubernetes_deployment" "nginx" {
  spec {
    replicas = 3
    template {
      spec {
        container {
          image = "nginx:latest"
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
```

**❌ 报错**
```
FailedScheduling: 0/3 nodes are available: Insufficient cpu (3), Insufficient memory (3)
```

**🔍 根本原因**
- Pod 申请的资源量大于节点可用资源
- 没有足够的节点来调度所有副本
- 其他 Pod 占用了大量资源

**✅ 解决方案 - 方案 A: 减少资源请求**
```hcl
resources {
  requests = {
    cpu    = "100m"      # 降低 CPU 请求
    memory = "128Mi"     # 降低内存请求
  }
  limits = {
    cpu    = "500m"
    memory = "256Mi"
  }
}
```

**✅ 解决方案 - 方案 B: 增加集群节点**
```bash
# 扩展节点池
kubectl get nodes  # 检查当前节点数
# 添加新节点（依赖于基础设施提供商）
```

**✅ 解决方案 - 方案 C: 配置资源配额**
```hcl
resource "kubernetes_resource_quota" "compute" {
  metadata {
    name      = "compute-quota"
    namespace = "production"
  }

  spec {
    hard = {
      "requests.cpu"    = "10"
      "requests.memory" = "20Gi"
    }
  }
}
```

**📚 涉及文档**
- `manage-resources.md` - 管理内存、CPU 和 API 资源
- `memory-constraint-namespace.md` - 配置命名空间内存约束
- `cpu-default-namespace.md` - 配置命名空间 CPU 限制

---

### 场景 3️⃣: Dockershim 已删除 - 容器运行时错误

**Terraform 代码**
```hcl
resource "kubernetes_pod" "test" {
  spec {
    container {
      image   = "busybox:latest"
      command = ["sleep", "3600"]
    }
  }
}
```

**❌ 报错**
```
CrashLoopBackOff
dial unix /var/run/dockershim.sock: connect: no such file or directory
```

**🔍 根本原因**
- Kubernetes 1.24+ 移除了 dockershim 支持
- 集群运行时从 Docker Engine 迁移到 containerd
- kubelet 仍在尝试使用不存在的 dockershim.sock

**✅ 解决方案 - 迁移到 containerd（推荐）**

在每个节点执行：
```bash
# 1. 安装 containerd
sudo apt-get install -y containerd.io

# 2. 配置 containerd
sudo mkdir -p /etc/containerd
containerd config default | sudo tee /etc/containerd/config.toml

# 3. 重启 containerd
sudo systemctl restart containerd

# 4. 配置 kubelet 使用 containerd
echo 'KUBELET_EXTRA_ARGS="--container-runtime=remote --container-runtime-endpoint=unix:///var/run/containerd/containerd.sock"' | sudo tee /etc/sysconfig/kubelet

# 5. 重启 kubelet
sudo systemctl restart kubelet
```

**✅ Terraform 自动化方案**
```hcl
resource "null_resource" "migrate_from_dockershim" {
  provisioner "remote-exec" {
    inline = [
      "set -e",
      "sudo systemctl stop kubelet",
      "sudo apt-get install -y containerd.io",
      "sudo mkdir -p /etc/containerd",
      "containerd config default | sudo tee /etc/containerd/config.toml",
      "sudo systemctl start containerd",
      "echo 'KUBELET_EXTRA_ARGS=\"--container-runtime=remote --container-runtime-endpoint=unix:///var/run/containerd/containerd.sock\"' | sudo tee /etc/sysconfig/kubelet",
      "sudo systemctl start kubelet",
    ]

    connection {
      type        = "ssh"
      user        = "ubuntu"
      private_key = file("~/.ssh/id_rsa")
      host        = var.node_ip
    }
  }
}
```

**📚 涉及文档**
- `migrating-from-dockershim.md` - 从 Dockershim 迁移
- `change-runtime-containerd.md` - 将容器运行时改为 containerd
- `find-out-runtime-you-use.md` - 查明节点使用的容器运行时

---

### 场景 4️⃣: 网络策略阻止流量

**Terraform 代码**
```hcl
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
```

**❌ 报错**
```
Pod connectivity failed
The pod is running but cannot receive any incoming traffic
```

**🔍 根本原因**
- NetworkPolicy `deny-all-ingress` 阻止所有入站流量
- 所有来自外部的连接都被拒绝
- 健康检查和监控也无法工作

**✅ 解决方案 - 配置允许规则**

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

    # 允许来自 ingress controller 的流量
    ingress {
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

    # 允许来自监控系统的健康检查
    ingress {
      from {
        pod_selector {
          match_labels = {
            app = "prometheus"
          }
        }
      }
      ports {
        port     = "9090"
        protocol = "TCP"
      }
    }
  }
}
```

**✅ 最佳实践**
```hcl
# 1. 默认拒绝所有
resource "kubernetes_network_policy" "default_deny" {
  metadata {
    name = "default-deny-ingress"
  }
  spec {
    pod_selector {}
    policy_types = ["Ingress"]
  }
}

# 2. 逐个允许必要的流量
resource "kubernetes_network_policy" "allow_necessary" {
  # ... 配置具体的 allow 规则
}
```

**📚 涉及文档**
- `declare-network-policy.md` - 声明网络策略
- `network-policy-provider.md` - 安装网络策略驱动（Calico、Cilium 等）
- `calico-network-policy.md` - 使用 Calico 提供 NetworkPolicy

---

### 场景 5️⃣: 节点资源枯竭 - Pod 无法调度

**Terraform 代码**
```hcl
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
```

**❌ 报错**
```
Desired replicas: 10
Created replicas: 5
FailedScheduling: 0/3 nodes are available: Insufficient cpu (3), Insufficient memory (2)
```

**🔍 根本原因**
- 虽然有 3 个节点，但每个节点的资源都已分配给其他 Pod
- 无法找到一个有足够资源的节点来调度新 Pod
- 这是资源碎片化问题

**✅ 解决方案 - 方案 A: 添加新节点**
```bash
# 使用 Terraform 扩展节点池
terraform apply -var="desired_capacity=5"
```

**✅ 解决方案 - 方案 B: 使用 HPA（水平自动扩展）**
```hcl
resource "kubernetes_horizontal_pod_autoscaler" "app" {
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
    target_memory_utilization_percentage = 80
  }
}
```

**✅ 解决方案 - 方案 C: 使用 VPA（垂直自动扩展）**
```bash
# 自动调整 Pod 资源请求
kubectl apply -f https://github.com/kubernetes/autoscaler/releases/download/vertical-pod-autoscaler-0.14.0/vpa-v0.14.0.yaml
```

**✅ 解决方案 - 方案 D: 优先级队列**
```hcl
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

**📚 涉及文档**
- `manage-resources.md` - 管理内存、CPU 和 API 资源
- `reserve-compute-resources.md` - 为系统守护进程预留计算资源
- `extended-resource-node.md` - 为节点发布扩展资源

---

## 📊 演示总结

| 错误类型 | 快速诊断 | 推荐解决方案 | 文档数 |
|---------|---------|-----------|-------|
| 证书过期 | `kubeadm certs check-expiration` | 证书续期 | 2 |
| 资源不足 | `kubectl top nodes/pods` | 调优 + 扩容 | 5 |
| Dockershim 移除 | 检查 `/var/run/dockershim.sock` | 迁移到 containerd | 3 |
| 网络策略 | `kubectl get networkpolicy` | 配置 allow 规则 | 6 |
| 节点资源 | `kubectl describe node` | HPA/VPA + 扩容 | 3 |

---

## 🔄 完整工作流程

```
用户遇到 Terraform 报错
  ↓
运维知识库 Agent 接收问题
  ↓
本地 TF-IDF 检索相关 K8s 文档
  ↓
Claude API 基于文档生成诊断
  ↓
返回：
  - 问题根因分析
  - 快速排查命令
  - 多个解决方案（含 Terraform 示例）
  - 最佳实践和预防措施
  ↓
用户应用解决方案
```

---

## 💡 关键技巧

### 1. 始终优先诊断
```bash
# ❌ 不要直接修改配置
# ✅ 先诊断根本原因
kubectl describe pod <pod-name>
kubectl get events
kubectl logs <pod-name>
```

### 2. 循序渐进应用规则
```hcl
# ❌ 不要一次性应用 deny-all
# ✅ 先配置允许规则，再应用拒绝规则
# 1. 配置 allow 规则
# 2. 测试流量
# 3. 再应用 deny-all
```

### 3. 资源申报要合理
```hcl
# ❌ 不要过度申报
# requests: cpu = "10"   (太多)
# ✅ 根据实际需求申报
# requests: cpu = "100m" (更合理)
```

### 4. 使用自动化工具
```
HPA (Horizontal Pod Autoscaler) → 副本数自动调整
VPA (Vertical Pod Autoscaler)   → 资源请求自动调整
PDB (Pod Disruption Budgets)    → 故障转移保证
```

---

## 📚 完整文档索引

该演示涉及的所有 K8s 官方文档已保存在 `/Users/kongxiangrui/k8s-qa-agent/data/docs/` 中，包括：

**证书相关**
- `certificates.md` - 手动生成证书
- `kubeadm-certs.md` - 使用 kubeadm 进行证书管理

**资源管理**
- `manage-resources.md` - 管理内存、CPU 和 API 资源
- `memory-constraint-namespace.md` - 内存约束
- `cpu-constraint-namespace.md` - CPU 约束
- `quota-memory-cpu-namespace.md` - 资源配额

**容器运行时**
- `migrating-from-dockershim.md` - Dockershim 迁移指南
- `change-runtime-containerd.md` - 迁移到 containerd
- `find-out-runtime-you-use.md` - 检查当前运行时

**网络策略**
- `declare-network-policy.md` - 网络策略声明
- `network-policy-provider.md` - 网络策略驱动
- `calico-network-policy.md` - Calico 网络策略
- `cilium-network-policy.md` - Cilium 网络策略

**集群管理**
- `kubeadm.md` - kubeadm 管理
- `cluster-upgrade.md` - 集群升级
- `reserve-compute-resources.md` - 资源预留

---

## 🎯 下一步

### 对于演示用户
1. 运行 `bash demo_all_scenarios.sh` 查看所有场景
2. 设置 API Key 后运行 `python3 simulate_terraform_error.py`
3. 添加你自己的故障场景到知识库

### 对于生产环境
1. 将知识库集成到你的 CD/CD 流程
2. 为团队定制问题模板
3. 定期更新文档库（新版本的 K8s 发布时）
4. 监控常见错误并优化文档

---

**演示完成！** 🎉
