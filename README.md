# 🌐 多云管理平台 (CMP_SNMP)

<div align="center">

![Version](https://img.shields.io/badge/version-1.0.0-blue.svg)
![Python](https://img.shields.io/badge/python-3.6+-green.svg)
![License](https://img.shields.io/badge/license-MIT-orange.svg)
![Based on](https://img.shields.io/badge/based%20on-codo-red.svg)

**基于 [codo](https://github.com/opendevops-cn/codo) 二次开发的多云管理平台，新增 SNMP 协议设备接入能力**

[快速开始](#快速开始) • [功能特性](#功能特性) • [技术栈](#技术栈) • [项目结构](#项目结构) • [部署指南](#部署指南)

</div>

---

## 📋 项目简介

本项目是基于 [codo](https://github.com/opendevops-cn/codo) 开源多云管理平台进行二次开发，在原有功能基础上新增了 **SNMP 协议设备接入** 能力，支持通过 SNMP 协议监控和管理网络设备、服务器等基础设施。

### ✨ 新增功能特性

- 🔌 **SNMP 设备接入**：支持通过 SNMP v1/v2c/v3 协议接入网络设备
- 📊 **设备监控**：实时监控设备状态、性能指标和告警信息
- 🎯 **智能发现**：自动发现网络中的 SNMP 设备
- 📈 **可视化展示**：提供丰富的图表和仪表板展示设备状态

## 🚀 功能特性

- **多云资源管理**：支持阿里云、腾讯云、华为云、AWS 等主流云平台
- **SNMP 设备监控**：网络设备、服务器等基础设施的全面监控
- **自动化运维**：定时任务、脚本执行、配置管理等
- **权限管理**：基于角色的细粒度权限控制
- **API 网关**：统一的 API 入口和认证授权
- **任务调度**：分布式任务调度和管理
- **工具集成**：丰富的运维工具和脚本库

## 🛠 技术栈

### 后端技术
- **Python 3.6+** - 主要开发语言
- **Tornado 6.1** - 异步 Web 框架
- **MySQL 5.7** - 关系型数据库
- **Redis** - 缓存和消息队列
- **Docker** - 容器化部署

### 前端技术
- **Vue.js** - 前端框架
- **Element UI** - UI 组件库
- **ECharts** - 数据可视化

### 开发工具
- **PyCharm 2020.1+** - IDE
- **Docker Compose** - 容器编排

## 📁 项目结构

```
idle-cloud-master/
├── 🌐 cloud-admin/          # 系统管理模块
├── 📊 cloud-cmdb/           # 资源管理模块 (含 SNMP 功能)
├── ⏰ cloud-cron/           # 定时任务管理
├── 🎨 cloud-frontend/       # 前端界面
├── ⚙️  cloud-kerrigan/      # 配置管理模块
├── 📋 cloud-task/           # 任务执行模块
├── 🔧 cloud-tools/          # 工具模块
├── 🚪 api-gateway/          # API 网关
├── 🐳 docker/               # Docker 配置文件
├── 🗄️  sql/                 # 数据库初始化脚本
└── 📖 README.md             # 项目说明文档
```

### 核心模块说明

| 模块 | 功能描述 | 新增特性 |
|------|----------|----------|
| `cloud-cmdb` | 资源管理 | ✨ SNMP 设备接入和监控 |
| `cloud-admin` | 系统管理 | 用户权限、系统配置 |
| `cloud-frontend` | 前端界面 | 设备监控可视化 |
| `cloud-task` | 任务管理 | SNMP 数据采集任务 |
| `api-gateway` | API 网关 | 统一接口管理 |

## 🚀 快速开始

### 环境要求

- Python 3.6+
- MySQL 5.7+
- Redis 3.0+
- Docker & Docker Compose

### 一键部署

1. **克隆项目**
   ```bash
   git clone <repository-url>
   cd idle-cloud-master
   ```

2. **配置环境**
   ```bash
   cd docker
   cp env.sh.example env.sh
   # 编辑 env.sh 配置文件
   vim env.sh
   ```

3. **启动服务**
   ```bash
   # 构建并启动所有服务
   docker-compose up -d
   
   # 查看服务状态
   docker-compose ps
   ```

4. **访问系统**
   - 前端界面：http://localhost:80
   - API 文档：http://localhost:8000/docs

### 手动部署

```bash
# 1. 进入所需模块目录
cd cloud-admin  # 或其他模块

# 2. 构建 Docker 镜像
docker build -t cloud-admin:latest .

# 3. 修改 docker-compose.yml 中的镜像名称
# 4. 启动服务
docker-compose up -d
```

## 📖 使用指南

### SNMP 设备接入

1. **添加 SNMP 设备**
   - 进入 CMDB 模块
   - 选择"设备管理" → "添加设备"
   - 配置 SNMP 连接参数

2. **配置监控指标**
   - 选择需要监控的 OID
   - 设置采集频率和告警阈值
   - 启用自动发现功能

3. **查看监控数据**
   - 访问设备监控页面
   - 查看实时数据和历史趋势
   - 配置告警通知

## 🤝 贡献指南

欢迎提交 Issue 和 Pull Request 来帮助改进项目！

1. Fork 本项目
2. 创建特性分支 (`git checkout -b feature/AmazingFeature`)
3. 提交更改 (`git commit -m 'Add some AmazingFeature'`)
4. 推送到分支 (`git push origin feature/AmazingFeature`)
5. 开启 Pull Request

## 📄 许可证

本项目基于 [MIT License](LICENSE) 开源协议。

## 🙏 致谢

- 感谢 [codo](https://github.com/opendevops-cn/codo) 开源项目提供的基础框架

---

<div align="center">

**⭐ 如果这个项目对您有帮助，请给我一个 Star！**

</div>
