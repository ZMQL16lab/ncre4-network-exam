#!/bin/bash
# lztOS 四级网络工程师刷题系统 - 安装脚本

set -e

GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

echo -e "${GREEN}========================================${NC}"
echo -e "${GREEN}zmql 四级网络工程师刷题系统 安装程序${NC}"
echo -e "${GREEN}========================================${NC}"

# 1. 检查 Python 依赖
echo -e "\n${YELLOW}[1/5] 检查 Python 依赖...${NC}"
if ! python3 -c "import PIL" 2>/dev/null; then
    echo "安装 Pillow（图片处理库）..."
    pip install --user pillow
fi

# 2. 创建应用目录
echo -e "\n${YELLOW}[2/5] 创建应用目录...${NC}"
mkdir -p ~/.local/share/ncre4
cp main.py danxuan.json duoxuan.json ~/.local/share/ncre4/

# 3. 复制图标（如果存在）
echo -e "\n${YELLOW}[3/5] 安装图标...${NC}"
if [ -f "icon.png" ]; then
    cp icon.png ~/.local/share/icons/ncre4.png
else
    # 使用系统默认图标
    echo "未找到 icon.png，将使用系统默认图标"
fi

# 4. 创建启动脚本
echo -e "\n${YELLOW}[4/5] 创建启动脚本...${NC}"
cat > ~/.local/bin/ncre4 << 'EOF'
#!/bin/bash
cd ~/.local/share/ncre4
python3 main.py
EOF
chmod +x ~/.local/bin/ncre4

# 5. 创建 .desktop 文件
echo -e "\n${YELLOW}[5/5] 创建桌面快捷方式...${NC}"
cat > ~/.local/share/applications/ncre4.desktop << EOF
[Desktop Entry]
Name=四级网络工程师刷题
Comment=全国计算机等级考试四级网络工程师备考工具
Exec=/home/${USER}/.local/bin/ncre4
Icon=${HOME}/.local/share/icons/ncre4.png
Terminal=false
Type=Application
Categories=Education;Utility;
Keywords=exam;network;ncre;
StartupWMClass=NCRE4
EOF

echo -e "\n${GREEN}========================================${NC}"
echo -e "${GREEN}安装完成！${NC}"
echo -e "${GREEN}========================================${NC}"
echo -e "在应用菜单中搜索「四级网络工程师刷题」即可启动"
echo -e "或直接在终端运行: ncre4"

# 询问是否立即启动
read -p "是否立即启动？ (y/N): " -n 1 -r
echo
if [[ $REPLY =~ ^[Yy]$ ]]; then
    ~/.local/bin/ncre4
fi