# 构建阶段
FROM node:18-alpine as build-stage

# 配置阿里云Alpine镜像源（加速apk安装）
RUN sed -i 's/dl-cdn.alpinelinux.org/mirrors.aliyun.com/g' /etc/apk/repositories

# 设置工作目录
WORKDIR /app

# 复制package文件
COPY package*.json ./

# 设置npm国内源
RUN npm config set registry https://registry.npmmirror.com

# 安装依赖
RUN npm ci --only=production

# 复制源代码
COPY . .

# 构建应用
RUN npm install && npm run build

# 生产阶段
FROM nginx:alpine

# 配置阿里云Alpine镜像源并安装工具（加速下载）
RUN sed -i 's/dl-cdn.alpinelinux.org/mirrors.aliyun.com/g' /etc/apk/repositories && \
    apk add --no-cache iputils wget

# 复制构建结果
COPY --from=build-stage /app/dist /usr/share/nginx/html

# 创建SSL目录
RUN mkdir -p /etc/nginx/ssl

# 暴露端口
EXPOSE 80 443

# 启动nginx
CMD ["nginx", "-g", "daemon off;"]
