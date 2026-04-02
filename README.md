# Primer Design System

同源重组引物设计系统。

当前项目支持：
- 线性化 backbone 输入，默认全长保留
- 单 insert 分别重组
- 多 insert 一起拼接
- 分组配对输入
- Excel 结果导出
- SnapGene TSV 导出

## 项目结构

- `backend/`：FastAPI 后端
- `frontend/`：React + Vite 前端
- `tests/`：测试
- `sample_data/`：示例导入文件
- `start_primer_design.bat` / `start_primer_design.ps1`：Windows 一键启动
- `stop_primer_design.bat` / `stop_primer_design.ps1`：Windows 一键关闭

## 环境要求

- Python 3
- Node.js 与 npm
- Windows 用户可直接使用仓库自带脚本启动

后端默认地址：`http://127.0.0.1:8000`

前端默认地址：`http://127.0.0.1:5173`

前端当前固定请求：`http://127.0.0.1:8000/api`

## 启动方式

### Windows 一键启动

直接双击：

- `start_primer_design.bat`

它会自动：
- 创建后端虚拟环境（如不存在）
- 安装后端依赖
- 启动后端 `uvicorn`
- 安装前端依赖（如不存在）
- 启动前端 Vite
- 自动打开浏览器

关闭时双击：

- `stop_primer_design.bat`

### 手动启动

#### 1. 启动后端

```bash
python -m venv backend/.venv
backend/.venv/Scripts/python.exe -m pip install -r backend/requirements.txt
backend/.venv/Scripts/python.exe -m uvicorn app.main:app --app-dir backend --host 127.0.0.1 --port 8000
```

Linux / macOS 可改为：

```bash
python3 -m venv backend/.venv
backend/.venv/bin/pip install -r backend/requirements.txt
backend/.venv/bin/python -m uvicorn app.main:app --app-dir backend --host 127.0.0.1 --port 8000
```

#### 2. 启动前端

```bash
cd frontend
npm install
npm run dev -- --host 127.0.0.1 --port 5173
```

#### 3. 健康检查

访问：

- `http://127.0.0.1:8000/health`

## 使用方法

1. 填写 backbone 名称和 backbone 序列
2. 选择输入模式：
   - 上传文件
   - 在线粘贴
   - 分组配对
3. 选择组装模式：
   - 分别重组
   - 一起拼接
4. 先生成预览
5. 再生成引物
6. 需要时导出：
   - Excel：`导出结果`
   - SnapGene：`导出 SnapGene`

## 输入格式

### 文件上传支持

- `.csv`
- `.xlsx`
- `.xls`

### 最简格式

只提供 `sequence` 列：

```csv
sequence
ATGCATGCATGC
GGCCGGCCGGCC
```

### 常用格式

提供 `name + sequence` 两列：

```csv
name,sequence
insert_A,ATGCATGCATGC
insert_B,GGCCGGCCGGCC
```

也支持第三列 `orientation`：

```csv
name,sequence,orientation
insert_A,ATGCATGCATGC,+
insert_B,GGCCGGCCGGCC,-
```

默认方向为 `+`（5′→3′）。

### 完整模板

也支持完整列：

- `construct_name`
- `group_id`
- `insert_name`
- `order`
- `sequence`
- `orientation`

可参考示例文件：

- `sample_data/insert_template.csv`

### 在线粘贴

支持：
- 直接粘贴序列，每行一个 insert
- 粘贴 `name + sequence`
- 直接粘贴 Excel 两列内容

## 测试与验证

### 后端测试

Windows：

```bash
backend/.venv/Scripts/python.exe -m pytest
```

Linux / macOS：

```bash
backend/.venv/bin/python -m pytest
```

### 前端构建

```bash
npm --prefix frontend run build
```

## 注意事项

- 当前前端 API 地址是硬编码的：`http://127.0.0.1:8000/api`
- 如果你修改了前后端端口，前端请求地址也要一起调整
- 当前仓库更偏本地运行与手动部署，不包含生产级 systemd / Nginx / HTTPS 配置
