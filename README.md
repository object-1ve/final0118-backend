# 智能客服语音质检系统 (Speech QC System)

这是一个基于 FastAPI 和 Vue 3 开发的智能客服语音质检系统，旨在通过语音情感识别技术自动评估客服通话质量，提供多维度的员工绩效分析和排名。

## 📁 项目结构

```
.
├── app/                        # 后端核心代码 (FastAPI)
│   ├── core/                   # 核心配置 (Config, Auth, Database)
│   ├── models/                 # 数据库模型与 Pydantic Schemas
│   ├── routers/                # API 路由接口 (Audio, Auth, Quality, Users)
│   ├── services/               # 业务逻辑服务 (音频处理, 质量评分)
│   └── ...
├── features/                   # 特征提取与模型相关
├── final0118-frontend/         # 前端项目 (Vue 3 + Vite)
├── sql/                        # 数据库初始化脚本
├── main.py                     # 后端启动入口
└── requirements.txt            # Python 依赖列表
```

## 🚀 技术栈

### 后端
- **框架**: FastAPI
- **数据库**: MySQL + SQLAlchemy
- **认证**: OAuth2 with JWT
- **音频处理**: Librosa
- **机器学习**: 自定义语音情感识别模型 (SER)

### 前端
- **框架**: Vue 3
- **构建工具**: Vite
- **UI 组件库**: Element Plus
- **数据可视化**: ECharts
- **状态管理**: Pinia

## ✨ 主要功能

1. **用户管理**
   - 用户注册、登录、鉴权 (支持管理员、质检员、普通用户角色)
   - 个人信息管理

2. **音频管理**
   - 音频文件上传 (支持单文件及批量上传)
   - 音频格式自动校验与转换
   - 在线音频播放与下载

3. **智能质检**
   - 自动语音情感识别 (愤怒, 开心, 中性, 悲伤, 惊讶)
   - 基于情感概率的多维度质量打分
   - 自动生成质检报告 (评分等级: A/B/C/D/E)

4. **数据分析**
   - **员工画像**: 个人通话质量统计、情感分布图
   - **绩效排名**: 基于平均分、合格率等多维度生成员工排行榜
   - **趋势分析**: 质检分数的时间趋势监控

## 🛠️ 部署说明

### 后端启动
1. 安装依赖:
   ```bash
   pip install -r requirements.txt
   ```
2. 配置环境变量 (参考 `.env.example`)
3. 启动服务:
   ```bash
   python main.py
   ```

### 前端启动
1. 进入前端目录:
   ```bash
   cd final0118-frontend
   ```
2. 安装依赖:
   ```bash
   npm install
   ```
3. 启动开发服务器:
   ```bash
   npm run dev
   ```

## 📝 数据库配置
请参考 `sql/` 目录下的 SQL 脚本进行数据库初始化，主要表结构包括：
- `users`: 用户表
- `call_records`: 通话记录表
- `customer_service_quality_records`: 质检结果表

## ⚖️ 评分算法
系统采用混合评分机制，综合考虑以下因素：
- **基础分**: 预设基准分
- **情感得分**: 基于积极/消极情感概率加权
- **情感冲击**: 愤怒等负面情绪对分数的惩罚权重
- **分布比例**: 积极/中性/消极情感在通话中的时间占比
