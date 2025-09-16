# Cloud-frontend

多云管理平台（闲云 - Leisure Cloud）前端

### 2、开发人员

陈旭

### 3、开发环境

node >= 10

npm 6.14.5

vue 2.0

VsCode latest

### 4、工程结构

```
├── docker			 		--------------------------------docker配置
├── public					--------------------------------公共资源
├── src						--------------------------------主要模块
├── releases				--------------------------------资源
├── Dockerfile				--------------------------------Dockerfile文件
├── vue.config.js	 		--------------------------------vue配置文件
```

### 5、编译方式

```
# 克隆项目
git clone ****

# 进入项目目录
cd web

# 安装依赖
# 建议不要直接使用 cnpm 安装依赖，会有各种诡异的 bug。可以通过如下操作解决 npm 下载速度慢的问题
npm install --registry=https://registry.npm.taobao.org

# 启动开发环境
npm run dev
```

浏览器访问 http://localhost:81

```
# 编译
npm run build
```

### 6、安装部署描述

采用docker方式部署该项目，具体步骤如下：

```
# 项目构建完成后，将编译后的文件进行压缩放到releases目录下命名与Dockerfile内配置的一致
# 构建镜像
docker build -t 镜像名 .
```