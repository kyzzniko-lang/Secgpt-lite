# 超算 BW 实例环境重建手册

> 适用:国家超算互联网 华中一区【A区】异构加速卡BW(DCU/DTK 26.04)Notebook 实例
> 实例于 2026-08-23 19:40 销毁后,按本手册重建(所有原料在本地 D:\AI_models\downloads\)
> 首次搭建日期:2026-08-20,验证结果:Qwen3-8B LoRA 50 步冒烟测试通过

## 本地原料清单(D:\AI_models\downloads\)

| 目录/文件 | 内容 | 用途 |
|-----------|------|------|
| `wheels/` | 106 个 manylinux wheel(已剔除 torch 全家桶) | 离线安装 llamafactory 及依赖 |
| `fix/numpy-1.26.4-*.whl` | numpy 1.26.4 | 降级(DTK torch 按 numpy1.x 编译,装完 bundle 必须降回) |
| `Qwen3-8B/` | 16.3GB 权重 | 冒烟/流程验证模型 |
| `sec_smoke.json` + `dataset_info.json` | 20 条安全问答冒烟数据集 | 离线冒烟测试 |
| `smoke_qwen3_8b.yaml` | 冒烟训练配置 | — |

连接方式:`ssh -p 10894 root@ssh.zzai.scnet.cn`(密钥 `~/.ssh/scnet_ed25519`,新实例端口会变,以控制台为准;新实例需重新装公钥,公钥在本地 `~/.ssh/scnet_ed25519.pub`)

## 重建步骤(约 20 分钟)

```bash
# 1. 环境变量(每次 SSH 会话都要,或写进 ~/.bashrc)
source /opt/dtk-26.04/env.sh

# 2. 验证基础环境
python -c "import torch; print(torch.__version__, torch.cuda.is_available())"
# 应输出: 2.9.0+das.opt1.dtk2604 True

# 3. 传输(在本地 Windows 执行,端口按新实例改)
scp -P <端口> -i ~/.ssh/scnet_ed25519 -r D:/AI_models/downloads/wheels root@ssh.zzai.scnet.cn:/root/works/
scp -P <端口> -i ~/.ssh/scnet_ed25519 D:/AI_models/downloads/fix/numpy-1.26.4-*.whl root@ssh.zzai.scnet.cn:/root/works/
scp -P <端口> -i ~/.ssh/scnet_ed25519 D:/AI_models/downloads/{sec_smoke.json,dataset_info.json,smoke_qwen3_8b.yaml} root@ssh.zzai.scnet.cn:/root/works/
# 模型(16GB,约30-45分钟,可后台):
tar -C D:/AI_models/downloads -cf - Qwen3-8B | ssh -p <端口> -i ~/.ssh/scnet_ed25519 root@ssh.zzai.scnet.cn "mkdir -p /root/works/models && tar -xf - -C /root/works/models/"

# 4. 离线安装(实例上执行)
cd /root/works/wheels
pip install --no-deps $(ls *.whl)          # 全部 no-deps,bundle 是完整闭包
pip install --no-deps --force-reinstall /root/works/numpy-1.26.4-*.whl   # 关键:降回 numpy1

# 5. 建桩(见下方"桩说明")
# 6. 写 sitecustomize.py(见下方)
# 7. 建数据目录并放数据
mkdir -p /root/works/data && mv /root/works/sec_smoke.json /root/works/dataset_info.json /root/works/data/

# 8. 冒烟验证(单卡)
CUDA_VISIBLE_DEVICES=0 llamafactory-cli train /root/works/smoke_qwen3_8b.yaml
# 成功标志:loss 从 ~2.3 降到 ~1.4,34 秒跑完 50 步
```

## 踩坑记录(每一条都是实际踩过的)

1. **libgalaxyhip.so.5 找不到** → `source /opt/dtk-26.04/env.sh`,非交互 SSH 不会自动加载;
2. **实例完全断网** → 所有东西本地下载后 scp,镜像源不可用;
3. **绝不能 pip install torch / 在线升级** → 会覆盖 DTK 定制版 torch(2.9.0+das),必须离线、no-deps;
4. **numpy 2.x 与 DTK torch 不兼容** → bundle 装完必须强制降回 numpy 1.26.4;
5. **llamafactory 硬依赖 torchaudio/torchvision** → pip 解析会失败,用 --no-deps + 桩绕过;
6. **torchvision 桩必须完整** → transformers 导入链需要 torchvision.io(ImageReadMode, decode_image)、transforms(InterpolationMode 完整枚举)、transforms.functional(pil_to_tensor)、transforms.v2.functional,缺一个都炸;
7. **DTK torch 的 SDPA flash/mem-efficient 后端损坏**(报 flash_attn_2_cuda*.so)→ sitecustomize.py 全局禁用,退 math 后端;
8. **flash_attn 参数不接受空串** → 用 `flash_attn: sdpa`(配合第 7 条的 sitecustomize);
9. **llamafactory 自动按可见卡数起 DDP** → 单卡测试加 `CUDA_VISIBLE_DEVICES=0`;
10. **alpaca 数据集必须带 input 字段**(可为空串),alpaca_zh_demo 等内置演示集需联网下载,断网环境用自建数据。

## 桩文件内容(步骤 5,直接粘贴)

```bash
SITE=/usr/local/lib/python3.11/site-packages
# torchaudio 桩
mkdir -p $SITE/torchaudio && echo '__version__ = "2.9.0"' > $SITE/torchaudio/__init__.py
# torchvision 桩(完整结构)
mkdir -p $SITE/torchvision/io $SITE/torchvision/transforms/functional $SITE/torchvision/transforms/v2/functional
echo '__version__ = "0.10.0"' > $SITE/torchvision/__init__.py
cat > $SITE/torchvision/io/__init__.py << 'EOF'
from enum import Enum
class ImageReadMode(Enum):
    UNCHANGED = 0; GRAY = 1; GRAY_ALPHA = 2; RGB = 3; RGB_ALPHA = 4
def decode_image(*a, **k):
    raise RuntimeError('torchvision stub')
def read_image(*a, **k):
    raise RuntimeError('torchvision stub')
EOF
cat > $SITE/torchvision/transforms/__init__.py << 'EOF'
from enum import Enum
class InterpolationMode(Enum):
    NEAREST = 0; NEAREST_EXACT = 1; BILINEAR = 2; BICUBIC = 3; LANCZOS = 4; BOX = 5; HAMMING = 6
EOF
cat > $SITE/torchvision/transforms/functional/__init__.py << 'EOF'
def _stub(*a, **k):
    raise RuntimeError('torchvision stub')
pil_to_tensor = to_tensor = resize = normalize = to_pil_image = _stub
EOF
cp $SITE/torchvision/transforms/functional/__init__.py $SITE/torchvision/transforms/v2/functional/__init__.py
cat > $SITE/torchvision/transforms/v2/__init__.py << 'EOF'
from enum import Enum
class InterpolationMode(Enum):
    NEAREST = 0; NEAREST_EXACT = 1; BILINEAR = 2; BICUBIC = 3; LANCZOS = 4; BOX = 5; HAMMING = 6
class Transform:
    pass
EOF
```

## sitecustomize.py(步骤 6,直接粘贴)

```bash
cat > /usr/local/lib/python3.11/site-packages/sitecustomize.py << 'EOF'
# DTK torch: flash/mem-efficient SDPA backends fail to load their kernels.
# Force the math backend globally so transformers' sdpa attention works.
try:
    import torch.backends.cuda as _bc
    _bc.enable_flash_sdp(False)
    _bc.enable_mem_efficient_sdp(False)
    _bc.enable_math_sdp(True)
except Exception:
    pass
EOF
```

## 实测性能基线(2026-08-20,单卡 BW)

- Qwen3-8B LoRA bf16(rank 8,cutoff 512,batch 1,梯度检查点,math 注意力后端):
  **1.469 样本/秒**(~700+ tokens/s),50 步 34 秒;
- 外推 27B(按参数量线性折算,仅供排期参考):单卡约 220 tokens/s → 3~5K 样本×3 epoch 约 10 小时,双卡约 5 小时(DDP 2 卡通信未实测,P2 阶段先验证);
- 模型从磁盘加载约 1.5~2 分钟。

## 下一步(P2:27B 正式训练)

1. 主线:Qwen3.8-27B——需先离线升级 transformers+llamafactory(当前版本无 qwen3_8 模板,但 qwen3_5/3.6 有);
2. 退路:Qwen3.5-27B / Qwen3.6-27B(当前环境直接支持,模板已确认存在);
3. 双卡 DDP 在 DTK 上未验证,正式训练前先小步数测试(RCCL/gloo 通信)。

---

## ⭐ 2026-08-21 重大更新:持久存储已启用(实例销毁不再是灾难)

**`/public/home/ackubswoti`(登录节点与 Notebook 实例共享,9.2PB 文件系统)已备份所有关键资产:**

```
/public/home/ackubswoti/secgpt/
├── models/Qwen3-8B/       (16GB,免重传)
├── models/Qwen3.8-27B/    (52GB,免重传!)
├── data/                  (训练数据+评测集)
└── *.yaml / *.json / *.py (配置与脚本)
```

- **实例销毁后重建**:新实例 → 挂载同一 /public/home → `cp -r /public/home/ackubswoti/secgpt/models/* /root/works/models/`(内网 ~600MB/s,2 分钟)→ 按"重建步骤"装环境(约 20 分钟)→ 开工。**不再需要从本地重传 70GB**;
- **登录节点直连**:`ssh -i ~/.ssh/scnet_ed25519 -p 65032 ackubswoti@zzeshell.scnet.cn`(公钥已装,免密),随时可查看/取回文件,不消耗任何算力额度;
- 新增踩坑记录:①聊天窗口粘贴私钥会损坏(base64 丢字符),私钥只能走文件传输;②`pkill -f` 匹配串会误杀自身 shell,且绝对路径启动的进程要用 PID 杀;③`cd xxx && A & B &` 中 B 不继承 cd,启动后台服务一律用绝对路径。
